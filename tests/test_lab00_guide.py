"""Checks for the Lab00 setup guide (labs/lab00/README.md).

The guide quotes lines that students should look for in the terminal. These
tests run the same tools and check that they still print those lines, so an
update of uv or JupyterLab that changes them shows up as a failing test. They
also check the links inside the guide, and that JupyterLab and its kernel are
reachable only from this computer, as the guide says when it explains the
encryption warning.
"""

import ipaddress
import json
import os
import queue
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path

import psutil
import pytest

GUIDE = Path(__file__).resolve().parents[1] / "labs" / "lab00" / "README.md"

URL_HEADER = "Or copy and paste one of these URLs:"
PORT_IN_USE = "The port {} is already in use, trying another port."
NO_PROJECT = "error: No `pyproject.toml` found in current directory or any parent directory"
KERNEL_WARNING = "Kernel is running over TCP without encryption."


def guide_text():
    return GUIDE.read_text(encoding="utf-8")


def github_heading_anchor(heading):
    """Return the anchor GitHub gives a Markdown heading."""
    text = re.sub(r"[^\w\- ]", "", heading.strip().lower())
    return text.replace(" ", "-")


def test_guide_section_links_match_headings():
    text = guide_text()
    headings = re.findall(r"^#{1,6} (.+)$", text, flags=re.MULTILINE)
    anchors = {github_heading_anchor(heading) for heading in headings}
    links = re.findall(r"\]\(#([^)]+)\)", text)
    assert links, "the guide has no links to its own sections"
    assert sorted(set(links) - anchors) == []


def test_guide_file_links_point_to_existing_files():
    links = re.findall(r"\]\(([^)#:]+)(?:#[^)]*)?\)", guide_text())
    missing = [link for link in links if not (GUIDE.parent / link).exists()]
    assert missing == []


def test_uv_reports_missing_project_outside_the_course_folder(tmp_path):
    assert NO_PROJECT in guide_text()
    uv = os.environ.get("UV") or shutil.which("uv")
    if not uv:
        pytest.skip("uv is not on PATH")
    result = subprocess.run(
        [uv, "sync", "--locked"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=120,
    )
    assert result.returncode != 0
    assert NO_PROJECT in result.stderr


def read_log_until(process, finished, timeout):
    """Collect output lines of a running process until finished(lines) is true."""
    pending = queue.Queue()

    def forward():
        for line in process.stdout:
            pending.put(line.rstrip())

    threading.Thread(target=forward, daemon=True).start()
    lines = []
    deadline = time.monotonic() + timeout
    while not finished(lines) and time.monotonic() < deadline:
        try:
            lines.append(pending.get(timeout=1))
        except queue.Empty:
            if process.poll() is not None:
                break
    return lines


def first_url_after_header(lines):
    for index, line in enumerate(lines):
        if line.strip() == URL_HEADER:
            for following in lines[index + 1 :]:
                if following.strip().startswith("http://localhost:"):
                    return following.strip()
    return None


def test_jupyterlab_prints_the_lines_quoted_in_the_guide(tmp_path):
    text = guide_text()
    assert URL_HEADER in text
    assert PORT_IN_USE.format(8888) in text
    assert "http://localhost:8888/lab?token=" in text

    env = dict(os.environ, PYTHONUTF8="1", JUPYTER_RUNTIME_DIR=str(tmp_path / "runtime"))
    with socket.socket() as busy:
        # Keep one port busy, as another running JupyterLab would.
        busy.bind(("127.0.0.1", 0))
        busy.listen()
        port = busy.getsockname()[1]
        server = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "jupyter",
                "lab",
                "--no-browser",
                f"--port={port}",
                f"--ServerApp.root_dir={tmp_path}",
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            env=env,
        )
        try:
            log = read_log_until(server, first_url_after_header, timeout=120)
        finally:
            server.terminate()
            server.wait(timeout=60)

    joined = "\n".join(log)
    assert PORT_IN_USE.format(port) in joined, joined
    url = first_url_after_header(log)
    assert url, joined
    match = re.fullmatch(r"http://localhost:(\d+)/lab\?token=\w+", url)
    assert match, url
    assert int(match.group(1)) != port


def listening_addresses(process):
    try:
        connections = process.net_connections(kind="inet")
    except psutil.Error:  # the process has just ended
        return set()
    return {connection.laddr.ip for connection in connections if connection.status == psutil.CONN_LISTEN}


def is_kernel(process):
    try:
        return "ipykernel_launcher" in " ".join(process.cmdline())
    except psutil.Error:
        return False


def test_jupyterlab_and_kernel_listen_only_on_this_computer(tmp_path):
    assert KERNEL_WARNING in guide_text()
    token = "lab00-guide-test"
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    env = dict(os.environ, PYTHONUTF8="1", JUPYTER_RUNTIME_DIR=str(tmp_path / "runtime"))
    server = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "jupyter",
            "lab",
            "--no-browser",
            f"--port={port}",
            f"--ServerApp.token={token}",
            f"--ServerApp.root_dir={tmp_path}",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        env=env,
    )
    base = f"http://127.0.0.1:{port}/api"
    headers = {"Authorization": f"token {token}", "Content-Type": "application/json"}
    kernel_id = None
    try:
        deadline = time.monotonic() + 120
        while True:
            try:
                status = urllib.request.Request(f"{base}/status", headers=headers)
                urllib.request.urlopen(status, timeout=5).close()
                break
            except OSError:
                assert time.monotonic() < deadline, "JupyterLab did not start"
                time.sleep(0.5)
        request = urllib.request.Request(
            f"{base}/kernels", data=b'{"name": "python3"}', headers=headers, method="POST"
        )
        with urllib.request.urlopen(request, timeout=120) as response:
            kernel_id = json.load(response)["id"]

        # On Windows, python.exe in a virtual environment starts the real
        # interpreter as a child process, so look at the whole process tree.
        server_tree = [psutil.Process(server.pid)]
        kernel_addresses = set()
        deadline = time.monotonic() + 120
        while not kernel_addresses and time.monotonic() < deadline:
            server_tree = [psutil.Process(server.pid), *psutil.Process(server.pid).children(recursive=True)]
            kernel_addresses = set().union(*(listening_addresses(p) for p in server_tree if is_kernel(p)))
            time.sleep(0.5)
        assert kernel_addresses, "the kernel did not start listening"
        server_addresses = set().union(*(listening_addresses(p) for p in server_tree if not is_kernel(p)))
        assert server_addresses, "JupyterLab is not listening"

        addresses = kernel_addresses | server_addresses
        assert all(ipaddress.ip_address(address).is_loopback for address in addresses), addresses

        connection_files = list((tmp_path / "runtime").glob("kernel-*.json"))
        assert connection_files
        for connection_file in connection_files:
            connection = json.loads(connection_file.read_text(encoding="utf-8"))
            assert ipaddress.ip_address(connection["ip"]).is_loopback, connection["ip"]
    finally:
        if kernel_id:
            stop = urllib.request.Request(f"{base}/kernels/{kernel_id}", headers=headers, method="DELETE")
            urllib.request.urlopen(stop, timeout=60).close()
        server.terminate()
        server.wait(timeout=60)

