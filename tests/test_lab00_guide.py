"""Checks for the Lab00 setup guide (labs/lab00/README.md).

The guide quotes lines that students should look for in the terminal. These
tests run the same tools and check that they still print those lines, so an
update of uv or JupyterLab that changes them shows up as a failing test. They
also check the links inside the guide, and that JupyterLab and its kernel are
reachable only from this computer, as the guide says when it explains the
encryption warning.

Stopping JupyterLab after such a test is cleanup, kept apart from the checks:
it also runs when a check fails, stops the processes JupyterLab started, and
kills what does not stop in time with a warning that keeps the server output
(see stop), so a slow shutdown neither fails the checks nor goes unnoticed.
"""

import contextlib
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
import warnings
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


SHUTDOWN_LIMIT = 60  # seconds that JupyterLab and the processes it started get to stop when asked
KILL_LIMIT = 10  # seconds to wait for processes that were killed


class SlowShutdown(UserWarning):
    """JupyterLab, or a process it started, did not stop in time after the test and was killed."""


class ServerOutput:
    """The output lines of a running process, collected in the background as they come."""

    def __init__(self, process):
        self.process = process
        self.pending = queue.Queue()
        self.lines = []
        self.reader = threading.Thread(target=self.forward, daemon=True)
        self.reader.start()

    def forward(self):
        for line in self.process.stdout:
            self.pending.put(line.rstrip())

    def read_until(self, finished, timeout):
        """Collect lines until finished(lines) is true, the process ends or timeout seconds pass; return them."""
        deadline = time.monotonic() + timeout
        while not finished(self.lines) and time.monotonic() < deadline:
            try:
                self.lines.append(self.pending.get(timeout=1))
            except queue.Empty:
                if self.process.poll() is not None:
                    break
        return list(self.lines)

    def everything(self):
        """All lines, also those printed while the process was stopping (call it once the process has ended)."""
        self.reader.join(timeout=KILL_LIMIT)
        while not self.pending.empty():
            self.lines.append(self.pending.get())
        return list(self.lines)


def stop(server, output=None):
    """Stop the server and every process it started; kill those that do not stop within SHUTDOWN_LIMIT.

    The processes it started (on Windows the interpreter behind python.exe of the virtual environment,
    and the kernels) are asked to stop together with it. Killing is cleanup, not a result of the test, so
    it gives a SlowShutdown warning with the names of the killed processes and the server's last output
    lines instead of failing the test; a process that cannot be stopped at all fails it.
    """
    try:
        started = psutil.Process(server.pid).children(recursive=True)
    except psutil.NoSuchProcess:
        started = []
    server.terminate()
    for process in started:
        try:
            process.terminate()
        except psutil.NoSuchProcess:
            pass
    deadline = time.monotonic() + SHUTDOWN_LIMIT
    try:
        server.wait(timeout=SHUTDOWN_LIMIT)
    except subprocess.TimeoutExpired:
        pass
    _, still_running = psutil.wait_procs(started, timeout=max(0, deadline - time.monotonic()))
    killed = []
    if server.poll() is None:
        killed.append(f"the server (pid {server.pid})")
        server.kill()
    for process in still_running:
        try:
            killed.append(f"{process.name()} (pid {process.pid})")
            process.kill()
        except psutil.NoSuchProcess:
            pass
    if not killed:
        return
    try:
        server.wait(timeout=KILL_LIMIT)
    except subprocess.TimeoutExpired:
        pass
    _, left = psutil.wait_procs(still_running, timeout=KILL_LIMIT)
    assert server.poll() is not None and not left, f"could not stop: {', '.join(killed)}"
    log = output.everything()[-40:] if output else ["(the output was not collected)"]
    warnings.warn(
        SlowShutdown(
            f"did not stop within {SHUTDOWN_LIMIT} s and was killed: {', '.join(killed)}. "
            "Last lines of the server's output:\n" + "\n".join(log)
        ),
        stacklevel=2,
    )


@contextlib.contextmanager
def running(command, env=None):
    """Run command with its output collected; on leaving, also after a failed check, stop it (see stop)."""
    server = subprocess.Popen(
        command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", env=env
    )
    output = ServerOutput(server)
    try:
        yield server, output
    finally:
        stop(server, output)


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
        command = [
            sys.executable,
            "-m",
            "jupyter",
            "lab",
            "--no-browser",
            f"--port={port}",
            f"--ServerApp.root_dir={tmp_path}",
        ]
        # The checks are about what JupyterLab prints; stopping it afterwards is cleanup (see stop).
        with running(command, env) as (server, output):
            log = output.read_until(first_url_after_header, timeout=120)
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
        try:
            if kernel_id:
                shutdown = urllib.request.Request(f"{base}/kernels/{kernel_id}", headers=headers, method="DELETE")
                urllib.request.urlopen(shutdown, timeout=60).close()
        finally:
            stop(server)



# Stopping JupyterLab after a test. The checks above are about what JupyterLab prints and where it
# listens; stopping it is cleanup. These tests run small Python programs in its place.


def python(code):
    """A command that runs code in Python with unbuffered output, standing in for JupyterLab."""
    return [sys.executable, "-u", "-c", code]


def is_running(pid):
    try:
        return psutil.Process(pid).status() != psutil.STATUS_ZOMBIE
    except psutil.NoSuchProcess:
        return False


def test_a_server_that_stops_in_time_is_stopped_without_a_warning():
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        with running(python("import time; print('ready'); time.sleep(60)")) as (server, output):
            assert output.read_until(lambda lines: "ready" in lines, timeout=30) == ["ready"]
    assert server.poll() is not None
    assert [warning for warning in caught if issubclass(warning.category, SlowShutdown)] == []


def server_with_a_child(child_code):
    """Code for a server that starts a child process running child_code, prints its pid and waits."""
    return (
        "import subprocess, sys, time\n"
        f"child = subprocess.Popen([sys.executable, '-c', {child_code!r}])\n"
        "print(child.pid)\n"
        "time.sleep(60)\n"
    )


def wait_until_stopped(pid, seconds=10):
    deadline = time.monotonic() + seconds
    while is_running(pid) and time.monotonic() < deadline:
        time.sleep(0.1)
    return not is_running(pid)


def test_processes_started_by_the_server_are_stopped_too(monkeypatch):
    # A child that stops when asked must not wait for the limit, nor be killed with a warning.
    monkeypatch.setattr(sys.modules[__name__], "SHUTDOWN_LIMIT", 5)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        with running(python(server_with_a_child("import time; time.sleep(60)"))) as (server, output):
            child = int(output.read_until(lambda lines: len(lines) == 1, timeout=30)[0])
            assert is_running(child)
    assert server.poll() is not None
    assert wait_until_stopped(child), "a process that the server started is still running"
    assert [warning for warning in caught if issubclass(warning.category, SlowShutdown)] == []


@pytest.mark.skipif(sys.platform == "win32", reason="on Windows terminate() ends a process at once, so it cannot be ignored")
def test_a_started_process_that_does_not_stop_in_time_is_killed_with_a_warning(monkeypatch):
    monkeypatch.setattr(sys.modules[__name__], "SHUTDOWN_LIMIT", 1)
    stubborn = "import signal, time; signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(60)"
    with pytest.warns(SlowShutdown) as caught:
        with running(python(server_with_a_child(stubborn))) as (server, output):
            child = int(output.read_until(lambda lines: len(lines) == 1, timeout=30)[0])
            time.sleep(0.5)  # let the child ignore SIGTERM before it is asked to stop
    message = str(caught[0].message)
    assert f"(pid {child})" in message and f"pid {server.pid}" not in message, "only the child was killed"
    assert wait_until_stopped(child)


def test_the_server_is_stopped_when_a_check_fails():
    with pytest.raises(AssertionError, match="the check of the output"):
        with running(python("import time; print('ready'); time.sleep(60)")) as (server, output):
            output.read_until(lambda lines: "ready" in lines, timeout=30)
            raise AssertionError("the check of the output")
    assert server.poll() is not None


@pytest.mark.skipif(sys.platform == "win32", reason="on Windows terminate() ends a process at once, so it cannot be ignored")
def test_a_server_that_does_not_stop_in_time_is_killed_with_its_log_in_a_warning(monkeypatch):
    monkeypatch.setattr(sys.modules[__name__], "SHUTDOWN_LIMIT", 1)
    code = (
        "import signal, time\n"
        "signal.signal(signal.SIGTERM, lambda *arguments: print('asked to stop, still running'))\n"
        "print('ready')\n"
        "time.sleep(60)\n"
    )
    with pytest.warns(SlowShutdown) as caught:
        with running(python(code)) as (server, output):
            output.read_until(lambda lines: "ready" in lines, timeout=30)
    message = str(caught[0].message)
    assert "did not stop within 1 s" in message and f"pid {server.pid}" in message
    assert "asked to stop, still running" in message, "the server's own output is kept"
    assert server.poll() is not None
