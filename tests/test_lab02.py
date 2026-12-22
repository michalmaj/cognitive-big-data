"""Facts of Lab02, computed independently from the data file.

Numbers and examples stated in the text match the data and what the code
computes; the histogram has one bar per value, centred on it; the expected
results of the tasks follow from the data; the tolerance of task B3 is as
small as the text says it must be.
"""

import re
import statistics

import pandas as pd
import pytest

from notebook_tools import LAB02, LABS, cell_by_id, checks_in, executed, printed_text, read

DATA = LABS / "lab02" / "data" / "drm.csv"


def polish(number, decimals):
    return f"{number:.{decimals}f}".replace(".", ",")


@pytest.fixture(scope="module")
def table():
    return pd.read_csv(DATA)


@pytest.fixture(scope="module")
def notebook():
    return executed(LAB02)


def text(notebook, cell_id):
    return cell_by_id(notebook, cell_id).source


def test_lab02_data_description_matches_the_data(table, notebook):
    description = text(notebook, "data-description")
    assert f"Autorzy uwzględnili w analizach wyniki {len(table)} osób" in description
    assert f"Tabela ma {len(table)} wierszy i {len(table.columns)} kolumny" in description
    for column in table.columns:
        assert f"`{column}`" in description
    assert f"od {table['person'].min()} do {table['person'].max()}" in description
    for column in ["lures_recalled", "studied_recalled"]:
        assert f"od {table[column].min()} do {table[column].max()}" in description, column
    groups = table["group"].value_counts()
    for group in ["immediate_am", "immediate_pm"]:
        assert f"`{group}` — test zaraz po obejrzeniu list, " in description
        assert f"({groups[group]} osoby)" in description
    for group in ["sleep", "wake"]:
        assert f"({groups[group]} osób)" in description
    assert "20 list po 8 angielskich słów, czyli 160 słów" in description and 20 * 8 == 160
    assert (table["studied_recalled"] < 20).mean() > 0.5, "the text says most people wrote fewer than 20 words"
    assert table.notna().all().all(), "the text says the table has no empty fields"


def test_lab02_part_a_numbers_match_the_data(table, notebook):
    lures = table["lures_recalled"]
    people = len(table)

    assert printed_text(notebook, "min-max-code") == f"{lures.min()} {lures.max()}\n"
    assert f"Pojawi się `{lures.min()} {lures.max()}`." in text(notebook, "min-max")
    assert f"to {lures.max()} z 20" in text(notebook, "min-max-interpretation")

    mean = lures.mean()
    assert float(printed_text(notebook, "lures-mean-code")) == pytest.approx(mean, abs=1e-12)
    assert polish(mean, 2) == "2,58"
    for cell_id in ["lures-mean-intro", "lures-mean-interpretation", "median-definition", "median-interpretation", "summary"]:
        assert "2,58" in text(notebook, cell_id), cell_id

    median = lures.median()
    assert median == statistics.median(lures) == 2
    assert printed_text(notebook, "median-code") == f"{median}\n"
    ordered = sorted(lures)
    assert people % 2 == 0 and ordered[people // 2 - 1] == ordered[people // 2] == median
    assert f"wartości {people // 2}. i {people // 2 + 1}.: przed pierwszą z nich i za drugą jest po {people // 2 - 1} wartości" in text(
        notebook, "median-definition"
    )
    assert median < mean

    with_lure = int((lures > 0).sum())
    assert printed_text(notebook, "proportion-code") == f"{with_lure} {with_lure / people}\n"
    proportion = text(notebook, "proportion-interpretation")
    assert f"{with_lure} z {people} osób" in proportion
    assert f"ok. {polish(with_lure / people, 3)}, czyli ok. {polish(100 * with_lure / people, 1)}%" in proportion
    without = int((lures == 0).sum())
    assert f"{people} − {with_lure} = {without} osób" in proportion
    assert 0.85 < with_lure / people < 0.9, "the text says almost 9 in 10 people"
    assert f"{with_lure} z {people} osób, czyli ok. {polish(100 * with_lure / people, 1)}%" in text(notebook, "summary")

    lure_proportion = lures / 20
    assert printed_text(notebook, "lure-proportion-code") == f"{lure_proportion.mean()} {lure_proportion.median()}\n"
    interpretation = text(notebook, "lure-proportion-interpretation")
    assert f"ok. {polish(lure_proportion.mean(), 3)}, czyli ok. {polish(100 * lure_proportion.mean(), 1)}%" in interpretation
    assert f"wynosi {polish(lure_proportion.median(), 2)}" in interpretation
    assert f"ok. {polish(100 * lure_proportion.mean(), 1)}% przynęt" in text(notebook, "summary")

    summary = text(notebook, "summary")
    assert f"wynikami {people} osób" in summary
    assert f"od {lures.min()} do {lures.max()} z 20" in summary
    assert f"a mediana — {median:g}" in summary


def test_lab02_histogram_answers_match_the_data(table, notebook):
    lures = table["lures_recalled"]
    counts = lures.value_counts()
    answer = text(notebook, "histogram-question")
    assert counts.idxmax() == 1
    assert f"słupek nad wartością {counts.idxmax()}: jedną przynętę zapisało {counts.max()} osób" in answer
    assert f"Żadnej przynęty nie zapisało {counts[0]} osób" in answer
    low = counts[0] + counts[1] + counts[2]
    assert f"Od 0 do 2 przynęt zapisało {low} osób ({counts[0]} + {counts[1]} + {counts[2]}), a więcej niż 2 — {len(lures) - low} osób" in answer
    assert f"{(lures >= 8).sum()} osób zapisało 8 przynęt albo więcej" in answer
    smaller = lures[lures < 8]
    assert smaller.mean() > smaller.median() == lures.median()
    assert f"bez {(lures >= 8).sum()} osób, które zapisały 8 przynęt albo więcej, średnia wyniosłaby ok. {polish(smaller.mean(), 2)}, a mediana nadal {lures.median():g}" in text(
        notebook, "median-interpretation"
    )
    median = lures.median()
    assert f"różnią się od niej najwyżej o {median - lures.min():g} ({lures.min()} przynęt), a wartości większe — nawet o {lures.max() - median:g} ({lures.max()} przynęt)" in text(
        notebook, "median-interpretation"
    )
    assert sorted(set(lures[lures < median])) == [0, 1], "the text says there are only two bars left of the median"
    assert set(range(12, 15)).isdisjoint(set(lures)), "the text says nobody wrote 12, 13 or 14 lures"
    assert "Nad wartościami 12, 13 i 14 nie będzie słupków" in text(notebook, "histogram-code-intro")


def test_lab02_histogram_has_one_bar_per_value_centred_on_it(table):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    source = text(read(LAB02), "histogram-code")
    namespace = {"drm": table}
    exec(source.replace("plt.show()", ""), namespace)
    bars = plt.gca().patches
    centres = [bar.get_x() + bar.get_width() / 2 for bar in bars]
    heights = [bar.get_height() for bar in bars]
    plt.close("all")
    assert centres == pytest.approx(list(range(16)))
    assert [bar.get_width() for bar in bars] == pytest.approx([1.0] * 16)
    assert heights == list(table["lures_recalled"].value_counts().reindex(range(16), fill_value=0))
    assert sum(heights) == len(table)

    # Without bins and range, the first of 10 bars would hold both 0 and 1, as the text says.
    default_counts, default_edges = np.histogram(table["lures_recalled"], bins=10)
    assert default_edges[1] == pytest.approx(1.5)
    assert default_counts[0] == ((table["lures_recalled"] == 0) | (table["lures_recalled"] == 1)).sum()
    assert "10 przedziałów o szerokości 1,5" in text(read(LAB02), "histogram-code-intro")
    assert any("image/png" in output.get("data", {}) for output in cell_by_id(executed(LAB02), "histogram-code").outputs)


def test_lab02_worked_examples_are_correct():
    notebook = read(LAB02)
    histogram = text(notebook, "histogram-basics")
    example = [0, 1, 1, 2, 4]
    rows = re.findall(r"^\| od (−?[\d,]+) do ([\d,]+) \| (\d+) \| (\d+) os", histogram, flags=re.MULTILINE)
    parsed = [(float(low.replace("−", "-").replace(",", ".")), float(high.replace(",", ".")), int(value), int(height)) for low, high, value, height in rows]
    assert parsed == [(value - 0.5, value + 0.5, value, example.count(value)) for value in range(5)]
    assert "1 + 2 + 1 + 0 + 1 = 5" in histogram and sum(example.count(v) for v in range(5)) == len(example)

    median = text(notebook, "median-definition")
    assert statistics.median([12, 15, 21]) == 15 and statistics.mean([12, 15, 21]) == 16
    assert statistics.median([12, 15, 51]) == 15 and statistics.mean([12, 15, 51]) == 26
    assert statistics.median([21, 12, 15]) == 15
    assert statistics.median([12, 15, 21, 30]) == 18
    assert "$(15 + 21) / 2 = 18$ s" in median

    proportion = text(notebook, "proportion-definition")
    assert 3 / 4 == 0.75 and 30 / 50 == 0.6 and 50 / 100 == 0.5
    assert "$3 / 4 = 0{,}75$" in proportion

    two_proportions = text(notebook, "lure-proportion-intro")
    lures = [0, 1, 5]
    assert sum(value > 0 for value in lures) / len(lures) == pytest.approx(0.67, abs=0.005)
    assert statistics.mean(value / 20 for value in lures) == pytest.approx(0.10)
    assert "$(0 + 0{,}05 + 0{,}25) / 3 = 0{,}10$" in two_proportions

    six = [0, 1, 1, 2, 4, 9]
    comment = text(notebook, "six-people-median-comment")
    assert f"Mediana wynosi {polish(statistics.median(six), 1)}" in comment
    assert f"= {sum(six)} / 6 \\approx {polish(statistics.mean(six), 2).replace(',', '{,}')}$" in comment
    five = six[:-1]
    assert statistics.mean(five) > statistics.median(five)
    assert f"średnia pozostałych pięciu liczb, {polish(statistics.mean(five), 1)}, byłaby większa od ich mediany, {statistics.median(five):g}" in comment


def test_lab02_demonstration_list_does_not_contain_the_lure():
    demo = text(read(LAB02), "drm-demo")
    shown = demo.split("<summary>Pokaż listę</summary>")[1].split("</details>")[0]
    words = [word.strip() for word in shown.strip().split(",")]
    assert words == ["gorący", "śnieg", "ciepły", "zima", "lód", "mokry", "mroźny", "chłodny"]
    assert "zimny" not in words
    assert "hot, snow, warm, winter, ice, wet, frigid, chilly" in text(read(LAB02), "data-description")


def test_lab02_sample_selection_numbers_add_up(table):
    selection = text(read(LAB02), "sample-selection")
    assert f"534 − 46 = {len(table)}" in selection and 534 - 46 == len(table)
    for number in ["2296 osób", "1940 osób", "904 osoby", "534 osoby", "46 osób"]:
        assert number in selection


def test_lab02_checks_are_for_tasks_b1_b2_and_b3():
    notebook = read(LAB02)
    checks = checks_in(notebook)
    assert [arguments["task"] for arguments in checks.values()] == ["B1", "B2", "B3"]
    for arguments in checks.values():
        assert text(notebook, arguments["value"].replace("_", "-")) == f"{arguments['value']} = None"
    assert "zadań B1, B2 i B3" in text(notebook, "check-function-intro")


def test_lab02_expected_results_follow_from_the_tasks(table):
    notebook = read(LAB02)
    checks = {arguments["task"]: arguments for arguments in checks_in(notebook).values()}

    six = [0, 1, 1, 2, 4, 9]
    assert "Sześć osób zapisało 0, 1, 1, 2, 4 i 9 przynęt." in text(notebook, "task-six-people-median")
    assert six == sorted(six)
    assert checks["B1"]["expected"] == statistics.median(six) == (1 + 2) / 2

    assert checks["B2"]["expected"] == table["studied_recalled"].median() == statistics.median(table["studied_recalled"])

    studied_proportion = table["studied_recalled"] / 160
    b3 = checks["B3"]
    assert abs(b3["expected"] - studied_proportion.mean()) < b3["tolerance"] / 10
    lure_proportion_mean = (table["lures_recalled"] / 20).mean()
    # The text says a tolerance of 0.01 would accept the mean lure proportion; 0.001 does not.
    assert abs(lure_proportion_mean - b3["expected"]) < 0.01
    assert abs(lure_proportion_mean - b3["expected"]) > b3["tolerance"]
    assert f"(ok. {polish(lure_proportion_mean, 3)})" in text(notebook, "studied-proportion-mean-check-intro")
    for mistake in [(table["studied_recalled"] / 20).mean(), studied_proportion.median(), table["studied_recalled"].mean()]:
        assert abs(mistake - b3["expected"]) > b3["tolerance"], mistake
    assert "Tolerancja wynosi tu 0,001" in text(notebook, "studied-proportion-mean-check-intro") and b3["tolerance"] == 0.001

    for task in ["B1", "B2"]:
        assert checks[task]["tolerance"] == 0.01
    for arguments in checks.values():
        assert arguments["hint"]


def test_lab02_b4_answer_and_part_c_numbers_match_the_data(table):
    notebook = read(LAB02)
    answer = text(notebook, "comparison-interpretation")
    lure_proportion = (table["lures_recalled"] / 20).mean()
    studied_proportion = (table["studied_recalled"] / 160).mean()
    assert f"ok. {polish(100 * lure_proportion, 1)}% z 20 przynęt i ok. {polish(100 * studied_proportion, 1)}% ze 160 słów" in answer
    assert f"Obie liczby dotyczą {len(table)} osób" in answer
    assert 3 / 20 == 0.15 and 0.01 < 3 / 160 < 0.02
    assert "3 przynęty to 15% wszystkich przynęt, a 3 słowa z list — niecałe 2% wszystkich słów z list" in answer
    task = text(notebook, "task-comparison")
    assert f"(ok. {polish(lure_proportion, 3)}," in task
    assert f"(wynik zadania B3, ok. {polish(studied_proportion, 3)})" in task

    questions = text(notebook, "drm-questions")
    means = table.groupby("group")["lures_recalled"].mean()
    assert f"ok. {polish(means['sleep'], 2)} przynęty w grupie `sleep` i ok. {polish(means['wake'], 2)} przynęty w grupie `wake`" in questions
    assert f"różnica ok. {polish(means['sleep'] - means['wake'], 1)} przynęty" in questions

    lure_by_person = table["lures_recalled"] / 20
    studied_by_person = table["studied_recalled"] / 160
    greater = int((lure_by_person > studied_by_person).sum())
    smaller = int((lure_by_person < studied_by_person).sum())
    equal = int((lure_by_person == studied_by_person).sum())
    assert greater + smaller + equal == len(table)
    assert f"u {greater} osób, a mniejsza — u {smaller} osób. U {equal} osób obie proporcje były równe, dlatego {greater} + {smaller} = {greater + smaller}, a nie {len(table)}" in questions


def test_lab02_sample_selection_exercise_numbers_match_the_source_stages(table):
    exercise = text(read(LAB02), "sample-selection-task")
    assert f"904 − 534 = {904 - 534} osób, a 46 spośród tych" in exercise
    assert 534 - 46 == len(table)
    assert "prawie 9 na 10 osób" in exercise and 0.85 < (table["lures_recalled"] > 0).mean() < 0.9


def test_lab02_histogram_tick_labels_are_every_two_values(table):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    namespace = {"drm": table}
    exec(text(read(LAB02), "histogram-code").replace("plt.show()", ""), namespace)
    ticks = [tick for tick in plt.gca().get_xticks() if -0.5 <= tick <= 15.5]
    plt.close("all")
    assert ticks == list(range(0, 16, 2)), ticks
    assert "Podpisy na osi x matplotlib umieści co 2" in text(read(LAB02), "histogram-code-intro")
