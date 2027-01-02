"""Facts of Lab09, computed independently from the data files.

The study files and the table of the database are read with the csv module,
without pandas, and the means, differences and counts are computed in plain
Python. Numbers stated in the text match these computations and what the
code prints; quotations from the readme files are in those files; the plot
shows six points above the diagonal; the exercises of Part A have the answers
the text gives; the code in the last hints and in the answers of Part C runs
without warnings and gives the results the answers state; the expected
results of the tasks follow from the data, and the tolerances reject the
mistakes the hints name.
"""

import contextlib
import csv
import io
import os
import re
import warnings
from collections import Counter, defaultdict

import pandas as pd
import pytest

from notebook_tools import LAB09, LABS, cell_by_id, checks_in, executed, printed_text, read

DATA = LABS / "lab09" / "data"
PART_A = ["Faivre_2018_bioRxiv", "Hu_2017", "Kantner_2012_E1", "Kvam_2016", "Schmidt_2019_memory", "Schmidt_2019_perception"]
# Ends of the confidence scales as the readme files describe them (checked in test_lab09_scale_ends_come_from_the_readme_files).
ENDS = {
    "Faivre_2018_bioRxiv": (1, 6),
    "Hu_2017": (1, 6),
    "Kantner_2012_E1": (1, 3),
    "Kvam_2016": (50, 100),
    "Schmidt_2019_memory": (1, 6),
    "Schmidt_2019_perception": (1, 6),
}
DOMAINS = {
    "Faivre_2018_bioRxiv": "percepcja",
    "Hu_2017": "pamięć",
    "Kantner_2012_E1": "pamięć",
    "Kvam_2016": "percepcja",
    "Schmidt_2019_memory": "pamięć",
    "Schmidt_2019_perception": "percepcja",
}


def polish(number, decimals):
    return f"{number:.{decimals}f}".replace(".", ",").replace("-", "−")


def thousands(number):
    """A whole number as the text writes it: groups of three digits separated by spaces from 10 000 up."""
    return f"{number:,}".replace(",", " ") if number >= 10_000 else str(number)


def text(notebook, cell_id):
    return cell_by_id(notebook, cell_id).source


def shown(notebook, cell_id):
    return "".join(output["data"]["text/plain"] for output in cell_by_id(notebook, cell_id).outputs if "data" in output)


def code_blocks(cell_text, language="python"):
    return re.findall(rf"```{language}\n(.*?)```", cell_text, re.S)


def hint_code(cell_text, hint):
    """The Python blocks of one hint of a task cell."""
    block = cell_text.split(f"<summary>{hint}</summary>")[1].split("</details>")[0]
    return code_blocks(block)


def answer_code(cell_text):
    """The Python blocks of the answer of a question of Part C."""
    return code_blocks(cell_text.split("<summary>Sprawdź odpowiedź</summary>")[1])


def run_code(code, namespace):
    """Run code in the lab folder with warnings as errors; return what it prints."""
    printed = io.StringIO()
    folder = os.getcwd()
    os.chdir(LAB09.parent)
    try:
        with warnings.catch_warnings(), contextlib.redirect_stdout(printed):
            warnings.simplefilter("error")
            exec(code.replace("plt.show()", ""), namespace)
    finally:
        os.chdir(folder)
    return printed.getvalue()


def numbers(printed):
    return [float(number) for number in re.findall(r"-?\d+\.\d+(?:e-?\d+)?", printed)]


def value(field):
    """A number, None for a missing value, or the text of a column of labels."""
    if field in ("", "NaN"):
        return None
    try:
        return float(field)
    except ValueError:
        return field


def study_rows(folder, study):
    """The rows of a study file as dictionaries of numbers (None for a missing value); the file may start with a BOM."""
    content = (DATA / folder / f"{study}.csv").read_bytes().decode("utf-8-sig")
    rows = []
    for row in csv.DictReader(io.StringIO(content, newline="")):
        rows.append({column: value(field) for column, field in row.items()})
    return rows


def columns(folder, study):
    content = (DATA / folder / f"{study}.csv").read_bytes().decode("utf-8-sig")
    return next(csv.reader(io.StringIO(content, newline="")))


def readme(study):
    return (DATA / "readme" / f"readme_{study}.txt").read_text(encoding="utf-8")


def mean(values):
    values = list(values)
    return sum(values) / len(values)


def is_correct(row):
    return row["Stimulus"] == row["Response"]


def gap(rows, confidence=lambda row: row["Confidence"]):
    """Mean confidence after correct answers minus mean confidence after errors, over trials."""
    return mean(confidence(row) for row in rows if is_correct(row)) - mean(confidence(row) for row in rows if not is_correct(row))


def scaled(study):
    low, high = ENDS[study]
    return lambda row: (row["Confidence"] - low) / (high - low)


def person_gaps(rows, confidence=lambda row: row["Confidence"]):
    persons = defaultdict(list)
    for row in rows:
        persons[row["Subj_idx"]].append(row)
    return {person: gap(trials, confidence) for person, trials in persons.items()}


def metadata():
    with (DATA / "database_information.csv").open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


@pytest.fixture(scope="module")
def notebook():
    return executed(LAB09)


@pytest.fixture(scope="module")
def studies():
    return {study: study_rows("studies", study) for study in PART_A}


@pytest.fixture(scope="module")
def part_a():
    """Variables after the code cells of Part A, run in the lab folder with warnings as errors."""
    import matplotlib

    matplotlib.use("Agg")
    notebook = read(LAB09)
    end = [cell.id for cell in notebook.cells].index("part-b")
    namespace = {}
    for cell in notebook.cells[:end]:
        if cell.cell_type == "code":
            run_code(cell.source, namespace)
    import matplotlib.pyplot as plt

    plt.close("all")
    return namespace


def test_lab09_scale_ends_come_from_the_readme_files(studies, notebook):
    quotes = {
        "Faivre_2018_bioRxiv": "between 1 (very unsure) to 6 (very sure)",
        "Hu_2017": "6-point scale from 1 (very low confidence) to 6 (very high confidence)",
        "Kantner_2012_E1": '1 = "Maybe", 2 = "Probably", 3 = "Definitely"',
        "Kvam_2016": "50 (uncertain) to 100 (certainly correct)",
        "Schmidt_2019_memory": "1 (sure I made an error) and 6 (sure I answered correctly)",
        "Schmidt_2019_perception": "1 (sure I made an error) and 6 (sure I answered correctly)",
    }
    for study, quote in quotes.items():
        assert quote in readme(study), study
        confidences = [row["Confidence"] for row in studies[study]]
        assert (min(confidences), max(confidences)) == ENDS[study], "the data have both ends of the scale and nothing outside it"
    scales = text(notebook, "scales-code")
    assert f'"low": {[ENDS[study][0] for study in PART_A]},' in scales and f'"high": {[ENDS[study][1] for study in PART_A]},' in scales
    assert f'"domain": {[DOMAINS[study] for study in PART_A]},'.replace("'", '"') in scales
    assert "W każdym z tych sześciu badań najmniejsza i największa ocena w danych są równe końcom skali z opisu" in text(notebook, "scaling-intro")
    rating = text(notebook, "confidence-rating")
    hu_scale = "6-point scale from 1 (very low confidence) to 6 (very high confidence). The point 1 indicates that participants were very unsure about whether their answer was correct. The point 6 indicates that participants were very sure that their answer was correct."
    assert hu_scale in readme("Hu_2017") and f"> {hu_scale}" in rating
    assert "Największa możliwa różnica wynosi 6 − 1 = 5" in rating


def test_lab09_data_description_matches_the_files(studies, notebook):
    description = text(notebook, "data-description")
    rows = {line.split("|")[1].strip(): line for line in description.splitlines() if line.startswith("| ") and "_" in line.split("|")[1]}
    for study in PART_A:
        trials = studies[study]
        persons = len({row["Subj_idx"] for row in trials})
        assert rows[study].endswith(f"| {thousands(len(trials))} | {persons} |"), study
        codes = {row["Stimulus"] for row in trials}
        assert codes == ({0, 1} if study == "Kantner_2012_E1" else {1, 2}), study
        assert {row["Response"] for row in trials} == codes, study
        assert all(row[column] is not None for row in trials for column in ["Stimulus", "Response", "Confidence"]), study
    assert sum("Accuracy" in columns("studies", study) for study in PART_A) == 4
    info = {row["Name_in_database"]: row for row in metadata()}
    assert len(info) == 180 and "w tabeli opisu bazy, z której skorzystamy w Części C, jest ich 180" in description
    simultaneous = sorted(study for study in PART_A if info[study]["Conf_simultaneous_with_decision"] == "yes")
    assert simultaneous == ["Kantner_2012_E1", "Kvam_2016"]
    assert all(info[study]["Conf_simultaneous_with_decision"] == "no" for study in PART_A if study not in simultaneous)
    assert all(("RT_decConf" in columns("studies", study)) == (study in simultaneous) for study in PART_A)
    assert "W czterech badaniach oceniała pewność po udzieleniu odpowiedzi, a w dwóch (Kantner_2012_E1 i Kvam_2016) jedna reakcja dawała naraz odpowiedź i ocenę pewności." in description
    assert "| 1 i 2; w Kantner_2012_E1 — 0 i 1 |" in description and "| tylko w czterech badaniach |" in description
    assert "| od 1 (very unsure) do 6 (very sure) |" in rows["Faivre_2018_bioRxiv"]
    assert "| 1 (maybe), 2 (probably), 3 (definitely) |" in rows["Kantner_2012_E1"]
    assert "Pliki badań są kopiami plików udostępnionych w OSF w 2020 r., a tabela opisu bazy — pliku udostępnionego w 2025 r." in description
    for study in ["Schmidt_2019_memory", "Schmidt_2019_perception"]:
        assert "Confidence Scale: Continuous" in readme(study) and any(row["Confidence"] != int(row["Confidence"]) for row in studies[study]), study
    assert "| ciągła: dowolna wartość od 1 (sure I made an error) do 6 (sure I answered correctly) |" in rows["Schmidt_2019_perception"]
    others = {study: study_rows("other_studies", study) for study in ["Palser_2018", "Mazancieux_2018", "Gherman_2018", "Rouault_2020"]}
    with_missing = [study for study, trials in others.items() if any(row["Response"] is None or row["Confidence"] is None for row in trials)]
    assert with_missing == ["Palser_2018", "Gherman_2018", "Rouault_2020"]
    outside = {"Palser_2018": 99, "Gherman_2018": 9, "Rouault_2020": 6}
    assert [study for study, high in outside.items() if max(row["Confidence"] for row in others[study] if row["Confidence"] is not None) > high] == ["Palser_2018", "Rouault_2020"]
    assert "W trzech z czterech badań Części B i C (Palser_2018, Gherman_2018 i Rouault_2020) są próby bez odpowiedzi albo bez oceny pewności, a w dwóch z nich (Palser_2018 i Rouault_2020) także oceny spoza skali podanej w opisie." in description
    assert "i w Części A ich nie analizujemy" in description


def test_lab09_one_study_and_its_confidence_gap(studies, notebook):
    hu = studies["Hu_2017"]
    accuracy = mean(row["Accuracy"] for row in hu)
    assert printed_text(notebook, "one-study-code").startswith("(5250, 7)\n")
    assert abs(numbers(printed_text(notebook, "one-study-code"))[0] - accuracy) < 1e-12
    per_person = Counter(row["Subj_idx"] for row in hu)
    assert (len(per_person), set(per_person.values())) == (35, {150})
    assert f"35 osób wykonało po 150 prób. Poprawność wynosi ok. {polish(accuracy, 3)}, czyli {polish(accuracy * 100, 1)}% prób" in text(notebook, "one-study-result")
    errors = mean(row["Confidence"] for row in hu if row["Accuracy"] == 0)
    corrects = mean(row["Confidence"] for row in hu if row["Accuracy"] == 1)
    printed = printed_text(notebook, "confidence-gap-code")
    assert re.search(rf"^0\s+{errors:.6f}\n1\s+{corrects:.6f}\n", printed, re.M)
    assert abs(numbers(printed)[-1] - (corrects - errors)) < 1e-12
    result = text(notebook, "confidence-gap-result")
    assert f"ok. {polish(errors, 2)}, a po poprawnych odpowiedziach ok. {polish(corrects, 2)}" in result
    assert f"Różnica pewności to ok. {polish(corrects - errors, 2)} punktu na skali od 1 do 6, czyli ok. {round((corrects - errors) / 5 * 100)}% największej możliwej różnicy ({polish(corrects - errors, 3)} / 5 ≈ {polish((corrects - errors) / 5, 3)})" in result
    example = text(notebook, "confidence-gap")
    assert (5 + 6) / 2 - (2 + 3) / 2 == 3 and "Średnie wynoszą 5,5 i 2,5, więc różnica pewności to 5,5 − 2,5 = 3 punkty skali." in example


def test_lab09_readme_of_faivre_and_the_correctness_rule(studies, notebook):
    description = readme("Faivre_2018_bioRxiv")
    assert printed_text(notebook, "metadata-code") == description + "\n"
    result = text(notebook, "metadata-result")
    for line in re.findall(r"^- `(.+?)` —", result, re.M):
        assert line in description.splitlines(), line
    assert "RT_decision" in description and "RT_confidence" in description
    assert columns("studies", "Faivre_2018_bioRxiv")[4:6] == ["RT_dec", "RT_conf"]
    lengths = [len(readme(study)) for study in [*PART_A, "Palser_2018", "Mazancieux_2018", "Gherman_2018", "Rouault_2020"]]
    assert 1000 <= min(lengths) and max(lengths) <= 3000 and "readme mają od tysiąca do trzech tysięcy znaków" in text(notebook, "metadata-definition")
    faivre = studies["Faivre_2018_bioRxiv"]
    assert printed_text(notebook, "faivre-missing-code") == "0 0\n"
    accuracy = mean(is_correct(row) for row in faivre)
    assert abs(numbers(printed_text(notebook, "correctness-code"))[0] - accuracy) < 1e-12
    assert f"Poprawność wynosi ok. {polish(accuracy, 3)}." in text(notebook, "rule-check")
    hu = studies["Hu_2017"]
    assert all(is_correct(row) == (row["Accuracy"] == 1) for row in hu)
    assert re.search(r"Accuracy\s+0\s+0\.0\s+1\s+1\.0\s+Name: correct", printed_text(notebook, "rule-check-code"))
    assert "Wynik to 0,0 i 1,0" in text(notebook, "faivre-gap-exercise")


def test_lab09_exercise_one_line_of_code(studies, part_a, notebook):
    exercise = text(notebook, "faivre-gap-exercise")
    [line] = code_blocks(exercise)
    namespace = dict(part_a)
    printed = run_code(text(notebook, "faivre-gap-code") + "\n" + line, namespace)
    faivre = studies["Faivre_2018_bioRxiv"]
    value_gap = gap(faivre)
    assert abs(numbers(printed)[-1] - value_gap) < 1e-12
    errors = mean(row["Confidence"] for row in faivre if not is_correct(row))
    corrects = mean(row["Confidence"] for row in faivre if is_correct(row))
    assert f"Pojawi się liczba bliska {polish(value_gap, 3)}: po błędach średnia pewność wynosi ok. {polish(errors, 2)}, a po poprawnych odpowiedziach ok. {polish(corrects, 2)}." in exercise
    hu_gap = gap(studies["Hu_2017"])
    assert 1.9 < hu_gap / value_gap < 2.3 and f"ok. dwa razy mniejsza niż w Hu_2017 ({polish(hu_gap, 3)})" in exercise
    assert sum("**Ćwiczenie: jedna linia kodu.**" in cell.source for cell in read(LAB09).cells) == 1
    assert "z wyjątkiem dwóch ćwiczeń: w jednym dopiszesz wiersz kodu, a w drugim zmienisz nazwę folderu" in text(notebook, "part-a")


def test_lab09_exercise_loop_over_the_other_studies(part_a, notebook):
    others = ["Gherman_2018", "Mazancieux_2018", "Palser_2018", "Rouault_2020"]
    trials = {study: study_rows("other_studies", study) for study in others}
    union = {column for study in others for column in columns("other_studies", study)} | {"study"}
    total = sum(len(rows) for rows in trials.values())
    ids = [cell.id for cell in read(LAB09).cells]
    assert ids.index("intersection-result") + 1 == ids.index("loop-exercise") == ids.index("loop-exercise-code") - 1 == ids.index("person-key") - 2
    code = text(notebook, "loop-exercise-code")
    assert code.splitlines()[1] == 'for path in sorted(Path("data/studies").glob("*.csv")):'
    assert printed_text(notebook, "loop-exercise-code").startswith("(52313, 16)\n"), "unchanged, the cell reads the studies of Part A"
    changed = code.replace('Path("data/studies")', 'Path("data/other_studies")')
    printed = run_code(changed, dict(part_a))
    assert printed.startswith(f"({total}, {len(union)})\n") and (total, len(union)) == (56226, 15)
    for study, rows in trials.items():
        assert re.search(rf"^{study}\s+{len(rows)}$", printed, re.M), study
    exercise = text(notebook, "loop-exercise")
    assert "**Ćwiczenie: zmiana kodu.**" in exercise and "W drugim wierszu `\"data/studies\"` trzeba zamienić na `\"data/other_studies\"`" in exercise
    [line] = code_blocks(exercise)
    assert line == changed.splitlines()[1] + "\n"
    widest = max(len(columns("other_studies", study)) for study in others)
    summed = " + ".join(thousands(len(trials[study])) for study in others)
    assert f"Tabela `other` ma {thousands(total)} wierszy, tyle, ile cztery badania razem ({summed}), i {len(union)} kolumn, choć żaden z plików nie ma więcej niż {widest}" in exercise
    assert "Task" in columns("other_studies", "Mazancieux_2018") and "Excluded_subj" in columns("other_studies", "Gherman_2018")
    for name in ["data", "tables", "paths", "common"]:
        assert not re.search(rf"(?<![\w.]){name}( =|\.append)", code), "the exercise keeps the tables of Part A"
    assert "[ćwiczeniu](#cell-id=loop-exercise)" in text(notebook, "concat-definition")
    assert "C1 i C5" not in text(notebook, "part-c")


def test_lab09_files_of_the_folder_and_the_combined_table(studies, notebook):
    assert printed_text(notebook, "path-glob-code") == "".join(f"{study}\n" for study in sorted(PART_A))
    assert printed_text(notebook, "glob-exercise-code") == "Schmidt_2019_memory\nSchmidt_2019_perception\n"
    assert "Dwie nazwy: `Schmidt_2019_memory` i `Schmidt_2019_perception`." in text(notebook, "glob-exercise")
    total = sum(len(studies[study]) for study in PART_A)
    union = {column for study in PART_A for column in columns("studies", study)} | {"study"}
    assert printed_text(notebook, "concat-code") == f"({total}, {len(union)})\n" == "(52313, 16)\n"
    widest = max(len(columns("studies", study)) for study in PART_A)
    summed = " + ".join(thousands(len(studies[study])) for study in sorted(PART_A))
    assert f"Tabela `data` ma {thousands(total)} wierszy, tyle, ile sześć tabel razem ({summed}), i {len(union)} kolumn, choć żaden z plików nie ma więcej niż {widest}." in text(notebook, "concat-result")


def test_lab09_schema_union_and_intersection(studies, notebook):
    total = sum(len(studies[study]) for study in PART_A)
    union = sorted({column for study in PART_A for column in columns("studies", study)})
    missing = {column: sum(row.get(column) is None for study in PART_A for row in studies[study]) for column in union}
    printed = printed_text(notebook, "schema-code")
    for column, count in missing.items():
        assert re.search(rf"^{column}\s+{count}$", printed, re.M), column
    assert re.search(r"^study\s+0$", printed, re.M)
    common = [column for column in union if all(column in columns("studies", study) for study in PART_A)]
    assert common == sorted(["Subj_idx", "Stimulus", "Response", "Confidence"]) and all(missing[column] == 0 for column in common)
    kvam = len(studies["Kvam_2016"])
    assert missing["DotProportion"] == total - kvam == 47913
    union_text = text(notebook, "schema-union-intersection")
    assert f"ma {thousands(total - kvam)} braków, czyli {thousands(total)} − {kvam}" in union_text
    without = [study for study in PART_A if "Accuracy" not in columns("studies", study)]
    assert without == ["Faivre_2018_bioRxiv", "Kvam_2016"] and missing["Accuracy"] == 12492
    assert "Skąd się biorą 12 492 braki w kolumnie `Accuracy`?" in union_text
    assert "Faivre_2018_bioRxiv (8092 próby) i Kvam_2016 (4400 prób), a 8092 + 4400 = 12 492" in union_text
    printed = printed_text(notebook, "intersection-code")
    assert printed.startswith(f"({total}, 5)\n") and all(re.search(rf"^{column}\s+0$", printed, re.M) for column in [*common, "study"])


def test_lab09_person_key(studies, notebook):
    ones = {study: sum(row["Subj_idx"] == 1 for row in studies[study]) for study in PART_A}
    printed = printed_text(notebook, "person-key-code")
    for study, count in ones.items():
        if count:
            assert re.search(rf"^{study}\s+{count}$", printed, re.M), study
    assert [study for study, count in ones.items() if count == 0] == ["Kantner_2012_E1"]
    assert min(row["Subj_idx"] for row in studies["Kantner_2012_E1"]) == 2
    assert "Numer 1 występuje w pięciu badaniach; w Kantner_2012_E1 numeracja zaczyna się od 2." in text(notebook, "person-key-result")
    groups = {}
    for study in ["Schmidt_2019_memory", "Schmidt_2019_perception"]:
        groups[study] = {row["Subj_idx"]: row["Condition"] for row in studies[study]}
    assert groups["Schmidt_2019_memory"] == groups["Schmidt_2019_perception"] and len(groups["Schmidt_2019_memory"]) == 27
    assert sorted(groups["Schmidt_2019_memory"])[:5] == [1, 2, 5, 15, 22]
    assert Counter(groups["Schmidt_2019_memory"].values()) == {"MM": 14, "SoB": 13}
    for study in groups:
        assert "27 Chilean Students (18-35)" in readme(study)
    citation = [line for line in readme("Schmidt_2019_memory").splitlines() if line.startswith("Citation")]
    assert citation and citation[0] in readme("Schmidt_2019_perception")
    assert "te same 27 numerów osób, z przerwami (1, 2, 5, 15, 22 …)" in text(notebook, "person-key-result")


def test_lab09_correctness_in_six_studies(studies, notebook):
    kantner = readme("Kantner_2012_E1")
    assert "(1 = Old, 0 = New)" in kantner and '1 = "Studied", 0 = "Not Studied"' in kantner
    assert "w Kantner_2012_E1 w obu kolumnach 1 oznacza element z listy do zapamiętania, a 0 — element nowy" in text(notebook, "correct-all")
    kvam = readme("Kvam_2016")
    assert "(response = 1)" in kvam and "(response = 2)" in kvam and not re.search(r"^Response:", kvam, re.M) and "Accuracy" not in columns("studies", "Kvam_2016")
    kvam_accuracy = mean(is_correct(row) for row in studies["Kvam_2016"])
    assert f"W Kvam_2016 opis podaje kody tylko przy odpowiedziach, więc to, że `Stimulus` ma te same kody, jest założeniem; wspiera je poprawność, którą obliczymy niżej (ok. {polish(kvam_accuracy, 2)}, znacznie więcej niż 0,5 przy zgadywaniu)." in text(notebook, "correct-all")
    assert printed_text(notebook, "all-missing-code") == "0 0\n"
    with_accuracy = [row for study in PART_A for row in studies[study] if row.get("Accuracy") is not None]
    assert all(is_correct(row) == (row["Accuracy"] == 1) for row in with_accuracy)
    assert printed_text(notebook, "all-rule-code") == f"({len(with_accuracy)}, 17)\n1.0\n"
    assert f"we wszystkich {thousands(len(with_accuracy))} próbach czterech badań" in text(notebook, "all-accuracy-intro")
    accuracy = {study: mean(is_correct(row) for row in studies[study]) for study in PART_A}
    printed = printed_text(notebook, "all-accuracy-code")
    for study, share in accuracy.items():
        assert abs(float(re.search(rf"^{study}\s+(\S+)$", printed, re.M).group(1)) - share) < 1e-6, study
    lowest, highest = min(accuracy, key=accuracy.get), max(accuracy, key=accuracy.get)
    assert (lowest, highest) == ("Schmidt_2019_perception", "Kvam_2016")
    assert f"od ok. {polish(accuracy[lowest], 3)} w {lowest} do ok. {polish(accuracy[highest], 3)} w {highest}" in text(notebook, "all-accuracy-result")


def test_lab09_raw_gaps(studies, notebook):
    gaps = {study: gap(studies[study]) for study in PART_A}
    table = shown(notebook, "raw-gaps-code")
    for study in PART_A:
        errors = mean(row["Confidence"] for row in studies[study] if not is_correct(row))
        corrects = mean(row["Confidence"] for row in studies[study] if is_correct(row))
        assert re.search(rf"^{study}\s+{errors:.3f}\s+{corrects:.3f}\s+{gaps[study]:.3f}$", table, re.M), study
    assert all(value_gap > 0 for value_gap in gaps.values())
    result = text(notebook, "raw-gaps-result")
    assert min(gaps, key=gaps.get) == "Kantner_2012_E1" and max(gaps, key=gaps.get) == "Kvam_2016"
    assert f"od ok. {polish(gaps['Kantner_2012_E1'], 1)} punktu skali w Kantner_2012_E1 do ok. {polish(gaps['Kvam_2016'], 1)} punktu w Kvam_2016" in result
    assert round(gaps["Kvam_2016"] / gaps["Hu_2017"]) == 10
    assert f"Różnica pewności w Kvam_2016 ({polish(gaps['Kvam_2016'], 2)}) jest ok. 10 razy większa niż w Hu_2017 ({polish(gaps['Hu_2017'], 2)})" in result


def test_lab09_trial_mean_and_person_mean(studies, notebook):
    paragraph = text(notebook, "trial-person-mean")
    kvam = studies["Kvam_2016"]
    errors = Counter(row["Subj_idx"] for row in kvam if not is_correct(row))
    assert (min(errors.values()), max(errors.values())) == (2, 87)
    persons = person_gaps(kvam)
    assert len(errors) == len(persons) == 29, "every person made at least one error"
    assert f"W Kvam_2016 liczba błędów jednej osoby wynosi od 2 do 87, a różnica pewności to {polish(gap(kvam), 2)} punktu jako średnia z prób i {polish(mean(persons.values()), 2)} punktu jako średnia z osób." in paragraph
    perception = studies["Schmidt_2019_perception"]
    errors = Counter(row["Subj_idx"] for row in perception if not is_correct(row))
    assert min(errors.values()) == 88
    assert f"obie średnie są prawie równe: {polish(gap(perception), 3)} i {polish(mean(person_gaps(perception).values()), 3)}" in paragraph
    shares = {}
    for study in PART_A:
        values = person_gaps(studies[study]).values()
        shares[study] = sum(value_gap > 0 for value_gap in values) / len(values)
    assert min(shares, key=shares.get) == "Faivre_2018_bioRxiv" and sum(share == 1 for share in shares.values()) == 4
    phrase = f"od {polish(shares['Faivre_2018_bioRxiv'] * 100, 1)}% osób (Faivre_2018_bioRxiv) do 100% osób (cztery badania)"
    assert phrase in paragraph
    assert f"od {polish(shares['Faivre_2018_bioRxiv'] * 100, 1)}% do 100% osób" in text(notebook, "summary")


def test_lab09_normalization_and_scaled_gaps(studies, notebook):
    hu = gap(studies["Hu_2017"])
    normalization = text(notebook, "min-max-normalization")
    assert f"W Hu_2017 daje to {polish(hu, 3)} / 5 ≈ {polish(hu / 5, 3)}" in normalization
    assert (60 - 50) / (100 - 50) == 0.2 and (2 - 1) / (3 - 1) == 0.5, "the exercise is a worked example, not data"
    assert "Ocena 60: $(60 - 50) / (100 - 50) = 10 / 50 = 0{,}2$" in normalization and "Ocena 2: $(2 - 1) / (3 - 1) = 1 / 2 = 0{,}5$" in normalization
    assert printed_text(notebook, "scaling-code") == "(52313, 21)\n0.0 1.0\n"
    observed = shown(notebook, "observed-range-code")
    for study in PART_A:
        low, high = ENDS[study]
        assert re.search(rf"^{study}\s+{low}(\.0)?\s+{high}(\.0)?$", observed, re.M), study
    gaps_01 = {study: gap(studies[study], scaled(study)) for study in PART_A}
    table = shown(notebook, "scaled-gaps-code")
    for study in PART_A:
        errors = mean(scaled(study)(row) for row in studies[study] if not is_correct(row))
        corrects = mean(scaled(study)(row) for row in studies[study] if is_correct(row))
        assert re.search(rf"^{study}\s+{errors:.3f}\s+{corrects:.3f}\s+{DOMAINS[study]}\s+{gaps_01[study]:.3f}$", table, re.M), study
    result = text(notebook, "scaled-gaps-result")
    assert min(gaps_01, key=gaps_01.get) == "Faivre_2018_bioRxiv" and max(gaps_01, key=gaps_01.get) == "Schmidt_2019_memory"
    assert f"od ok. {polish(gaps_01['Faivre_2018_bioRxiv'], 3)} długości skali w Faivre_2018_bioRxiv do ok. {polish(gaps_01['Schmidt_2019_memory'], 3)} w Schmidt_2019_memory" in result
    assert f"w Kvam_2016 {polish(gap(studies['Kvam_2016']), 3)} / 50 ≈ {polish(gaps_01['Kvam_2016'], 3)}" in result
    assert f"Hu_2017 ({polish(gaps_01['Hu_2017'], 3)}) i Kantner_2012_E1 ({polish(gaps_01['Kantner_2012_E1'], 3)})" in result
    errors = {study: mean(scaled(study)(row) for row in studies[study] if not is_correct(row)) for study in PART_A}
    assert min(errors, key=errors.get) == "Kvam_2016" and max(errors, key=errors.get) == "Schmidt_2019_perception"
    plot = text(notebook, "scaled-plot-result")
    assert f"od ok. {polish(errors['Kvam_2016'], 2)} w Kvam_2016 do ok. {polish(errors['Schmidt_2019_perception'], 2)} w Schmidt_2019_perception" in plot
    memory = mean(gaps_01[study] for study in PART_A if DOMAINS[study] == "pamięć")
    perception = mean(gaps_01[study] for study in PART_A if DOMAINS[study] == "percepcja")
    assert f"pamięci (kwadraty, {polish(memory, 3)}) jest większa niż w trzech badaniach percepcji (kółka, {polish(perception, 3)})" in plot
    assert gaps_01["Kvam_2016"] > gaps_01["Kantner_2012_E1"]
    assert f"Kvam_2016 (percepcja, {polish(gaps_01['Kvam_2016'], 3)}) ma większą różnicę niż Kantner_2012_E1 (pamięć, {polish(gaps_01['Kantner_2012_E1'], 3)})" in plot
    limits = text(notebook, "cannot-conclude")
    assert "Średnia różnic w badaniach pamięci jest większa ([wykres](#cell-id=scaled-plot-result))" in limits and "0,273" not in limits
    schmidt = {study: mean(is_correct(row) for row in studies[study]) for study in ["Schmidt_2019_memory", "Schmidt_2019_perception"]}
    assert f"różni się zadaniem i trudnością (poprawność {polish(schmidt['Schmidt_2019_memory'], 3)} i {polish(schmidt['Schmidt_2019_perception'], 3)})" in limits
    summary = text(notebook, "summary")
    assert f"od ok. {polish(min(gap(studies[s]) for s in PART_A), 1)} do ok. {polish(max(gap(studies[s]) for s in PART_A), 1)}" in summary
    assert f"od {polish(min(gaps_01.values()), 2)} do {polish(max(gaps_01.values()), 2)} długości skali" in summary


def test_lab09_plot_shows_six_studies_above_the_diagonal(part_a, notebook):
    import matplotlib.pyplot as plt

    namespace = dict(part_a)
    run_code(text(notebook, "scaled-plot-code"), namespace)
    axes = plt.gca()
    [diagonal] = axes.get_lines()
    assert list(diagonal.get_xdata()) == [0, 1] and list(diagonal.get_ydata()) == [0, 1] and diagonal.get_color() == "gray"
    points = [collection.get_offsets() for collection in axes.collections]
    assert [len(offsets) for offsets in points] == [3, 3]
    assert all(y > x for offsets in points for x, y in offsets)
    assert [text_.get_text() for text_ in axes.get_legend().get_texts()] == ["percepcja", "pamięć"]
    assert axes.get_xlim() == (0, 1) and axes.get_ylim() == (0, 1)
    assert axes.get_xlabel() == "Średnia pewność po błędach [0–1]" and axes.get_title() == "Sześć badań po przeskalowaniu pewności"
    plt.close("all")
    outputs = cell_by_id(notebook, "scaled-plot-code").outputs
    assert any("image/png" in output.get("data", {}) for output in outputs)


def test_lab09_measurement_comparability_quotes_the_readme_files(studies, notebook):
    section = text(notebook, "measurement-comparability")
    assert "very unsure" in readme("Faivre_2018_bioRxiv") and "very low confidence" in readme("Hu_2017")
    assert "sure I made an error" in readme("Schmidt_2019_memory") and "sure I made an error" in readme("Schmidt_2019_perception")
    assert "adjusted from the original scale, which was 0 (certain green) to 100 (certain pink)" in readme("Kvam_2016")
    assert "extracted from response on the 1-6 scale used in the experiment" in readme("Kantner_2012_E1")
    assert "50 (uncertain)" in readme("Kvam_2016") and '1 = "Maybe"' in readme("Kantner_2012_E1")
    for quote in ["very unsure", "very low confidence", "sure I made an error", "uncertain", "maybe", "adjusted from the original scale, which was 0 (certain green) to 100 (certain pink)", "extracted from response on the 1-6 scale used in the experiment"]:
        assert f"„{quote}”" in section, quote
    accuracy = {study: mean(is_correct(row) for row in studies[study]) for study in PART_A}
    assert f"(poprawność od {polish(min(accuracy.values()), 3)} do {polish(max(accuracy.values()), 3)})" in section
    assert "Feedback was given after each trial" in readme("Kvam_2016")
    nothing = {"Feedback: none", "Feedback: None", "No trial-by-trial feedback was provided.", "No feedback was provided."}
    for study in [study for study in PART_A if study != "Kvam_2016"]:
        lines = readme(study).splitlines()
        assert any(line.strip() in nothing for line in lines), study
    assert "w Kvam_2016 po każdej próbie osoba dowiadywała się, czy odpowiedziała poprawnie, a w pozostałych pięciu badaniach takiej informacji nie było" in section
    gaps_01 = {study: gap(studies[study], scaled(study)) for study in PART_A}
    assert f"Różnica {polish(gaps_01['Hu_2017'], 3)} w Hu_2017 może być większa od {polish(gaps_01['Schmidt_2019_perception'], 3)} w Schmidt_2019_perception" in section
    assert "Schmidt_2019_memory" not in section.split("**Definicja.**")[1], "the pair of task B3 is not discussed before the task"
    assert f"wynosi {polish(gaps_01['Hu_2017'], 3)} wobec {polish(gaps_01['Faivre_2018_bioRxiv'], 3)}, a obie skale mają końce 1 i 6" in section
    assert ENDS["Hu_2017"] == ENDS["Faivre_2018_bioRxiv"] == (1, 6)
    assert f"trudnością (poprawność {polish(accuracy['Hu_2017'], 3)} i {polish(accuracy['Faivre_2018_bioRxiv'], 3)})" in section
    assert "Thirty-five young adults" in readme("Hu_2017") and "EPFL students (18-35)" in readme("Faivre_2018_bioRxiv")
    assert "osobami (młode osoby dorosłe i osoby studiujące w EPFL)" in section


def test_lab09_limits_name_the_populations(notebook):
    populations = {
        "Faivre_2018_bioRxiv": "EPFL students (18-35)",
        "Hu_2017": "Thirty-five young adults",
        "Kantner_2012_E1": "Undergraduate students.",
        "Kvam_2016": "29 Michigan State University students",
        "Schmidt_2019_memory": "27 Chilean Students (18-35)",
        "Schmidt_2019_perception": "27 Chilean Students (18-35)",
    }
    for study, phrase in populations.items():
        assert phrase in readme(study), study
    limits = text(notebook, "cannot-conclude")
    assert "Według opisów badań brały w nich udział osoby studiujące (m.in. w EPFL w Szwajcarii, na Michigan State University w USA i w Chile) albo młode osoby dorosłe." in limits
    assert "rekrut" not in limits
    student_text = "\n".join(cell.source for cell in read(LAB09).cells if cell.cell_type == "markdown")
    assert "istotn" not in student_text and "test statystyczn" not in student_text, "terms not explained in Lab00-Lab09"


def test_lab09_checks_are_for_tasks_b1_and_b2():
    notebook = read(LAB09)
    checks = checks_in(notebook)
    assert [arguments["task"] for arguments in checks.values()] == ["B1 (liczba wierszy)", "B1 (różnica pewności)", "B2"]
    for arguments in checks.values():
        assert text(notebook, arguments["value"].replace("_", "-")) == f"{arguments['value']} = None"
    assert [arguments["tolerance"] for arguments in checks.values()] == [0, 0.0001, 0.001]
    part_b = text(notebook, "part-b")
    assert "W B1 liczba wierszy ma tolerancję 0, bo musi się zgadzać co do wiersza, a różnica pewności — tolerancję 0,0001" in part_b
    assert "W B2 tolerancja wynosi 0,001, więc wystarczą trzy miejsca po przecinku." in part_b
    for cell_id in ["b1-readme", "b1-code", "b2-code"]:
        assert text(notebook, cell_id).startswith("# ") and "\n" not in text(notebook, cell_id)


@pytest.fixture(scope="module")
def palser():
    return study_rows("other_studies", "Palser_2018")


def test_lab09_task_b1_palser(palser, notebook):
    checks = {arguments["task"]: arguments for arguments in checks_in(read(LAB09)).values()}
    rows_check, gap_check = checks["B1 (liczba wierszy)"], checks["B1 (różnica pewności)"]
    answered = [row for row in palser if row["Response"] is not None]
    rated = [row for row in answered if row["Confidence"] is not None]
    kept = [row for row in rated if row["Confidence"] <= 99]
    assert (len(palser), len(palser) - len(answered), sum(row["Confidence"] is None for row in palser)) == (9600, 64, 107)
    assert len(rated) == 9493 and len(kept) == rows_check["expected"] == 9461 and len(answered) == 9536
    assert len([row for row in palser if row["Confidence"] is not None and row["Confidence"] <= 99]) == len(kept), "<= 99 alone gives the same table"
    for mistake in [len(palser), len(rated), len(answered)]:
        assert abs(mistake - rows_check["expected"]) > rows_check["tolerance"], mistake
    value_gap = gap(kept, lambda row: (row["Confidence"] - 1) / 98)
    assert abs(value_gap - gap_check["expected"]) <= gap_check["tolerance"] and abs(round(value_gap, 4) - gap_check["expected"]) <= gap_check["tolerance"]
    with_above = gap(rated, lambda row: (row["Confidence"] - 1) / 98)
    # The ends taken from the data are 1 and 109 only when the ratings above 99 stay.
    from_data = gap(rated, lambda row: (row["Confidence"] - 1) / 108)
    raw = gap(kept)
    for mistake in [from_data, raw]:
        assert abs(mistake - gap_check["expected"]) > gap_check["tolerance"], mistake
    assert abs(with_above - gap_check["expected"]) <= gap_check["tolerance"], "only the check of the rows catches the ratings above 99"
    below = [row for row in rated if row["Confidence"] < 99]
    assert len(below) == 8592 and sum(row["Confidence"] == 99 for row in rated) == 869
    assert "9600 to wszystkie wiersze pliku, 9493 wychodzi, gdy oceny większe niż 99 zostają, 9536 — gdy usunięto tylko próby bez odpowiedzi, a 8592 — gdy usunięto też oceny równe 99." in rows_check["hint"]
    ends = {(lo, hi): gap(kept, lambda row, lo=lo, hi=hi: (row["Confidence"] - lo) / (hi - lo)) for lo, hi in [(0, 99), (1, 100), (0, 100)]}
    assert polish(ends[(0, 99)], 3) == polish(ends[(1, 100)], 3)
    for mistake in [*ends.values(), gap(below, lambda row: (row["Confidence"] - 1) / 98)]:
        assert abs(mistake - gap_check["expected"]) > gap_check["tolerance"], mistake
    assert f"Ok. {polish(from_data, 3)} wychodzi przy końcach 1 i 109, wziętych z danych, ok. {polish(ends[(0, 99)], 3)} — przy końcach 0 i 99 albo 1 i 100, ok. {polish(ends[(0, 100)], 3)} — przy 0 i 100, a ok. {polish(raw, 1)} — bez przeskalowania." in gap_check["hint"]
    assert max(row["Confidence"] for row in rated) == 109

    description = readme("Palser_2018")
    assert "These were discarded in our analyses." in description and "Stimulus: Coded as 1 or 2." in description
    assert [line.split(":")[0] for line in description.splitlines() if line.startswith("Response")] == ["Response device"], "no codes of Response"
    task = text(notebook, "task-palser")
    assert "Opis badania podaje kody w kolumnie `Stimulus`, ale nie w `Response`." in task
    [readme_code, code] = hint_code(task, "Wskazówka 3")
    assert readme_code == text(notebook, "metadata-code").replace("Faivre_2018_bioRxiv", "Palser_2018") + "\n"
    namespace = {"pd": pd}
    assert run_code(readme_code, namespace) == description + "\n"
    printed = run_code(code, namespace)
    accuracy = mean(is_correct(row) for row in kept)
    assert printed.startswith("(9600, 8)\n64 107 109.0\n(9461, 10)\n")
    assert [abs(a - b) < 1e-12 for a, b in zip(numbers(printed.split("(9461, 10)\n")[1]), [accuracy, value_gap])] == [True, True]

    answer = text(notebook, "b1-model-answer")
    above = [row for row in rated if row["Confidence"] > 99]
    assert len(above) == 32 and len({row["Subj_idx"] for row in above}) == 16
    assert f"W pozostałych 9461 próbach poprawność wynosi {polish(accuracy, 3)}, a różnica pewności — {polish(value_gap, 3)} długości skali" in answer
    assert "Usunięto próby bez odpowiedzi (64) i bez oceny pewności (razem 107)" in answer and "a potem 32 oceny większe niż 99" in answer
    assert f"Poprawność jest zgodna z założeniem o kodach w `Response`, bo przy odwrotnych kodach wyszłoby {polish(1 - accuracy, 3)}, mniej niż przy zgadywaniu (0,5)”." in answer
    assert "w trzech lub czterech zdaniach" in text(notebook, "b1-answer") and "napisz w trzech lub czterech zdaniach" in task
    assert f"z ocenami większymi niż 99 (9493 próby) różnica wynosi {polish(with_above, 4)}" in answer
    assert f"aż do {polish((109 - 1) / 98, 3)}" in answer
    assert f"z końcami wziętymi z danych, 1 i 109, różnica wynosi {polish(from_data, 4)}" in answer
    naive = mean(row["Response"] is not None and is_correct(row) for row in palser)
    assert f"poprawność obliczona przed usunięciem braków wyniosłaby {polish(naive, 3)} zamiast {polish(accuracy, 3)}" in answer


def test_lab09_task_b2_mazancieux(notebook):
    rows = study_rows("other_studies", "Mazancieux_2018")
    assert all(row[column] is not None for row in rows for column in ["Stimulus", "Response", "Confidence"])
    persons = {row["Subj_idx"] for row in rows}
    per_task = Counter((row["Subj_idx"], row["Task"]) for row in rows)
    assert len(persons) == 181 and set(per_task.values()) == {40} and len(per_task) == 181 * 4
    assert {row["Confidence"] for row in rows} == set(range(11))
    description = readme("Mazancieux_2018")
    assert "The tasks were presented in a random order for each subject." in description and "40 trials per task" in description
    assert "11-point rating scale (from 0% of confidence to 100% of confidence)" in description
    task = text(notebook, "task-tasks")
    assert "181 osób wykonało cztery zadania, każda osoba w losowej kolejności, po 40 prób w każdym" in task
    tasks = {}
    for name in ["EF", "EM", "SM", "VP"]:
        trials = [row for row in rows if row["Task"] == name]
        tasks[name] = (gap(trials), mean(is_correct(row) for row in trials))
    check = next(arguments for arguments in checks_in(read(LAB09)).values() if arguments["task"] == "B2")
    vp = tasks["VP"][0]
    assert abs(vp - check["expected"]) <= check["tolerance"] / 10 and abs(round(vp, 3) - check["expected"]) <= check["tolerance"]
    mistakes = [vp / 10, -vp, tasks["SM"][0], tasks["EF"][0]]
    for mistake in mistakes:
        assert abs(mistake - check["expected"]) > check["tolerance"], mistake
    assert f"Ok. {polish(vp / 10, 3)} to wynik przeskalowany do zakresu od 0 do 1, ok. {polish(-vp, 3)} — różnica odjęta w odwrotnej kolejności, a ok. {polish(tasks['SM'][0], 3)} i {polish(tasks['EF'][0], 3)} to zadania SM i EF." in check["hint"]
    [code] = hint_code(task, "Wskazówka 3")
    namespace = {"pd": pd}
    assert run_code(code, namespace) == "0 0\n"
    for name, (value_gap, accuracy) in tasks.items():
        assert abs(namespace["tasks"].loc[name, "gap"] - value_gap) < 1e-12 and abs(namespace["tasks"].loc[name, "accuracy"] - accuracy) < 1e-12
    answer = text(notebook, "b2-model-answer")
    assert sorted(tasks, key=lambda name: tasks[name][0]) == ["VP", "SM", "EM", "EF"]
    assert f"(EF, {polish(tasks['EF'][0], 2)} punktu skali od 0 do 10), mniejsza w zadaniach pamięciowych (EM {polish(tasks['EM'][0], 2)}, SM {polish(tasks['SM'][0], 2)}), a najmniejsza w zadaniu percepcyjnym (VP, {polish(vp, 2)})" in answer
    assert max(tasks, key=lambda name: tasks[name][1]) == "EF" and min(tasks, key=lambda name: tasks[name][1]) == "VP"
    assert f"poprawność wynosi od {polish(tasks['EF'][1], 3)} w EF do {polish(tasks['VP'][1], 3)} w VP" in answer


def test_lab09_task_b3_model_answer(studies, notebook):
    accuracy = {study: mean(is_correct(row) for row in studies[study]) for study in ["Schmidt_2019_memory", "Faivre_2018_bioRxiv"]}
    gaps_01 = {study: gap(studies[study], scaled(study)) for study in accuracy}
    question = text(notebook, "task-comparison")
    assert f"wynosi {polish(gaps_01['Schmidt_2019_memory'], 3)} wobec {polish(gaps_01['Faivre_2018_bioRxiv'], 3)}" in question
    assert gaps_01["Schmidt_2019_memory"] / gaps_01["Faivre_2018_bioRxiv"] > 2, "the statement says more than twice"
    answer = text(notebook, "b3-model-answer")
    assert f"(poprawność {polish(accuracy['Schmidt_2019_memory'], 3)} i {polish(accuracy['Faivre_2018_bioRxiv'], 3)})" in answer
    assert "(„sure I made an error”)" in answer and "(„very unsure”)" in answer
    quote = answer.split("Przykładowa odpowiedź: „", 1)[1].split("”.\n", 1)[0]
    assert len(re.findall(r"[.!?](?:\s|$)", quote + ".")) == 3, "the answer has as many sentences as the task asks for"
    assert "jakie osoby badano (część `Subject population` w plikach readme obu badań)" in question
    assert all("Subject population" in readme(study) for study in accuracy) and "kto był" not in question


def test_lab09_part_c_answers_match_the_data(studies, part_a, notebook):
    gherman = study_rows("other_studies", "Gherman_2018")
    rated = [row for row in gherman if row["Response"] is not None and row["Confidence"] is not None]
    kept = [row for row in rated if row["Excluded_subj"] == 0]
    excluded = sorted({row["Subj_idx"] for row in gherman if row["Excluded_subj"] == 1})
    assert excluded == [2, 16, 18, 22, 26, 27]
    description = readme("Gherman_2018")
    assert "(subjects #2, #16, #18, and #22)" in description and "(subject #27)" in description and "(subject #26)" in description
    assert "insufficient use of the confidence scale range" in description and "(1=guess; 9=certain)" in description
    to_01 = lambda row: (row["Confidence"] - 1) / 8  # noqa: E731
    c1 = text(notebook, "excluded-persons")
    with_all, without = gap(rated, to_01), gap(kept, to_01)
    accuracy = mean(is_correct(row) for row in rated)
    naive = mean(row["Response"] is not None and is_correct(row) for row in gherman)
    assert (sum(row["Response"] is None for row in gherman), sum(row["Confidence"] is None for row in gherman)) == (187, 370)
    assert (len(rated), len({row["Subj_idx"] for row in rated}), len(kept), len({row["Subj_idx"] for row in kept})) == (9230, 30, 7383, 24)
    assert f"zostaje 9230 prób 30 osób. Poprawność wynosi w nich {polish(accuracy, 3)}; przed usunięciem braków wyszłoby {polish(naive, 3)}." in c1
    assert f"Różnica pewności wynosi {polish(with_all, 3)} ze wszystkimi osobami i {polish(without, 3)} bez sześciu osób wykluczonych (7383 próby 24 osób)" in c1
    assert f"Wykluczenie zwiększa różnicę o ok. {polish(without - with_all, 3)}" in c1
    [code] = answer_code(c1)
    printed = run_code(code, {"pd": pd})
    assert printed.startswith("187 370\n(9230, 9) ") and "\n(7383, 9)\n" in printed
    assert [abs(a - b) < 1e-12 for a, b in zip(numbers(printed), [accuracy, with_all, without])] == [True] * 3

    meta = metadata()
    categories = Counter(row["Category"] for row in meta)
    types = Counter(row["Confidence_type"] for row in meta)
    stripped = sum(row["Category"].strip() == "Perception" for row in meta)
    c2 = text(notebook, "metadata-table")
    assert (len(meta), categories["Perception"], stripped, categories["Perception "]) == (180, 112, 119, 7)
    assert "Porównanie z `\"Perception\"` daje 112 badań, a po `str.strip` — 119: w 7 wierszach etykieta kończy się spacją" in c2
    assert (categories["Cognitive"], categories["Cognition"], types["confidence rating"], types["Confidence rating"]) == (16, 1, 137, 1)
    assert "obok `Cognitive` (16 badań) jest `Cognition` (1), a w `Confidence_type` obok `confidence rating` (137) jest `Confidence rating` (1)" in c2
    [code] = answer_code(c2)
    assert run_code(code, {"pd": pd}) == "(180, 16)\n112\n119\n"

    c3 = text(notebook, "pooled-mean")
    trials = [(study, row) for study in PART_A for row in studies[study]]
    pooled = mean(scaled(study)(row) for study, row in trials if is_correct(row)) - mean(scaled(study)(row) for study, row in trials if not is_correct(row))
    gaps_01 = {study: gap(studies[study], scaled(study)) for study in PART_A}
    assert f"Różnica ze wszystkich prób wynosi {polish(pooled, 3)}, a średnia sześciu różnic — {polish(mean(gaps_01.values()), 3)}." in c3
    largest = max(PART_A, key=lambda study: len(studies[study]))
    accuracy = {study: mean(is_correct(row) for row in studies[study]) for study in PART_A}
    assert largest == min(accuracy, key=accuracy.get) == "Schmidt_2019_perception"
    correct_share = sum(is_correct(row) for row in studies[largest]) / sum(is_correct(row) for _, row in trials)
    error_share = sum(not is_correct(row) for row in studies[largest]) / sum(not is_correct(row) for _, row in trials)
    errors_01 = {study: mean(scaled(study)(row) for row in studies[study] if not is_correct(row)) for study in PART_A}
    assert max(errors_01, key=errors_01.get) == largest
    assert f"Schmidt_2019_perception, badanie z największą liczbą prób ({thousands(len(studies[largest]))}) i najniższą poprawnością, daje {round(correct_share * 100)}% wszystkich prób poprawnych, ale {round(error_share * 100)}% wszystkich błędów, a po błędach ma najwyższą średnią pewność ({polish(errors_01[largest], 3)})" in c3
    weighted = sum(gaps_01[study] * len(studies[study]) for study in PART_A) / len(trials)
    assert pooled < weighted < mean(gaps_01.values()), "both the weights and the shares of errors lower the pooled gap"
    assert "a jej różnica" not in c3
    [code] = answer_code(c3)
    assert [abs(a - b) < 1e-12 for a, b in zip(numbers(run_code(code, dict(part_a))), [pooled, mean(gaps_01.values())])] == [True, True]

    c4 = text(notebook, "calibration")
    kvam = studies["Kvam_2016"]
    confidence, accuracy = mean(row["Confidence"] for row in kvam) / 100, mean(is_correct(row) for row in kvam)
    assert f"Średnia pewność wynosi {polish(confidence * 100, 1)}, czyli {polish(confidence, 3)}, a poprawność — {polish(accuracy, 3)}." in c4
    assert "participants were under-confident for high dot numbers and high dot proportions" in readme("Kvam_2016")
    [code] = answer_code(c4)
    assert [abs(a - b) < 1e-12 for a, b in zip(numbers(run_code(code, dict(part_a))), [confidence, accuracy])] == [True, True]

    c5 = text(notebook, "special-codes")
    rouault = study_rows("other_studies", "Rouault_2020")
    rated = [row for row in rouault if row["Response"] is not None and row["Confidence"] is not None]
    codes = [row for row in rated if row["Confidence"] == 999]
    usual = [row for row in rated if row["Confidence"] != 999]
    assert sorted({row["Confidence"] for row in usual}) == [1, 2, 3, 4, 5, 6] and len(codes) == 19
    assert sum(row["Confidence"] is None for row in rouault) == 87 == sum(row["Response"] is None for row in rouault)
    assert max(row["RT_conf"] for row in codes) == 0
    from_data = gap(rated, lambda row: (row["Confidence"] - 1) / 998)
    described = gap(usual, lambda row: (row["Confidence"] - 1) / 5)
    assert "NaN fields come from when the time limit on response and/or confidence rating were missed" in readme("Rouault_2020")
    assert "999" not in readme("Rouault_2020")
    assert f"odcinek od 0 do ok. {polish(5 / 998, 3)}, a różnica pewności wyniosłaby ok. {polish(from_data, 3)} zamiast {polish(described, 3)}" in c5
    assert "W danych są oceny od 1 do 6, a w 19 próbach — 999. 87 prób nie ma odpowiedzi ani oceny" in c5
    assert "czas oceny pewności (`RT_conf`) nie jest większy niż 0" in c5
    [code] = answer_code(c5)
    printed = run_code(code, {"pd": pd})
    assert printed.startswith("1.0 999.0\n19 87\n0.0\n")
    assert [abs(a - b) < 1e-12 for a, b in zip(numbers(printed.split("0.0\n", 1)[1]), [from_data, described])] == [True, True]


def test_lab09_concept_index_lists_the_new_concepts():
    index = cell_by_id(read(LABS / "concepts.ipynb"), "lab09-concepts").source
    ids = re.findall(r"\(lab09/lab09\.ipynb#cell-id=([\w-]+)\)", index)
    order = [cell.id for cell in read(LAB09).cells]
    assert ids == sorted(ids, key=order.index), "in the order of the notebook"
    assert "[Jedna różnica czy średnia różnic](lab09/lab09.ipynb#cell-id=pooled-mean): waga próby i waga badania; udział badań w próbach poprawnych i w błędach (Część C)." in index
    for cell_id in ["metacognition", "metadata-definition", "path-glob", "concat-definition", "schema-union-intersection", "min-max-normalization", "measurement-comparability", "metadata-table", "calibration"]:
        assert cell_id in ids, cell_id
