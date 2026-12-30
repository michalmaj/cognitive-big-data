"""Preparation of lab data from the course data releases by labs/course_data.py, without GitHub and without the internet.

The module downloads the files that the manifest lists for a lab from a data
release of the course (a fixed tag, data-labNN-vK) and keeps a file only after
checking its size and SHA-256. These tests use invented bytes, a manifest made
for each test and web servers on this computer, which answer as a test needs:
the file, a redirect, an error, a broken connection, no answer. The HTTPS
server uses tests/lab06_test_certificate.pem; a test trusts it by giving the
module a TLS context with that certificate, never by turning verification off.
Tests that prepare data work in a course folder whose path has spaces and
Polish letters.

What is checked:

- a download keeps the file under its name only after the check; a later run
  needs no network; a redirect to another https address is followed, and a
  redirect to http is refused before anything is sent to the http address;
- server errors, a broken or stopped download, no answer, more bytes than the
  manifest says, a different file, a certificate that cannot be verified, too
  little free space, a file that cannot be written: each gives its own message
  in Polish, which ends with the details for the person running the class (and,
  where it helps, the manual way), and leaves no file that a later run could
  take for the data;
- a file put in the data folder by hand under another name is used after the
  same check; a different file under the target name stays until its
  successor has been checked; leftovers of interrupted downloads are removed;
- mistakes in the manifest (address of the latest release or without a fixed
  version, http, archives, paths outside the data folder of the lab or names
  that are not safe on Windows) are refused before any network;
- --check only reports: it changes no file and uses no network;
- the command for the person running the class, also with an output that
  cannot show Polish letters;
- the cases that differ on Windows: replacing an existing file, an interrupted
  download (also by stopping a real kernel), a target file kept open by
  another process;
- in a real kernel, an error shows only the message and stops Run All.
"""

import errno
import hashlib
import http.client
import json
import os
import shutil
import ssl
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "labs" / "course_data.py"
# A self-signed certificate and its key, for 127.0.0.1; made only for tests.
TEST_CERTIFICATE = Path(__file__).with_name("lab06_test_certificate.pem")
# Invented bytes in place of a data file: 300 000 bytes, not real data.
PAYLOAD = bytes(range(250)) * 1200
OTHER = bytes(reversed(PAYLOAD))  # the same size, different bytes
NAME = "circle.ndjson"
PATH = f"labs/lab08/data/{NAME}"
DETAILS = "Szczegóły dla osoby prowadzącej zajęcia:"
MANIFEST_MESSAGE = "Opis danych w materiałach kursu (plik labs/data-manifest.json) nie pozwala przygotować tych danych"


def sha256(content):
    return hashlib.sha256(content).hexdigest()


def course_data():
    """A fresh copy of labs/course_data.py, so that a test can change its settings."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("course_data", MODULE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Server(ThreadingHTTPServer):
    """A web server on this computer that answers each request with the next planned answer."""

    daemon_threads = True

    def __init__(self, scheme):
        super().__init__(("127.0.0.1", 0), Answer)
        self.scheme = scheme
        self.answers = []
        self.requests = 0

    def url(self, path):
        return f"{self.scheme}://127.0.0.1:{self.server_port}{path}"

    def handle_error(self, request, client_address):
        # The module may stop reading on purpose (too many bytes, a file it cannot write); other errors are shown.
        if not isinstance(sys.exception(), ConnectionError):
            super().handle_error(request, client_address)


class Answer(BaseHTTPRequestHandler):
    def do_GET(self):
        self.server.requests += 1
        kind, value = self.server.answers.pop(0) if self.server.answers else ("status", 404)
        if kind == "file":
            self.send_response(200)
            self.send_header("Content-Length", str(len(value)))
            self.end_headers()
            self.wfile.write(value)
        elif kind == "redirect":
            self.send_response(302)
            self.send_header("Location", value)
            self.end_headers()
        elif kind == "broken":  # promises the whole file, sends half and closes the connection
            self.send_response(200)
            self.send_header("Content-Length", str(len(value)))
            self.end_headers()
            self.wfile.write(value[: len(value) // 2])
            self.close_connection = True
        elif kind == "silent":  # answers nothing for longer than the module waits
            time.sleep(value)
        elif kind == "slow":  # sends the file in small pieces, slowly
            self.send_response(200)
            self.send_header("Content-Length", str(len(value)))
            self.end_headers()
            for start in range(0, len(value), 1000):
                self.wfile.write(value[start : start + 1000])
                self.wfile.flush()
                time.sleep(0.05)
        else:
            self.send_error(value)

    def log_message(self, *arguments):
        pass


def start(scheme):
    running = Server(scheme)
    if scheme == "https":
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(TEST_CERTIFICATE)
        running.socket = context.wrap_socket(running.socket, server_side=True)
    threading.Thread(target=running.serve_forever, daemon=True).start()
    return running


def stop(running):
    running.shutdown()
    running.server_close()


@pytest.fixture
def https_server():
    running = start("https")
    yield running
    stop(running)


@pytest.fixture
def http_server():
    running = start("http")
    yield running
    stop(running)


def trusting_test_certificate():
    return ssl.create_default_context(cafile=TEST_CERTIFICATE)


@pytest.fixture
def module(https_server):
    """course_data set up to take the releases from the HTTPS test server, trusting its certificate."""
    copy = course_data()
    copy.RELEASES = https_server.url("/releases/download/")
    copy.https_context = trusting_test_certificate
    copy.TIMEOUT = 2
    return copy


def release_url(server, tag="data-lab08-v1", name=NAME):
    return server.url(f"/releases/download/{tag}/{name}")


def make_course(tmp_path, entries):
    """A course folder with a manifest of these entries and an empty data folder of Lab08."""
    root = tmp_path / "kurs danych" / "zażółć gęślą jaźń"
    (root / "labs" / "lab08" / "data").mkdir(parents=True)
    manifest = {"about": "Test manifest.", "format": 1, "files": entries}
    (root / "labs" / "data-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
    return root


def entry(location, content=PAYLOAD, **changes):
    """A manifest entry of a file downloaded from a release, in the format of labs/data-manifest.json."""
    return {
        "lab": "lab08",
        "path": PATH,
        "location": location,
        "bytes": len(content),
        "sha256": sha256(content),
        "unpack": "none",
        "unpack_to": None,
        "license": "CC-BY-4.0",
        "source": "https://example.org/data",
        "prepared_from": None,
        "prepared_by": None,
    } | changes


@pytest.fixture
def course(tmp_path, https_server):
    """A course folder whose manifest lists one Lab08 file of the release data-lab08-v1 on the test server."""
    return make_course(tmp_path, [entry(release_url(https_server))])


def data_folder(root):
    return root / "labs" / "lab08" / "data"


def leftovers(root):
    return sorted(path.name for path in data_folder(root).iterdir() if path.name.endswith(".part"))


def snapshot(root):
    """Every file and folder under root, with its size, time of change and content."""
    state = {}
    for path in sorted(root.rglob("*")):
        status = path.stat()
        state[path.relative_to(root)] = (path.is_file(), status.st_size, status.st_mtime_ns, path.read_bytes() if path.is_file() else None)
    return state


def message_of(error):
    return str(error.value)


def assert_ends_with_manual_way_and_details(text, url, folder, browser=True):
    """The message tells how to get the file by hand and ends with one line of details for the person running the class.

    The manual way sends the student to the browser only where the browser can help: not when the address
    gives an error or a different file, or redirects to http.
    """
    assert url in text and "labs/lab08/data" in text and str(folder) in text and "Uruchom tę komórkę ponownie" in text
    assert ("Otwórz w przeglądarce" in text) is browser
    assert browser or "Poproś osobę prowadzącą zajęcia o plik" in text
    last = text.splitlines()[-1]
    assert last.startswith(DETAILS) and text.count(DETAILS) == 1


# Download, check and reuse.


def test_downloads_the_file_and_then_needs_no_network(module, course, https_server, capsys):
    https_server.answers = [("file", PAYLOAD)]
    module.prepare("lab08", root=course)
    assert (data_folder(course) / NAME).read_bytes() == PAYLOAD
    assert leftovers(course) == [] and https_server.requests == 1
    assert "Pobrano i sprawdzono plik labs/lab08/data/circle.ndjson (0,3 MB)" in capsys.readouterr().out

    stop(https_server)  # a second run must not need the server
    module.prepare("lab08", root=course)
    assert "jest już gotowy" in capsys.readouterr().out
    assert (data_folder(course) / NAME).read_bytes() == PAYLOAD


def test_follows_a_redirect_to_another_https_address(module, course, https_server):
    https_server.answers = [("redirect", https_server.url("/storage/abc")), ("file", PAYLOAD)]
    module.prepare("lab08", root=course)
    assert (data_folder(course) / NAME).read_bytes() == PAYLOAD
    assert https_server.requests == 2 and leftovers(course) == []


def test_refuses_a_redirect_from_https_to_http(module, course, https_server, http_server):
    https_server.answers = [("redirect", http_server.url("/storage/abc"))]
    http_server.answers = [("file", PAYLOAD)]
    with pytest.raises(module.DataNotReady) as error:
        module.prepare("lab08", root=course)
    assert http_server.requests == 0, "nothing is sent to the http address"
    assert "bez szyfrowania" in message_of(error)
    assert "Uruchom tę komórkę ponownie za" not in message_of(error), "trying again does not help"
    assert_ends_with_manual_way_and_details(message_of(error), release_url(https_server), data_folder(course), browser=False)
    assert not (data_folder(course) / NAME).exists() and leftovers(course) == []


@pytest.mark.parametrize(
    ("code", "says", "browser"),
    [
        (403, "tymczasowo odmówił", True),
        (429, "tymczasowo odmówił", True),
        (404, "inny niż ten, którego wymagają materiały, albo go nie ma", False),
        (410, "inny niż ten, którego wymagają materiały, albo go nie ma", False),
        (500, "chwilowy problem", True),
        (503, "chwilowy problem", True),
    ],
)
def test_an_error_of_the_server_gives_its_own_message(module, course, https_server, code, says, browser):
    https_server.answers = [("status", code)]
    with pytest.raises(module.DataNotReady) as error:
        module.prepare("lab08", root=course)
    assert says in message_of(error) and str(code) in message_of(error)
    assert_ends_with_manual_way_and_details(message_of(error), release_url(https_server), data_folder(course), browser)
    assert not (data_folder(course) / NAME).exists() and leftovers(course) == []


def test_a_broken_connection_leaves_no_file_and_the_next_run_downloads_again(module, course, https_server):
    https_server.answers = [("broken", PAYLOAD)]
    with pytest.raises(module.DataNotReady) as error:
        module.prepare("lab08", root=course)
    assert "Pobieranie zostało przerwane" in message_of(error)
    assert_ends_with_manual_way_and_details(message_of(error), release_url(https_server), data_folder(course))
    assert not (data_folder(course) / NAME).exists() and leftovers(course) == []

    https_server.answers = [("file", PAYLOAD)]
    module.prepare("lab08", root=course)
    assert (data_folder(course) / NAME).read_bytes() == PAYLOAD


def test_a_server_that_does_not_answer(module, course, https_server):
    module.TIMEOUT = 0.5
    https_server.answers = [("silent", 2)]
    with pytest.raises(module.DataNotReady) as error:
        module.prepare("lab08", root=course)
    assert "Nie udało się połączyć z serwerem z danymi" in message_of(error)
    assert_ends_with_manual_way_and_details(message_of(error), release_url(https_server), data_folder(course))
    assert not (data_folder(course) / NAME).exists() and leftovers(course) == []


@pytest.mark.parametrize("sent", [PAYLOAD + b"x", OTHER], ids=["more bytes than the manifest says", "different bytes"])
def test_a_different_file_is_not_kept(module, course, https_server, sent):
    https_server.answers = [("file", sent)]
    with pytest.raises(module.DataNotReady) as error:
        module.prepare("lab08", root=course)
    assert "inny niż ten, którego wymagają materiały" in message_of(error)
    assert "Zgłoś to osobie prowadzącej zajęcia" in message_of(error)
    assert_ends_with_manual_way_and_details(message_of(error), release_url(https_server), data_folder(course), browser=False)
    assert not (data_folder(course) / NAME).exists() and leftovers(course) == []


class CountingFile:
    """A file opened for writing that adds up the bytes written to it."""

    def __init__(self, file, written):
        self.file, self.written = file, written

    def write(self, data):
        self.written.append(len(data))
        return self.file.write(data)

    def __getattr__(self, name):
        return getattr(self.file, name)

    def __enter__(self):
        return self

    def __exit__(self, *details):
        return self.file.__exit__(*details)


def test_a_download_stops_at_the_size_from_the_manifest(module, course, https_server, monkeypatch):
    """A server that sends more than the manifest says cannot fill the disk: nothing beyond the size is written."""
    written = []
    opened = module.Path.open

    def counting(self, mode="r", *arguments, **settings):
        file = opened(self, mode, *arguments, **settings)
        return CountingFile(file, written) if "w" in mode else file

    monkeypatch.setattr(module.Path, "open", counting)
    module.BLOCK = 15_000
    https_server.answers = [("file", PAYLOAD * 10)]
    with pytest.raises(module.DataNotReady):
        module.prepare("lab08", root=course)
    assert written and sum(written) <= len(PAYLOAD)
    assert leftovers(course) == []


def test_downloads_always_verify_the_certificate_and_the_name_of_the_server():
    context = course_data().https_context()
    assert context.verify_mode == ssl.CERT_REQUIRED and context.check_hostname


def test_a_certificate_that_cannot_be_verified_stops_the_download(module, course, https_server):
    module.https_context = course_data().https_context  # the module's own settings, which do not trust the test certificate
    https_server.answers = [("file", PAYLOAD)]
    with pytest.raises(module.DataNotReady) as error:
        module.prepare("lab08", root=course)
    text = message_of(error)
    assert "certyfikatu" in text and "Ponowne uruchomienie komórki nie pomoże" in text
    assert ssl.OPENSSL_VERSION in text.splitlines()[-1]
    assert_ends_with_manual_way_and_details(text, release_url(https_server), data_folder(course))
    assert not (data_folder(course) / NAME).exists() and leftovers(course) == []


def test_too_little_free_space_stops_before_the_download(module, course, https_server, monkeypatch):
    usage = shutil.disk_usage(course)
    monkeypatch.setattr(module.shutil, "disk_usage", lambda path: usage._replace(free=100_000))
    https_server.answers = [("file", PAYLOAD)]
    with pytest.raises(module.DataNotReady) as error:
        module.prepare("lab08", root=course)
    assert "Potrzeba ok. 0,3 MB wolnego miejsca, a jest 0,1 MB" in message_of(error)
    assert "Zwolnij miejsce na dysku" in message_of(error) and "przenieś" not in message_of(error)
    assert https_server.requests == 0 and not (data_folder(course) / NAME).exists()


@pytest.mark.parametrize(("free", "downloads"), [(round(len(PAYLOAD) * 1.05), False), (round(len(PAYLOAD) * 1.1), True)])
def test_the_free_space_needed_is_the_file_and_ten_percent_more(module, course, https_server, monkeypatch, free, downloads):
    usage = shutil.disk_usage(course)
    monkeypatch.setattr(module.shutil, "disk_usage", lambda path: usage._replace(free=free))
    https_server.answers = [("file", PAYLOAD)]
    if downloads:
        module.prepare("lab08", root=course)
        assert (data_folder(course) / NAME).read_bytes() == PAYLOAD
    else:
        with pytest.raises(module.DataNotReady):
            module.prepare("lab08", root=course)
        assert https_server.requests == 0


def test_a_file_that_cannot_be_written_is_not_called_a_network_problem(module, course, https_server, monkeypatch):
    opened = module.Path.open

    def refuse_writing(self, mode="r", *arguments, **settings):
        if "w" in mode:
            raise PermissionError(13, "Permission denied", str(self))
        return opened(self, mode, *arguments, **settings)

    monkeypatch.setattr(module.Path, "open", refuse_writing)
    https_server.answers = [("file", PAYLOAD)]
    with pytest.raises(module.DataNotReady) as error:
        module.prepare("lab08", root=course)
    assert "Nie udało się zapisać pobieranego pliku" in message_of(error)
    assert "Jeśli to się powtarza, zgłoś to osobie prowadzącej zajęcia" in message_of(error)
    assert "połączyć" not in message_of(error) and "internet" not in message_of(error)
    assert message_of(error).splitlines()[-1].startswith(DETAILS)
    assert not (data_folder(course) / NAME).exists() and leftovers(course) == []


def test_a_network_error_during_the_download_is_not_called_a_disk_problem(module, course, https_server, monkeypatch):
    """An OSError of the network that is not a ConnectionError (here: the network went down) after the first block."""
    read = http.client.HTTPResponse.read
    calls = []

    def network_goes_down(self, *arguments):
        calls.append(arguments)
        if len(calls) > 1:
            raise OSError(errno.ENETDOWN, "Network is down")
        return read(self, *arguments)

    monkeypatch.setattr(http.client.HTTPResponse, "read", network_goes_down)
    module.BLOCK = 15_000
    https_server.answers = [("file", PAYLOAD)]
    with pytest.raises(module.DataNotReady) as error:
        module.prepare("lab08", root=course)
    assert "Pobieranie zostało przerwane" in message_of(error) and "zapisać" not in message_of(error)
    assert not (data_folder(course) / NAME).exists() and leftovers(course) == []


def test_progress_is_shown_every_tenth_of_the_file(module, course, https_server, capsys):
    module.BLOCK = 15_000  # 20 blocks
    https_server.answers = [("file", PAYLOAD)]
    module.prepare("lab08", root=course)
    lines = [line for line in capsys.readouterr().out.splitlines() if line.startswith("Pobrano ") and "%" in line]
    assert [int(line.split()[1].rstrip("%")) for line in lines] == list(range(10, 101, 10))


# Files that are already in the data folder.


def test_a_file_put_in_by_hand_under_another_name_is_checked_and_renamed(module, course, https_server, capsys):
    (data_folder(course) / "circle (1).ndjson").write_bytes(PAYLOAD)
    module.prepare("lab08", root=course)
    assert https_server.requests == 0
    assert (data_folder(course) / NAME).read_bytes() == PAYLOAD
    assert not (data_folder(course) / "circle (1).ndjson").exists()
    assert "circle (1).ndjson" in capsys.readouterr().out


def test_a_file_of_the_same_size_with_other_content_is_not_used(module, course, https_server, capsys):
    (data_folder(course) / "circle (1).ndjson").write_bytes(OTHER)
    https_server.answers = [("file", PAYLOAD)]
    module.prepare("lab08", root=course)
    assert https_server.requests == 1
    assert (data_folder(course) / NAME).read_bytes() == PAYLOAD
    assert (data_folder(course) / "circle (1).ndjson").read_bytes() == OTHER
    assert "circle (1).ndjson ma taki sam rozmiar jak wymagany plik circle.ndjson, ale inną zawartość" in capsys.readouterr().out


def test_a_different_file_under_the_name_stays_when_the_download_fails(module, course, https_server):
    old = b"an older or broken copy\n"
    (data_folder(course) / NAME).write_bytes(old)
    https_server.answers = [("status", 404)]
    with pytest.raises(module.DataNotReady) as error:
        module.prepare("lab08", root=course)
    assert (data_folder(course) / NAME).read_bytes() == old
    assert "jest inny niż wymagany" in message_of(error) and "zostaje bez zmian" in message_of(error)
    assert leftovers(course) == []


def test_sizes_that_look_the_same_in_megabytes_are_given_in_bytes(module, course, https_server):
    (data_folder(course) / NAME).write_bytes(PAYLOAD[:-2000])
    https_server.answers = [("status", 404)]
    with pytest.raises(module.DataNotReady) as error:
        module.prepare("lab08", root=course)
    assert "ma 298 000 B zamiast 300 000 B" in message_of(error)


def test_a_different_file_under_the_name_is_replaced_after_the_new_one_is_checked(module, course, https_server):
    """Windows case 1: Path.replace must replace an existing file, also on Windows."""
    (data_folder(course) / NAME).write_bytes(OTHER)
    https_server.answers = [("file", PAYLOAD)]
    module.prepare("lab08", root=course)
    assert (data_folder(course) / NAME).read_bytes() == PAYLOAD and leftovers(course) == []


def test_leftovers_of_interrupted_downloads_are_removed(module, course, https_server):
    (data_folder(course) / NAME).write_bytes(PAYLOAD)
    (data_folder(course) / f"{NAME}.4242.part").write_bytes(PAYLOAD[:1000])
    module.prepare("lab08", root=course)
    assert leftovers(course) == [] and https_server.requests == 0


def test_an_interrupted_download_leaves_no_file(module, course, https_server):
    """Windows case 2, quick variant: KeyboardInterrupt during the download; the .part file is really gone, the old file is untouched.

    test_stopping_the_kernel_during_the_download_leaves_no_file interrupts a real kernel.
    """
    (data_folder(course) / NAME).write_bytes(OTHER)

    def interrupt(*arguments):
        raise KeyboardInterrupt

    module.show_progress = interrupt
    https_server.answers = [("file", PAYLOAD)]
    with pytest.raises(module.DataNotReady) as error:
        module.prepare("lab08", root=course)
    assert "Pobieranie przerwano" in message_of(error)
    assert leftovers(course) == [] and (data_folder(course) / NAME).read_bytes() == OTHER


def test_a_file_that_cannot_be_replaced_gives_a_possible_cause(module, course, https_server, monkeypatch):
    (data_folder(course) / NAME).write_bytes(OTHER)

    def refuse(self, target):
        raise PermissionError(13, "Permission denied", str(self))

    monkeypatch.setattr(module.Path, "replace", refuse)
    https_server.answers = [("file", PAYLOAD)]
    with pytest.raises(module.DataNotReady) as error:
        module.prepare("lab08", root=course)
    assert "Możliwa przyczyna: plik jest otwarty w innym programie" in message_of(error)
    assert message_of(error).splitlines()[-1].startswith(DETAILS)
    assert (data_folder(course) / NAME).read_bytes() == OTHER and leftovers(course) == []


def test_another_error_of_the_replacement_gives_no_guessed_cause(module, course, https_server, monkeypatch):
    def refuse(self, target):
        raise OSError(errno.EIO, "Input/output error", str(self))

    monkeypatch.setattr(module.Path, "replace", refuse)
    https_server.answers = [("file", PAYLOAD)]
    with pytest.raises(module.DataNotReady) as error:
        module.prepare("lab08", root=course)
    assert "otwarty w innym programie" not in message_of(error)
    assert "jeśli błąd się powtarza, zgłoś to osobie prowadzącej zajęcia" in message_of(error)
    assert not (data_folder(course) / NAME).exists() and leftovers(course) == []


def test_a_file_prepared_meanwhile_by_another_run_is_accepted(module, course, https_server, monkeypatch):
    """Two runs at the same time: the other one has removed this run's .part file and put the checked file in place."""
    target = data_folder(course) / NAME

    def other_run_was_faster(self, destination):
        target.write_bytes(PAYLOAD)
        raise FileNotFoundError(errno.ENOENT, "No such file or directory", str(self))

    monkeypatch.setattr(module.Path, "replace", other_run_was_faster)
    https_server.answers = [("file", PAYLOAD)]
    module.prepare("lab08", root=course)
    assert target.read_bytes() == PAYLOAD and leftovers(course) == []


HOLD_OPEN = "import sys\nfile = open(sys.argv[1], 'rb')\nprint('open', flush=True)\nsys.stdin.read()\n"


def test_a_target_file_kept_open_by_another_process(module, course, https_server):
    """Windows case 3: on Windows the open file cannot be replaced; elsewhere it can."""
    target = data_folder(course) / NAME
    target.write_bytes(OTHER)
    holder = subprocess.Popen(
        [sys.executable, "-I", "-c", HOLD_OPEN, str(target)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True
    )
    try:
        assert holder.stdout.readline().strip() == "open"
        https_server.answers = [("file", PAYLOAD)]
        if sys.platform == "win32":
            with pytest.raises(module.DataNotReady) as error:
                module.prepare("lab08", root=course)
            assert "Możliwa przyczyna: plik jest otwarty w innym programie" in message_of(error)
            assert target.read_bytes() == OTHER
        else:
            module.prepare("lab08", root=course)
            assert target.read_bytes() == PAYLOAD
        assert leftovers(course) == []
    finally:
        holder.stdin.close()
        holder.wait(timeout=30)


# Mistakes in the manifest are refused before any network.


@pytest.mark.parametrize(
    "mistake",
    [
        "latest release",
        "release without a version",
        "latest tag",
        "http address",
        "release of another lab",
        "address outside the releases",
        "archive",
        "path outside the data folder",
        "file name ..",
        "backslashes in the path",
        "drive in the path",
        "no files to download",
    ],
)
@pytest.mark.parametrize("call", ["prepare", "check"])
def test_a_mistake_in_the_manifest_is_refused_before_any_network(module, tmp_path, https_server, mistake, call):
    good = entry(release_url(https_server))
    wrong = {
        "latest release": good | {"location": https_server.url(f"/releases/latest/download/{NAME}")},
        "release without a version": good | {"location": release_url(https_server, tag="data-lab08")},
        "latest tag": good | {"location": release_url(https_server, tag="data-lab08-latest")},
        "http address": good | {"location": release_url(https_server).replace("https://", "http://")},
        "release of another lab": good | {"location": release_url(https_server, tag="data-lab09-v1")},
        "address outside the releases": good | {"location": https_server.url(f"/files/{NAME}")},
        "archive": good | {"unpack": "zip", "unpack_to": "labs/lab08/data"},
        "path outside the data folder": good | {"path": f"labs/lab08/data/../{NAME}"},
        "file name ..": good | {"path": "labs/lab08/data/.."},
        "backslashes in the path": good | {"path": "labs/lab08/data/..\\..\\..\\circle.ndjson"},
        "drive in the path": good | {"path": "labs/lab08/data/C:\\Users\\circle.ndjson"},
        "no files to download": good | {"lab": "lab07"},
    }[mistake]
    root = make_course(tmp_path, [wrong])
    before = snapshot(root)
    with pytest.raises(module.DataNotReady) as error:
        getattr(module, call)("lab08", root=root)
    assert message_of(error).startswith(MANIFEST_MESSAGE)
    assert message_of(error).splitlines()[-1].startswith(DETAILS)
    assert mistake != "no files to download" or "np. lab08" in message_of(error)
    assert https_server.requests == 0 and snapshot(root) == before


def test_lab06_data_are_not_downloaded_by_this_module(module, tmp_path, monkeypatch):
    """Lab06 downloads from the publisher after a question (labs/lab06/words_data.py); its manifest entry is not a course release."""
    root = tmp_path / "course"
    (root / "labs").mkdir(parents=True)
    shutil.copyfile(ROOT / "labs" / "data-manifest.json", root / "labs" / "data-manifest.json")
    monkeypatch.setattr(module, "download", lambda *arguments: pytest.fail("this module must not download the Lab06 data"))
    with pytest.raises(module.DataNotReady) as error:
        module.prepare("lab06", root=root)
    assert message_of(error).startswith(MANIFEST_MESSAGE) and "ndownloader.figshare.com" in message_of(error)
    assert sorted(path.relative_to(root).as_posix() for path in root.rglob("*")) == ["labs", "labs/data-manifest.json"]


# --check only reports.


def missing(folder):
    pass


def ready(folder):
    (folder / NAME).write_bytes(PAYLOAD)


def different(folder):
    (folder / NAME).write_bytes(OTHER)


def by_hand(folder):
    (folder / "circle (1).ndjson").write_bytes(PAYLOAD)


def leftover(folder):
    (folder / NAME).write_bytes(PAYLOAD)
    (folder / f"{NAME}.4242.part").write_bytes(PAYLOAD[:1000])


def no_data_folder(folder):
    folder.rmdir()


@pytest.mark.parametrize(
    ("state", "is_ready", "says"),
    [
        (missing, False, "Brak pliku"),
        (ready, True, "Gotowe"),
        (different, False, "inny niż wymagany"),
        (by_hand, False, "circle (1).ndjson"),
        (leftover, True, f"{NAME}.4242.part"),
        (no_data_folder, False, "Brak pliku"),
    ],
    ids=lambda value: getattr(value, "__name__", str(value)),
)
def test_check_changes_no_file_and_uses_no_network(module, course, https_server, capsys, state, is_ready, says):
    state(data_folder(course))
    https_server.answers = [("file", PAYLOAD)]
    before = snapshot(course)
    assert module.check("lab08", root=course) is is_ready
    assert snapshot(course) == before and https_server.requests == 0
    assert says in capsys.readouterr().out


# The command for the person running the class.


def test_the_command_prepares_and_checks(module, course, https_server, capsys):
    assert module.main(["lab08", "--check"], root=course) == 1
    https_server.answers = [("file", PAYLOAD)]
    assert module.main(["lab08"], root=course) == 0
    assert (data_folder(course) / NAME).read_bytes() == PAYLOAD
    assert module.main(["lab08", "--check"], root=course) == 0
    https_server.answers = [("status", 404)]
    (data_folder(course) / NAME).write_bytes(OTHER)
    assert module.main(["lab08"], root=course) == 1
    assert "inny niż ten, którego wymagają materiały" in capsys.readouterr().err


def run_command(*arguments):
    # -X utf8: the output in UTF-8 on every system (-I ignores PYTHONIOENCODING).
    return subprocess.run(
        [sys.executable, "-I", "-X", "utf8", str(MODULE), *arguments], capture_output=True, text=True, encoding="utf-8", timeout=60
    )


def test_the_command_runs_from_the_course_folder():
    shown = run_command("--help")
    assert shown.returncode == 0 and "--check" in shown.stdout and "sprawdź" in shown.stdout
    refused = run_command("lab06", "--check")
    assert refused.returncode == 1 and refused.stderr.startswith(MANIFEST_MESSAGE)


def test_the_command_works_with_an_output_without_polish_letters():
    """On Windows, output redirected to a file or a pipe may use a code page without Polish letters, e.g. cp1252."""
    environment = os.environ | {"PYTHONIOENCODING": "cp1252"}
    for arguments, code in [(["--help"], 0), (["lab06", "--check"], 1)]:
        result = subprocess.run([sys.executable, str(MODULE), *arguments], capture_output=True, env=environment, timeout=60)
        assert result.returncode == code and b"Traceback" not in result.stderr
        assert (result.stdout if code == 0 else result.stderr).strip()


# The preparation cell in a real kernel, as JupyterLab runs it.

PREPARATION_CELL = (
    "# Kod techniczny: przygotowanie danych tego laboratorium (pobranie albo sprawdzenie pliku)\n"
    "import sys\n"
    'sys.path.append("..")\n'
    "import course_data\n"
    'course_data.prepare("lab08")\n'
)


def run_in_kernel(lab, setup):
    from jupyter_client.manager import start_new_kernel

    manager, client = start_new_kernel(kernel_name="python3", cwd=str(lab))
    outputs = []
    try:
        assert client.execute_interactive(setup, timeout=60)["content"]["status"] == "ok"
        status = client.execute_interactive(PREPARATION_CELL, output_hook=outputs.append, timeout=120)["content"]["status"]
    finally:
        client.stop_channels()
        manager.shutdown_kernel(now=True)
    return status, outputs


def kernel_setup(course, server):
    """Put the module into the course folder; code for the kernel that makes it use the test server."""
    (course / "labs" / "course_data.py").write_bytes(MODULE.read_bytes())
    return (
        "import ssl, sys\n"
        'sys.path.append("..")\n'
        "import course_data\n"
        f"course_data.RELEASES = {server.url('/releases/download/')!r}\n"
        f"course_data.https_context = lambda: ssl.create_default_context(cafile={str(TEST_CERTIFICATE)!r})\n"
    )


@pytest.mark.parametrize("answer", [("file", PAYLOAD), ("status", 404)], ids=["file", "error"])
def test_the_preparation_cell_in_a_kernel(course, https_server, answer):
    setup = kernel_setup(course, https_server)
    https_server.answers = [answer]
    status, outputs = run_in_kernel(course / "labs" / "lab08", setup)
    errors = [output["content"] for output in outputs if output["msg_type"] == "error"]
    if answer[0] == "file":
        assert status == "ok" and errors == []
        assert (data_folder(course) / NAME).read_bytes() == PAYLOAD
    else:
        assert status == "error", "the error stops Run All"
        [error] = errors
        assert error["ename"] == "DataNotReady"
        assert "inny niż ten, którego wymagają materiały" in error["traceback"][0]
        assert not any("Traceback" in line or "course_data.py" in line for line in error["traceback"])


def test_stopping_the_kernel_during_the_download_leaves_no_file(course, https_server):
    """Windows case 2 in a real kernel: the kernel is interrupted during the download, as by the stop button of JupyterLab."""
    from jupyter_client.manager import start_new_kernel

    setup = kernel_setup(course, https_server) + "course_data.BLOCK = 1000\n"
    https_server.answers = [("slow", PAYLOAD)]  # about 15 seconds in pieces of 1000 bytes
    manager, client = start_new_kernel(kernel_name="python3", cwd=str(course / "labs" / "lab08"))
    outputs, replies = [], []
    try:
        assert client.execute_interactive(setup, timeout=60)["content"]["status"] == "ok"

        def run_the_cell():
            replies.append(client.execute_interactive(PREPARATION_CELL, output_hook=outputs.append, timeout=120))

        cell = threading.Thread(target=run_the_cell, daemon=True)
        cell.start()
        deadline = time.monotonic() + 60
        while not leftovers(course) and time.monotonic() < deadline:
            time.sleep(0.05)
        assert leftovers(course), "the download has started"
        manager.interrupt_kernel()
        cell.join(timeout=120)
    finally:
        client.stop_channels()
        manager.shutdown_kernel(now=True)
    assert replies and replies[0]["content"]["status"] == "error"
    [error] = [output["content"] for output in outputs if output["msg_type"] == "error"]
    assert error["ename"] == "DataNotReady" and error["traceback"][0].startswith("Pobieranie przerwano")
    assert leftovers(course) == [] and not (data_folder(course) / NAME).exists()
