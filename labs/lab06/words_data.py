"""Przygotowanie danych Lab06: pobranie arkusza ANPW_R od wydawcy i utworzenie pliku data/words.csv.

To kod techniczny, który uruchamia komórka z sekcji „Przygotowanie danych”
w notebooku lab06.ipynb. Nie trzeba go czytać ani zmieniać.

Notes for the authors of the materials
--------------------------------------

The course repository does not hold the ANPW_R data. The notebook calls
prepare_data(), which makes labs/lab06/data/words.csv on the student's
computer from the spreadsheet "Data Sheet 1" of the 2021 corrigendum of
Imbir (2016), doi:10.3389/fpsyg.2021.707540.s001, Figshare record 16451367.
labs/lab06/data/DATASET.md describes the data and the terms of use.

prepare_data() does, in this order:

1. If data/words.csv exists and has the expected SHA-256 checksum, it does
   nothing more: no question, no network.
2. If a spreadsheet with the expected size and SHA-256 is in data/ (under any
   name ending in .xlsx, e.g. downloaded by hand in a browser), it makes
   words.csv from it, without asking and without the network.
3. Otherwise it asks whether to download the spreadsheet. Only the answer
   "tak" starts the download. The file is written to a .part file, checked
   (size and SHA-256), and only then renamed; a failed or interrupted
   download leaves no file that a later run could take for the data.
4. It makes words.csv: the Polish word, the English translation and the
   means of the eight scales, rounded to two decimal places. The text is
   written only if its SHA-256 matches the expected words.csv, so every
   student gets the same bytes.

When the data cannot be prepared (no answer "tak", no network, a different
file), it raises DataNotReady with a message in Polish; the error stops
Run All, and IPython shows only the message, without a traceback. The
certificate of the HTTPS server is always checked. A certificate that cannot
be verified gets its own message, which sends the student to the download in
a browser, without guessing the cause; the technical details for the person
running the class come last.

The spreadsheet is read with the standard library (zipfile and
xml.etree), so the course environment needs no package for Excel files.
The XML is parsed only after the checksum shows it is the expected file.
"""

import csv
import hashlib
import http.client
import io
import ssl
import urllib.error
import urllib.request
import xml.etree.ElementTree as ElementTree
import zipfile
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"

SHEET_NAME = "Data_Sheet_1.XLSX"
# download_url of the only file of Figshare record 16451367, version 1.
SHEET_URL = "https://ndownloader.figshare.com/files/30470925"
# The record page (url_public_html of the Figshare API), for downloading by hand.
SHEET_PAGE = (
    "https://frontiersin.figshare.com/articles/dataset/Data_Sheet_1_Corrigendum_Affective_Norms_for_4900_Polish_Words_Reload_"
    "ANPW_R_Assessments_for_Valence_Arousal_Dominance_Origin_Significance_Concreteness_Imageability_and_Age_of_Acquisition_XLSX/16451367"
)
SHEET_BYTES = 3_801_150
SHEET_SHA256 = "04d18f0e36fc2fad5fa5322896853a4dca25b53424158b138634a35335f806c9"
WORDS_NAME = "words.csv"
WORDS_BYTES = 282_363
WORDS_SHA256 = "e6dca6727df078b125b822bed85c4b146e0add464c364bd705f9e8740d15a234"
TIMEOUT = 60  # seconds to wait for the server before giving up

WORDS = 4905
ADDED_BY_CORRIGENDUM = ["na zewnątrz", "z powrotem"]
# Column of the spreadsheet -> column of words.csv. The spreadsheet spells
# some names differently ("concretness", "imegability", "ageOfAquisition").
TEXT = {"polish word": "word_pl", "english word": "word_en"}
MEANS = {
    "Valence_M": "valence",
    "arousal_M": "arousal",
    "dominance_M": "dominance",
    "origin_M": "origin",
    "significance_M": "significance",
    "concretness_M": "concreteness",
    "imegability_M": "imageability",
    "ageOfAquisition_M": "age_of_acquisition",
}
SCALE = {column: (1, 9) for column in MEANS.values()} | {"age_of_acquisition": (3, 18)}
COLUMNS = [*TEXT.values(), *MEANS.values()]

MANUAL = (
    "Jak pobrać arkusz samodzielnie:\n"
    "1. Otwórz w przeglądarce adres poniżej. Przeglądarka od razu zacznie pobierać plik\n"
    "   i zapisze go, zwykle w katalogu Pobrane:\n"
    f"   {SHEET_URL}\n"
    "   Jeśli to nie zadziała, otwórz stronę arkusza i kliknij na niej Download:\n"
    f"   {SHEET_PAGE}\n"
    "2. W panelu plików JupyterLab otwórz katalog labs/lab06/data i przeciągnij do niego pobrany plik\n"
    "   z okna Eksploratora plików (Windows) albo menedżera plików (Linux). Nazwy pliku nie trzeba zmieniać.\n"
    "3. Uruchom tę komórkę ponownie.\n"
    "Ten sposób opisuje też sekcja „Przygotowanie danych” w notebooku. Jeśli i to się nie uda,\n"
    "zgłoś to osobie prowadzącej zajęcia."
)


class DataNotReady(Exception):
    """The data cannot be prepared; the message says why and what to do next, in Polish."""

    def _render_traceback_(self):
        # IPython shows these lines instead of a traceback.
        return str(self).splitlines()


def sha256(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def is_expected(path, size, checksum):
    return path.is_file() and path.stat().st_size == size and sha256(path) == checksum


def find_sheet(folder):
    """The expected spreadsheet in folder, under any name ending in .xlsx, or None and the .xlsx files that are not it."""
    named = folder / SHEET_NAME
    others = sorted(path for path in folder.glob("*") if path.suffix.lower() == ".xlsx" and path != named)
    candidates = [path for path in [named, *others] if path.is_file()]
    for path in candidates:
        if is_expected(path, SHEET_BYTES, SHEET_SHA256):
            return path, []
    return None, candidates


def ask_for_consent(ask):
    print(
        "Notebook potrzebuje arkusza z danymi ANPW_R (ok. 3,8 MB). Materiały kursu go nie zawierają,\n"
        "dlatego trzeba go jednorazowo pobrać z repozytorium Figshare wydawcy czasopisma (Frontiers):\n"
        f"  {SHEET_URL}\n"
        "Arkusz i utworzona z niego tabela zostaną zapisane w katalogu labs/lab06/data.\n"
    )
    try:
        answer = (ask or input)("Czy pobrać arkusz teraz? Wpisz „tak” i naciśnij Enter:")
    except (EOFError, NotImplementedError):
        raise DataNotReady(
            "Ten program nie pozwala odpowiedzieć na pytanie w notebooku, więc niczego nie pobrano.\n"
            "Otwórz notebook w JupyterLab i uruchom tę komórkę ponownie.\n\n" + MANUAL
        ) from None
    except KeyboardInterrupt:
        answer = ""
    if answer.strip().lower() != "tak":
        raise DataNotReady(
            "Niczego nie pobrano, więc dalsze komórki notebooka nie zadziałają.\n\n"
            "Co możesz zrobić:\n"
            "- uruchomić tę komórkę ponownie i wpisać „tak”;\n"
            "- albo pobrać arkusz samodzielnie (opis niżej).\n\n" + MANUAL
        )


def download(url, target, size, checksum):
    """Download url to target, keeping the file only if it has the expected size and SHA-256."""
    part = target.with_name(target.name + ".part")
    digest = hashlib.sha256()
    received = 0
    try:
        with urllib.request.urlopen(url, timeout=TIMEOUT) as response, part.open("wb") as file:
            while chunk := response.read(64 * 1024):
                received += len(chunk)
                if received > size:
                    break
                digest.update(chunk)
                file.write(chunk)
    except urllib.error.HTTPError as error:
        part.unlink(missing_ok=True)
        raise DataNotReady(
            f"Serwer odpowiedział błędem {error.code}, więc arkusza nie pobrano.\n"
            "Uruchom tę komórkę ponownie za kilka minut. Jeśli błąd się powtarza, pobierz arkusz samodzielnie.\n\n" + MANUAL
        ) from None
    except http.client.IncompleteRead:
        received = min(received, size - 1)  # the connection broke before the end of the file
    except (OSError, http.client.HTTPException) as error:
        part.unlink(missing_ok=True)
        if certificate_not_verified(error):
            raise DataNotReady(
                "Arkusza nie pobrano, bo nie udało się potwierdzić certyfikatu bezpieczeństwa serwera, z którego pochodzi plik.\n"
                "Certyfikat pozwala sprawdzić, że połączenie prowadzi do właściwego serwera. Bez tego potwierdzenia notebook nie pobiera pliku.\n"
                "Pobierz arkusz w przeglądarce według opisu niżej. Nie trzeba niczego zmieniać w ustawieniach komputera.\n\n"
                + MANUAL
                + "\n\nSzczegóły dla osoby prowadzącej zajęcia: nie udało się zweryfikować certyfikatu TLS"
                f" przy pobieraniu {url} ({error}). {certificate_settings()}"
            ) from None
        raise DataNotReady(
            "Nie udało się pobrać arkusza.\n"
            "Sprawdź, czy komputer ma połączenie z internetem, i uruchom tę komórkę ponownie.\n"
            "Jeśli błąd się powtarza, pobierz arkusz samodzielnie.\n\n"
            + MANUAL
            + f"\n\nSzczegóły dla osoby prowadzącej zajęcia: {error}"
        ) from None
    except KeyboardInterrupt:
        part.unlink(missing_ok=True)
        raise DataNotReady(
            "Pobieranie przerwano. Niepełny plik usunięto. Aby pobrać arkusz, uruchom tę komórkę ponownie."
        ) from None
    if received < size:
        part.unlink(missing_ok=True)
        raise DataNotReady(
            f"Pobieranie zostało przerwane albo serwer przysłał inny plik: dotarło tylko {received} z {size} bajtów.\n"
            "Niepełny plik usunięto. Sprawdź połączenie z internetem i uruchom tę komórkę ponownie.\n"
            "Jeśli błąd się powtarza, pobierz arkusz samodzielnie.\n\n" + MANUAL
        )
    if received > size or digest.hexdigest() != checksum:
        part.unlink(missing_ok=True)
        raise DataNotReady(
            "Pobrany plik różni się od oczekiwanego arkusza (ma inną sumę kontrolną), więc go usunięto.\n"
            "Uruchom tę komórkę ponownie. Jeśli błąd się powtarza, pobierz arkusz samodzielnie.\n\n" + MANUAL
        )
    replace(part, target)


def certificate_not_verified(error):
    """Whether the download failed because the certificate of the server could not be verified."""
    reason = error.reason if isinstance(error, urllib.error.URLError) else error
    return isinstance(reason, ssl.SSLCertVerificationError)


def certificate_settings():
    """Where this Python looks for trusted certificates, for the person running the class."""
    paths = ssl.get_default_verify_paths()
    return (
        f"{ssl.OPENSSL_VERSION}; plik certyfikatów: {paths.cafile or paths.openssl_cafile}; "
        f"katalog certyfikatów: {paths.capath or paths.openssl_capath}."
    )


def replace(part, target):
    """Give the checked file its final name; a file that cannot be replaced (e.g. open in Excel) gives a message."""
    try:
        part.replace(target)
    except OSError as error:
        part.unlink(missing_ok=True)
        raise DataNotReady(
            f"Nie udało się zapisać pliku labs/lab06/data/{target.name} (szczegóły błędu: {error}).\n"
            "Jeśli ten plik jest otwarty w innym programie, np. w Excelu, zamknij go i uruchom tę komórkę ponownie."
        ) from None


# Reading the spreadsheet: an .xlsx file is a ZIP archive of XML files.
MAIN = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
RELATIONSHIP = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"


def column_number(reference):
    """0 for column A of a cell reference such as "A1", 1 for B, ..., 26 for AA."""
    number = 0
    for letter in reference:
        if not letter.isalpha():
            break
        number = number * 26 + ord(letter.upper()) - ord("A") + 1
    return number - 1


def shared_text(item):
    plain = item.find(f"{MAIN}t")
    if plain is not None:
        return plain.text or ""
    return "".join(run.findtext(f"{MAIN}t", "") for run in item.findall(f"{MAIN}r"))


def cell_value(cell, strings):
    """The value of a cell as openpyxl gives it with data_only=True: text, int, float, bool or None."""
    kind = cell.get("t", "n")
    if kind == "inlineStr":
        return "".join(text.text or "" for text in cell.iter(f"{MAIN}t"))
    value = cell.findtext(f"{MAIN}v")
    if value is None:
        return None
    if kind == "s":
        return strings[int(value)]
    if kind == "b":
        return value == "1"
    if kind in ("str", "e"):
        return value
    return float(value) if any(sign in value for sign in ".Ee") else int(value)


def read_sheet(content):
    """Rows (tuples of cell values) of the first sheet of an .xlsx file, the column names first."""
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        workbook = ElementTree.fromstring(archive.read("xl/workbook.xml"))
        first = workbook.find(f"{MAIN}sheets/{MAIN}sheet").get(RELATIONSHIP)
        links = ElementTree.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
        target = next(link.get("Target") for link in links if link.get("Id") == first)
        sheet_path = target.lstrip("/") if target.startswith("/") else f"xl/{target}"
        strings = []
        if "xl/sharedStrings.xml" in archive.namelist():
            shared = ElementTree.fromstring(archive.read("xl/sharedStrings.xml"))
            strings = [shared_text(item) for item in shared.findall(f"{MAIN}si")]
        sheet = ElementTree.fromstring(archive.read(sheet_path))
    rows = []
    for row in sheet.iter(f"{MAIN}row"):
        number = int(row.get("r", len(rows) + 1))
        rows.extend([] for _ in range(number - 1 - len(rows)))
        values = {}
        for cell in row.findall(f"{MAIN}c"):
            position = column_number(cell.get("r")) if cell.get("r") else len(values)
            values[position] = cell_value(cell, strings)
        rows.append([values.get(position) for position in range(max(values, default=-1) + 1)])
    while rows and all(value is None for value in rows[-1]):
        rows.pop()
    width = max((len(row) for row in rows), default=0)
    return [tuple(row + [None] * (width - len(row))) for row in rows]


# Making the table words.csv from the rows of the spreadsheet.


def two_places(value):
    """The number rounded to two decimal places, halves up, as text with two decimals."""
    return str(Decimal(repr(float(value))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def prepare(rows, words=WORDS, added=ADDED_BY_CORRIGENDUM):
    """Return the Lab06 table, as CSV text, from the rows of the sheet (column names first)."""
    header, *data = rows
    position = {}
    for name in [*TEXT, *MEANS]:
        found = [number for number, cell in enumerate(header) if cell == name]
        if len(found) != 1:
            raise ValueError(f"expected one column named {name!r}, found {len(found)}")
        position[name] = found[0]
    if len(data) != words:
        raise ValueError(f"expected {words} words, found {len(data)}")
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(COLUMNS)
    seen = set()
    for number, row in enumerate(data, start=2):
        texts = [row[position[name]] for name in TEXT]
        if not all(isinstance(text, str) and text.strip() for text in texts):
            raise ValueError(f"row {number}: the Polish word and its translation must be non-empty text")
        word_pl, word_en = (text.rstrip() for text in texts)
        if word_pl in seen:
            raise ValueError(f"row {number}: the word {word_pl!r} is repeated")
        seen.add(word_pl)
        means = []
        for name, column in MEANS.items():
            value = row[position[name]]
            low, high = SCALE[column]
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not low <= value <= high:
                raise ValueError(f"row {number}: {name} must be a number from {low} to {high}, found {value!r}")
            means.append(two_places(value))
        writer.writerow([word_pl, word_en, *means])
    missing = [phrase for phrase in added if phrase not in seen]
    if missing:
        raise ValueError(f"the phrases added by the corrigendum are missing: {missing}; this is not the corrected sheet")
    return output.getvalue()


def make_words(sheet, target):
    """Write the table made from the spreadsheet to target, only if it is the expected words.csv."""
    try:
        content = prepare(read_sheet(sheet.read_bytes()), words=WORDS, added=ADDED_BY_CORRIGENDUM).encode("utf-8")
    except (ValueError, KeyError, IndexError, zipfile.BadZipFile, ElementTree.ParseError) as error:
        raise DataNotReady(f"Nie udało się odczytać arkusza ({error}). Zgłoś ten błąd osobie prowadzącej zajęcia.") from None
    if hashlib.sha256(content).hexdigest() != WORDS_SHA256:
        raise DataNotReady(
            "Tabela utworzona z arkusza różni się od oczekiwanej, więc jej nie zapisano. Zgłoś ten błąd osobie prowadzącej zajęcia."
        )
    part = target.with_name(target.name + ".part")
    part.write_bytes(content)
    replace(part, target)


def prepare_data(folder=None, ask=None):
    """Make data/words.csv for Lab06, downloading the spreadsheet only after the answer "tak"."""
    folder = DATA if folder is None else Path(folder)
    words = folder / WORDS_NAME
    if is_expected(words, WORDS_BYTES, WORDS_SHA256):
        print("Dane są gotowe: plik labs/lab06/data/words.csv jest na miejscu i jest poprawny. Nic nie trzeba pobierać.")
        return
    folder.mkdir(parents=True, exist_ok=True)
    sheet, rejected = find_sheet(folder)
    for path in rejected:
        print(f"Plik {path.name} w katalogu labs/lab06/data nie jest oczekiwanym arkuszem (ma inną sumę kontrolną), więc go pomijam.")
    if sheet is None:
        ask_for_consent(ask)
        sheet = folder / SHEET_NAME
        print("Pobieram arkusz…")
        download(SHEET_URL, sheet, SHEET_BYTES, SHEET_SHA256)
        print(f"Pobrano arkusz i sprawdzono, że jest to oczekiwany plik: labs/lab06/data/{sheet.name}")
    else:
        print(f"Arkusz jest już w katalogu labs/lab06/data ({sheet.name}), więc nic nie trzeba pobierać.")
    make_words(sheet, words)
    print(
        f"Utworzono plik labs/lab06/data/{WORDS_NAME}: {WORDS} słów i średnie ocen ośmiu skal.\n"
        "Przy kolejnych uruchomieniach ta komórka tylko sprawdzi pliki i niczego nie pobierze."
    )
