"""Checks for the Lab00 setup guide (labs/lab00/README.md).

The guide quotes lines that students should look for in the terminal. These
tests run the same tools and check that they still print those lines, so an
update of uv or JupyterLab that changes them shows up as a failing test. They
also check the links inside the guide.
"""

import os
import queue
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

GUIDE = Path(__file__).resolve().parents[1] / "labs" / "lab00" / "README.md"

URL_HEADER = "Or copy and paste one of these URLs:"
PORT_IN_USE = "The port {} is already in use, trying another port."
NO_PROJECT = "error: No `pyproject.toml` found in current directory or any parent directory"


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
