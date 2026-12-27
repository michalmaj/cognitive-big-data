"""Preparation of the Lab06 data by labs/lab06/words_data.py, without the real data and without the internet.

The notebook downloads the ANPW_R spreadsheet from the publisher's Figshare
repository and makes data/words.csv from it. These tests use a synthetic
spreadsheet (tests/lab06_tools.py) and a web server on this computer, which
answers as a test needs: the file, an error, a broken connection, a different
file. Each test works in a course folder whose path has spaces and Polish
letters. The download from Figshare itself is not tested here, so the tests
do not depend on the Figshare servers.

What is checked:

- the first run asks once, and downloads only after the answer "tak";
  after any other answer, or when the program cannot ask, nothing is
  downloaded and the message says what to do, including the manual download;
- a later run with the data in place asks nothing and needs no network;
- a sheet put in the data folder by hand, under any name, is used without a
  question; a different .xlsx file is skipped;
- no network, an error of the server, a broken or stopped download, a file
  of another size or checksum: no file is kept that a later run could take
  for the data, and the next run downloads again;
- an HTTPS server on this computer whose certificate cannot be verified
  (tests/lab06_test_certificate.pem): the download stops with its own
  message, which sends the student to the browser and keeps the technical
  details for the person running the class; certificate checks stay on;
- words.csv is written only when it is the expected table;
- the spreadsheet reader and the rules that make words.csv from its rows;
- in a real kernel, input() shows the question, and an error shows only the
  message, without a traceback, and stops Run All.
"""

import hashlib
import io
import json
import socket
import ssl
import threading
import time
import urllib.request
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from lab06_tools import LAB06_FOLDER, MODULE, course_copy, settings_code, synthetic_data, synthetic_rows, words_data, xlsx

# The addresses that the messages give for downloading the sheet by hand (the tests change SHEET_URL).
FIGSHARE_URL = words_data().SHEET_URL
FIGSHARE_PAGE = words_data().SHEET_PAGE
# A self-signed certificate and its key, for 127.0.0.1; made only for these tests.
TEST_CERTIFICATE = Path(__file__).with_name("lab06_test_certificate.pem")


class Server(ThreadingHTTPServer):
    """A web server on this computer that answers each request with the next planned answer."""

    daemon_threads = True

    def __init__(self):
        super().__init__(("127.0.0.1", 0), Answer)
        self.answers = []
        self.requests = 0

    def url(self, path="/files/1", scheme="http"):
        return f"{scheme}://127.0.0.1:{self.server_port}{path}"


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
        else:
            self.send_error(value)

    def log_message(self, *arguments):
        pass


@pytest.fixture
def server():
    running = Server()
    thread = threading.Thread(target=running.serve_forever, daemon=True)
    thread.start()
    yield running
    running.shutdown()
    running.server_close()


@pytest.fixture
def https_server():
    """The same server, answering over HTTPS with a certificate that no certificate authority has signed."""
    running = Server()
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(TEST_CERTIFICATE)
    running.socket = context.wrap_socket(running.socket, server_side=True)
    thread = threading.Thread(target=running.serve_forever, daemon=True)
    thread.start()
    yield running
    running.shutdown()
    running.server_close()


@pytest.fixture
def data():
    """The synthetic spreadsheet, the table made from it and the settings that make them the expected files."""
    return synthetic_data()


@pytest.fixture
def module(data, server):
    """words_data set up for the synthetic sheet, downloading it from the test server."""
    _, _, settings = data
    copy = words_data()
    for name, value in settings.items():
        setattr(copy, name, value)
    copy.SHEET_URL = server.url()
    copy.TIMEOUT = 2
    return copy


@pytest.fixture
def folder(tmp_path):
    return course_copy(tmp_path) / "data"


def answers(*replies):
    """A replacement for input(): records the questions and gives the replies in turn."""
    asked = []

    def ask(question):
        asked.append(question)
        return replies[len(asked) - 1]

    ask.asked = asked
    return ask


def never_ask(question):
    raise AssertionError(f"asked again: {question}")


def closed_port():
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def files_in(folder):
    return sorted(path.name for path in folder.iterdir())


def test_first_run_asks_and_downloads_after_tak(module, data, server, folder, capsys):
    sheet, words, _ = data
    server.answers = [("redirect", server.url("/storage/sheet.xlsx")), ("file", sheet)]  # like Figshare: a redirect to the file
    ask = answers("tak")
    module.prepare_data(folder, ask=ask)
    assert len(ask.asked) == 1 and "tak" in ask.asked[0]
    assert server.requests == 2
    assert files_in(folder) == ["DATASET.md", "Data_Sheet_1.XLSX", "words.csv"]
    assert (folder / "Data_Sheet_1.XLSX").read_bytes() == sheet and (folder / "words.csv").read_bytes() == words
    printed = capsys.readouterr().out
    assert "ok. 3,8 MB" in printed and module.SHEET_URL in printed and "labs/lab06/data" in printed
    assert "Utworzono plik labs/lab06/data/words.csv" in printed and "niczego nie pobierze" in printed


@pytest.mark.parametrize("reply", ["Tak", " TAK ", "tak\n"])
def test_the_answer_tak_may_have_capitals_and_spaces(module, data, server, folder, reply):
    server.answers = [("file", data[0])]
    module.prepare_data(folder, ask=answers(reply))
    assert (folder / "words.csv").read_bytes() == data[1]


@pytest.mark.parametrize("reply", ["nie", "", "t", "tak, ale później", "yes"])
def test_without_tak_nothing_is_downloaded_and_the_message_says_what_to_do(module, server, folder, reply):
    with pytest.raises(module.DataNotReady) as refused:
        module.prepare_data(folder, ask=answers(reply))
    assert server.requests == 0
    assert files_in(folder) == ["DATASET.md"]
    message = str(refused.value)
    assert "Niczego nie pobrano" in message and "uruchomić tę komórkę ponownie i wpisać „tak”" in message
    assert FIGSHARE_URL in message and FIGSHARE_PAGE in message and "Przygotowanie danych" in message
    assert "W panelu plików JupyterLab otwórz katalog labs/lab06/data" in message and "osobie prowadzącej zajęcia" in message


@pytest.mark.parametrize("problem", [EOFError, NotImplementedError, KeyboardInterrupt])
def test_when_the_question_cannot_be_answered_nothing_is_downloaded(module, server, folder, problem):
    """NotImplementedError: what IPython raises when the program running the notebook cannot ask (no stdin)."""

    def ask(question):
        raise problem

    with pytest.raises(module.DataNotReady) as stopped:
        module.prepare_data(folder, ask=ask)
    assert server.requests == 0 and files_in(folder) == ["DATASET.md"]
    assert FIGSHARE_URL in str(stopped.value)


def test_a_later_run_asks_nothing_and_needs_no_network(module, data, server, folder, capsys):
    server.answers = [("file", data[0])]
    module.prepare_data(folder, ask=answers("tak"))
    module.SHEET_URL = f"http://127.0.0.1:{closed_port()}/"
    for _ in range(2):
        module.prepare_data(folder, ask=never_ask)
    assert server.requests == 1
    assert capsys.readouterr().out.count("Dane są gotowe") == 2


def test_words_csv_is_made_again_from_the_sheet_without_a_question(module, data, server, folder, capsys):
    sheet, words, _ = data
    (folder / "Data_Sheet_1.XLSX").write_bytes(sheet)
    (folder / "words.csv").write_bytes(words[:100])  # e.g. a file cut short or changed by hand
    module.prepare_data(folder, ask=never_ask)
    assert server.requests == 0
    assert (folder / "words.csv").read_bytes() == words
    assert "nic nie trzeba pobierać" in capsys.readouterr().out


def test_a_sheet_downloaded_by_hand_is_found_by_its_checksum(module, data, server, folder, capsys):
    sheet, words, _ = data
    by_hand = "Data_Sheet_1_Corrigendum_ Affective Norms for 4900 Polish Words Reload (ANPW_R)_ Co.XLSX"
    (folder / by_hand).write_bytes(sheet)
    (folder / "other.xlsx").write_bytes(b"PK not the sheet")
    module.prepare_data(folder, ask=never_ask)
    assert server.requests == 0 and (folder / "words.csv").read_bytes() == words
    assert not (folder / "Data_Sheet_1.XLSX").exists()
    assert f"({by_hand})" in capsys.readouterr().out


def test_a_different_sheet_in_the_folder_is_skipped_and_the_right_one_downloaded(module, data, server, folder, capsys):
    rows = synthetic_rows()
    del rows[3]  # like the sheet from before the corrigendum: a different file
    (folder / "Data_Sheet_1.XLSX").write_bytes(xlsx(rows))
    server.answers = [("file", data[0])]
    module.prepare_data(folder, ask=answers("tak"))
    assert (folder / "Data_Sheet_1.XLSX").read_bytes() == data[0]
    assert "Plik Data_Sheet_1.XLSX w katalogu labs/lab06/data nie jest oczekiwanym arkuszem" in capsys.readouterr().out


def without_network(module, server):
    module.SHEET_URL = f"http://127.0.0.1:{closed_port()}/files/1"


def server_error(module, server):
    server.answers = [("status", 503)]


def broken_connection(module, server):
    server.answers = [("broken", module.sheet)]


def no_answer(module, server):
    module.TIMEOUT = 0.3
    server.answers = [("silent", 2)]


def different_file(module, server):
    server.answers = [("file", bytes(reversed(module.sheet)))]


def larger_file(module, server):
    server.answers = [("file", module.sheet + b"more")]


def page_instead_of_file(module, server):
    server.answers = [("file", b"<html>Please wait...</html>")]


@pytest.mark.parametrize(
    "problem, message",
    [
        (without_network, "Sprawdź, czy komputer ma połączenie z internetem"),
        (server_error, "odpowiedział błędem 503"),
        (no_answer, "Sprawdź, czy komputer ma połączenie z internetem"),
        (broken_connection, "dotarło tylko"),
        (page_instead_of_file, "Pobieranie zostało przerwane"),
        (different_file, "ma inną sumę kontrolną"),
        (larger_file, "ma inną sumę kontrolną"),
    ],
)
def test_a_failed_download_keeps_no_file_and_the_next_run_downloads_again(module, data, server, folder, problem, message):
    module.sheet = data[0]
    problem(module, server)
    with pytest.raises(module.DataNotReady) as failed:
        module.prepare_data(folder, ask=answers("tak"))
    assert message in str(failed.value) and "uruchom tę komórkę ponownie" in str(failed.value).lower()
    assert FIGSHARE_URL in str(failed.value), "the message gives the manual download"
    assert files_in(folder) == ["DATASET.md"], "no partial file is left"

    module.SHEET_URL = server.url()
    server.answers = [("file", data[0])]
    module.prepare_data(folder, ask=answers("tak"))
    assert (folder / "words.csv").read_bytes() == data[1]
    assert files_in(folder) == ["DATASET.md", "Data_Sheet_1.XLSX", "words.csv"]


def test_a_download_stopped_by_the_user_keeps_no_file(module, data, folder, monkeypatch):
    class Stopped:
        def __enter__(self):
            return self

        def __exit__(self, *details):
            return False

        def read(self, size):
            raise KeyboardInterrupt  # Kernel > Interrupt Kernel during the download

    monkeypatch.setattr(module.urllib.request, "urlopen", lambda url, timeout: Stopped())
    with pytest.raises(module.DataNotReady, match="Pobieranie przerwano"):
        module.prepare_data(folder, ask=answers("tak"))
    assert files_in(folder) == ["DATASET.md"]


def before_manual(message):
    """The part of a message above the description of the manual download."""
    return message.split("Jak pobrać arkusz samodzielnie:")[0]


def test_a_network_error_says_what_to_do_without_naming_a_cause(module, folder):
    without_network(module, None)
    with pytest.raises(module.DataNotReady) as failed:
        module.prepare_data(folder, ask=answers("tak"))
    message = str(failed.value)
    assert message.startswith("Nie udało się pobrać arkusza.\n")
    assert "przyczyna" not in message.lower(), "the message does not guess the cause"
    assert "certyfikat" not in message.lower()
    assert "\n\nSzczegóły dla osoby prowadzącej zajęcia: <urlopen error" in message, "the details come last"
    assert message.index(FIGSHARE_URL) < message.index("Szczegóły dla osoby prowadzącej zajęcia")


def test_a_certificate_that_cannot_be_verified_gives_its_own_message(module, data, https_server, folder):
    https_server.answers = [("file", data[0]), ("file", data[0])]
    module.SHEET_URL = https_server.url(scheme="https")
    trusted = ssl.create_default_context(cafile=TEST_CERTIFICATE)
    with urllib.request.urlopen(module.SHEET_URL, timeout=5, context=trusted) as response:
        assert response.read() == data[0], "the server works for a client that trusts its certificate"

    with pytest.raises(module.DataNotReady) as failed:
        module.prepare_data(folder, ask=answers("tak"))
    message = str(failed.value)
    student = before_manual(message)
    assert student.startswith("Arkusza nie pobrano, bo nie udało się potwierdzić certyfikatu bezpieczeństwa serwera")
    assert "Pobierz arkusz w przeglądarce według opisu niżej" in student
    assert "Nie trzeba niczego zmieniać w ustawieniach komputera" in student
    assert "internet" not in student and "ponownie" not in student, "neither the connection nor another run is suggested"
    assert "przyczyna" not in message.lower(), "the message does not guess the cause"
    assert FIGSHARE_URL in message and FIGSHARE_PAGE in message, "the message gives the manual download"
    details = message.split("\n\nSzczegóły dla osoby prowadzącej zajęcia: ")[1]
    assert "CERTIFICATE_VERIFY_FAILED" in details and module.SHEET_URL in details
    assert ssl.OPENSSL_VERSION in details and "plik certyfikatów:" in details and "katalog certyfikatów:" in details
    assert files_in(folder) == ["DATASET.md"], "no partial file is left"
    assert https_server.requests == 1, "the refused connection never asked for the file"


def test_a_certificate_error_that_is_not_wrapped_gets_the_same_message(module, folder, monkeypatch):
    def refused(url, timeout):
        raise ssl.SSLCertVerificationError(1, "[SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed")

    monkeypatch.setattr(module.urllib.request, "urlopen", refused)
    with pytest.raises(module.DataNotReady, match="nie udało się potwierdzić certyfikatu bezpieczeństwa serwera"):
        module.prepare_data(folder, ask=answers("tak"))
    assert files_in(folder) == ["DATASET.md"]


def test_the_module_never_turns_off_certificate_checks():
    source = MODULE.read_text(encoding="utf-8")
    for setting in ["CERT_NONE", "_create_unverified_context", "check_hostname", "verify_mode", "context="]:
        assert setting not in source, setting


def test_a_part_file_left_by_an_earlier_run_is_not_taken_for_the_data(module, data, server, folder):
    (folder / "Data_Sheet_1.XLSX.part").write_bytes(data[0][:1000])  # e.g. the computer was switched off
    server.answers = [("file", data[0])]
    ask = answers("tak")
    module.prepare_data(folder, ask=ask)
    assert len(ask.asked) == 1
    assert files_in(folder) == ["DATASET.md", "Data_Sheet_1.XLSX", "words.csv"]


def test_words_csv_is_not_written_when_it_differs_from_the_expected_table(module, data, server, folder):
    module.WORDS_SHA256 = "0" * 64
    server.answers = [("file", data[0])]
    with pytest.raises(module.DataNotReady, match="różni się od oczekiwanej"):
        module.prepare_data(folder, ask=answers("tak"))
    assert not (folder / "words.csv").exists() and not (folder / "words.csv.part").exists()


def test_a_file_that_cannot_be_replaced_gives_a_message(module, data, folder, monkeypatch):
    """E.g. in Windows, words.csv open in Excel cannot be replaced."""
    (folder / "Data_Sheet_1.XLSX").write_bytes(data[0])

    def locked(self, target):
        raise PermissionError("[WinError 32] The process cannot access the file")

    monkeypatch.setattr(module.Path, "replace", locked)
    with pytest.raises(module.DataNotReady, match="zamknij go i uruchom tę komórkę ponownie"):
        module.prepare_data(folder, ask=never_ask)
    assert files_in(folder) == ["DATASET.md", "Data_Sheet_1.XLSX"], "no .part file is left"


def test_the_message_is_shown_without_a_traceback():
    module = words_data()
    error = module.DataNotReady("Pierwszy wiersz.\nDrugi wiersz.")
    assert error._render_traceback_() == ["Pierwszy wiersz.", "Drugi wiersz."]


def test_the_data_folder_is_next_to_the_module():
    """Not the folder the kernel runs in, so that the data go to labs/lab06/data wherever the notebook is opened from."""
    assert words_data().DATA == MODULE.parent / "data"


def test_the_reader_gives_the_cell_values_of_the_first_sheet():
    rows = [
        [None, "polish word", "english word", "Valence_N", "Valence_M"],
        [1, "absurd ", "absurd", 50, 4.625],
        [2, "z powrotem", None, 49, 5.020408163265306],
        [3, "x", "y", True, 1e-05],
    ]
    module = words_data()
    assert module.read_sheet(xlsx(rows)) == [tuple(row) for row in rows]


def test_the_reader_handles_rich_text_inline_text_gaps_and_empty_rows():
    """Forms of cells that Excel and LibreOffice write, which openpyxl reads in the same way."""
    with zipfile.ZipFile(io.BytesIO(xlsx([["a"]]))) as archive:
        files = {name: archive.read(name) for name in archive.namelist()}
    files["xl/sharedStrings.xml"] = (
        b'<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        b"<si><r><t>na </t></r><r><t>zewn\xc4\x85trz</t></r></si><si><t>plain</t></si></sst>"
    )
    files["xl/worksheets/sheet1.xml"] = (
        b'<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>'
        b'<row r="1"><c r="A1" t="s"><v>0</v></c><c r="C1" t="inlineStr"><is><t>inline</t></is></c></row>'
        b'<row r="3"><c r="B3" t="s"><v>1</v></c><c r="AA3"><v>7</v></c><c r="AB3" t="str"><f>A1</f><v>calc</v></c></row>'
        b'<row r="4"/>'
        b"</sheetData></worksheet>"
    )
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w") as archive:
        for name, content in files.items():
            archive.writestr(name, content)
    module = words_data()
    rows = module.read_sheet(output.getvalue())
    width = 28
    assert rows == [
        ("na zewnątrz", None, "inline") + (None,) * (width - 3),
        (None,) * width,
        (None, "plain") + (None,) * 24 + (7, "calc"),
    ]


def test_the_table_keeps_the_means_rounded_to_two_places():
    """The rules of the table, on rows in the format of the sheet: a row number, other columns and the means."""
    module = words_data()
    means = list(module.MEANS)
    header = [None, "polish word", "english word", "Valence_N", *means, "Valence_M_Female"]
    rows = [
        header,
        [1, "absurd ", "absurd", 50, 3.5, 4.625, 5, 4.6249, 1, 9, 2.335, 18, 4.0],
        [2, "na zewnątrz", "outside", 49, 246 / 49, 2.0, 7.125, 8.995, 3.3, 1.5, 6.0, 3, 8.0],
        [3, "z powrotem", "back", 50, 9, 1, 2.5, 2.5, 2.5, 2.5, 2.5, 10.5, 1.0],
    ]
    assert module.prepare(rows, words=3) == (
        "word_pl,word_en,valence,arousal,dominance,origin,significance,concreteness,imageability,age_of_acquisition\n"
        "absurd,absurd,3.50,4.63,5.00,4.62,1.00,9.00,2.34,18.00\n"
        "na zewnątrz,outside,5.02,2.00,7.13,9.00,3.30,1.50,6.00,3.00\n"
        "z powrotem,back,9.00,1.00,2.50,2.50,2.50,2.50,2.50,10.50\n"
    )
    assert round(2.335, 2) == 2.33 and module.two_places(2.335) == "2.34"


def renamed(rows, old, new):
    rows[0] = [new if name == old else name for name in rows[0]]
    return rows


def changed(rows, row, column, value):
    rows[row][rows[0].index(column)] = value
    return rows


def three_words():
    module = words_data()
    header = [None, "polish word", "english word", "Valence_N", *module.MEANS, "Valence_M_Female"]
    return [
        header,
        [1, "absurd ", "absurd", 50, 3.5, 4.625, 5, 4.6249, 1, 9, 2.335, 18, 4.0],
        [2, "na zewnątrz", "outside", 49, 246 / 49, 2.0, 7.125, 8.995, 3.3, 1.5, 6.0, 3, 8.0],
        [3, "z powrotem", "back", 50, 9, 1, 2.5, 2.5, 2.5, 2.5, 2.5, 10.5, 1.0],
    ]


@pytest.mark.parametrize(
    "change, message",
    [
        (lambda rows: renamed(rows, "Valence_M", "valence_M"), "one column named 'Valence_M', found 0"),
        (lambda rows: renamed(rows, "Valence_M_Female", "arousal_M"), "one column named 'arousal_M', found 2"),
        (lambda rows: rows[:-1], "expected 3 words, found 2"),
        (lambda rows: changed(rows, 2, "english word", None), "row 3: the Polish word and its translation"),
        (lambda rows: changed(rows, 1, "polish word", " "), "row 2: the Polish word and its translation"),
        (lambda rows: changed(rows, 2, "polish word", "absurd"), "row 3: the word 'absurd' is repeated"),
        (lambda rows: changed(rows, 1, "Valence_M", "3,5"), "row 2: Valence_M must be a number from 1 to 9"),
        (lambda rows: changed(rows, 1, "arousal_M", 0.5), "row 2: arousal_M must be a number from 1 to 9"),
        (lambda rows: changed(rows, 3, "dominance_M", True), "row 4: dominance_M must be a number"),
        (lambda rows: changed(rows, 1, "ageOfAquisition_M", 2.5), "ageOfAquisition_M must be a number from 3 to 18"),
        (lambda rows: changed(rows, 3, "polish word", "zostawić"), "missing: \\['z powrotem'\\]"),
    ],
)
def test_the_table_is_not_made_from_unexpected_rows(change, message):
    module = words_data()
    with pytest.raises(ValueError, match=message):
        module.prepare(change(three_words()), words=3)


def test_an_unexpected_sheet_gives_a_message_instead_of_a_traceback(module, folder):
    rows = three_words()
    sheet = xlsx(renamed(rows, "Valence_M", "valence_M"))
    module.SHEET_BYTES, module.SHEET_SHA256 = len(sheet), hashlib.sha256(sheet).hexdigest()
    module.WORDS = 3
    (folder / "Data_Sheet_1.XLSX").write_bytes(sheet)
    with pytest.raises(module.DataNotReady, match="Nie udało się odczytać arkusza"):
        module.prepare_data(folder, ask=never_ask)
    assert not (folder / "words.csv").exists()


# The preparation cell in a real kernel, as JupyterLab runs it.


def preparation_cell():
    notebook = json.loads((LAB06_FOLDER / "lab06.ipynb").read_text(encoding="utf-8"))
    return "".join(next(cell for cell in notebook["cells"] if cell["id"] == "data-preparation-code")["source"])


def run_in_kernel(lab, setup, reply):
    """Run setup and then the preparation cell in a kernel started in lab, answering the question with reply."""
    from jupyter_client.manager import start_new_kernel

    manager, client = start_new_kernel(kernel_name="python3", cwd=str(lab))
    questions, outputs = [], []

    def answer(message):
        questions.append(message["content"]["prompt"])
        client.input(reply)

    try:
        assert client.execute_interactive(setup, timeout=60)["content"]["status"] == "ok"
        status = client.execute_interactive(
            preparation_cell(), allow_stdin=True, stdin_hook=answer, output_hook=outputs.append, timeout=120
        )["content"]["status"]
    finally:
        client.stop_channels()
        manager.shutdown_kernel(now=True)
    return status, questions, outputs


@pytest.mark.parametrize("reply", ["tak", "nie"])
def test_the_preparation_cell_asks_in_the_kernel(data, server, tmp_path, reply):
    sheet, words, settings = data
    lab = course_copy(tmp_path)
    server.answers = [("file", sheet)]
    setup = settings_code(settings | {"SHEET_URL": server.url()})
    status, questions, outputs = run_in_kernel(lab, setup, reply)
    assert len(questions) == 1 and "Wpisz „tak” i naciśnij Enter" in questions[0]
    printed = "".join(output["content"].get("text", "") for output in outputs if output["msg_type"] == "stream")
    errors = [output["content"] for output in outputs if output["msg_type"] == "error"]
    if reply == "tak":
        assert status == "ok" and errors == []
        assert "Utworzono plik labs/lab06/data/words.csv" in printed
        assert (lab / "data" / "words.csv").read_bytes() == words
    else:
        assert status == "error", "the error stops Run All"
        assert server.requests == 0 and not (lab / "data" / "words.csv").exists()
        [error] = errors
        assert error["ename"] == "DataNotReady"
        assert error["traceback"][0] == "Niczego nie pobrano, więc dalsze komórki notebooka nie zadziałają."
        assert not any("Traceback" in line or "words_data.py" in line for line in error["traceback"])
