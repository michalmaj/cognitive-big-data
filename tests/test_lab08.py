"""Facts of Lab08, computed independently from the data files.

The two files of drawings are read with the json module, without pandas, and
the signed area of a stroke is computed with indices modulo the number of
points, a different way of writing the formula than the function of the
notebook. Numbers stated in the text match these records and what the code
prints; the plot of the first drawing shows the stroke with the start marked
and the y axis pointing down; the exercises of Part A have the answers the
text gives; the code in the last hints and in the answers of Part C runs
without warnings and gives the results the answers state; the expected
results of the tasks follow from the data, and the tolerances reject the
mistakes the hints name.

labs/lab08/data/circle.ndjson comes from the course data release. The first
test runs the notebook, whose preparation cell downloads the file where it is
missing (e.g. in CI), as in the lab; the other tests use the file the same
command for the person running the class has checked.
"""

import contextlib
import csv
import importlib.util
import io
import json
import os
import re
import statistics
import subprocess
import sys
import warnings
from collections import Counter, defaultdict

import pandas as pd
import pytest

from notebook_tools import LAB08, LABS, ROOT, cell_by_id, checks_in, executed, printed_text, read

DATA = LABS / "lab08" / "data"
MANIFEST = LABS / "data-manifest.json"
THRESHOLD = 300


def polish(number, decimals):
    return f"{number:.{decimals}f}".replace(".", ",").replace("-", "−")


def thousands(number):
    """A whole number as the text writes it: groups of three digits separated by spaces from 10 000 up."""
    return f"{number:,}".replace(",", " ") if number >= 10_000 else str(number)


def text(notebook, cell_id):
    return cell_by_id(notebook, cell_id).source


def shown(notebook, cell_id):
    return "".join(output["data"]["text/plain"] for output in cell_by_id(notebook, cell_id).outputs if "data" in output)


def html(notebook, cell_id):
    return "".join(output["data"]["text/html"] for output in cell_by_id(notebook, cell_id).outputs if "data" in output)


def area(stroke):
    """Signed area of the polygon of a stroke (indices modulo the number of points); positive is clockwise with y down."""
    xs, ys = stroke
    n = len(xs)
    return sum(xs[i] * ys[(i + 1) % n] - xs[(i + 1) % n] * ys[i] for i in range(n)) / 2


def ndjson(path):
    with open(path, encoding="utf-8") as file:
        return [json.loads(line) for line in file]


def code_blocks(cell_text, language="python"):
    return re.findall(rf"```{language}\n(.*?)```", cell_text, re.S)


def hint_code(cell_text, hint):
    """The Python blocks of one hint of a task cell."""
    block = cell_text.split(f"<summary>{hint}</summary>")[1].split("</details>")[0]
    return code_blocks(block)


def run_code(code, namespace):
    """Run code in the lab folder on a copy of the variables, with warnings as errors; return what it prints."""
    printed = io.StringIO()
    folder = os.getcwd()
    os.chdir(LAB08.parent)
    try:
        with warnings.catch_warnings(), contextlib.redirect_stdout(printed):
            warnings.simplefilter("error")
            exec(code.replace("plt.show()", ""), namespace)
    finally:
        os.chdir(folder)
    return printed.getvalue()


def share(rows, condition):
    return sum(1 for row in rows if condition(row)) / len(rows)


@pytest.fixture(scope="module")
def notebook():
    return executed(LAB08)


def test_lab08_preparation_cell_reuses_or_downloads_the_file(notebook):
    """The first test, so that in CI (no file yet) the notebook itself downloads it, as students do."""
    printed = printed_text(notebook, "data-preparation-code")
    ready = "Plik labs/lab08/data/circle.ndjson jest już gotowy (suma kontrolna się zgadza). Internet nie jest potrzebny.\n"
    if printed != ready:
        lines = printed.splitlines()
        assert lines[0] == "Pobieram plik circle.ndjson (40,4 MB) z wydania danych kursu…"
        assert [re.fullmatch(r"Pobrano (\d+)% \(\d+,\d MB z 40,4 MB\)\.", line) is not None for line in lines[1:-1]] == [True] * 10
        assert [int(line.split()[1].rstrip("%")) for line in lines[1:-1]] == list(range(10, 101, 10))
        assert lines[-1] == "Pobrano i sprawdzono plik labs/lab08/data/circle.ndjson (40,4 MB). Dane są gotowe; dalsza praca nie wymaga internetu."
    assert [path.name for path in DATA.iterdir() if path.name.endswith(".part")] == []
    preparation = text(notebook, "data-preparation-code")
    assert preparation.startswith("# Kod techniczny: pobranie albo sprawdzenie pliku circle.ndjson.")
    assert cell_by_id(notebook, "data-preparation-code").metadata["jupyter"]["source_hidden"] is True


def test_lab08_progress_example_is_the_first_progress_line(capsys):
    """The text shows the line the module prints at the first tenth, reading the file in blocks of BLOCK bytes."""
    spec = importlib.util.spec_from_file_location("course_data_for_lab08", LABS / "course_data.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    size = next(entry["bytes"] for entry in json.loads(MANIFEST.read_text(encoding="utf-8"))["files"] if entry["path"].endswith("circle.ndjson"))
    received = module.BLOCK
    while received * 10 // size < 1:
        received += module.BLOCK
    assert module.show_progress(received, size, 0) == 1
    line = capsys.readouterr().out.strip()
    assert line == "Pobrano 10% (4,2 MB z 40,4 MB)."
    assert f"„{line}”" in text(read(LAB08), "data-preparation")


def test_lab08_text_says_to_wait_for_the_download(notebook):
    """Cells run one after another, so a cell started during the download only waits; the text says so."""
    title = text(notebook, "title")
    assert "Potem wróć tutaj i czytaj dalej w czasie pobierania." in title
    assert "pierwsze kroki Części A korzystają" not in title
    assert "kilkadziesiąt razy większy od największej tabeli z poprzednich laboratoriów" in title
    preparation = text(notebook, "data-preparation")
    assert "„Pobieram plik circle.ndjson (40,4 MB) z wydania danych kursu…”" in preparation
    assert "„Dane są gotowe; dalsza praca nie wymaga internetu.”" in preparation
    assert "Kolejne komórki uruchamiaj dopiero po komunikacie, że dane są gotowe" in preparation
    assert "jądro [wykonuje komórki po kolei](../lab00/lab00.ipynb#cell-id=execution-order), więc komórka uruchomiona wcześniej tylko czeka na swoją kolej, oznaczona `[*]`." in preparation
    assert "duży plik będzie potrzebny dopiero" not in preparation
    reading = text(notebook, "record-by-record-reading")
    assert "wypisała komunikat o błędzie, wróć do niej: bez dużego pliku komórka poniżej zakończy się błędem `FileNotFoundError`" in reading
    assert "zaczekaj" not in reading


@pytest.fixture(scope="module")
def circle():
    """The records of circle.ndjson, after the command for the person running the class has prepared and checked the file."""
    for arguments in [["lab08"], ["lab08", "--check"]]:
        result = subprocess.run(
            [sys.executable, "-X", "utf8", str(LABS / "course_data.py"), *arguments],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=600,
        )
        assert result.returncode == 0, result.stdout + result.stderr
    assert "Dane lab08 są gotowe." in result.stdout
    return ndjson(DATA / "circle.ndjson")


@pytest.fixture(scope="module")
def examples():
    return ndjson(DATA / "examples.ndjson")


@pytest.fixture(scope="module")
def drawings(circle):
    """One row per drawing: country, recognized, signed area of the first stroke and number of strokes."""
    return [
        {
            "country": record["countrycode"],
            "recognized": record["recognized"],
            "area": area(record["drawing"][0]),
            "strokes": len(record["drawing"]),
            "first": record["drawing"][0],
        }
        for record in circle
    ]


@pytest.fixture(scope="module")
def known(drawings):
    return [row for row in drawings if row["recognized"] and row["area"] != 0]


@pytest.fixture(scope="module")
def by_country(known):
    groups = defaultdict(list)
    for row in known:
        groups[row["country"]].append(row)
    return {country: (len(rows), share(rows, lambda row: row["area"] > 0)) for country, rows in groups.items()}


@pytest.fixture(scope="module")
def part_a(circle):
    """Variables after the code cells of Part A (without data preparation), run in the lab folder with warnings as errors."""
    import matplotlib

    matplotlib.use("Agg")
    notebook = read(LAB08)
    end = [cell.id for cell in notebook.cells].index("part-b")
    namespace = {}
    for cell in notebook.cells[:end]:
        if cell.cell_type == "code" and cell.id != "data-preparation-code":
            run_code(cell.source, namespace)
    import matplotlib.pyplot as plt

    plt.close("all")
    return namespace


def test_lab08_data_description_matches_the_records(circle, notebook):
    description = text(notebook, "data-description")
    assert {record["word"] for record in circle} == {"circle"} and "| `circle` we wszystkich rekordach |" in description
    codes = Counter(record["countrycode"] for record in circle)
    assert len(codes) == 172 and codes["ZZ"] == 89
    assert "| 172 różne kody, w tym `ZZ` (89 rekordów), którego opis zbioru nie wyjaśnia |" in description
    days = sorted(record["timestamp"][:10] for record in circle)
    assert (days[0], days[-1]) == ("2017-01-23", "2017-03-29") and "| od 23 stycznia do 29 marca 2017 r. |" in description
    recognized = Counter(record["recognized"] for record in circle)
    assert (recognized[True], recognized[False]) == (118808, 4068)
    assert "| `true` w 118 808 rekordach, `false` w 4068 |" in description
    assert len({record["key_id"] for record in circle}) == len(circle) and "| inny w każdym rekordzie |" in description
    strokes = [len(record["drawing"]) for record in circle]
    coordinates = [value for record in circle for stroke in record["drawing"] for values in stroke for value in values]
    assert (min(strokes), max(strokes), min(coordinates), max(coordinates)) == (1, 100, 0, 255)
    assert "| od 1 do 100 kresek; współrzędne od 0 do 255 |" in description
    assert all(len(stroke) == 2 and len(stroke[0]) == len(stroke[1]) for record in circle for stroke in record["drawing"])
    assert [list(record) for record in circle[:1]] == [["word", "countrycode", "timestamp", "recognized", "key_id", "drawing"]]
    assert "Każdy rekord ma sześć elementów" in description

    def as_readme_says(record):
        xs = [x for stroke in record["drawing"] for x in stroke[0]]
        ys = [y for stroke in record["drawing"] for y in stroke[1]]
        return min(xs) == 0 and min(ys) == 0 and max(xs + ys) == 255

    assert polish(share(circle, as_readme_says) * 100, 1) == "71,2"
    assert "71,2%" not in description, "the discrepancy is described in DATASET.md, not in the notebook"
    assert len(circle) == 122876 and "wszystkie 122 876 rysunków koła" in description


def test_lab08_data_description_agrees_with_dataset_notes(notebook):
    description = text(notebook, "data-description")
    notes = (DATA / "DATASET.md").read_text(encoding="utf-8")
    warning = "Please keep in mind that while this collection of drawings was individually moderated, it may still contain inappropriate content"
    assert f"„{warning}”" in description and f"> {warning}." in notes
    assert "<https://github.com/googlecreativelab/quickdraw-dataset>" in description and "<https://github.com/googlecreativelab/quickdraw-dataset>" in notes
    assert "Creative Commons Attribution 4.0 (CC BY 4.0)" in description and "Creative Commons Attribution 4.0 International (CC BY 4.0)" in notes
    assert "w obszarze 256 × 256 pikseli" in description and "w obszarze 256 × 256" in notes
    assert "Opis tych zmian nie wspomina o zmianie kolejności punktów." in description
    assert "Opis tych kroków nie wspomina o zmianie kolejności punktów w kresce." in notes
    assert "W pliku tak jest w 87 520 rysunkach (71,2%)." in notes
    assert "oglądamy tylko rysunki z małego pliku, obejrzane przed udostępnieniem" in description
    assert "Dlatego Lab08 pokazuje na wykresie tylko rysunki z `examples.ndjson`" in notes
    assert "Wszystkie osiem obejrzano przed publikacją." in notes
    task = text(notebook, "drawing-task")
    assert "w mniej niż 20 sekund" in task and "in less than 20 seconds" in notes and "Draw in under 20 seconds" in notes
    assert "sieć neuronowa" in task and "a neural network tries to guess what you’re drawing" in notes
    assert "Nie wiemy natomiast, na jakich urządzeniach rysowano, np. myszą czy palcem na ekranie dotykowym, ani jak gra ustalała kraj" in task
    assert "jak gra ustalała kraj, na jakich urządzeniach (mysz, ekran dotykowy)" in notes
    assert "według strony gry uczyła się ona dalej" in description and "the more you play with it, the more it will learn" in notes


def test_lab08_research_question_is_about_drawings(notebook):
    """The unit of analysis is the drawing, not the person, so the question asks about drawings."""
    wording = "W którą stronę rysowano koło w grze Quick, Draw! i czy odsetek kół narysowanych zgodnie z ruchem wskazówek zegara różni się między krajami przypisanymi do rysunków?"
    question = text(notebook, "research-question")
    assert f"\n{wording}\n" in question and "osoby grające" not in question
    title = text(notebook, "title")
    assert "sprawdzimy, w którą stronę rysowano koło w internetowej grze Quick, Draw! i czy odsetek kół narysowanych zgodnie z ruchem wskazówek zegara różni się między krajami przypisanymi do rysunków." in title
    assert "osoby grające" not in title


def test_lab08_research_context_cites_the_two_studies(notebook):
    question = text(notebook, "research-question")
    assert "doi:10.1177/0022022197286005" in question and "*Journal of Cross-Cultural Psychology*, 28(6), 730–742" in question
    assert "doi:10.1080/713754473" in question and "*Laterality*, 8(1), 39–52" in question
    assert "Obie prace wiążą te różnice z nauką pisania." in question
    assert "Badania te są powodem, żeby zadać pytanie, ale na nie nie odpowiadają" in question


def test_lab08_screen_coordinates_sketch(notebook):
    """Points 1-4 of the sketch: top, right, bottom, left; clockwise on a screen with y down."""
    assert "Według opisu zbioru punkty rysunku są zapisane we **współrzędnych ekranowych** (szczegóły w pliku `data/DATASET.md`)" in text(notebook, "drawing-direction")
    sketch = re.search(r"```\n(.*?)\n```", text(notebook, "drawing-direction"), re.S).group(1)
    points = {}
    for row, line in enumerate(sketch.splitlines()):
        for match in re.finditer(r"(\d) \((\d+), (\d+)\)", line):
            points[int(match.group(1))] = (match.start(), row, int(match.group(2)), int(match.group(3)))
    assert sorted(points) == [1, 2, 3, 4]
    (c1, r1, x1, y1), (c2, r2, x2, y2), (c3, r3, x3, y3), (c4, r4, x4, y4) = (points[n] for n in range(1, 5))
    assert r1 < r2 == r4 < r3 and c4 < c1 == c3 < c2, "1 top, 2 right, 3 bottom, 4 left as drawn"
    assert y1 < y2 == y4 < y3 and x4 < x1 == x3 < x2, "the coordinates agree with the positions, with y down"
    assert area([[x1, x2, x3, x4], [y1, y2, y3, y4]]) > 0, "clockwise"


def test_lab08_file_sizes(notebook):
    files = {entry["path"]: entry for entry in json.loads(MANIFEST.read_text(encoding="utf-8"))["files"]}
    stroop, fixations = files["labs/lab01/data/stroop.csv"]["bytes"], files["labs/lab07/data/fixations.csv"]["bytes"]
    circle_bytes = files["labs/lab08/data/circle.ndjson"]["bytes"]
    assert (DATA / "circle.ndjson").stat().st_size == circle_bytes
    sizes = text(notebook, "record-by-record-reading")
    assert "Rozmiar pliku mierzy się w **bajtach**" not in text(notebook, "json-definition")
    assert sizes.index("Rozmiar pliku mierzy się w **bajtach** (B).") < sizes.index("**Ćwiczenie: szacunek.**"), "the sizes come just before the estimate that uses them"
    assert "W komórce poniżej pętla nie zamienia wierszy" in sizes[: sizes.index("Rozmiar pliku mierzy się w **bajtach**")]
    assert f"od {stroop} B (`stroop.csv` w Lab01) do {thousands(fixations)} B (`fixations.csv` w Lab07)" in sizes
    read_in_labs = [
        files[f"labs/lab0{number}/data/{name}"]["bytes"]
        for number in range(1, 8)
        for cell in read(LABS / f"lab0{number}" / f"lab0{number}.ipynb").cells
        if cell.cell_type == "code"
        for name in re.findall(r'pd\.read_csv\("data/([^"]+)"\)', cell.source)
    ]
    assert len(read_in_labs) >= 7 and (min(read_in_labs), max(read_in_labs)) == (stroop, fixations), "the tables that labs read"
    assert files["labs/lab06/data/Data_Sheet_1.XLSX"]["bytes"] > fixations and "większy arkusz z Lab06 przetwarzał kod techniczny" in sizes
    assert round(circle_bytes / fixations) == 49 and f"ma {thousands(circle_bytes)} B, czyli 40,4 MB: ok. 49 razy więcej niż `fixations.csv`" in sizes
    assert "cała wersja uproszczona zbioru to 345 plików, po jednym na kategorię, razem 24,0 GB" in sizes
    notes = (DATA / "DATASET.md").read_text(encoding="utf-8")
    assert "„The Quick Draw Dataset is a collection of 50 million drawings across 345 categories" in notes
    assert polish(24_012_946_545 / 1e9, 1) == "24,0" and "345 plików `.ndjson`, po jednym na kategorię, razem 24 012 946 545 B (24,0 GB)" in notes
    assert "ok. 50 milionów rysunków z 345 kategorii" in text(notebook, "data-description")


def test_lab08_json_and_csv_examples_hold_the_same_drawing(notebook):
    definition = text(notebook, "json-definition")
    csv_text, json_text = re.findall(r"```\n(.*?)\n```", definition, re.S)
    drawing = json.loads(json_text)
    points = list(csv.DictReader(io.StringIO(csv_text)))
    assert {(row["key_id"], row["countrycode"]) for row in points} == {(drawing["key_id"], drawing["countrycode"])}
    strokes = [[[int(row["x"]) for row in points if row["stroke"] == number], [int(row["y"]) for row in points if row["stroke"] == number]] for number in ["1", "2"]]
    assert strokes == drawing["drawing"]
    assert [len(xs) for xs, _ in drawing["drawing"]] == [3, 3] and "dwiema kreskami po trzy punkty" in definition
    first = list(zip(*drawing["drawing"][0]))
    assert first == [(10, 0), (20, 10), (10, 20)] and "Pierwsza kreska powyżej ma więc punkty (10, 0), (20, 10) i (10, 20)." in definition
    second = list(zip(*drawing["drawing"][1]))
    assert second == [(30, 30), (40, 40), (50, 30)]
    question, answer = definition.split("<details>")
    assert "**Ćwiczenie: odczyt.** Jakie punkty ma druga kreska tego rysunku?" in question and "(30, 30)" not in question
    assert "(30, 30), (40, 40) i (50, 30)" in answer and "`[30, 40, 50]`" in answer and "`[30, 40, 30]`" in answer
    assert "trzy ostatnie wiersze, z numerem kreski 2" in answer
    assert "### Cały rysunek w jednym zapisie: format JSON" in definition and "dużego pliku" not in definition


def test_lab08_file_reading_wording(notebook):
    lines = text(notebook, "json-lines")
    assert "Typowe narzędzia czytają taki plik w całości" in lines and "trzeba przeczytać w całości" not in lines
    opening = text(notebook, "file-open")
    assert "Wiersz kończy się dwukropkiem, a plik jest otwarty tylko w **bloku** pod nim" in opening
    assert "Wiersz `with` skopiujesz bez zmian w zadaniu B1." in opening and "a `json.loads` skopiujesz bez zmian" in text(notebook, "dictionary")
    assert "przepiszesz" not in opening + text(notebook, "dictionary")
    assert "Wartość `record[\"drawing\"]`, którą zapiszemy w zmiennej `strokes`, to lista kresek" in text(notebook, "nested-list")
    assert "strokes = record[\"drawing\"]" in text(notebook, "nested-list-code")


def test_lab08_first_two_records_as_text(notebook):
    lines = (DATA / "examples.ndjson").read_text(encoding="utf-8").splitlines(keepends=True)
    assert printed_text(notebook, "file-open-code") == lines[0] + "\n" + lines[1] + "\n"
    lengths = [len(line.rstrip("\n")) for line in lines[:2]]
    assert lengths == [306, 312] and "bo pierwszy ma 306 znaków, a drugi 312" in text(notebook, "file-open-result")
    assert all(line.startswith("{") and line.endswith("}\n") for line in lines)


def test_lab08_dictionary_and_nested_lists(examples, notebook):
    first = examples[0]
    assert printed_text(notebook, "dictionary-code") == f"{first['countrycode']} {first['recognized']} {first['word']}\n" == "PL True circle\n"
    assert "Wynik to `PL True circle`" in text(notebook, "dictionary-result")
    xs, ys = first["drawing"][0]
    assert printed_text(notebook, "nested-list-code") == f"{len(first['drawing'])}\n{len(xs)} {xs[0]} {ys[0]}\n" == "1\n24 48 13\n"
    assert "Rysunek ma jedną kreskę z 24 punktami." in text(notebook, "nested-list-result")
    assert "Punkt (48, 13) leży blisko lewego górnego rogu" in text(notebook, "nested-list-result")


def test_lab08_stroke_plot_shows_the_first_drawing_as_on_screen(examples, notebook):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.close("all")
    xs, ys = examples[0]["drawing"][0]
    run_code(text(notebook, "stroke-plot-code"), {"xs": xs, "ys": ys})
    axes = plt.gca()
    stroke, start, second = axes.get_lines()
    assert (list(stroke.get_xdata()), list(stroke.get_ydata())) == (xs, ys)
    assert (start.get_marker(), list(start.get_xdata()), list(start.get_ydata())) == ("o", [xs[0]], [ys[0]])
    assert (second.get_marker(), list(second.get_xdata()), list(second.get_ydata())) == ("s", [xs[1]], [ys[1]])
    assert axes.get_xlim() == (0.0, 255.0) and axes.get_ylim() == (255.0, 0.0), "y grows downwards, as on the screen"
    assert axes.get_aspect() == 1.0
    assert axes.get_xlabel() == "x [piksele]" and axes.get_ylabel() == "y [piksele]" and axes.get_title()
    legend = axes.get_legend()
    assert [text.get_text() for text in legend.get_texts()] == ["start (pierwszy punkt)", "drugi punkt"]
    assert 'plt.legend(loc="center")' in text(notebook, "stroke-plot-code")
    axes.figure.canvas.draw()
    box = legend.get_window_extent()
    pairs = list(zip(xs, ys))
    along = [(x0 + (x1 - x0) * step / 20, y0 + (y1 - y0) * step / 20) for (x0, y0), (x1, y1) in zip(pairs, pairs[1:]) for step in range(21)]
    assert not any(box.contains(*axes.transData.transform(point)) for point in along), "the legend does not cover the stroke"
    plot_text = text(notebook, "stroke-plot")
    assert "To narzędzie do oglądania przykładów z małego pliku" in plot_text and "czyli kratkach siatki 256 × 256" in plot_text
    plt.close("all")
    assert any("image/png" in output.get("data", {}) for output in cell_by_id(notebook, "stroke-plot-code").outputs)
    plotting = [cell.id for cell in read(LAB08).cells if cell.cell_type == "code" and "plt." in cell.source]
    assert plotting == ["stroke-plot-code"], "only the eight checked drawings are shown"


def test_lab08_direction_of_the_first_drawing(examples, notebook):
    """Counterclockwise: the start is top left and the stroke goes left first."""
    xs, ys = examples[0]["drawing"][0]
    assert area(examples[0]["drawing"][0]) < 0
    assert xs[1] < xs[0] and ys[0] < 50 and xs[0] < 128
    answer = text(notebook, "stroke-direction-exercise")
    assert "Przeciwnie do ruchu wskazówek zegara. Start (kółko) jest u góry, po lewej, a drugi punkt (kwadrat) leży na lewo od niego" in answer


def test_lab08_loop_over_the_examples(examples, notebook):
    expected = "".join(f"{number} {record['countrycode']} {len(record['drawing'])}\n" for number, record in enumerate(examples, 1))
    assert printed_text(notebook, "for-loop-code") == expected
    assert [number for number, record in enumerate(examples, 1) if len(record["drawing"]) == 2] == [6, 7]
    assert "Rysunki 6 i 7 mają po dwie kreski, a pozostałe po jednej." in text(notebook, "for-loop-result")
    assert sorted({record["countrycode"] for record in examples}) == ["GB", "JP", "PL", "US"]
    [exercise] = code_blocks(text(notebook, "for-loop-result"))
    assert exercise.replace("    print(", "        print(", 1) == text(notebook, "for-loop-code") + "\n", "only the indentation of print differs"
    namespace = {"json": json}
    assert run_code(exercise, namespace) == "8 GB 1\n"
    assert "Jeden wiersz: `8 GB 1`." in text(notebook, "for-loop-result")


def test_lab08_function_gives_the_signed_area(circle, part_a, notebook):
    signed_area = part_a["signed_area"]
    assert all(signed_area(record["drawing"][0]) == area(record["drawing"][0]) for record in circle)
    assert printed_text(notebook, "triangle-code") == "50.0\n-50.0\n"
    a, b, c = (0, 0), (10, 0), (0, 10)
    products = [p[0] * q[1] - q[0] * p[1] for p, q in [(a, b), (b, c), (c, a)]]
    assert products == [0, 100, 0] and sum(products) / 2 == 50 == area([[0, 10, 0], [0, 0, 10]])
    definition = text(notebook, "function-definition")
    assert "| A–B | 0 · 0 − 10 · 0 | 0 |" in definition and "| B–C | 10 · 10 − 0 · 0 | 100 |" in definition and "| C–A | 0 · 0 − 0 · 10 | 0 |" in definition
    assert area([[0, 0, 10], [0, 10, 0]]) == -50 and "−50" not in definition and "Suma wynosi 100, a jej połowa — 50." in definition
    check = text(notebook, "triangle-check")
    question, answer = check.split("<details>")
    assert "**Ćwiczenie: przewidywanie.** Jaki wynik da funkcja dla punktów w kolejności A, C i B?" in question
    assert "Odpowiedz przed uruchomieniem komórki poniżej" in question and "-50" not in question and "−50" not in question
    assert check.rstrip().endswith("</details>"), "as in the other exercises, the answer closes the cell"
    assert "Pierwszy wiersz komórki powinien wypisać `50.0`" in question
    assert "−50, czyli `-50.0`" in answer and "przeciwny do ruchu wskazówek zegara" in answer
    assert "Wyniki zgadzają się z rachunkiem w tabeli i z odpowiedzią do ćwiczenia." in text(notebook, "areas-intro")
    assert "def signed_area(stroke):" in text(notebook, "function-definition-code")
    assert "Dla figury, której kreska się nie przecina, wartość bezwzględna wyniku to jej pole" in definition
    assert "w środku pętla przechodzi" not in definition and "oddaje wynik, połowę sumy `total`, w miejsce wywołania" in definition


def test_lab08_areas_of_the_examples(examples, notebook):
    areas = [area(record["drawing"][0]) for record in examples]
    expected = "".join(f"{number} {record['countrycode']} {value}\n" for number, (record, value) in enumerate(zip(examples, areas), 1))
    assert printed_text(notebook, "areas-code") == expected
    result = text(notebook, "areas-result")
    assert [n for n, value in enumerate(areas, 1) if value > 0] == [2, 3, 8] and "Dodatnie pola mają rysunki 2, 3 i 8" in result
    assert [n for n, value in enumerate(areas, 1) if value < 0] == [1, 4, 5, 6] and "ujemne — 1, 4, 5 i 6" in result
    assert [n for n, value in enumerate(areas, 1) if value == 0] == [7] and "Rysunek 7 ma pole 0." in result
    seventh = examples[6]["drawing"]
    assert seventh[0] == [[131, 131], [171, 171]] and len(seventh[1][0]) == 29
    unknown = text(notebook, "unknown-direction-result")
    assert "dwa punkty o tych samych współrzędnych (131, 171)" in unknown and "drugą kreską tego rysunku (29 punktów)" in unknown
    assert area([[10, 200], [10, 50]]) == 0, "two different points have area 0 too"
    assert "Kreska z dwóch punktów nie obejmuje żadnego obszaru, więc jej pole wynosi 0" in unknown and "właśnie dlatego pole wynosi 0" not in unknown


def test_lab08_records_read_one_by_one(circle, notebook):
    assert printed_text(notebook, "count-records-code") == f"{len(circle)}\n" == "122876\n"
    size = (DATA / "circle.ndjson").stat().st_size
    result = text(notebook, "record-by-record-result")
    assert polish(size / len(circle), 1) == "328,6" and "przeciętny wiersz ma 328,6 bajta" in result
    assert "wszystkie 122 876 wierszy" in result
    assert "razem 24,0 GB" in result and "To wniosek z działania pętli, a nie pomiar." in result
    estimate = 40_400_000 / 300
    assert round(estimate, -3) == 135_000 and len(circle) < estimate
    assert "40 400 000 / 300 ≈ 135 000" in text(notebook, "record-by-record-reading")
    reading = text(notebook, "record-by-record-reading")
    assert "(ang. *streaming*; tym słowem nazywa się też przetwarzanie danych napływających na bieżąco)" in reading
    assert "Nie analizujemy danych napływających na bieżąco" in reading
    assert "nie dzielimy pracy między wiele komputerów" in reading


def test_lab08_records_to_table(examples, circle, notebook):
    examples_table = shown(notebook, "examples-table-code").splitlines()
    assert examples_table[0].split() == ["country", "recognized", "area"] and len(examples_table) == 9
    for line, record in zip(examples_table[1:], examples):
        index, country, recognized, value = line.split()
        assert (country, recognized, float(value)) == (record["countrycode"], str(record["recognized"]), area(record["drawing"][0]))
    assert "122876 rows × 3 columns" in html(notebook, "full-table-code")
    memory = text(notebook, "results-memory")
    assert "Tabela `table` ma 122 876 wierszy i 3 kolumny (napis `122876 rows × 3 columns` pod tabelą)." in memory
    points = statistics.mean(sum(len(stroke[0]) for stroke in record["drawing"]) for record in circle)
    assert polish(points, 1) == "26,8" and round(2 * points) == 54
    assert "zamiast średnio ok. 54 współrzędnych: rysunek ma średnio 26,8 punktu" in memory
    assert "Liczba wartości nie mówi jednak, ile pamięci zajmują wyniki; tego nie mierzyliśmy." in memory
    assert "Z pamięcią jest tu inaczej niż przy [samym liczeniu wierszy](#cell-id=record-by-record-result)" in memory
    assert "Pamięć zajmowana przez cały program to jeszcze inna wielkość: obejmuje też sam Python, biblioteki, np. pandas, i wszystkie inne dane programu." in memory
    assert "suma" not in memory
    assert "pamięci mogłoby więc zabraknąć na wyniki, a nie na samo czytanie" in memory
    full = text(notebook, "full-table-code")
    assert text(notebook, "examples-table-code").replace("import pandas as pd\n\n", "").replace("examples.ndjson", "circle.ndjson") == full


def test_lab08_unknown_direction_and_known_table(drawings, known, notebook):
    zero = [row for row in drawings if row["area"] == 0]
    assert printed_text(notebook, "unknown-direction-code") == f"{len(zero)}\n" == "1080\n"
    assert sum(len(row["first"][0]) == 2 for row in zero) == 1079
    assert sum(len(row["first"][0]) > 2 for row in zero) == 1, "one stroke of three or more points on a straight line"
    assert "Pole 0 ma 1080 rysunków, w tym 1079 takich, w których pierwsza kreska ma tylko dwa punkty." in text(notebook, "unknown-direction-result")
    clockwise = share(known, lambda row: row["area"] > 0)
    assert printed_text(notebook, "known-code") == f"({len(known)}, 4)\n{clockwise}\n"
    assert len(known) == 117996 and polish(clockwise, 3) == "0,162"
    assert "Taką proporcję nazywamy w tym laboratorium odsetkiem" in text(notebook, "unknown-direction-result")
    assert "tak jak [kolumnę `predictable` w Lab07](../lab07/lab07.ipynb#cell-id=predictable-groups)" in text(notebook, "unknown-direction")
    assert "effect-column-intro" not in text(notebook, "unknown-direction")
    assert "W tabeli `known` jest 117 996 rysunków" in text(notebook, "known-result") and "narysowano 0,162 z nich, czyli ok. 16%" in text(notebook, "known-result")


def test_lab08_countries_and_threshold(known, by_country, notebook):
    small = {country: value for country, (n, value) in by_country.items() if n < 30}
    assert printed_text(notebook, "countries-code") == f"({len(by_country)}, 2)\n{len(small)}\n" == "(171, 2)\n78\n"
    assert (min(small.values()), max(small.values())) == (0, 1)
    result = text(notebook, "countries-result")
    assert "ZZ" in by_country and by_country["ZZ"][0] == 85
    assert "Tabela ma 171 wierszy, czyli kodów krajów występujących w tabeli `known` (w tym `ZZ`), a 78 z nich ma mniej niż 30 rysunków. Ich odsetki sięgają od 0 do 1." in result
    assert "Tym razem słownik podany `pd.DataFrame` opisuje kolumny, a nie wiersz: klucz to nazwa kolumny, a wartość — wynik grupowania." in text(notebook, "minimum-group-size")
    assert polish(100 / 30, 1) == "3,3" and polish(100 / 300, 2) == "0,33"
    assert "Przy 30 rysunkach to 3,3 **punktu procentowego**" in result and "Przy 300 rysunkach to 0,33 punktu procentowego." in result

    countries = {country: (n, value) for country, (n, value) in by_country.items() if n >= THRESHOLD}
    assert printed_text(notebook, "threshold-code") == f"({len(countries)}, 2)\n" == "(46, 2)\n"
    table = html(notebook, "threshold-code")
    rows = re.findall(r"<tr>\s*<th>([A-Z]{2})</th>\s*<td>(\d+)</td>\s*<td>([\d.]+)</td>", table)
    assert len(rows) == 46 and "..." not in table, "all 46 rows are shown"
    ordered = sorted(countries.items(), key=lambda item: item[1][1])
    assert [(country, int(n), float(value)) for country, n, value in rows] == [(country, n, round(value, 3)) for country, (n, value) in ordered]
    drawings_in = sum(n for n, _ in countries.values())
    final = text(notebook, "threshold-result")
    assert drawings_in == 112360 and polish(drawings_in / len(known) * 100, 1) == "95,2"
    assert "Próg spełnia 46 krajów, w których jest 112 360 rysunków, czyli 95,2% tabeli `known`." in final
    named = {"VN": "Wietnam (VN): 0,049", "PL": "Polska (PL, 1538 rysunków) ma 0,131", "US": "Stany Zjednoczone (US, 53 024 rysunki) — 0,142",
             "KR": "Korea Południowa (KR, 0,281)", "SA": "Arabia Saudyjska (SA, 0,342)", "TH": "Tajlandia (TH, 0,365)",
             "IL": "Izrael (IL, 0,368)", "TW": "Tajwan (TW, 0,574)", "JP": "Japonia (JP, 0,802, 854 rysunki)"}
    for country, phrase in named.items():
        assert polish(countries[country][1], 3) in phrase and phrase in final, country
    for country in ["PL", "US", "JP"]:
        assert f"{thousands(countries[country][0])} rysun" in named[country], country
    assert ordered[0][0] == "VN" and [country for country, _ in ordered[-2:]] == ["TW", "JP"]
    assert [country for country, _ in ordered[-6:-2]] == ["KR", "SA", "TH", "IL"]
    assert ordered[-7][0] == "AE" and polish(ordered[-7][1][1], 3) == "0,278"
    assert "Sześć najwyższych odsetków mają Korea Południowa (KR, 0,281)" in final
    values = [value for _, value in countries.values()]
    assert polish(statistics.median(values), 3) == "0,150" and "wynosi ok. 0,150" in final
    assert sum(value < 0.25 for value in values) == 39 and "39 z 46 krajów ma odsetek mniejszy niż 0,25" in final


def test_lab08_summary_and_limits(drawings, known, by_country, notebook):
    summary = text(notebook, "summary")
    countries = {country: value for country, (n, value) in by_country.items() if n >= THRESHOLD}
    assert "zgodnie z nim narysowano 16% ze 117 996 kół o określonym kierunku" in summary
    assert round(countries["PL"] * 100) == 13 and round(countries["JP"] * 100) == 80 and round(countries["TW"] * 100) == 57
    assert "w Polsce wynosił 13%" in summary and "Japonii (80%) i Tajwanu (57%)" in summary
    assert [round(countries[c] * 100) for c in ["SA", "TH", "IL"]] == [34, 37, 37] and "Izraela, Tajlandii i Arabii Saudyjskiej (34–37%)" in summary
    assert "W 39 z 46 krajów z co najmniej 300 takimi rysunkami odsetek był mniejszy niż 25%" in summary
    assert all(countries[c] > 0.3 for c in ["SA", "TH", "IL", "TW", "JP"]) and countries["KR"] < 0.3
    assert "Spośród 7 pozostałych najwyższe odsetki miały koła przypisane do Japonii (80%) i Tajwanu (57%), a ponad 30% — także koła przypisane do Izraela" in summary
    assert "Nie sprawdzamy też, czy takie różnice mogłyby powstać przypadkiem." in text(notebook, "cannot-conclude")
    student_text = "\n".join(cell.source for cell in read(LAB08).cells if cell.cell_type == "markdown")
    assert "istotn" not in student_text and "test statystyczn" not in student_text, "terms not explained in Lab00-Lab08"
    unknown_recognized = sum(row["recognized"] and row["area"] == 0 for row in drawings)
    assert unknown_recognized == 812 and "bez 812 rozpoznanych rysunków o kierunku nieokreślonym" in text(notebook, "cannot-conclude")
    proxy = text(notebook, "proxy-variable")
    assert "tendencja do rysowania kół zgodnie z ruchem wskazówek zegara była słabsza niż u mieszkających w Japonii" in proxy


def test_lab08_checks_are_for_tasks_b1_and_b2():
    notebook = read(LAB08)
    checks = checks_in(notebook)
    assert [arguments["task"] for arguments in checks.values()] == ["B1", "B2"]
    for arguments in checks.values():
        assert text(notebook, arguments["value"].replace("_", "-")) == f"{arguments['value']} = None"
    assert [arguments["tolerance"] for arguments in checks.values()] == [0.005, 0.005]
    assert "W B1 i B2 tolerancja wynosi 0,005, więc sprawdzenie przyjmie też wynik zaokrąglony do dwóch miejsc po przecinku." in text(notebook, "part-b")
    assert "zadań B1 i B2" in text(notebook, "check-function-intro")
    assert text(notebook, "b1-table").startswith("# ") and "\n" not in text(notebook, "b1-table")
    assert text(notebook, "b2-code").startswith("# ") and "\n" not in text(notebook, "b2-code")
    part_b = text(notebook, "part-b")
    assert "(etykiety `True` i `False` pisze się bez cudzysłowu)" in part_b
    assert "Jeśli w B2 brakuje kolumny `clockwise`, tabelę `table` zastąpiono w B1: uruchom ponownie komórki Części A od sekcji [Z rekordów do tabeli](#cell-id=records-to-table)." in part_b


def test_lab08_task_b1_one_stroke(drawings, known, part_a):
    notebook = read(LAB08)
    b1 = next(arguments for arguments in checks_in(notebook).values() if arguments["task"] == "B1")
    one = sum(row["strokes"] == 1 for row in drawings)
    assert one == 110302 and abs(b1["expected"] - one / len(drawings)) < b1["tolerance"] / 10
    for accepted in [round(one / len(drawings), 2), round(one / len(drawings), 3)]:
        assert abs(accepted - b1["expected"]) <= b1["tolerance"], accepted
    in_known = share(known, lambda row: row["strokes"] == 1)
    for mistake in [one, 1 - one / len(drawings), in_known]:
        assert abs(mistake - b1["expected"]) > b1["tolerance"], mistake
    assert (polish(1 - one / len(drawings), 2), polish(in_known, 2)) == ("0,10", "0,93")
    assert "110302 to liczba rysunków z jedną kreską, ok. 0,10 to część rysunków z więcej niż jedną kreską, a ok. 0,93 to wynik dla samej tabeli known." in b1["hint"]

    task = text(notebook, "task-one-stroke")
    [skeleton] = hint_code(task, "Wskazówka 2")
    [code] = hint_code(task, "Wskazówka 3")
    copied = text(notebook, "full-table-code").replace("table = pd.DataFrame", "table_b1 = pd.DataFrame").rsplit("\n", 1)[0]
    added = '            "strokes": len(record["drawing"]),\n'
    assert code == copied.replace('signed_area(record["drawing"][0]),\n', 'signed_area(record["drawing"][0]),\n' + added) + '\nprint((table_b1["strokes"] == 1).mean())\n'
    assert skeleton == code.replace('len(record["drawing"])', "...").replace("== 1)", "== ...)")
    mistaken = dict(part_a)
    run_code(code.replace("table_b1", "table"), mistaken)
    [b2_code] = hint_code(text(notebook, "task-recognized"), "Wskazówka 3")
    with pytest.raises(KeyError, match="clockwise"):
        run_code(b2_code, mistaken)
    namespace = dict(part_a)
    assert run_code(code, namespace) == f"{one / len(drawings)}\n"
    assert namespace["table"] is part_a["table"], "the task keeps the table of Part A for B2"
    answer = text(notebook, "b1-model-answer")
    assert "Jedną kreskę ma 110 302 ze 122 876 rysunków, czyli 0,898." in answer and polish(one / len(drawings), 3) == "0,898"
    assert "Prawie 90% rysunków ma jedną kreskę" in answer
    assert "pierwsza kreska jest całym rysunkiem, a jej kierunek — kierunkiem rysowania całego rysunku" in answer
    assert "Tak jest w rysunku 7 z małego pliku ([Kierunek nieokreślony](#cell-id=unknown-direction))." in answer


def test_lab08_task_b2_recognized_and_not(drawings, part_a):
    notebook = read(LAB08)
    b2 = next(arguments for arguments in checks_in(notebook).values() if arguments["task"] == "B2")
    with_direction = [row for row in drawings if row["area"] != 0]
    unrecognized = [row for row in with_direction if not row["recognized"]]
    recognized = [row for row in with_direction if row["recognized"]]
    value = share(unrecognized, lambda row: row["area"] > 0)
    assert (len(unrecognized), len(recognized)) == (3800, 117996)
    assert abs(b2["expected"] - value) < b2["tolerance"] / 10
    for accepted in [round(value, 2), round(value, 3)]:
        assert abs(accepted - b2["expected"]) <= b2["tolerance"], accepted
    all_unrecognized = [row for row in drawings if not row["recognized"]]
    with_zero = share(all_unrecognized, lambda row: row["area"] > 0)
    mistakes = [with_zero, share(recognized, lambda row: row["area"] > 0), share(with_direction, lambda row: row["area"] > 0)]
    for mistake in mistakes:
        assert abs(mistake - b2["expected"]) > b2["tolerance"], mistake
    assert [polish(mistake, 2) for mistake in mistakes] == ["0,28", "0,16", "0,17"]
    assert "Ok. 0,28 wychodzi, gdy rysunki z polem 0 zostają w danych, ok. 0,16 to grupa True, a ok. 0,17 to wszystkie rysunki o określonym kierunku razem." in b2["hint"]

    [code] = hint_code(text(notebook, "task-recognized"), "Wskazówka 3")
    namespace = dict(part_a)
    printed = run_code(code, namespace)
    assert re.search(rf"False\s+{value:.6f}\n", printed) and re.search(r"False\s+3800\nTrue\s+117996\n", printed)
    answer = text(notebook, "b2-model-answer")
    assert round(value * 100) == 30 and "narysowano 30% z 3800 rysunków nierozpoznanych i 16% ze 117 996 rozpoznanych" in answer
    zero_unrecognized = sum(row["area"] == 0 for row in all_unrecognized)
    assert (zero_unrecognized, len(all_unrecognized), round(with_zero * 100)) == (268, 4068, 28)
    assert "wśród nierozpoznanych wyszłoby 28%: kierunek nieokreślony ma 268 z 4068 z nich" in answer
    assert "sama różnica nie mówi, czy mogła powstać przypadkiem ani czy ma znaczenie w praktyce" in answer


def test_lab08_task_b3_states_the_shares_of_the_text(by_country, notebook):
    question = text(notebook, "task-country-cause")
    assert round(by_country["JP"][1] * 100) == 80 and round(by_country["PL"][1] * 100) == 13
    assert "przypisanych do Japonii 80% narysowano zgodnie z ruchem wskazówek zegara, a wśród przypisanych do Polski — 13%" in question


def test_lab08_part_c_answers_match_the_data(circle, known, by_country, part_a, notebook):
    c1 = text(notebook, "threshold-question")
    at_100 = {country: (n, value) for country, (n, value) in by_country.items() if n >= 100}
    added = sorted((country, n, value) for country, (n, value) in at_100.items() if n < THRESHOLD and value > 0.3)
    assert len(at_100) == 67 and "Zostaje 67 krajów, czyli o 21 więcej." in c1
    assert [(country, n, polish(value, 3)) for country, n, value in added] == [("EG", 212, "0,396"), ("IQ", 222, "0,374"), ("JO", 137, "0,336")]
    assert "EG (Egipt, 0,396, 212 rysunków), IQ (Irak, 0,374, 222 rysunki) i JO (Jordania, 0,336, 137 rysunków)" in c1
    [code] = code_blocks(c1)
    namespace = dict(part_a)
    assert run_code(code, namespace) == "(67, 2)\n"
    assert len(namespace["countries_100"]) > pd.get_option("display.max_rows"), "too long to be shown whole"

    c2 = text(notebook, "start-position")
    starts = [row["first"][1][0] - min(row["first"][1]) < (max(row["first"][1]) - min(row["first"][1])) / 2 for row in known]
    rows = list(zip(known, starts))
    overall = sum(starts) / len(starts)
    ccw = share([top for row, top in rows if row["area"] < 0], bool)
    cw = share([top for row, top in rows if row["area"] > 0], bool)
    japan_cw = [top for row, top in rows if row["area"] > 0 and row["country"] == "JP"]
    assert (polish(overall * 100, 1), polish(ccw * 100, 1), polish(cw * 100, 1)) == ("88,2", "97,7", "39,1")
    assert (len(japan_cw), polish(share(japan_cw, bool) * 100, 1)) == (685, "3,2")
    assert "w 88,2% rysunków rozpoznanych o określonym kierunku: w 97,7% kół narysowanych przeciwnie do ruchu wskazówek zegara i tylko w 39,1%" in c2
    assert "Wśród 685 kół przypisanych do Japonii i narysowanych zgodnie z ruchem wskazówek zegara w górnej połowie zaczyna się tylko 3,2%" in c2
    [code] = code_blocks(c2)
    printed = run_code(code, dict(part_a))
    assert printed.startswith(f"{overall}\n")
    assert re.search(rf"False\s+{ccw:.6f}\nTrue\s+{cw:.6f}\n", printed)
    assert re.search(rf"True\s+{share(japan_cw, bool):.6f}\n", printed) and re.search(r"True\s+685\n", printed)

    c3 = text(notebook, "polygon-area")
    octagon = [[3, 7, 10, 10, 7, 3, 0, 0], [0, 0, 3, 7, 10, 10, 7, 3]]
    reverse = [octagon[0][::-1], octagon[1][::-1]]
    assert area(octagon) == 100 - 4 * 3 * 3 / 2 == 82 and area(reverse) == -82
    [code] = code_blocks(c3)
    assert f"signed_area({octagon})" in c3 and f"signed_area({reverse})" in code
    assert run_code(code, dict(part_a)) == "82.0\n-82.0\n"
    assert "100 − 4 · 4,5 = 82" in c3

    c4 = text(notebook, "read-json")
    table = run_code_value('pd.read_json("data/examples.ndjson", lines=True)', part_a)
    assert table.shape == (8, 6) and list(table.columns) == ["word", "countrycode", "timestamp", "recognized", "key_id", "drawing"]
    assert all(isinstance(value, list) for value in table["drawing"])
    assert "Tabela ma 8 wierszy i 6 kolumn, po jednej na każdy klucz rekordu." in c4
    assert "tego nie mierzyliśmy" in c4 and "przy dużym pętla wymaga dużo mniej pamięci" not in c4
    whole = run_code_value('pd.read_json("data/circle.ndjson", lines=True).shape', part_a)
    assert whole == (len(circle), 6) and "Przy pliku tej wielkości działają oba sposoby" in c4
    assert "pytania C2 i C4 wymagają nowych narzędzi, a pytanie C3 — nowej matematyki" in text(notebook, "part-c")

    c5 = text(notebook, "writing-hypothesis")
    assert "*Brain and Cognition*, 48(2–3), 597–602, <https://pubmed.ncbi.nlm.nih.gov/12030514/>" in c5
    assert "porównywać grupy osób podobnych pod innymi względami, a różniących się doświadczeniem z pismem" in c5


def test_lab08_concept_index_names_the_new_method():
    index = cell_by_id(read(LABS / "concepts.ipynb"), "lab08-concepts").source
    assert "próg 300 jako definicja robocza; sortowanie wierszy metodą `sort_values`." in index
    assert "- [Format JSON](lab08/lab08.ipynb#cell-id=json-definition): obiekt, lista i zagnieżdżenie w JSON; dlaczego rysunek nie pasuje do pliku CSV." in index
    assert "- [Czytanie rekord po rekordzie](lab08/lab08.ipynb#cell-id=record-by-record-reading): pętla po całym pliku; rozmiar pliku w bajtach, liczba przeczytanych rekordów" in index


def run_code_value(expression, namespace):
    folder = os.getcwd()
    os.chdir(LAB08.parent)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            return eval(expression, dict(namespace))
    finally:
        os.chdir(folder)
