"""Facts of Lab05, computed independently from the data file.

Numbers stated in the text match the data and what the code prints; the
groups, their labels and their sizes are the ones the text describes; the
quantiles are computed both by the rule the text states (position
1 + (n - 1) * p, with interpolation) and by pandas; the plots have the lines,
styles and axes the text describes; the expected results of the tasks follow
from the data, and the tolerances reject the mistakes the hints name.
"""

import math
import statistics

import pandas as pd
import pytest

from notebook_tools import LAB05, LABS, cell_by_id, checks_in, executed, printed_text, read

DATA = LABS / "lab05" / "data" / "children.csv"
WORDS = 670
AGES = list(range(18, 37))


def polish(number, decimals):
    return f"{number:.{decimals}f}".replace(".", ",")


def quantile(values, p):
    """The rule of the text, written out without pandas: position 1 + (n - 1) * p, counted from 1."""
    ordered = sorted(values)
    position = 1 + (len(ordered) - 1) * p
    below = math.floor(position)
    if below == len(ordered):
        return float(ordered[-1])
    return ordered[below - 1] + (position - below) * (ordered[below] - ordered[below - 1])


@pytest.fixture(scope="module")
def table():
    return pd.read_csv(DATA)


@pytest.fixture(scope="module")
def by_age(table):
    """Words of the children of each age, as plain lists, without groupby."""
    return {age: list(table.loc[table["age"] == age, "words"]) for age in AGES}


@pytest.fixture(scope="module")
def notebook():
    return executed(LAB05)


def text(notebook, cell_id):
    return cell_by_id(notebook, cell_id).source


def shown(notebook, cell_id):
    return "".join(output["data"]["text/plain"] for output in cell_by_id(notebook, cell_id).outputs if "data" in output)


def drawn(cell_id, namespace):
    """Run a plotting cell of Part A without showing the plot; return the axes."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.close("all")
    exec(text(read(LAB05), cell_id).replace("plt.show()", ""), {"plt": plt, "pd": pd, **namespace})
    return plt.gca()


def lines_of(axes):
    return [(list(line.get_xdata()), list(line.get_ydata()), line.get_linestyle(), line.get_label()) for line in axes.get_lines()]


def test_lab05_data_description_matches_the_data(table, notebook):
    description = text(notebook, "data-description")
    assert list(table.columns) == ["age", "sex", "birth_order", "words"]
    assert f"Tabela ma {len(table)} wierszy i {len(table.columns)} kolumny" in description
    assert sorted(table["age"].unique()) == AGES and table["age"].dtype.kind == "i"
    assert "liczby całkowite od 18 do 36" in description
    sex = table["sex"].value_counts()
    assert set(sex.index) == {"female", "male"}
    assert f"`female` ({sex['female']} dzieci), `male` ({sex['male']})" in description
    order = table["birth_order"].value_counts()
    assert set(order.index) == {"first", "second", "third_or_later"}
    missing = table["birth_order"].isna().sum()
    assert missing == 10
    assert f"`first` ({order['first']}), `second` ({order['second']}), `third_or_later` ({order['third_or_later']}); brak u {missing} dzieci" in description
    assert f"U {missing} dzieci w pliku nie ma kolejności urodzenia." in description
    assert table.drop(columns="birth_order").notna().all().all() and "W pozostałych kolumnach braków nie ma." in description
    assert table["words"].dtype.kind == "i" and table["words"].min() == 0 and table["words"].max() == WORDS
    assert f"liczby całkowite od 0 do {WORDS}" in description
    assert not table["age"].is_monotonic_increasing and "a nie według wieku" in description
    assert "2297 z 2586 formularzy" in description and "a 289 — jako spoza niej" in description
    assert 2297 + 289 == len(table)
    per_month = table[table["birth_order"] == "third_or_later"].groupby("age").size()
    assert len(per_month) == 19 and (per_month.min(), per_month.max()) == (8, 28)
    assert "nawet połączona kategoria liczy w jednym miesiącu wieku od 8 do 28 dzieci" in description
    assert table["age"].nunique() == 19 and "takich grup jest 19" in text(notebook, "title")
    assert f"na którym lista liczy {WORDS} słów" in text(notebook, "cdi-inventory")


def test_lab05_table_and_one_age_match_the_data(table, by_age, notebook):
    shown_table = cell_by_id(notebook, "read-data-code").outputs[0]["data"]["text/html"]
    assert f"{len(table)} rows × {len(table.columns)} columns" in shown_table
    description = text(notebook, "table-description")
    assert f"`{len(table)} rows × {len(table.columns)} columns`" in description
    first = table.iloc[0]
    assert (first["age"], first["sex"], first["birth_order"], first["words"]) == (30, "female", "third_or_later", 658)
    assert "dziewczynka w wieku 30 miesięcy, urodzona jako trzecie albo kolejne dziecko, która według rodzica mówi 658 słów" in description
    assert list(table["age"].iloc[1:5]) == [25, 32, 20, 25] and "25, 32, 20, 25 miesięcy" in description
    assert f"od 0 do {len(table) - 1}" in description
    assert table.head().notna().all().all() and table.tail().notna().all().all(), "no NaN in the rows shown"

    words_24 = by_age[24]
    assert len(words_24) == 135 and statistics.median(words_24) == 150
    assert printed_text(notebook, "one-age-code") == "(135, 4)\n150.0\n"
    assert "Pojawi się `(135, 4)` i `150.0`." in text(notebook, "one-age")
    interpretation = text(notebook, "one-age-interpretation")
    assert len(words_24) % 2 == 1 and sorted(words_24)[67] == 150 and "na 68. miejscu" in interpretation
    assert "135 dzieci" in interpretation and "Mediana liczby słów wynosi 150" in interpretation


def test_lab05_groupby_object_has_no_numbers(notebook):
    printed = printed_text(notebook, "groupby-code")
    assert printed.startswith("<pandas.api.typing.SeriesGroupBy object at 0x") and printed.endswith(">\n")
    assert "`<pandas.api.typing.SeriesGroupBy object at`" in text(notebook, "groupby-definition")
    assert "`SeriesGroupBy`" in text(notebook, "groupby-object")


def test_lab05_medians_and_sizes_match_the_data(table, by_age, notebook):
    medians = {age: statistics.median(words) for age, words in by_age.items()}
    output = shown(notebook, "group-aggregation-code")
    lines = output.splitlines()
    assert lines[0] == "age" and lines[-1] == "Name: words, dtype: float64"
    assert [line.split() for line in lines[1:-1]] == [[str(age), f"{float(medians[age])}"] for age in AGES]
    assert len(AGES) == 19 and "Pojawi się 19 median" in text(notebook, "group-aggregation")
    result = text(notebook, "groupby-result")
    assert medians[30] == 501.5 and "jak 501,5 w wieku 30 miesięcy" in result
    assert AGES.index(24) == 6 and "grupa 24 jest siódma od góry" in result
    assert printed_text(notebook, "groupby-result-code") == f"{float(medians[24])}\n" == "150.0\n"

    sizes = {age: len(words) for age, words in by_age.items()}
    output = shown(notebook, "group-size-code").splitlines()
    assert output[0] == "age" and output[-1] == "Name: words, dtype: int64"
    assert [line.split() for line in output[1:-1]] == [[str(age), str(sizes[age])] for age in AGES]
    assert sum(sizes.values()) == len(table)
    smallest, largest = min(sizes, key=sizes.get), max(sizes, key=sizes.get)
    assert list(sizes.values()).count(sizes[smallest]) == 1 and list(sizes.values()).count(sizes[largest]) == 1
    answer = text(notebook, "group-size-answer")
    assert f"Najmniej dzieci, {sizes[smallest]}, jest w wieku {smallest} miesięcy, a najwięcej, {sizes[largest]}, w wieku {largest} miesięcy" in answer
    assert (smallest, sizes[smallest], largest, sizes[largest]) == (18, 103, 25, 158)
    assert min(sizes.values()) > 100 and "z ponad stu dzieci" in answer


def test_lab05_median_plot_and_its_declines(by_age, notebook):
    medians = pd.Series({age: statistics.median(words) for age, words in by_age.items()}, name="words")
    axes = drawn("median-plot-code", {"medians": medians})
    lines = lines_of(axes)
    ticks = list(axes.get_xticks())
    ylim, xlabel, ylabel, title = axes.get_ylim(), axes.get_xlabel(), axes.get_ylabel(), axes.get_title()
    import matplotlib.pyplot as plt

    plt.close("all")
    assert len(lines) == 1 and lines[0][0] == AGES and lines[0][1] == list(medians)
    assert ticks == AGES and ylim == (0, WORDS)
    assert (xlabel, ylabel) == ("Wiek [miesiące]", f"Mediana liczby słów (z {WORDS})")
    assert f"({sum(len(words) for words in by_age.values())} dzieci)" in title

    question = text(notebook, "median-plot-question")
    assert (medians[18], medians[36]) == (68, 602) and "od 68 słów w wieku 18 miesięcy do 602 w wieku 36 miesięcy" in question
    assert (medians[23], medians[24]) == (158, 150) and "mediana wynosi 158 słów, a w wieku 24 miesięcy — 150" in question
    declines = {age: medians[age - 1] - medians[age] for age in AGES[1:] if medians[age] < medians[age - 1]}
    assert list(declines) == [21, 24, 27, 28, 32, 36]
    assert "W sześciu miesiącach" in question and "w 21., 24., 27., 28., 32. i 36. miesiącu" in question
    assert max(declines.values()) == 14 and "najwyżej 14 słów" in question
    assert medians[36] - medians[18] == 534 and "534 słowa" in question
    equal = [age for age in AGES[1:] if medians[age] == medians[age - 1]]
    assert equal == [19] and medians[19] == 68 and "a w 19. miesiącu jest taka sama jak w 18. (68 słów)" in question


def test_lab05_quantile_examples_follow_the_rule(notebook):
    definition = text(notebook, "quantile-definition")
    eleven = [3, 5, 8, 10, 12, 15, 18, 21, 25, 30, 40]
    assert ", ".join(map(str, eleven)) in definition and eleven == sorted(eleven)
    for p, position, value in [(0.1, 2, 5), (0.5, 6, 15), (0.9, 10, 30)]:
        assert 1 + 10 * p == pytest.approx(position)
        assert quantile(eleven, p) == value == pd.Series(eleven).quantile(p)
        assert f"1 + 10 · {polish(p, 1)} = {position}" in definition
    assert sum(value < 5 for value in eleven) == 1 and sum(value > 30 for value in eleven) == 1
    assert "10. percentyl to 2. wartość, czyli 5" in definition and "90. percentyl to 10. wartość, 30" in definition

    times = [12, 15, 21]
    assert quantile(times, 0.25) == 13.5 == pd.Series(times).quantile(0.25)
    assert quantile(times, 0.1) == pytest.approx(12.6) and pd.Series(times).quantile(0.1) == pytest.approx(12.6)
    assert "1 + 2 · 0,25 = 1,5" in definition and "Wynosi więc 13,5 s" in definition
    assert "1 + 2 · 0,1 = 1,2" in definition and "12 + 0,2 · (15 − 12) = 12,6 s" in definition
    four = [12, 15, 21, 30]
    assert quantile(four, 0.5) == 18 == statistics.median(four) == pd.Series(four).quantile(0.5)
    assert "1 + 3 · 0,5 = 2,5" in definition and "wynosi 18 s" in definition
    assert printed_text(notebook, "quantile-code") == "13.5 12.6 15.0\n"
    intro = text(notebook, "quantile-code-intro")
    assert "Pojawi się `13.5 12.6 15.0`" in intro
    with pytest.raises(ValueError):
        pd.Series(times).quantile(10)
    assert "`quantile(10)` dałoby błąd `ValueError`" in intro


def test_lab05_percentiles_at_24_months(by_age, notebook):
    words_24 = by_age[24]
    p10, median, p90 = quantile(words_24, 0.1), statistics.median(words_24), quantile(words_24, 0.9)
    assert p10 == pytest.approx(pd.Series(words_24).quantile(0.1)) and p90 == pytest.approx(pd.Series(words_24).quantile(0.9))
    printed = printed_text(notebook, "group-quantiles-code").split()
    assert float(printed[0]) == pytest.approx(p10) and printed[0] != "23.2" and printed[1:] == ["150.0", "500.6"]
    assert "Pojawi się liczba bliska 23,2 z wieloma cyframi po kropce, `150.0` i `500.6`." in text(notebook, "group-quantiles")
    interpretation = text(notebook, "group-quantiles-interpretation")
    assert polish(p10, 1) == "23,2" and polish(p90, 1) == "500,6"
    assert "10. percentyl wynosi ok. 23,2 słowa, a 90. percentyl — 500,6 słowa" in interpretation
    assert p90 / p10 > 20 and "ponad 20 razy większa" in interpretation
    ordered = sorted(words_24)
    assert 1 + 134 * 0.1 == pytest.approx(14.4) and "1 + 134 · 0,1 = 14,4" in interpretation
    assert (ordered[13], ordered[14]) == (22, 25) and "14. dzieckiem w szeregu (22 słowa) a 15. (25 słów)" in interpretation
    assert 22 + 0.4 * 3 == pytest.approx(p10) and "22 + 0,4 · (25 − 22) = 23,2" in interpretation
    below = sum(value < p10 for value in words_24)
    assert below == 14 and f"ok. {polish(100 * below / len(words_24), 1)}%" in interpretation
    assert 0.09 < below / len(words_24) < 0.11 and sum(value > p90 for value in words_24) == 14
    assert median in words_24 and "Percentyl może być wynikiem któregoś dziecka, jak mediana 150 w tym wieku, ale nie musi" in interpretation


def test_lab05_percentile_plot(by_age, notebook):
    medians = pd.Series({age: statistics.median(words) for age, words in by_age.items()}, name="words")
    p10 = pd.Series({age: quantile(words, 0.1) for age, words in by_age.items()}, name="words")
    p90 = pd.Series({age: quantile(words, 0.9) for age, words in by_age.items()}, name="words")
    axes = drawn("percentile-plot-code", {"medians": medians, "p10": p10, "p90": p90})
    lines = lines_of(axes)
    legend = [entry.get_text() for entry in axes.get_legend().get_texts()]
    ticks, ylim = list(axes.get_xticks()), axes.get_ylim()
    import matplotlib.pyplot as plt

    plt.close("all")
    assert [(style, label) for _, _, style, label in lines] == [
        (":", "90. percentyl"),
        ("-", "mediana"),
        ("--", "10. percentyl"),
    ]
    assert lines[0][1] == pytest.approx(list(p90)) and lines[1][1] == list(medians) and lines[2][1] == pytest.approx(list(p10))
    assert all(line[0] == AGES for line in lines) and legend == [line[3] for line in lines]
    assert ticks == AGES and ylim == (0, WORDS)
    interpretation = text(notebook, "percentile-plot-interpretation")
    shares = [sum(p10[age] < value < p90[age] for value in words) / len(words) for age, words in by_age.items()]
    assert 0.75 < min(shares) and max(shares) < 0.82, "the text says about 80% lie between the lines"
    assert "mniej więcej 80% dzieci" in interpretation and "od ok. 23 do ok. 501 słów" in interpretation
    assert min(p90[age] - p10[age] for age in AGES) > 200, "the 90th percentile lies far above the 10th in every month"
    assert max(p90) == p90[35] == p90[36] == 669

    assert printed_text(notebook, "percentile-plot-reading-code") == "63.0 324.0 632.0\n"
    assert (p10[26], medians[26], p90[26]) == (63, 324, 632)
    assert "w wieku 26 miesięcy" in text(notebook, "percentile-plot-reading")
    assert "W wieku 26 miesięcy 10. percentyl wynosi 63 słowa, mediana — 324, a 90. percentyl — 632." in interpretation
    assert p90[26] < 650, "the reading exercise does not give away Part C question 1"


def test_lab05_percentile_norms_example(by_age, notebook):
    words_24 = by_age[24]
    fewer = sum(value < 20 for value in words_24)
    assert printed_text(notebook, "percentile-norms-code") == f"{fewer}\n" == "11\n"
    assert "Pojawi się `11`." in text(notebook, "percentile-norms")
    assert 20 < quantile(words_24, 0.1) and "trochę poniżej 10. percentyla" in text(notebook, "percentile-norms")
    assert f"ma {fewer} ze 135 dzieci w wieku 24 miesięcy, czyli ok. {round(100 * fewer / len(words_24))}%" in text(notebook, "percentile-norms-interpretation")
    assert polish(quantile(words_24, 0.1), 1) == "23,2" and "10. percentyl w tym wieku to ok. 23,2 słowa" in text(notebook, "percentile-norms-interpretation")


def test_lab05_ceiling_at_36_months(by_age, notebook):
    words_36 = by_age[36]
    at_least_650 = sum(value >= 650 for value in words_36)
    all_words = sum(value == WORDS for value in words_36)
    assert printed_text(notebook, "ceiling-code") == f"{at_least_650} {all_words}\n" == "44 12\n"
    assert "Pojawi się `44 12`." in text(notebook, "ceiling-effect")
    assert sum(value == 650 for value in words_36) > 0, "the text explains that >= counts a result of exactly 650"
    interpretation = text(notebook, "ceiling-interpretation")
    assert f"Spośród {len(words_36)} dzieci w wieku 36 miesięcy {at_least_650}, czyli ok. {round(100 * at_least_650 / len(words_36))}%" in interpretation
    assert f"a {all_words} ma zaznaczone wszystkie {WORDS}" in interpretation
    assert quantile(words_36, 0.9) == 669 == quantile(by_age[35], 0.9) and max(words_36) == WORDS
    assert "W tym wieku 90. percentyl wynosi 669 słów" in interpretation and "równy 669 w wieku 35 i 36 miesięcy" in interpretation
    medians = [statistics.median(by_age[age]) for age in [34, 35, 36]]
    assert medians == [580, 605, 602] and "(580, 605 i 602 słowa)" in interpretation


def test_lab05_grouping_with_missing_values(table, notebook):
    order = table["birth_order"]
    counts = {name: int((order == name).sum()) for name in ["first", "second", "third_or_later"]}
    output = shown(notebook, "groupby-missing-code").splitlines()
    assert output[0] == "birth_order" and output[-1] == "Name: words, dtype: int64"
    assert [line.split() for line in output[1:-1]] == [[name, str(count)] for name, count in counts.items()]
    assert sorted(counts) == list(counts), "alphabetical order is also the birth order"
    interpretation = text(notebook, "groupby-missing-interpretation")
    total = sum(counts.values())
    assert total == len(table) - order.isna().sum() == 2576
    assert f"{counts['first']} + {counts['second']} + {counts['third_or_later']} = {total}, czyli o {len(table) - total} mniej" in interpretation
    dropna = shown(notebook, "groupby-dropna-code").splitlines()
    assert [line.split() for line in dropna[1:-1]] == [[name, str(count)] for name, count in counts.items()] + [["NaN", str(order.isna().sum())]]
    assert f"czwarta grupa, `NaN`, z {order.isna().sum()} dziećmi" in interpretation
    assert f"liczebności dają razem {len(table)}" in text(notebook, "groupby-dropna-interpretation")


def test_lab05_summary_matches_the_data(table, by_age, notebook):
    summary = text(notebook, "summary")
    medians = {age: statistics.median(words) for age, words in by_age.items()}
    assert f"od {medians[18]:g} w wieku 18 miesięcy do {medians[36]:g} w wieku 36 miesięcy" in summary
    assert "w sześciu miesiącach" in summary
    assert round(quantile(by_age[24], 0.1)) == 23 and round(quantile(by_age[24], 0.9)) == 501
    assert "10. percentyl wynosi ok. 23 słowa, a 90. percentyl — ok. 501" in summary
    assert f"dla {len(table)} dzieci" in summary
    assert "a 289 z nich jest spoza próby normalizacyjnej" in text(notebook, "cannot-conclude")


def test_lab05_checks_are_for_tasks_b1_b2_and_b3():
    notebook = read(LAB05)
    checks = checks_in(notebook)
    assert [arguments["task"] for arguments in checks.values()] == ["B1", "B2", "B3"]
    for arguments in checks.values():
        assert text(notebook, arguments["value"].replace("_", "-")) == f"{arguments['value']} = None"
        assert arguments["hint"] and arguments["tolerance"] == 0.5
    assert "zadań B1, B2 i B3" in text(notebook, "check-function-intro")
    assert "tutaj 0,5" in text(notebook, "part-b") and "Przy tolerancji 0,5" in text(notebook, "task-p25-30")


def test_lab05_expected_results_follow_from_the_tasks(table, by_age):
    notebook = read(LAB05)
    checks = {arguments["task"]: arguments for arguments in checks_in(notebook).values()}

    b1 = checks["B1"]
    words_30 = by_age[30]
    assert abs(b1["expected"] - quantile(words_30, 0.25)) < b1["tolerance"] / 10
    assert abs(b1["expected"] - pd.Series(words_30).quantile(0.25)) < b1["tolerance"] / 10
    assert abs(round(b1["expected"]) - b1["expected"]) <= b1["tolerance"], "a result rounded to a whole number is accepted"
    for mistake in [
        statistics.median(words_30),  # the median
        quantile(words_30, 0.1),  # the 10th percentile
        quantile(words_30, 0.75),  # the 75th percentile
        quantile(list(table["words"]), 0.25),  # all ages together
        quantile(by_age[24], 0.25),  # another age
    ]:
        assert abs(mistake - b1["expected"]) > b1["tolerance"], mistake

    girls = table[(table["sex"] == "female") & (table["age"] == 30)]["words"]
    boys = table[(table["sex"] == "male") & (table["age"] == 30)]["words"]
    b2 = checks["B2"]
    assert abs(b2["expected"] - statistics.median(girls)) < b2["tolerance"] / 10
    for mistake in [statistics.median(boys), statistics.median(words_30), table.loc[table["sex"] == "female", "words"].median()]:
        assert abs(mistake - b2["expected"]) > b2["tolerance"], mistake

    age_30 = table[table["age"] == 30]
    groups = {name: list(age_30.loc[age_30["birth_order"] == name, "words"]) for name in ["first", "second", "third_or_later"]}
    b3 = checks["B3"]
    assert abs(b3["expected"] - statistics.median(groups["third_or_later"])) < b3["tolerance"] / 10
    all_ages_third = table.loc[table["birth_order"] == "third_or_later", "words"]
    for mistake in [statistics.median(words_30), statistics.median(groups["first"]), statistics.median(groups["second"]), all_ages_third.median()]:
        assert abs(mistake - b3["expected"]) > b3["tolerance"], mistake


def test_lab05_task_answers_match_the_data(table, by_age):
    notebook = read(LAB05)
    girls = table[table["sex"] == "female"]
    boys = table[table["sex"] == "male"]
    girls_30, boys_30 = list(girls.loc[girls["age"] == 30, "words"]), list(boys.loc[boys["age"] == 30, "words"])
    answer = text(notebook, "girls-30-question")
    assert (statistics.median(girls_30), statistics.median(boys_30)) == (523, 469)
    assert "mediana dziewczynek wynosi 523 słowa, a chłopców 469, czyli jest o 54 słowa wyższa" in answer
    assert (len(girls_30), len(boys_30)) == (77, 65) and "z 77 dzieci, a chłopców — z 65" in answer

    age_30 = table[table["age"] == 30]
    assert age_30["birth_order"].notna().all() and len(age_30) == 142
    answer = text(notebook, "third-or-later-30-question")
    parts = []
    for name, label in [("first", "pierwsze"), ("second", "drugie"), ("third_or_later", "trzecie albo kolejne")]:
        words = list(age_30.loc[age_30["birth_order"] == name, "words"])
        parts.append((statistics.median(words), len(words)))
    assert parts == [(516, 80), (503, 41), (382, 21)]
    assert "516 słów u dzieci urodzonych jako pierwsze (80 dzieci), 503 u urodzonych jako drugie (41) i 382 u urodzonych jako trzecie albo kolejne (21)" in answer
    assert "Razem to 142 dzieci, tyle samo co `group_sizes[30]`" in answer
    by_order = table.groupby(["age", "birth_order"])["words"].median().unstack()
    lowest = sum(by_order.idxmin(axis=1) == "third_or_later")
    highest = sum(by_order.idxmax(axis=1) == "third_or_later")
    assert (lowest, highest) == (10, 5) and "najniższą medianę w 10 z 19 miesięcy, ale w 5 najwyższą" in answer
    assert (by_order.loc[31, "third_or_later"], by_order.loc[31, "first"]) == (599, 535) and "(599 słów wobec 535" in answer

    words_24 = by_age[24]
    b4 = text(notebook, "norm-interpretation-answer")
    assert quantile(words_24, 0.1) < 40 < statistics.median(words_24) == 150
    assert "między 10. percentylem (ok. 23 słowa) a medianą (150 słów)" in b4 and "90. percentyl wynosi ok. 501 słów" in b4
    assert 0.45 < sum(value < 150 for value in words_24) / len(words_24) < 0.55 and "mniej więcej połowa — mniej niż 150" in b4
    assert "Liczba 150 z poradnika jest równa medianie tej grupy" in b4


def test_lab05_part_c_answers_match_the_data(table, by_age):
    notebook = read(LAB05)
    answers = text(notebook, "vocabulary-questions")
    p90 = {age: quantile(words, 0.9) for age, words in by_age.items()}
    above = [age for age in AGES if p90[age] > 650]
    assert above == list(range(29, 37)) and polish(p90[29], 1) == "650,4"
    assert "W wieku 29 miesięcy: 90. percentyl wynosi tam 650,4" in answers and "W każdym kolejnym miesiącu, aż do 36., jest większy niż 650" in answers

    q = {(age, p): quantile(by_age[age], p) for age in [18, 36] for p in [0.25, 0.75]}
    assert (q[18, 0.25], q[18, 0.75], WORDS - q[18, 0.75]) == (38, 158, 512)
    assert (q[36, 0.25], q[36, 0.75], WORDS - q[36, 0.75]) == (471.5, 659.75, 10.25)
    assert "25. percentyl wynosi 38 słów, a 75. percentyl 158, czyli 512 mniej niż 670" in answers
    assert "25. percentyl wynosi 471,5, a 75. percentyl 659,75, czyli tylko 10,25 mniej niż 670" in answers
    at_least_660 = sum(value >= 660 for value in by_age[36]) / len(by_age[36])
    assert 0.24 < at_least_660 < 0.27 and "mniej więcej co czwarte dziecko ma więc wynik co najmniej 660 z 670 słów" in answers

    girls = table[table["sex"] == "female"]
    boys = table[table["sex"] == "male"]
    girls_medians = {age: statistics.median(girls.loc[girls["age"] == age, "words"]) for age in AGES}
    boys_medians = {age: statistics.median(boys.loc[boys["age"] == age, "words"]) for age in AGES}
    higher = [age for age in AGES if girls_medians[age] > boys_medians[age]]
    lower = [age for age in AGES if girls_medians[age] < boys_medians[age]]
    assert len(higher) == 16 and lower == [22, 23, 24] and len(higher) + len(lower) == 19
    assert "wyższa w 16 z 19 miesięcy, a mediana chłopców — w wieku 22, 23 i 24 miesięcy" in answers
    sizes = [len(group.loc[group["age"] == age]) for group in [girls, boys] for age in AGES]
    assert (min(sizes), max(sizes)) == (47, 86) and "od 47 do 86 dzieci" in answers
    assert "W którym miesiącu wieku 90. percentyl" in answers
    assert "650" not in text(notebook, "percentile-plot-interpretation"), "the plot text does not give away question 1"
