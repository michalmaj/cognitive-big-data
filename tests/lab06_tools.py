"""Helpers for the Lab06 tests: the data module, synthetic spreadsheets and the data prepared by the notebook.

The repository does not hold the ANPW_R data: the notebook downloads the
spreadsheet and makes data/words.csv on the student's computer. Tests that
need the real data run only where the notebook has prepared them (they are
skipped elsewhere, e.g. in CI). Everything else runs on a synthetic
spreadsheet: invented words and numbers in the format of Data Sheet 1,
written here without any package for Excel files. It is not the real data
set and is never stored as a file in the repository.
"""

import hashlib
import importlib.util
import io
import random
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
LAB06_FOLDER = ROOT / "labs" / "lab06"
MODULE = LAB06_FOLDER / "words_data.py"
LAB06_WORDS = LAB06_FOLDER / "data" / "words.csv"
# A course folder unpacked by a student may have spaces and Polish letters in its path.
COURSE_FOLDER_NAME = "Kurs Big Data – zajęcia ąćęłńóśźż"


def words_data():
    """A fresh copy of labs/lab06/words_data.py, so that a test can change its settings."""
    spec = importlib.util.spec_from_file_location("words_data", MODULE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def letters(number):
    """Column letters of a column number counted from 0: A, B, ..., Z, AA."""
    name = ""
    number += 1
    while number:
        number, rest = divmod(number - 1, 26)
        name = chr(ord("A") + rest) + name
    return name


CONTENT_TYPES = (
    '<?xml version="1.0" encoding="UTF-8"?>'
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
    '<Default Extension="xml" ContentType="application/xml"/>'
    '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
    '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
    '<Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"/>'
    "</Types>"
)
PACKAGE_LINKS = (
    '<?xml version="1.0" encoding="UTF-8"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
    "</Relationships>"
)
WORKBOOK = (
    '<?xml version="1.0" encoding="UTF-8"?>'
    '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
    '<sheets><sheet name="Arkusz1" sheetId="1" r:id="rId2"/></sheets></workbook>'
)
WORKBOOK_LINKS = (
    '<?xml version="1.0" encoding="UTF-8"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/sharedStrings" Target="sharedStrings.xml"/>'
    '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
    "</Relationships>"
)


def xlsx(rows):
    """An .xlsx file (bytes) with one sheet: text as shared strings, numbers as numbers, None as no cell."""
    strings = []
    sheet_rows = []
    for row_number, row in enumerate(rows, start=1):
        cells = []
        for column, value in enumerate(row):
            reference = f"{letters(column)}{row_number}"
            if value is None:
                continue
            if isinstance(value, str):
                strings.append(value)
                cells.append(f'<c r="{reference}" t="s"><v>{len(strings) - 1}</v></c>')
            elif isinstance(value, bool):
                cells.append(f'<c r="{reference}" t="b"><v>{int(value)}</v></c>')
            else:
                cells.append(f'<c r="{reference}"><v>{value!r}</v></c>')
        sheet_rows.append(f'<row r="{row_number}">{"".join(cells)}</row>')
    shared = "".join(f'<si><t xml:space="preserve">{escape(text)}</t></si>' for text in strings)
    files = {
        "[Content_Types].xml": CONTENT_TYPES,
        "_rels/.rels": PACKAGE_LINKS,
        "xl/workbook.xml": WORKBOOK,
        "xl/_rels/workbook.xml.rels": WORKBOOK_LINKS,
        "xl/sharedStrings.xml": (
            '<?xml version="1.0" encoding="UTF-8"?>'
            f'<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" count="{len(strings)}" uniqueCount="{len(strings)}">{shared}</sst>'
        ),
        "xl/worksheets/sheet1.xml": (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            f'<sheetData>{"".join(sheet_rows)}</sheetData></worksheet>'
        ),
    }
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, text in files.items():
            archive.writestr(name, text)
    return output.getvalue()


def synthetic_rows(words=60, seed=6):
    """Rows in the format of Data Sheet 1, column names first: invented words and ratings, not the real data.

    Besides the eight means, the sheet has a row number, a number of ratings
    and a mean for women, which are not copied to words.csv. The words
    include the two examples of the notebook and the two phrases added by
    the corrigendum, so that every cell of the notebook has rows to show.
    """
    module = words_data()
    names = list(module.MEANS)
    header = [None, "polish word", "english word", "Valence_N", *names, "Valence_M_Female"]
    generator = random.Random(seed)
    fixed = [("łyżka", "spoon"), ("nadzieja", "hope"), ("na zewnątrz", "outside"), ("z powrotem", "back")]
    pairs = fixed + [(f"słowo {number}", f"word {number}") for number in range(1, words - len(fixed) + 1)]
    rows = [header]
    for number, (polish, english) in enumerate(pairs, start=1):
        valence = 1.5 + 7 * (number - 1) / (words - 1)
        means = [round(valence, 3)]
        for name in names[1:]:
            low, high = (3, 18) if name == "ageOfAquisition_M" else (1, 9)
            means.append(round(generator.uniform(low + 0.5, high - 0.5), generator.choice([2, 3, 4])))
        rows.append([number, polish + (" " if number % 7 == 0 else ""), english, 50, *means, round(valence, 2)])
    return rows


def synthetic_data(rows=None):
    """A synthetic spreadsheet and the settings of words_data that make it the expected one."""
    rows = synthetic_rows() if rows is None else rows
    sheet = xlsx(rows)
    words = words_data().prepare(rows, words=len(rows) - 1).encode("utf-8")
    settings = {
        "SHEET_BYTES": len(sheet),
        "SHEET_SHA256": hashlib.sha256(sheet).hexdigest(),
        "WORDS": len(rows) - 1,
        "WORDS_BYTES": len(words),
        "WORDS_SHA256": hashlib.sha256(words).hexdigest(),
    }
    return sheet, words, settings


def settings_code(settings):
    """Python code that gives the module words_data these settings, for a kernel."""
    lines = ["import words_data", *(f"words_data.{name} = {value!r}" for name, value in settings.items())]
    return "\n".join(lines) + "\n"


def course_copy(folder):
    """A copy of labs/lab06 without its data, in a course folder whose path has spaces and Polish letters."""
    lab = folder / COURSE_FOLDER_NAME / "labs" / "lab06"
    (lab / "data").mkdir(parents=True)
    for name in ["lab06.ipynb", "words_data.py"]:
        (lab / name).write_bytes((LAB06_FOLDER / name).read_bytes())
    (lab / "data" / "DATASET.md").write_bytes((LAB06_FOLDER / "data" / "DATASET.md").read_bytes())
    return lab
