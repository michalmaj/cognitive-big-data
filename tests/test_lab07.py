"""Facts of Lab07, computed independently from the data files.

The two tables are read with the csv module and joined by hand, with a
dictionary from word_id to the row of the word, without pandas: numbers
stated in the text match these tables and what the code prints. The sketch
of fixations shows the skips and the return of the eyes that the text
describes; the wrong key gives the error and the number of rows the text
states; the code in the last hints runs without warnings and gives the
results of the model answers; the expected results of the tasks follow from
the data, and the tolerances reject the mistakes the hints name.
"""

import contextlib
import csv
import io
import math
import os
import re
import statistics
import warnings
from collections import Counter

import pandas as pd
import pytest

from notebook_tools import LAB07, LABS, cell_by_id, checks_in, executed, printed_text, read

DATA = LABS / "lab07" / "data"
PARTICIPANTS = 20


def polish(number, decimals):
    return f"{number:.{decimals}f}".replace(".", ",").replace("-", "−")


def thousands(number):
    return f"{number:,}".replace(",", " ")


def text(notebook, cell_id):
    return cell_by_id(notebook, cell_id).source


def shown(notebook, cell_id):
    return "".join(output["data"]["text/plain"] for output in cell_by_id(notebook, cell_id).outputs if "data" in output)


def html(notebook, cell_id):
    return "".join(output["data"]["text/html"] for output in cell_by_id(notebook, cell_id).outputs if "data" in output)


def proportion(rows):
    return sum(row["skipped"] for row in rows) / len(rows)


def csv_rows(name):
    with open(DATA / name, encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


@pytest.fixture(scope="module")
def words():
    """words.csv as a dictionary from word_id to the row of the word."""
    table = {}
    for row in csv_rows("words.csv"):
        assert row["word_id"] not in table
        table[row["word_id"]] = {
            "text_id": int(row["text_id"]),
            "word_number": int(row["word_number"]),
            "word_length": int(row["word_length"]),
            "cloze": float(row["cloze"]),
        }
    return table


@pytest.fixture(scope="module")
def fixations():
    """fixations.csv as a list of rows; empty fields are None."""
    return [
        {
            "participant": int(row["participant"]),
            "word_id": row["word_id"] or None,
            "skipped": int(row["skipped"]),
            "first_fixation_ms": int(row["first_fixation_ms"]) if row["first_fixation_ms"] else None,
        }
        for row in csv_rows("fixations.csv")
    ]


@pytest.fixture(scope="module")
def known(words, fixations):
    """Readings joined by hand with their word, only those with a known cloze, and the group of predictability."""
    joined = []
    for row in fixations:
        word = words.get(row["word_id"])
        if word is not None:
            joined.append(row | word | {"predictable": word["cloze"] >= 0.5})
    return joined


@pytest.fixture(scope="module")
def notebook():
    return executed(LAB07)


@pytest.fixture(scope="module")
def part_a():
    """Variables after the code cells of Part A, run in the lab folder with warnings as errors."""
    notebook = read(LAB07)
    end = [cell.id for cell in notebook.cells].index("part-b")
    namespace = {}
    folder = os.getcwd()
    os.chdir(LAB07.parent)
    try:
        with warnings.catch_warnings(), contextlib.redirect_stdout(io.StringIO()):
            warnings.simplefilter("error")
            for cell in notebook.cells[:end]:
                if cell.cell_type == "code":
                    exec(cell.source, namespace)
    finally:
        os.chdir(folder)
    return namespace


def hint_code(cell_text, hint):
    """The Python blocks of one hint of a task cell."""
    block = cell_text.split(f"<summary>{hint}</summary>")[1].split("</details>")[0]
    return re.findall(r"```python\n(.*?)```", block, re.S)


def run_hint(code, namespace):
    """Run hint code on a copy of the Part A variables, with warnings as errors; return what it prints."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.close("all")
    printed = io.StringIO()
    with warnings.catch_warnings(), contextlib.redirect_stdout(printed):
        warnings.simplefilter("error")
        exec(code.replace("plt.show()", ""), namespace)
    return printed.getvalue()


def test_lab07_tables_have_the_rows_the_text_describes(words, fixations, notebook):
    description = text(notebook, "data-description")
    assert len(words) == 2688 and "Plik ma 2688 wierszy" in description
    assert {word["text_id"] for word in words.values()} == set(range(1, 56)) and "| `text_id` | numer tekstu | od 1 do 55 |" in description
    numbers = [word["word_number"] for word in words.values()]
    assert (min(numbers), max(numbers)) == (2, 62) and "| od 2 do 62: pierwszego słowa tekstu nie ma w tabeli" in description
    lengths = [word["word_length"] for word in words.values()]
    assert (min(lengths), max(lengths)) == (1, 15) and "| długość słowa: zwykle liczba liter (dokładny opis w `data/DATASET.md`) | od 1 do 15 |" in description
    assert all(0 <= word["cloze"] <= 1 for word in words.values()) and "podały to słowo | od 0 do 1 |" in description
    short = [word_id for word_id in words if not word_id.startswith("QID")]
    assert len(short) == 12 and all(re.fullmatch(r"Q\d+", word_id) for word_id in short) and "Q2684" in short
    assert "12 identyfikatorów jest w źródle zapisanych bez liter `ID`, np. `Q2684`" in description
    assert "W pliku `words.csv` nie ma brakujących wartości." in description

    assert len(fixations) == 54860 and "Plik ma 54 860 wierszy" in description
    assert {row["participant"] for row in fixations} == set(range(1, PARTICIPANTS + 1))
    assert "| `participant` | numer osoby czytającej | od 1 do 20 |" in description
    assert sum(row["word_id"] is None for row in fixations) == 1160 and "| puste pole w 1160 wierszach |" in description
    assert {row["skipped"] for row in fixations} == {0, 1}
    times = [row["first_fixation_ms"] for row in fixations if row["first_fixation_ms"] is not None]
    assert (min(times), max(times)) == (81, 796) and len(fixations) - len(times) == 15752
    assert "| od 81 do 796; puste pole, gdy w danych nie ma fiksacji na słowie (15 752 wiersze) |" in description
    assert "obejmują 20 z 84 osób: osoby o najniższych numerach w zbiorze, od 1 do 20" in description


def test_lab07_data_description_agrees_with_dataset_notes(notebook):
    description = text(notebook, "data-description")
    notes = (DATA / "DATASET.md").read_text(encoding="utf-8")
    assert "doi:10.3758/s13428-017-0908-4" in description and "<https://doi.org/10.3758/s13428-017-0908-4>" in notes
    assert "*Behavior Research Methods*, 50(2), 826–833" in description and "*Behavior Research Methods*, 50(2), 826–833" in notes
    assert "<https://osf.io/sjefs/>" in description and "<https://osf.io/sjefs/>" in notes
    assert "Ruchy oczu zarejestrowano u 84 osób z Brigham Young University" in description and "zarejestrowano u 84 osób z Brigham Young University" in notes
    assert "te same 55 krótkich tekstów, w innej, losowej kolejności" in description and "te same 55 tekstów co w teście uzupełniania, każda w innej, losowej kolejności" in notes
    assert "usunięto z nich fiksacje krótsze niż 80 ms i dłuższe niż 800 ms, czyli ok. 4% danych" in description
    assert "usunięto fiksacje krótsze niż 80 ms i dłuższe niż 800 ms, czyli ok. 4% danych" in notes
    assert "W danych są odpowiedzi 470 innych osób z tej samej uczelni; nikt z osób czytających nie brał udziału w teście" in description
    assert "w normach są odpowiedzi 470 osób" in notes and "Nikt z nich nie brał udziału w teście uzupełniania." in notes
    assert "Każda osoba uzupełniała pięć tekstów" in description and "Każda osoba dostała losowo pięć tekstów." in notes
    assert "dostało od 19 do 43 odpowiedzi, średnio 40" in description and "Każde słowo dostało od 19 do 43 odpowiedzi, średnio 40." in notes
    sources = "z wiadomości w internecie, czasopism popularnonaukowych i literatury z domeny publicznej"
    assert f"Teksty pochodzą {sources}" in description and f"fragmentów {sources}" in notes
    assert "Creative Commons Attribution 4.0 (CC BY 4.0)" in description and "Creative Commons Attribution 4.0 International (CC BY 4.0)" in notes
    cannot = text(notebook, "cannot-conclude")
    assert "Artykuł nie podaje wieku ani płci tych osób." in cannot and "Artykuł nie podaje wieku ani płci tych osób." in notes


def test_lab07_sketch_of_fixations_shows_what_the_text_says(notebook):
    reading = text(notebook, "eye-tracking-reading")
    lines = re.search(r"```\n(.*?)\n```", reading, re.S).group(1).splitlines()
    assert len(lines) == 2
    spans = [(match.start(), match.end(), match.group().rstrip(".")) for match in re.finditer(r"\S+", lines[0])]
    fixation_of = {}
    for match in re.finditer(r"\d+", lines[1]):
        under = [index for index, (start, end, _) in enumerate(spans) if start <= match.start() and match.end() <= end]
        assert len(under) == 1, f"number {match.group()} is not under one word"
        fixation_of[int(match.group())] = under[0]
    assert sorted(fixation_of) == list(range(1, len(fixation_of) + 1))
    order = [fixation_of[number] for number in sorted(fixation_of)]
    names = [name for _, _, name in spans]
    first = {index: order.index(index) for index in set(order)}

    def skipped(index):
        """No fixation on the word before a fixation on a later word."""
        later = [position for position, word in enumerate(order) if word > index]
        return index not in first or (later and later[0] < first[index])

    assert [names[index] for index in range(len(names)) if skipped(index)] == ["rano", "i"]
    assert "Na rysunku pominięte są „rano” i „i”." in reading
    assert [names[index] for index in range(len(names)) if index not in first] == ["i"]
    assert "Słowo „i” nie ma czasu pierwszej fiksacji, bo nie było na nim żadnej fiksacji." in reading
    returns = [(names[a], names[b]) for a, b in zip(order, order[1:]) if b < a]
    assert returns == [("gorącej", "rano")] and "Po fiksacji na „gorącej” wrócił do „rano”" in reading
    assert order[first[names.index("rano")]] == names.index("rano") and sorted(fixation_of)[first[names.index("rano")]] == 5
    assert "„rano” ma czas pierwszej fiksacji, czyli czas fiksacji nr 5, choć zostało pominięte" in reading
    jump = order[order.index(names.index("wypiła")) + 1]
    assert names[jump] == "filiżankę" and "Wzrok przeskoczył nad słowem „rano” z „wypiła” na „filiżankę”." in reading


def test_lab07_definitions_hold_in_the_data(fixations, notebook):
    """Every reading without a skip has a first fixation; skipped readings may have one."""
    assert all(row["first_fixation_ms"] is not None for row in fixations if row["skipped"] == 0)
    assert any(row["first_fixation_ms"] is not None for row in fixations if row["skipped"] == 1)
    assert "słowo pominięte może mieć czas pierwszej fiksacji" in text(notebook, "eye-tracking-reading")


def test_lab07_cloze_example_and_definition(notebook):
    cloze = text(notebook, "cloze-predictability")
    assert 34 + 4 + 2 == 40 and 34 / 40 == 0.85 and 4 / 40 == 0.1
    assert "34 wpisały „padać”, 4 — „lać”, a 2 — „grzmieć”" in cloze
    assert "34 / 40 = 0,85" in cloze and "4 / 40 = 0,1" in cloze


def test_lab07_tables_shown_match_the_data(words, fixations, notebook):
    assert "2688 rows × 5 columns" in html(notebook, "read-words-code")
    assert "`2688 rows × 5 columns`" in text(notebook, "read-fixations")
    assert "54860 rows × 4 columns" in html(notebook, "read-fixations-code")
    description = text(notebook, "tables-description")
    assert "Tabela `fixations` ma 54 860 wierszy i 4 kolumny." in description
    assert fixations[3]["first_fixation_ms"] is None and all(fixations[index]["first_fixation_ms"] for index in [0, 1, 2, 4])
    assert "W wierszu o indeksie 3 brakuje czasu pierwszej fiksacji" in description
    assert fixations[-1]["word_id"] is None and fixations[-2]["word_id"] is None and fixations[-3]["word_id"] is not None
    assert "w dwóch ostatnich wierszach — identyfikatora słowa (`NaN`)" in description
    assert fixations[0]["first_fixation_ms"] == 147 and "np. `147.0`" in description
    assert 20 < len(fixations) / len(words) < 21 and "ok. 20 razy więcej wierszy" in description
    assert PARTICIPANTS * len(words) == 53760 and "Dokładnie 20 × 2688 = 53 760 wierszy nie wychodzi" in description
    unread = set(words) - {row["word_id"] for row in fixations}
    assert unread == {"QID2694", "QID2745", "QID2746"} and "a 3 słowa z `words` nie mają w `fixations` żadnego wiersza" in description


def test_lab07_key_is_unique_in_words_only(words, fixations, notebook):
    assert printed_text(notebook, "key-words-code") == "1\n" and "Pierwsza wypisze `1`." in text(notebook, "join-key-definition")
    counts = Counter(row["word_id"] for row in fixations if row["word_id"] is not None)
    assert max(counts.values()) == PARTICIPANTS and printed_text(notebook, "key-fixations-code") == "20\n"
    assert set(counts.values()) == {PARTICIPANTS}, "every word in fixations is read by all 20 people"
    assert "W `fixations` największa liczebność wynosi 20" in text(notebook, "key-interpretation")
    sketch = text(notebook, "join-key-definition")
    assert words["QID4"]["cloze"] == 0.075 and "QID4     ...  0.075" in sketch


def test_lab07_one_word_by_hand(words, fixations, notebook):
    word = words["QID4"]
    assert (word["text_id"], word["word_number"], word["word_length"], word["cloze"]) == (1, 5, 4, 0.075)
    interpretation = text(notebook, "manual-join-interpretation")
    assert "`QID4` to piąte słowo tekstu nr 1. Ma 4 litery i przewidywalność 0,075: w teście uzupełniania podało je 7,5% osób." in interpretation
    readings = [row for row in fixations if row["word_id"] == "QID4"]
    assert [row["participant"] for row in readings] == list(range(1, 21)) and "ma 20 wierszy, po jednym na każdą osobę" in interpretation
    assert len(shown(notebook, "one-word-readings-code").splitlines()) == 21


def test_lab07_merge_keeps_every_reading(words, fixations, notebook):
    assert printed_text(notebook, "merge-code") == "(54860, 4) (2688, 5) (54860, 8)\n"
    assert "Pojawi się `(54860, 4) (2688, 5) (54860, 8)`." in text(notebook, "merge-definition")
    unread = set(words) - {row["word_id"] for row in fixations}
    assert len(unread) == 3 and "Wiersze prawej tabeli bez pary w lewej do wyniku nie trafiają, np. 3 słowa, których nie ma w `fixations`." in text(notebook, "merge-definition")
    assert "54860 rows × 8 columns" in html(notebook, "reading-code")
    result = text(notebook, "merge-result")
    assert "Tabela `reading` ma tyle wierszy co `fixations`, 54 860" in result and "Ma 8 kolumn: 4 z `fixations` i 4 z `words`" in result
    last = shown(notebook, "reading-code").splitlines()
    assert any(line.split()[:3] == ["54859", "20", "NaN"] for line in last)
    assert "kolumny `text_id`, `word_number` i `word_length` mają teraz część dziesiętną, np. `1.0`" in text(notebook, "reading-description")


def test_lab07_missing_keys_after_the_join(words, fixations, notebook):
    assert printed_text(notebook, "merge-validation-code") == "1160 0\n" and "Pojawi się `1160 0`." in text(notebook, "merge-validation")
    assert all(row["word_id"] in words for row in fixations if row["word_id"] is not None)
    per_person = Counter(row["participant"] for row in fixations if row["word_id"] is None)
    assert set(per_person.values()) == {58} and len(per_person) == PARTICIPANTS and 55 + 2 + 1 == 58
    interpretation = text(notebook, "merge-validation-interpretation")
    assert "Po połączeniu brakuje `cloze` w 1160 wierszach." in interpretation and "Każda z 20 osób ma 58 takich wierszy" in interpretation
    assert "- 55 to pierwsze słowa 55 tekstów." in interpretation and "- 2 słowa nie mają identyfikatora w źródle;" in interpretation
    assert "- 1 słowo w tekście 55 ma w źródle identyfikator innego słowa, z tekstu 18." in interpretation
    assert "Te 1160 czytań zniknęłoby z wyniku bez żadnego komunikatu." in interpretation
    assert "W tych danych są to dokładnie czytania z pustym `word_id`." in interpretation


def test_lab07_wrong_key_gives_merge_error_and_many_rows(words, fixations, part_a, notebook):
    positions = Counter(word["word_number"] for word in words.values())
    assert max(positions.values()) == 55 == positions[5] and printed_text(notebook, "word-number-code") == "55\n"
    assert "piąte słowo ma każdy z 55 tekstów" in text(notebook, "wrong-join-key") and "Pojawi się `55`." in text(notebook, "wrong-join-key")
    demo = re.search(r"```python\n(.*?)\n```", text(notebook, "wrong-join-key-demo"), re.S).group(1)
    hidden = cell_by_id(read(LAB07), "wrong-join-key-code")
    assert hidden.metadata["jupyter"]["source_hidden"] is True
    assert hidden.source.splitlines()[2] == "    " + demo, "the collapsed cell runs the command shown in the text"
    printed = printed_text(notebook, "wrong-join-key-code")
    assert printed.startswith("MergeError: Merge keys are not unique in right dataset; not a many-to-one merge\n")
    duplicates = printed.split("Duplicates in right:\n")[1].split()
    assert duplicates[:4] == ["word_number", "2", "3", "4"] and all(positions[int(value)] > 1 for value in duplicates[1:6])
    interpretation = text(notebook, "wrong-join-key-interpretation")
    assert "„Merge keys are not unique in right dataset; not a many-to-one merge”" in interpretation
    assert "pierwsze powtórzone wartości `word_number`: 2, 3, 4 i dalsze" in interpretation
    assert not printed.splitlines()[-1].startswith("MergeError"), "the description is not in the last line"
    assert "ale tym razem opis jest w pierwszym wierszu, a nie w ostatnim" in interpretation

    by_hand = sum(positions[words[row["word_id"]]["word_number"]] for row in fixations if row["word_id"] is not None)
    by_hand += sum(row["word_id"] is None for row in fixations)
    reading = part_a["reading"]
    without_validate = reading[["word_number"]].merge(part_a["words"][["word_number"]], on="word_number", how="left")
    assert by_hand == len(without_validate) == 2760260
    assert "Zamiast 54 860 wierszy wynik miałby 2 760 260" in interpretation
    repeated = sum(positions[words[row["word_id"]]["word_number"]] > 1 for row in fixations if row["word_id"] is not None)
    assert 0.95 < repeated / len(fixations) < 1 and "a prawie każde czytanie występowałoby w nim wiele razy" in interpretation


def test_lab07_known_and_predictable_groups(words, known, notebook):
    assert len(known) == 53700 == 54860 - 1160 and printed_text(notebook, "known-code") == "(53700, 8)\n"
    assert "Pojawi się `(53700, 8)`, czyli 54 860 − 1160 wierszy." in text(notebook, "known-table")
    predictable_words = [word for word in words.values() if word["cloze"] >= 0.5]
    predictable_rows = [row for row in known if row["predictable"]]
    assert (len(predictable_words), len(predictable_rows)) == (467, 9340) and printed_text(notebook, "predictable-code") == "467 9340\n"
    assert "Pojawi się `467 9340`." in text(notebook, "predictable-groups")
    interpretation = text(notebook, "predictable-interpretation")
    assert polish(100 * 467 / 2688, 1) == "17,4" == polish(100 * 9340 / 53700, 1)
    assert "Przewidywalnych jest 467 z 2688 słów, czyli 17,4% słów, i 9340 z 53 700 zdarzeń czytania, czyli 17,4% czytań." in interpretation
    assert "`NaN >= 0.5` daje `False`" in text(notebook, "predictable-groups") and not (math.nan >= 0.5)


def test_lab07_skips_by_group(known, notebook):
    skip = {group: proportion([row for row in known if row["predictable"] == group]) for group in [False, True]}
    lines = shown(notebook, "skip-by-group-code").splitlines()
    assert lines[0] == "predictable" and lines[-1] == "Name: skipped, dtype: float64"
    assert [line.split() for line in lines[1:-1]] == [["False", f"{skip[False]:.6f}"], ["True", f"{skip[True]:.6f}"]]
    interpretation = text(notebook, "skip-by-group-interpretation")
    assert (polish(skip[True], 3), polish(skip[False], 3)) == ("0,552", "0,370")
    assert "Słowa przewidywalne zostały pominięte w ok. 55% czytań (0,552), a pozostałe — w ok. 37% (0,370)." in interpretation
    assert "w 55% wobec 37% zdarzeń czytania" in text(notebook, "summary")


def test_lab07_skipped_words_with_a_first_fixation(known, notebook):
    missing = sum(row["first_fixation_ms"] is None for row in known)
    skipped = [row for row in known if row["skipped"] == 1]
    with_time = sum(row["first_fixation_ms"] is not None for row in skipped)
    assert (missing, len(skipped), with_time) == (15466, 21572, 6106) and len(skipped) - with_time == missing
    assert printed_text(notebook, "eye-tracker-data-code") == "15466\n(21572, 9) 6106\n"
    assert "Pojawi się `15466`, a pod nim `(21572, 9) 6106`." in text(notebook, "eye-tracker-data")
    interpretation = text(notebook, "eye-tracker-data-interpretation")
    assert "Wśród 21 572 wierszy z pominięciem 6106 ma jednak ten czas, a 21 572 − 6106 = 15 466" in interpretation
    assert "- w 6106 pominiętych czytaniach pierwsza fiksacja zapisana w danych nastąpiła po powrocie wzroku" in interpretation
    assert "- w 15 466 wierszach w udostępnionych danych nie ma żadnej fiksacji na słowie." in interpretation


def test_lab07_word_length_as_a_confounder(words, known, notebook):
    predictable = [word["word_length"] for word in words.values() if word["cloze"] >= 0.5]
    others = [word["word_length"] for word in words.values() if word["cloze"] < 0.5]
    assert len(predictable) + len(others) == len(words)
    printed = printed_text(notebook, "length-groups-code").split()
    assert float(printed[0]) == pytest.approx(statistics.mean(predictable)) and float(printed[1]) == pytest.approx(statistics.mean(others))
    assert (polish(statistics.mean(predictable), 2), polish(statistics.mean(others), 2)) == ("3,50", "5,03")
    assert "Pojawią się liczby bliskie 3,50 i 5,03." in text(notebook, "confounding-variable")
    interpretation = text(notebook, "length-groups-interpretation")
    assert "Słowa przewidywalne mają średnio 3,5 litery, a pozostałe — 5,0 litery." in interpretation
    r = statistics.correlation([word["cloze"] for word in words.values()], [word["word_length"] for word in words.values()])
    assert polish(r, 2) == "−0,32" and "wynosi w tabeli `words` ok. −0,32" in interpretation

    by_length = {length: proportion([row for row in known if row["word_length"] == length]) for length in range(1, 16)}
    lines = shown(notebook, "skip-by-length-code").splitlines()
    assert lines[0] == "word_length" and lines[-1] == "Name: skipped, dtype: float64"
    assert [line.split() for line in lines[1:-1]] == [[f"{length:.1f}", f"{value:.6f}"] for length, value in by_length.items()]
    values = list(by_length.values())
    decreasing = [length + 1 for length, (a, b) in enumerate(zip(values, values[1:]), start=1) if not a > b]
    assert decreasing == [14] and by_length[13] == by_length[14]
    assert "Z wyjątkiem słów 13- i 14-literowych proporcja pominięć maleje wraz z długością słowa" in text(notebook, "skip-by-length-interpretation")
    assert [round(100 * by_length[length]) for length in [1, 4, 10]] == [77, 39, 9]
    assert "słowa jednoliterowe zostały pominięte w 77% czytań, czteroliterowe — w 39%, a dziesięcioliterowe — w 9%" in text(notebook, "skip-by-length-interpretation")


def test_lab07_summary_and_limits(notebook):
    assert "Jest to [opis danych](../lab01/lab01.ipynb#cell-id=observation-vs-conclusion) dla 20 osób i 55 tekstów." in text(notebook, "summary")
    cannot = text(notebook, "cannot-conclude")
    assert "Teksty czytały 84 osoby z jednej amerykańskiej uczelni" in cannot and "a analizujemy 20 z nich; dla pozostałych liczby byłyby nieco inne" in cannot
    assert "**Czy przewidywalność powoduje pomijanie słów i krótsze fiksacje.**" in cannot


def test_lab07_checks_are_for_tasks_b1_and_b3():
    notebook = read(LAB07)
    checks = checks_in(notebook)
    assert [arguments["task"] for arguments in checks.values()] == ["B1", "B3"]
    for arguments in checks.values():
        assert text(notebook, arguments["value"].replace("_", "-")) == f"{arguments['value']} = None"
    assert [arguments["tolerance"] for arguments in checks.values()] == [0, 0.005]
    part_b = text(notebook, "part-b")
    assert "W B1 tolerancja wynosi 0" in part_b and "W B3 wynosi 0,005" in part_b
    assert "zadań B1 i B3" in text(notebook, "check-function-intro")
    assert [cell.id for cell in notebook.cells if cell.cell_type == "code" and cell.source.startswith("# Histogram")] == ["ffd-histogram"]
    assert text(notebook, "ffd-measure").startswith("#") and "\n" not in text(notebook, "ffd-measure")


def test_lab07_task_b1_inner_join(words, fixations, known, part_a):
    notebook = read(LAB07)
    b1 = next(arguments for arguments in checks_in(notebook).values() if arguments["task"] == "B1")
    inner_by_hand = sum(row["word_id"] in words for row in fixations)
    assert b1["expected"] == inner_by_hand == len(known) == 53700
    for mistake in [len(fixations), 1160, 8, PARTICIPANTS * len(words)]:
        assert abs(mistake - b1["expected"]) > b1["tolerance"], mistake
    hint = "Przy how równym left wynik ma tyle wierszy co fixations, 1160 to liczba braków cloze, a druga liczba z shape to liczba kolumn."
    assert hint in b1["hint"]

    namespace = dict(part_a)
    [code] = hint_code(text(notebook, "task-inner-join"), "Wskazówka 3")
    assert run_hint(code, namespace) == "(53700, 8)\n"
    columns = ["participant", "word_id", "skipped"]
    assert namespace["inner"][columns].values.tolist() == part_a["known"][columns].values.tolist(), "inner and known keep the same rows"
    answer = text(notebook, "b1-model-answer")
    assert "Tabela `inner` ma 53 700 wierszy, czyli 54 860 − 1160." in answer
    assert all(row["cloze"] for row in csv_rows("words.csv")) and "w tabeli `words` żadnemu słowu nie brakuje `cloze`" in answer


def test_lab07_task_b2_first_fixation(known, part_a):
    notebook = read(LAB07)
    task = text(notebook, "task-first-fixation")
    timed = [row for row in known if row["first_fixation_ms"] is not None]
    groups = {group: [row for row in timed if row["predictable"] == group] for group in [True, False]}
    everything = {group: sum(row["predictable"] == group for row in known) for group in [True, False]}
    assert (len(timed), len(groups[True]), len(groups[False])) == (38234, 5166, 33068)
    assert (everything[True], everything[False]) == (9340, 44360)
    assert "w 38 234 z 53 700 zdarzeń czytania, w tym w 5166 z 9340 dla słów przewidywalnych i w 33 068 z 44 360 dla pozostałych" in task
    distinct = {group: len({row["word_id"] for row in rows}) for group, rows in groups.items()}
    people = {group: len({row["participant"] for row in rows}) for group, rows in groups.items()}
    assert distinct == {True: 467, False: 2216} and people == {True: PARTICIPANTS, False: PARTICIPANTS}
    assert "dotyczą 467 różnych słów przewidywalnych i 2216 pozostałych, czytanych przez tych samych 20 osób" in task
    steps = task.split("<details>")[0]
    assert "1. W pierwszej komórce poniżej wczytaj matplotlib" in steps and "`import matplotlib.pyplot as plt`" in steps
    second = task.split("<summary>Wskazówka 2</summary>")[1].split("</details>")[0]
    assert "median" not in second and "wybraną miarę w grupach" in second, "the hint does not suggest a measure"

    times = {group: [row["first_fixation_ms"] for row in rows] for group, rows in groups.items()}
    all_times = [row["first_fixation_ms"] for row in timed]
    means = {group: statistics.mean(values) for group, values in times.items()}
    medians = {group: statistics.median(values) for group, values in times.items()}
    assert (polish(means[True], 1), polish(means[False], 1)) == ("200,3", "210,8") and (medians[True], medians[False]) == (183, 196)
    answer = text(notebook, "ffd-model-answer")
    assert "Średnia wynosi 200,3 ms dla słów przewidywalnych i 210,8 ms dla pozostałych, a mediana — 183 ms i 196 ms." in answer
    assert "Dlatego wybieram medianę: 183 ms dla słów przewidywalnych i 196 ms dla pozostałych" in answer
    assert medians[False] - medians[True] == 13
    assert 10 <= means[False] - means[True] < 11 and "mediany różnią się o 13 ms, a średnie o ok. 10 ms" in answer
    shares = {group: len(groups[group]) / everything[group] for group in [True, False]}
    assert (round(100 * shares[True]), round(100 * shares[False])) == (55, 75)
    assert "tylko czytań z fiksacją, których wśród słów przewidywalnych jest mniej (55% wobec 75%)" in answer
    assert (min(all_times), max(all_times)) == (81, 796) and "Wartości leżą między 81 a 796 ms." in answer
    center = statistics.mean(all_times)
    third = sum((value - center) ** 3 for value in all_times)
    assert center > statistics.median(all_times) and third > 0, "the distribution is skewed to the right"
    assert sum(150 <= value <= 250 for value in all_times) / len(all_times) > 0.5
    assert "większość czasów leży między ok. 150 a 250 ms" in answer
    bars = Counter(value // 20 for value in all_times)
    tallest = max(bars, key=bars.get)
    assert (20 * tallest, 20 * tallest + 20) == (160, 180) and "wypada przy 160–180 ms" in answer

    namespace = dict(part_a)
    histogram, measures = hint_code(task, "Wskazówka 3")
    import matplotlib.pyplot as plt

    assert run_hint(histogram, namespace) == "81.0 796.0\n"
    axes = plt.gca()
    heights = [patch.get_height() for patch in axes.patches]
    assert len(heights) == 40 and sum(heights) == len(all_times), "the range of the hint shows every value"
    assert axes.get_xlabel() == "Czas pierwszej fiksacji [ms]" and axes.get_ylabel() == "Liczba zdarzeń czytania"
    assert "(20 osób)" in axes.get_title()
    plt.close("all")
    printed = run_hint(measures, namespace).splitlines()
    assert [line.split()[0] for line in printed if line.split()[:1] in (["False"], ["True"])] == ["False", "True", "False", "True"]
    values = [float(line.split()[1]) for line in printed if line.split()[:1] in (["False"], ["True"])]
    assert values == pytest.approx([means[False], means[True], medians[False], medians[True]])


def test_lab07_task_b3_four_letter_words(known, part_a):
    notebook = read(LAB07)
    b3 = next(arguments for arguments in checks_in(notebook).values() if arguments["task"] == "B3")
    four = [row for row in known if row["word_length"] == 4]
    groups = {group: [row for row in four if row["predictable"] == group] for group in [True, False]}
    skip = {group: proportion(rows) for group, rows in groups.items()}
    assert abs(b3["expected"] - skip[True]) < b3["tolerance"] / 10
    for accepted in [round(skip[True], 2), round(skip[True], 3)]:
        assert abs(accepted - b3["expected"]) <= b3["tolerance"], accepted
    everything = {group: proportion([row for row in known if row["predictable"] == group]) for group in [True, False]}
    for mistake in [everything[True], skip[False], proportion(four), skip[True] - skip[False]]:
        assert abs(mistake - b3["expected"]) > b3["tolerance"], mistake
    assert (round(everything[True], 2), round(skip[False], 2), round(proportion(four), 2)) == (0.55, 0.38, 0.39)
    assert "Ok. 0,55 to wynik bez wyboru długości, ok. 0,38 to grupa False, a ok. 0,39 to wszystkie słowa czteroliterowe razem." in b3["hint"]

    namespace = dict(part_a)
    [code] = hint_code(text(notebook, "task-four-letters"), "Wskazówka 3")
    printed = run_hint(code, namespace)
    assert printed.startswith(f"({len(four)}, 9)\n") and namespace["b3_skip"] == pytest.approx(skip[True])

    answer = text(notebook, "b3-model-answer")
    assert (polish(skip[True], 3), polish(skip[False], 3)) == ("0,469", "0,380")
    assert "proporcja pominięć wynosi ok. 0,469 dla słów przewidywalnych i 0,380 dla pozostałych" in answer
    assert polish(skip[True] - skip[False], 2) == "0,09" and polish(everything[True] - everything[False], 2) == "0,18"
    assert "(0,47 wobec 0,38, czyli ok. 0,09)" in answer and "(0,55 wobec 0,37, czyli ok. 0,18)" in answer
    distinct = len({row["word_id"] for row in groups[True]})
    people = len({row["participant"] for row in groups[True]})
    assert (len(groups[True]), distinct, people) == (1340, 67, PARTICIPANTS)
    assert "Grupa słów przewidywalnych to 1340 zdarzeń czytania, ale nie 1340 niezależnych obserwacji, tylko 67 różnych słów" in answer
    causal = text(notebook, "causal-claim-answer")
    assert "jest mniejsza niż w całym analizowanym zbiorze (ok. 0,09 wobec 0,18), ale nie znika" in causal


def test_lab07_part_c_answers_match_the_data(known):
    notebook = read(LAB07)
    answers = text(notebook, "reading-questions")
    everything = {group: proportion([row for row in known if row["predictable"] == group]) for group in [True, False]}
    difference = everything[True] - everything[False]
    found = {}
    for length in [3, 5]:
        rows = [row for row in known if row["word_length"] == length]
        groups = {group: [row for row in rows if row["predictable"] == group] for group in [True, False]}
        found[length] = (
            proportion(groups[True]),
            proportion(groups[False]),
            len({row["word_id"] for row in groups[True]}),
            len({row["word_id"] for row in groups[False]}),
        )
        assert abs(found[length][0] - found[length][1]) < difference
    three, five = found[3], found[5]
    assert (polish(three[0], 3), polish(three[1], 3), three[2], three[3]) == ("0,577", "0,576", 149, 396)
    assert "proporcja pominięć wynosi 0,577 dla słów przewidywalnych i 0,576 dla pozostałych, więc różnicy prawie nie ma (149 i 396 różnych słów)" in answers
    assert (polish(five[0], 3), polish(five[1], 3), polish(five[0] - five[1], 2), five[2], five[3]) == ("0,335", "0,289", "0,05", 30, 270)
    assert "wynosi 0,335 i 0,289, czyli różnica to ok. 0,05 (30 i 270 różnych słów)" in answers
    four = [row for row in known if row["word_length"] == 4]
    four_difference = proportion([row for row in four if row["predictable"]]) - proportion([row for row in four if not row["predictable"]])
    assert polish(four_difference, 2) == "0,09" and "(30 i 270 różnych słów), a wśród czteroliterowych — ok. 0,09" in answers
    assert "1. Nie. Wśród słów trzyliterowych" in answers and "jest taka sama jak wśród słów czteroliterowych?" in answers
    assert "mniejsza niż 0,18 w całym analizowanym zbiorze" in answers

    people = {person: proportion([row for row in known if row["participant"] == person]) for person in range(1, 21)}
    lowest, highest = min(people, key=people.get), max(people, key=people.get)
    assert (lowest, polish(people[lowest], 2), highest, polish(people[highest], 2)) == (18, "0,27", 16, "0,56")
    assert "Najniższą proporcję ma osoba nr 18 (ok. 0,27), a najwyższą osoba nr 16 (ok. 0,56)." in answers
    assert polish(people[highest] - people[lowest], 2) == "0,29" and people[highest] - people[lowest] > difference
    assert "Czy różnica między nimi jest większa niż różnica 0,18 między słowami przewidywalnymi a pozostałymi?" in answers
    assert "Różnica między nimi, ok. 0,29, jest większa niż 0,18, ale jest to różnica między dwiema skrajnymi osobami" in answers
