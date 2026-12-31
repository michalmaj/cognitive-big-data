"""Checks for the Lab08 data: drawings of circles from the Quick, Draw! dataset.

labs/lab08/data/examples.ndjson (eight whole records, stored in the repository)
and the preparation script scripts/prepare_lab08_quickdraw.py are checked
without the network; the script downloads from a web server on this computer.

labs/lab08/data/circle.ndjson (40.4 MB) is a file of the course data release
data-lab08-v1. The integration tests at the end download it with
labs/course_data.py, as the lab does, from the address in
labs/data-manifest.json, and check it against the manifest, the examples and
the notes. They need the internet. A file that is already there is checked
and reused, as in the lab.
"""

import base64
import hashlib
import importlib.util
import json
import re
import ssl
import statistics
import subprocess
import sys
import threading
import time
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "labs" / "lab08" / "data"
SCRIPT = ROOT / "scripts" / "prepare_lab08_quickdraw.py"
MANIFEST = ROOT / "labs" / "data-manifest.json"
TEST_CERTIFICATE = Path(__file__).with_name("lab06_test_certificate.pem")
RELEASE = "https://github.com/michalmaj/cognitive-big-data/releases/download/data-lab08-v1/circle.ndjson"
KEYS = ["word", "countrycode", "timestamp", "recognized", "key_id", "drawing"]


def script():
    """The Lab08 preparation script as a module (scripts/ is not a package)."""
    spec = importlib.util.spec_from_file_location("prepare_lab08_quickdraw", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def lab08_entries():
    files = json.loads(MANIFEST.read_text(encoding="utf-8"))["files"]
    return {Path(entry["path"]).name: entry for entry in files if entry["lab"] == "lab08"}


def notes():
    return (DATA / "DATASET.md").read_text(encoding="utf-8")


def polish(number):
    """A whole number as the notes write it: groups of three digits separated by spaces (from 10 000 up)."""
    return f"{number:,}".replace(",", " ") if number >= 10_000 else str(number)


def record(key_id, country="PL", recognized=True, strokes=1):
    """One record in the format of circle.ndjson, as the bytes of one line without the line ending."""
    drawing = [[[0, 10, 20], [5, 15, 5]] for _ in range(strokes)]
    fields = {
        "word": "circle",
        "countrycode": country,
        "timestamp": "2017-01-25 03:11:35.55071 UTC",
        "recognized": recognized,
        "key_id": key_id,
        "drawing": drawing,
    }
    return json.dumps(fields, separators=(",", ":")).encode("ascii")


# The data in the repository and the manifest.


def test_manifest_lists_the_release_file_and_the_examples():
    prepare = script()
    entries = lab08_entries()
    assert list(entries) == ["circle.ndjson", "examples.ndjson"]
    circle, examples = entries["circle.ndjson"], entries["examples.ndjson"]
    assert circle["location"] == RELEASE == prepare.RELEASE
    assert (circle["bytes"], circle["sha256"]) == (prepare.ORIGINAL["bytes"], prepare.ORIGINAL["sha256"])
    assert circle["source"] == examples["source"] == prepare.ORIGINAL["url"]
    assert circle["license"] == examples["license"] == "CC-BY-4.0"
    assert circle["prepared_from"] is None and circle["prepared_by"] is None, "the release file is the original, unchanged"
    assert examples["location"] == "repository"
    assert examples["prepared_from"] == "labs/lab08/data/circle.ndjson"
    assert examples["prepared_by"] == f"scripts/{SCRIPT.name}"
    content = (DATA / "examples.ndjson").read_bytes()
    assert (examples["bytes"], examples["sha256"]) == (len(content), hashlib.sha256(content).hexdigest())


def test_licence_is_the_text_of_cc_by_4_0():
    licence = (DATA / "LICENSE").read_bytes()
    assert licence.decode("utf-8").startswith("Attribution 4.0 International")
    assert licence == (ROOT / "labs" / "lab07" / "data" / "LICENSE").read_bytes()


def test_examples_are_the_listed_records_unchanged():
    prepare = script()
    content = (DATA / "examples.ndjson").read_bytes()
    assert b"\r" not in content and content.endswith(b"\n") and content.isascii()
    lines = content.split(b"\n")[:-1]
    assert len(lines) == len(prepare.KEY_IDS) == 8
    records = [json.loads(line) for line in lines]
    assert [list(fields) for fields in records] == [KEYS] * 8, "keys in the order of circle.ndjson"
    assert [fields["key_id"] for fields in records] == prepare.KEY_IDS
    assert {fields["word"] for fields in records} == {"circle"}
    for line, fields in zip(lines, records):
        assert json.dumps(fields, separators=(",", ":")).encode("ascii") == line, "written as in circle.ndjson"
    assert [fields["countrycode"] for fields in records] == ["PL", "PL", "JP", "JP", "US", "US", "US", "GB"]
    assert [fields["recognized"] for fields in records] == [True] * 7 + [False]
    assert [len(fields["drawing"]) for fields in records] == [1, 1, 1, 1, 1, 2, 2, 1]
    # Lab08 prints the first two lines whole, so they must stay this short.
    assert [len(line) for line in lines[:2]] == [306, 312]
    seventh = records[6]["drawing"][0]
    assert seventh[0][0] == seventh[0][1] and seventh[1][0] == seventh[1][1] and len(seventh[0]) == 2
    assert "Pierwsza kreska rysunku 7 to dwa punkty o tych samych współrzędnych." in notes()
    for fields in records:
        for x, y in fields["drawing"]:
            assert len(x) == len(y) and all(isinstance(value, int) and 0 <= value <= 255 for value in x + y)
    unlike_readme = [number for number, fields in enumerate(records, start=1) if not as_readme_says(fields)]
    assert f"Wśród wybranych rysunków dotyczy to rysunków {', '.join(map(str, unlike_readme[:-1]))} i {unlike_readme[-1]}." in notes()


def as_readme_says(fields):
    """Whether the drawing's smallest x and smallest y are 0 and its largest coordinate is 255, as README says."""
    xs = [value for x, _ in fields["drawing"] for value in x]
    ys = [value for _, y in fields["drawing"] for value in y]
    return min(xs) == 0 and min(ys) == 0 and max(xs + ys) == 255


# The preparation script, without the network.


def test_examples_are_chosen_by_key_id_in_the_order_of_the_list():
    prepare = script()
    ids = prepare.KEY_IDS
    # The records of the list in another order, between other records; one written with spaces after the
    # commas, which must stay as it is: the examples are copies of whole lines.
    spaced = record(ids[0]).replace(b",", b", ")
    lines = [record("1"), *[record(key_id) for key_id in reversed(ids[1:])], record("2"), spaced]
    written = prepare.examples(b"\n".join(lines) + b"\n")
    assert written == b"".join(line + b"\n" for line in [spaced, *[record(key_id) for key_id in ids[1:]]])
    with pytest.raises(ValueError, match=f"{ids[3]} is not in the file"):
        prepare.examples(b"\n".join(record(key_id) for key_id in ids if key_id != ids[3]) + b"\n")
    with pytest.raises(ValueError, match=f"{ids[0]} is in the file twice"):
        prepare.examples(b"\n".join([record(ids[0])] + [record(key_id) for key_id in ids]) + b"\n")


def test_preparation_stops_without_the_published_file(tmp_path):
    prepare = script()
    wrong = tmp_path / "circle.ndjson"
    wrong.write_bytes(b"\n".join(record(key_id) for key_id in prepare.KEY_IDS) + b"\n")
    output = tmp_path / "examples.ndjson"
    for raw, message in [(wrong, "is not the published circle.ndjson (size or SHA-256 differs)"), (tmp_path / "missing.ndjson", "file not found")]:
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--raw", str(raw), "--output", str(output)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=300,
        )
        assert result.returncode != 0
        assert message in result.stderr
        assert prepare.ORIGINAL["url"] in result.stderr and prepare.ORIGINAL["sha256"] in result.stderr
        assert not output.exists()


def test_preparation_checks_the_sha_256_and_not_only_the_size(tmp_path, monkeypatch):
    prepare = script()
    content = b"\n".join(record(key_id) for key_id in prepare.KEY_IDS) + b"\n"
    raw = tmp_path / "circle.ndjson"
    raw.write_bytes(content)
    monkeypatch.setitem(prepare.ORIGINAL, "bytes", len(content))
    monkeypatch.setitem(prepare.ORIGINAL, "sha256", hashlib.sha256(content).hexdigest())
    assert prepare.read_original(raw) == content
    raw.write_bytes(content[::-1])
    with pytest.raises(SystemExit, match=r"size or SHA-256 differs"):
        prepare.read_original(raw)


class Storage(ThreadingHTTPServer):
    """A web server on this computer that answers like Google Cloud Storage: the file and its MD5 in x-goog-hash."""

    daemon_threads = True

    def __init__(self):
        super().__init__(("127.0.0.1", 0), StorageAnswer)
        self.payload = b""
        self.md5 = None
        self.redirect = None
        self.status = 200
        self.sent = None  # how many bytes of the payload to send before closing the connection (None: all)
        self.stall = 0  # seconds to wait after those bytes, before closing
        self.requests = 0

    def url(self, path="/circle.ndjson"):
        return f"https://127.0.0.1:{self.server_port}{path}"

    def handle_error(self, request, client_address):
        """Stay quiet when the script closes the connection first (e.g. after a timeout)."""


class StorageAnswer(BaseHTTPRequestHandler):
    def do_GET(self):
        self.server.requests += 1
        if self.server.redirect:
            self.send_response(302)
            self.send_header("Location", self.server.redirect)
            self.end_headers()
            return
        if self.server.status != 200:
            self.send_error(self.server.status)
            return
        self.send_response(200)
        self.send_header("Content-Length", str(len(self.server.payload)))
        self.send_header("x-goog-hash", "crc32c=AAAAAA==")
        if self.server.md5:
            self.send_header("x-goog-hash", f"md5={self.server.md5}")
        self.end_headers()
        self.wfile.write(self.server.payload[: self.server.sent])
        self.wfile.flush()
        time.sleep(self.server.stall)

    def log_message(self, *arguments):
        pass


@pytest.fixture
def storage():
    running = Storage()
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(TEST_CERTIFICATE)
    running.socket = context.wrap_socket(running.socket, server_side=True)
    threading.Thread(target=running.serve_forever, daemon=True).start()
    yield running
    running.shutdown()
    running.server_close()


def made_up_original(storage, payload):
    """The description of a made-up original file served by the local server."""
    return {
        "name": "circle.ndjson",
        "url": storage.url(),
        "bytes": len(payload),
        "sha256": hashlib.sha256(payload).hexdigest(),
        "md5": base64.b64encode(hashlib.md5(payload).digest()).decode("ascii"),
    }


TEST_CONTEXT = ssl.create_default_context(cafile=TEST_CERTIFICATE)
PAYLOAD = b"\n".join(record(str(number)) for number in range(2000)) + b"\n"


def test_download_checks_the_file_and_keeps_it_only_when_it_is_the_original(storage, tmp_path):
    prepare = script()
    original = made_up_original(storage, PAYLOAD)
    storage.payload, storage.md5 = PAYLOAD, original["md5"]
    target = prepare.download(tmp_path, original, context=TEST_CONTEXT)
    assert target == tmp_path / "circle.ndjson" and target.read_bytes() == PAYLOAD
    assert sorted(path.name for path in tmp_path.iterdir()) == ["circle.ndjson"]


@pytest.mark.parametrize(
    "case, message",
    [
        ("other md5 from the server", "MD5 given by the server"),
        ("no md5 from the server", "gives no MD5"),
        ("other bytes, same size", "MD5 of the downloaded file"),
        ("fewer bytes", "size differs"),
        ("more bytes", "size differs"),
        ("other sha-256", "SHA-256 differs"),
    ],
)
def test_download_stops_when_the_file_is_not_the_original(storage, tmp_path, case, message):
    prepare = script()
    original = made_up_original(storage, PAYLOAD)
    storage.payload, storage.md5 = PAYLOAD, original["md5"]
    if case == "other md5 from the server":
        storage.md5 = base64.b64encode(hashlib.md5(b"other").digest()).decode("ascii")
    elif case == "no md5 from the server":
        storage.md5 = None
    elif case == "other bytes, same size":
        storage.payload = PAYLOAD[::-1]
    elif case == "fewer bytes":
        storage.payload = PAYLOAD[:-1]
    elif case == "more bytes":
        storage.payload = PAYLOAD + b"x"
    elif case == "other sha-256":
        original["sha256"] = "0" * 64
    with pytest.raises(SystemExit, match=message):
        prepare.download(tmp_path, original, context=TEST_CONTEXT)
    assert list(tmp_path.iterdir()) == [], "nothing is kept when the file is not the original"


def test_download_says_why_it_stopped(storage, tmp_path, monkeypatch):
    prepare = script()
    original = made_up_original(storage, PAYLOAD)
    storage.payload, storage.md5 = PAYLOAD, original["md5"]
    storage.sent = 1000
    with pytest.raises(SystemExit, match=f"received 1000 bytes, expected {len(PAYLOAD)}"):
        prepare.download(tmp_path, original, context=TEST_CONTEXT)
    monkeypatch.setattr(prepare, "TIMEOUT", 1)
    storage.stall = 3
    with pytest.raises(SystemExit, match="the download stopped"):
        prepare.download(tmp_path, original, context=TEST_CONTEXT)
    storage.sent, storage.stall, storage.status = None, 0, 404
    with pytest.raises(SystemExit, match="the server answered 404"):
        prepare.download(tmp_path, original, context=TEST_CONTEXT)
    assert list(tmp_path.iterdir()) == []


def test_download_follows_no_redirect_to_http(storage, tmp_path):
    prepare = script()
    original = made_up_original(storage, PAYLOAD)
    plain = Storage()  # the same server without TLS: a request that reached it would be sent in plain text
    plain.payload, plain.md5 = PAYLOAD, original["md5"]
    threading.Thread(target=plain.serve_forever, daemon=True).start()
    try:
        storage.redirect = f"http://127.0.0.1:{plain.server_port}/circle.ndjson"
        with pytest.raises(SystemExit, match="not an https address"):
            prepare.download(tmp_path, original, context=TEST_CONTEXT)
    finally:
        plain.shutdown()
        plain.server_close()
    assert (storage.requests, plain.requests) == (1, 0) and list(tmp_path.iterdir()) == []


def test_download_verifies_the_certificate(storage, tmp_path):
    prepare = script()
    original = made_up_original(storage, PAYLOAD)
    storage.payload, storage.md5 = PAYLOAD, original["md5"]
    with pytest.raises(SystemExit, match="certificate"):
        prepare.download(tmp_path, original)
    assert list(tmp_path.iterdir()) == []


def test_help_names_the_original_file():
    prepare = script()
    result = subprocess.run([sys.executable, str(SCRIPT), "--help"], capture_output=True, text=True, encoding="utf-8", timeout=300)
    assert result.returncode == 0
    for value in [prepare.ORIGINAL["url"], str(prepare.ORIGINAL["bytes"]), prepare.ORIGINAL["sha256"], prepare.ORIGINAL["md5"]]:
        assert value in result.stdout


# The notes, as far as they can be checked without the whole file.


def test_notes_match_the_examples_the_manifest_and_the_script():
    prepare = script()
    text = notes()
    original = prepare.ORIGINAL
    assert f"| `circle.ndjson` | <{original['url']}> | {polish(original['bytes'])} B | `{original['sha256']}` | `{original['md5']}` |" in text
    megabytes = f"{original['bytes'] / 1_000_000:.1f}".replace(".", ",")
    assert f"`circle.ndjson` ma {polish(original['bytes'])} B ({megabytes} MB)" in text
    assert f"| `examples.ndjson` | {len(prepare.KEY_IDS)} rysunków z `circle.ndjson`" in text
    assert re.search(r"\w+(li|ły)śmy\b", text) is None, "no past-tense forms of 'we', which in Polish show gender"
    assert "bez gwarancji (sekcja 5 licencji)" in text
    assert "Section 5 -- Disclaimer of Warranties and Limitation of Liability." in (DATA / "LICENSE").read_text(encoding="utf-8")
    assert f"<{RELEASE}>" in text
    assert "https://github.com/michalmaj/cognitive-big-data/releases/tag/data-lab08-v1" in text
    assert "/releases/latest" not in text
    assert "> This data made available by Google, Inc. under the Creative Commons Attribution 4.0 International license." in text
    assert "> Please keep in mind that while this collection of drawings was individually moderated, it may still contain inappropriate content." in text
    examples = [json.loads(line) for line in (DATA / "examples.ndjson").read_bytes().splitlines()]
    for number, fields in enumerate(examples, start=1):
        answer = "tak" if fields["recognized"] else "nie"
        assert f"| {number} | `{fields['key_id']}` | {fields['countrycode']} | {len(fields['drawing'])} | {answer} |" in text
    size = (DATA / "examples.ndjson").stat().st_size
    assert f"`examples.ndjson` ma {size} B" in text
    lengths = [len(line) for line in (DATA / "examples.ndjson").read_bytes().splitlines()]
    assert f"wiersze mają od {min(lengths)} do {max(lengths)} znaków" in text
    assert f"uv run --locked python scripts/{SCRIPT.name} --download ŚCIEŻKA" in text
    assert f"uv run --locked python scripts/{SCRIPT.name} --raw ŚCIEŻKA/circle.ndjson" in text
    assert f"uv run --locked python scripts/{SCRIPT.name} --help" in text
    assert "uv run python labs/course_data.py lab08" in text and "uv run python labs/course_data.py lab08 --check" in text


# Integration tests: the file of the data release, downloaded as in the lab. They need the internet.


@pytest.fixture(scope="module")
def circle():
    """labs/lab08/data/circle.ndjson, prepared by the command for the person running the class, then checked by --check."""
    for arguments in [["lab08"], ["lab08", "--check"]]:
        result = subprocess.run(
            [sys.executable, "-X", "utf8", str(ROOT / "labs" / "course_data.py"), *arguments],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=600,
        )
        assert result.returncode == 0, result.stdout + result.stderr
    assert "Dane lab08 są gotowe." in result.stdout
    return DATA / "circle.ndjson"


def test_downloaded_file_matches_the_manifest(circle):
    entry = lab08_entries()["circle.ndjson"]
    content = circle.read_bytes()
    assert len(content) == entry["bytes"]
    assert hashlib.sha256(content).hexdigest() == entry["sha256"]
    assert base64.b64encode(hashlib.md5(content).digest()).decode("ascii") == script().ORIGINAL["md5"]
    assert [path.name for path in DATA.iterdir() if path.name.endswith(".part")] == [], "no unfinished download is left"


def test_examples_are_made_again_from_the_downloaded_file(circle, tmp_path):
    output = tmp_path / "examples.ndjson"
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--raw", str(circle), "--output", str(output)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=600,
    )
    assert result.returncode == 0, result.stderr
    assert output.read_bytes() == (DATA / "examples.ndjson").read_bytes()
    lines = circle.read_bytes().split(b"\n")[:-1]
    numbers = {json.loads(line)["key_id"]: number for number, line in enumerate(lines, start=1)}
    text = notes()
    examples = [json.loads(line) for line in (DATA / "examples.ndjson").read_bytes().splitlines()]
    for number, fields in enumerate(examples, start=1):
        answer = "tak" if fields["recognized"] else "nie"
        row = f"| {number} | `{fields['key_id']}` | {fields['countrycode']} | {len(fields['drawing'])} | {answer} | {numbers[fields['key_id']]} |"
        assert row in text


def signed_area(stroke):
    """Twice the signed area of the polygon of the stroke's points (shoelace formula); its sign gives the direction."""
    x, y = stroke
    return sum(x[i] * y[(i + 1) % len(x)] - x[(i + 1) % len(x)] * y[i] for i in range(len(x)))


def test_each_example_is_the_first_record_that_meets_its_condition(circle):
    records = [json.loads(line) for line in circle.read_bytes().split(b"\n")[:-1]]

    def first(condition):
        return next(fields["key_id"] for fields in records if condition(fields))

    def one_stroke(fields, country):
        return fields["recognized"] and len(fields["drawing"]) == 1 and fields["countrycode"] == country

    def drawn(country, sign):
        return first(lambda fields: one_stroke(fields, country) and signed_area(fields["drawing"][0]) * sign > 0)

    ids = script().KEY_IDS
    at_least, only = 3, 2  # points of the first stroke in drawings 6 and 7
    assert {ids[0], ids[1]} == {drawn("PL", 1), drawn("PL", -1)}, "from PL, the first drawn in each direction"
    assert {ids[2], ids[3]} == {drawn("JP", 1), drawn("JP", -1)}, "from JP, the first drawn in each direction"
    assert ids[4] == first(lambda fields: one_stroke(fields, "US"))
    assert ids[5] == first(lambda fields: fields["recognized"] and len(fields["drawing"]) == 2 and len(fields["drawing"][0][0]) >= at_least)
    assert ids[6] == first(lambda fields: fields["recognized"] and len(fields["drawing"][0][0]) == only)
    assert ids[7] == first(lambda fields: not fields["recognized"] and len(fields["drawing"]) == 1)
    text = notes()
    assert "Każdy to pierwszy rekord w kolejności pliku `circle.ndjson`, który spełnia swój warunek" in text
    assert (
        "rysunki 1–5: rozpoznane przez grę, z jedną kreską; z Polski i z Japonii po jednym rysowanym w każdym z dwóch "
        "kierunków (zgodnie z ruchem wskazówek zegara i przeciwnie), ze Stanów Zjednoczonych jeden;"
    ) in text
    assert f"rysunek 6: rozpoznany, z dwiema kreskami, z których pierwsza ma co najmniej {at_least} punkty;" in text
    assert f"rysunek 7: rozpoznany, którego pierwsza kreska ma tylko {only} punkty;" in text
    assert "rysunek 8: nierozpoznany przez grę, z jedną kreską." in text


def test_notes_match_the_whole_file(circle):
    content = circle.read_bytes()
    assert b"\r" not in content and content.endswith(b"\n") and content.isascii()
    lines = content.split(b"\n")[:-1]
    records = [json.loads(line) for line in lines]
    text = notes()
    assert f"Wszystkie {polish(len(records))} rysunków" in text
    assert {tuple(fields) for fields in records} == {tuple(KEYS)}
    assert len(KEYS) == 6 and "Każdy rekord ma sześć kluczy, zawsze w tej samej kolejności." in text
    ids = [fields["key_id"] for fields in records]
    assert all(isinstance(key_id, str) and key_id.isdigit() for key_id in ids)
    assert len(set(ids)) == len(ids) and f"{polish(len(ids))} różnych" in text
    assert f"np. `{records[0]['key_id']}`" in text and f"np. `{records[0]['timestamp']}`" in text, "the examples are from the first record"
    assert {fields["word"] for fields in records} == {"circle"}
    countries = Counter(fields["countrycode"] for fields in records)
    assert f"{len(countries)} różne kody; `ZZ` w {countries['ZZ']} rekordach" in text
    assert f"kodu `ZZ`, który występuje w {countries['ZZ']} rekordach" in text
    stamps = sorted(fields["timestamp"] for fields in records)
    assert all(stamp.endswith(" UTC") for stamp in stamps)
    assert f"od {stamps[0][:10]} do {stamps[-1][:10]}" in text
    months = ["stycznia", "lutego", "marca", "kwietnia", "maja", "czerwca", "lipca", "sierpnia", "września", "października", "listopada", "grudnia"]
    (year, month, day), (last_year, last_month, last_day) = [map(int, stamp[:10].split("-")) for stamp in (stamps[0], stamps[-1])]
    assert year == last_year
    assert f"z okresu od {day} {months[month - 1]} do {last_day} {months[last_month - 1]} {year} r." in text
    recognized = Counter(fields["recognized"] for fields in records)
    assert f"`true` w {polish(recognized[True])} rekordach, `false` w {polish(recognized[False])}" in text
    strokes = Counter(len(fields["drawing"]) for fields in records)
    share = f"{100 * strokes[1] / len(records):.1f}".replace(".", ",")
    assert f"od {min(strokes)} do {max(strokes)} kresek; 1 kreska w {polish(strokes[1])} rysunkach ({share}%)" in text
    points = [sum(len(x) for x, _ in fields["drawing"]) for fields in records]
    assert f"od {min(points)} do {max(points)} punktów, średnio {statistics.mean(points):.1f}".replace(".", ",") in text
    values = [value for fields in records for stroke in fields["drawing"] for value in stroke[0] + stroke[1]]
    assert all(isinstance(value, int) for value in values) and (min(values), max(values)) == (0, 255)
    assert f"Współrzędne są liczbami całkowitymi od {min(values)} do {max(values)}." in text
    assert all(len(stroke) == 2 and len(stroke[0]) == len(stroke[1]) for fields in records for stroke in fields["drawing"])
    lengths = [len(line) for line in lines]
    assert f"od {min(lengths)} do {polish(max(lengths))} znaków" in text
    # README: the smallest x and the smallest y of each drawing are 0 and its largest coordinate is 255.
    xs = [[value for x, _ in fields["drawing"] for value in x] for fields in records]
    ys = [[value for _, y in fields["drawing"] for value in y] for fields in records]
    left = [min(x) for x in xs if min(x) > 0]
    top = [min(y) for y in ys if min(y) > 0]
    largest = [max(x + y) for x, y in zip(xs, ys) if max(x + y) < 255]
    agree = sum(as_readme_says(fields) for fields in records)
    rest = len(records) - agree
    share = f"{100 * agree / len(records):.1f}".replace(".", ",")
    assert (
        f"W pliku tak jest w {polish(agree)} rysunkach ({share}%). W pozostałych {polish(rest)}: najmniejsze x jest "
        f"większe od 0 w {polish(len(left))} rysunkach (najwyżej {max(left)}), najmniejsze y — w {polish(len(top))} "
        f"(najwyżej {max(top)}), a największa współrzędna jest mniejsza od 255 w {polish(len(largest))} (najmniej {min(largest)})."
    ) in text
