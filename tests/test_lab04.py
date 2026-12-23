"""Facts of Lab04, computed independently from the data file.

Numbers and examples stated in the text match the data and what the code
prints; the histograms have the bins, ranges and lines the text describes,
and values on a bin edge fall where the text says; the standard deviation is
computed both by the formula and by pandas, with the convention the text
states; the expected results of the tasks follow from the data, and the
tolerances reject the mistakes the hints name.
"""

import math

import pandas as pd
import pytest

from notebook_tools import LAB04, LABS, cell_by_id, checks_in, executed, printed_text, read

DATA = LABS / "lab04" / "data" / "estimates.csv"
JARS = [54, 139, 659, 5897, 27852]
TRUTH = 659


def polish(number, decimals):
    return f"{number:.{decimals}f}".replace(".", ",")


def spaced(number):
    return f"{number:,}".replace(",", " ")


def polish_spaced(number, decimals):
    return f"{number:,.{decimals}f}".replace(",", " ").replace(".", ",")


def minus(number):
    return str(number).replace("-", "−")


@pytest.fixture(scope="module")
def table():
    return pd.read_csv(DATA)


@pytest.fixture(scope="module")
def jar(table):
    return table.loc[table["true_count"] == TRUTH, "estimate"]


@pytest.fixture(scope="module")
def notebook():
    return executed(LAB04)


def text(notebook, cell_id):
    return cell_by_id(notebook, cell_id).source


def sample_sd(values):
    """The formula of the text, written out without pandas."""
    values = list(values)
    mean = sum(values) / len(values)
    return math.sqrt(sum((value - mean) ** 2 for value in values) / (len(values) - 1))


def in_bins(values, start, stop, count):
    """Counts per bin as the text describes them: a value on an inner edge goes right; the last bin includes its end."""
    width = (stop - start) / count
    counts = []
    for number in range(count):
        low, high = start + number * width, start + (number + 1) * width
        last = number == count - 1
        counts.append(int(((values >= low) & ((values <= high) if last else (values < high))).sum()))
    return counts


def drawn(cell_id, jar):
    """Run a plotting cell of Part A without showing the plot; return the axes."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.close("all")
    namespace = {"plt": plt, "jar_659": pd.DataFrame({"estimate": jar}), "estimate_mean": jar.mean(), "estimate_median": jar.median()}
    exec(text(read(LAB04), cell_id).replace("plt.show()", ""), namespace)
    return plt.gca()


def bar_heights(axes):
    return [int(patch.get_height()) for patch in axes.patches]


def closer_than_median(estimates, true_count):
    distance = (estimates - true_count).abs()
    return distance < abs(estimates.median() - true_count)


def test_lab04_data_description_matches_the_data(table, notebook):
    description = text(notebook, "data-description")
    assert list(table.columns) == ["true_count", "estimate"]
    assert f"Tabela ma {len(table)} wierszy i {len(table.columns)} kolumny" in description
    sizes = table["true_count"].value_counts()
    assert sorted(sizes.index) == JARS
    listed = ", ".join(f"{true_count} ({sizes[true_count]}{' osób' if true_count == 54 else ''})" for true_count in JARS)
    assert f"| {listed} |" in description
    estimate = table["estimate"]
    assert estimate.dtype.kind == "i" and estimate.min() > 0
    assert f"liczby całkowite od {estimate.min()} do {spaced(estimate.max())}" in description
    assert table.notna().all().all() and "W tabeli nie ma brakujących wartości." in description
    assert table["true_count"].is_monotonic_increasing, "the text says the rows are ordered by jar"
    ordered = [true_count for true_count, estimates in table.groupby("true_count")["estimate"] if estimates.is_monotonic_increasing]
    assert ordered == [54, TRUTH, 5897]
    assert "W słoikach z 54, 659 i 5897 przedmiotami oszacowania są uporządkowane od najmniejszego do największego" in description
    others = [sizes[true_count] for true_count in JARS if true_count != TRUTH]
    assert f"od {min(others)} do {max(others)}" in description and "od 36 do 69" in text(notebook, "cannot-conclude")
    assert "z 54, 139, 659, 5897 i 27 852 przedmiotami" in description
    assert sizes.idxmax() == TRUTH, "the text says the jar of 659 objects was rated by the most people"


def test_lab04_table_and_jar_selection_match_the_data(table, jar, notebook):
    shown = cell_by_id(notebook, "read-data-code").outputs[0]["data"]["text/html"]
    assert f"{len(table)} rows × {len(table.columns)} columns" in shown
    description = text(notebook, "table-description")
    assert f"`{len(table)} rows × {len(table.columns)} columns`" in description
    first = table.iloc[0]
    assert (first["true_count"], first["estimate"]) == (54, 32) and "oszacowała, że jest ich 32" in description
    assert table.iloc[:5]["true_count"].eq(54).all() and table.iloc[-5:]["true_count"].eq(27852).all()
    assert f"od 0 do {len(table) - 1}" in description

    selected = cell_by_id(notebook, "select-jar-code").outputs[0]["data"]["text/html"]
    assert f"{len(jar)} rows × 2 columns" in selected and f"`{len(jar)} rows × 2 columns`" in text(notebook, "select-jar")
    before = (table["true_count"] < TRUTH).sum()
    assert jar.index[0] == before == 87 and table["true_count"].value_counts()[[54, 139]].sum() == 87
    show = text(notebook, "select-jar-show")
    assert "Indeks zaczyna się od 87" in show and "pierwsze 87 wierszy (od 0 do 86)" in show
    assert printed_text(notebook, "min-max-code") == f"{jar.min()} {jar.max()}\n" == "75 10000\n"
    assert "Pojawi się `75 10000`." in show
    interpretation = text(notebook, "min-max-interpretation")
    assert 8.5 < TRUTH / jar.min() < 9 and "prawie 9 razy mniejsze" in interpretation
    assert 15 < jar.max() / TRUTH < 15.5 and "ponad 15 razy większe" in interpretation


def test_lab04_mean_and_median_match_the_data(table, jar, notebook):
    mean, median = jar.mean(), jar.median()
    printed = printed_text(notebook, "mean-median-code").split()
    assert float(printed[0]) == pytest.approx(mean, abs=1e-9) and printed[1] == "550.0"
    assert f"Pojawi się liczba bliska {polish(mean, 1)} i `550.0`." in text(notebook, "mean-median")
    question = text(notebook, "mean-median-question")
    assert f"średnia (ok. {polish(mean, 1)}) czy mediana ({median:.0f})" in question
    assert round(mean - TRUTH) == 65 and TRUTH - median == 109
    assert f"za duża o ok. 65 przedmiotów (ok. {polish(mean, 1)} − 659)" in question and "za mała o 109 (659 − 550 = 109)" in question
    assert abs(mean - TRUTH) < abs(median - TRUTH), "the text says the mean is closer to the truth in this jar"
    closer_mean = [
        true_count
        for true_count, estimates in table.groupby("true_count")["estimate"]
        if abs(estimates.mean() - true_count) < abs(estimates.median() - true_count)
    ]
    assert closer_mean == [139, 659, 5897]
    assert "średnia była bliżej prawdy w trzech, a mediana w dwóch" in text(notebook, "mean-median-interpretation")


def test_lab04_histograms_show_the_bins_the_text_describes(jar, notebook):
    definition = text(notebook, "distribution-definition")
    assert f"od {jar.min()} do {spaced(jar.max())}" in definition
    assert "(10 000 − 0) / 10 = 1000" in definition and "(10 000 − 0) / 50 = 200" in text(notebook, "histogram-50")
    assert (jar == 1000).sum() == 16 and "dokładnie 1000 oszacowało 16 osób" in definition

    import matplotlib.pyplot as plt

    axes = drawn("histogram-10-code", jar)
    ten = bar_heights(axes)
    top = axes.get_ylim()[1]
    plt.close("all")
    assert ten == in_bins(jar, 0, 10000, 10) == [484, 90, 18, 6, 3, 0, 0, 0, 0, 1]
    assert 480 < top < 520, "the text says the y axis reaches 500"
    answer = text(notebook, "histogram-10-question")
    assert f"obejmuje {ten[0]} osoby, czyli ok. {round(100 * ten[0] / len(jar))}% z 602" in answer
    assert (jar < 1000).sum() == ten[0] and ((jar >= 1000) & (jar < 2000)).sum() == ten[1]
    assert f"słupki z {ten[1]} osobami (od 1000 do 2000, w tym 16 osób z oszacowaniem 1000), {ten[2]}, {ten[3]} i {ten[4]} osobami" in answer
    assert sum(height > 0 for height in ten) == 6 and ten[5:9] == [0, 0, 0, 0] and ten[9] == 1
    assert "Widać pięć słupków." in answer and "Od 5000 do 9000 nie ma żadnego oszacowania." in answer

    axes = drawn("histogram-50-code", jar)
    fifty = bar_heights(axes)
    top = axes.get_ylim()[1]
    plt.close("all")
    assert fifty == in_bins(jar, 0, 10000, 50)
    assert fifty[:5] == [35, 144, 146, 108, 51] and sum(fifty[:5]) == ten[0]
    assert max(fifty) == fifty[2] == 146 and fifty[-1] == 1
    assert 140 < top < 160, "the text says the y axis reaches about 150"
    comparison = text(notebook, "histogram-comparison")
    assert "na pięć węższych: 35, 144, 146, 108 i 51 osób" in comparison and "od 400 do 600 (146 osób)" in comparison


def test_lab04_tail_and_lines_match_the_data(jar, notebook):
    above = (jar > 2000).sum()
    assert printed_text(notebook, "skewness-code") == f"{above}\n" == "26\n"
    assert "Pojawi się `26`." in text(notebook, "skewness")
    interpretation = text(notebook, "skewness-interpretation")
    assert f"26 z 602 oszacowań (ok. {round(100 * above / len(jar))}%)" in interpretation and 2000 / TRUTH > 3
    assert f"ok. {polish(jar.mean(), 1)} wobec {jar.median():.0f}" in interpretation
    larger = jar.where(jar < jar.max(), 100_000)
    assert jar.max() == 10_000 and (larger == 100_000).sum() == 1
    assert larger.median() == jar.median() == 550 and round(larger.mean()) == 873
    assert "wynosiło 100 000 zamiast 10 000, mediana nadal wynosiłaby 550, a średnia wzrosłaby do ok. 873" in interpretation

    import matplotlib.pyplot as plt

    axes = drawn("vertical-lines-code", jar)
    heights = bar_heights(axes)
    lines = [(line.get_xdata()[0], line.get_linestyle(), line.get_color(), line.get_label()) for line in axes.get_lines()]
    legend = [entry.get_text() for entry in axes.get_legend().get_texts()]
    title = axes.get_title()
    plt.close("all")
    assert heights == in_bins(jar, 0, 2000, 40) and len(heights) == 40
    assert sum(heights) == len(jar) - above, "only the estimates above 2000 are left out"
    assert (jar == 2000).sum() == 2, "the two estimates of exactly 2000 are in the last bin"
    assert lines == [
        (TRUTH, "-", "black", "prawdziwa liczba (659)"),
        (jar.mean(), "--", "red", f"średnia (ok. {jar.mean():.0f})"),
        (jar.median(), ":", "blue", f"mediana ({jar.median():.0f})"),
    ]
    assert legend == [line[3] for line in lines]
    assert f"bez {above} oszacowań większych niż 2000" in title
    section = text(notebook, "vertical-lines")
    assert f"nie obejmie więc {above} oszacowań większych niż 2000" in section and "szerokość 50" in section
    after = text(notebook, "vertical-lines-interpretation")
    assert max(heights) == heights[7] == 43 and "43 osoby, obejmuje oszacowania od 350 do 400" in after
    assert heights[20] == 21 and (jar == 1000).sum() == 16 and "słupek od 1000 do 1050: 21 osób, w tym 16" in after
    assert (jar == 500).sum() == 12 and "1000 podało 16 osób, a 500 — 12" in after
    assert jar.median() < TRUTH < jar.mean()
    drawn_jar = jar[jar <= 2000]
    assert (drawn_jar < TRUTH).sum() > 1.5 * (drawn_jar > TRUTH).sum(), "the text says clearly more estimates are left of the truth"


def test_lab04_standard_deviation_examples_follow_the_formula(notebook):
    spread = text(notebook, "spread-intuition")
    definition = text(notebook, "standard-deviation-definition")
    for values, expected in [([14, 16, 18], 2), ([4, 16, 28], 12)]:
        assert sum(values) / 3 == 16 and pd.Series(values).median() == 16
        assert sample_sd(values) == pytest.approx(expected) and pd.Series(values).std() == pytest.approx(expected)
        deviations = ", ".join(minus(value - 16) for value in values)
        assert f"| {', '.join(map(str, values))} | {deviations} |" in spread
        squares = [(value - 16) ** 2 for value in values]
        assert f"{squares[0]}, 0 i {squares[2]}, " in definition and f"suma {sum(squares)}, ${sum(squares)} / 2 = {sum(squares) // 2}$" in definition
    assert "Dla grup z przykładu powyżej wynosi dokładnie 2 i 12." in definition
    assert "$(14 + 16 + 18) / 3 = 48 / 3 = 16$" in spread and "$(4 + 16 + 28) / 3 = 48 / 3 = 16$" in spread

    times = [12, 15, 21]
    deviations = [time - 16 for time in times]
    squares = [deviation**2 for deviation in deviations]
    assert sum(times) / 3 == 16 and sum(deviations) == 0 and squares == [16, 1, 25] and sum(squares) == 42
    assert "$-4 - 1 + 5 = 0$" in definition and "$16 + 1 + 25 = 42$" in definition and "$42 / 2 = 21$" in definition
    assert sample_sd(times) == pytest.approx(math.sqrt(21)) and polish(math.sqrt(21), 2) == "4,58"
    assert pd.Series(times).std() == pytest.approx(math.sqrt(21)), "pandas divides by n - 1, as the text says"
    assert pd.Series(times).std(ddof=0) != pytest.approx(math.sqrt(21), abs=0.1)
    assert round(4.58 * 4.58, 2) == 20.98 and "$4{,}58 \\cdot 4{,}58 \\approx 20{,}98$" in definition
    assert "ok. 4,58 s" in definition

    code_intro = text(notebook, "standard-deviation-code-intro")
    assert 5**2 == 25 and 2**3 == 8 and 25**0.5 == 5.0 and (12 - 16) ** 2 == 16 and 12 - 16**2 == -244
    assert "`5 ** 2` daje `25`" in code_intro and "`25 ** 0.5` daje `5.0`" in code_intro
    assert "`(12 - 16) ** 2` daje `16`" in code_intro and "12 − 16² = 12 − 256 = −244" in code_intro
    printed = printed_text(notebook, "standard-deviation-code").split()
    assert printed[0] == "42" and float(printed[1]) == pytest.approx(math.sqrt(21))
    assert "Pojawi się `42` i liczba bliska 4,58." in code_intro


def test_lab04_standard_deviation_of_the_estimates(jar, notebook):
    sd = jar.std()
    assert sd == pytest.approx(sample_sd(jar)), "the method std follows the formula of the text"
    assert float(printed_text(notebook, "std-method-code")) == pytest.approx(sd, abs=1e-9)
    assert f"Pojawi się liczba bliska {polish(sd, 1)}." in text(notebook, "std-method-intro")
    interpretation = text(notebook, "std-interpretation")
    assert f"wynosi ok. {sd:.0f} przedmiotów, prawie tyle co średnia (ok. {jar.mean():.0f})" in interpretation
    assert f"wynik wynosiłby ok. {polish(jar.std(ddof=0), 1)}" in interpretation
    deviations = jar - jar.mean()
    assert 100 < deviations.abs().median() < 1000, "the text says the estimates usually differ from the mean by hundreds"
    share = deviations.max() ** 2 / (deviations**2).sum()
    assert f"większe o ok. {deviations.max():.0f}" in interpretation
    assert round(100 * share) == 29 and "ok. 29% sumy kwadratów" in interpretation
    assert round(deviations.abs().median(), -2) == 300 < sd
    assert "połowa oszacowań leży od średniej bliżej niż ok. 300 przedmiotów" in interpretation

    without = jar[jar < 10000]
    assert len(without) == len(jar) - 1 == 601 and "tych 601 oszacowań" in text(notebook, "without-max")
    printed = [float(value) for value in printed_text(notebook, "without-max-code").split()]
    assert printed == pytest.approx([without.std(), without.mean(), without.median()])
    answer = text(notebook, "without-max-answer")
    drop = sd - without.std()
    assert f"z ok. {sd:.0f} do ok. {without.std():.0f}, czyli o ok. {drop:.0f} (ok. {100 * drop / sd:.0f}%)" in answer
    assert f"z ok. {polish(jar.mean(), 1)} do ok. {polish(without.mean(), 1)}" in answer
    assert without.median() == jar.median() == 550 and "ok. 29% sumy kwadratów" in answer
    ordered = sorted(jar)
    assert len(jar) % 2 == 0 and ordered[300] == ordered[301] == sorted(without)[300] == 550
    assert "średnia 301. i 302. wartości uporządkowanego szeregu, a przy 601 — sama 301. wartość" in answer
    middle = [position + 1 for position, value in enumerate(ordered) if value == 550]
    assert middle == list(range(297, 306)) and "pośrodku szeregu stoi aż 9 oszacowań równych 550" in answer

    limits = text(notebook, "sd-limits")
    assert f"Ze średniej ok. {jar.mean():.0f} i odchylenia standardowego ok. {sd:.0f}" in limits
    assert round(100 * (jar < 1000).mean()) == 80 and "ok. 80% oszacowań jest mniejszych niż 1000" in limits


def test_lab04_distances_match_the_data(jar, notebook):
    median_distance = abs(jar.median() - TRUTH)
    mean_distance = abs(jar.mean() - TRUTH)
    printed = printed_text(notebook, "absolute-difference-code").split()
    assert printed[0] == "109.0" and float(printed[1]) == pytest.approx(mean_distance, abs=1e-9)
    section = text(notebook, "absolute-difference")
    assert f"Pojawi się `109.0` i liczba bliska {polish(mean_distance, 1)}" in section
    differences = [estimate - TRUTH for estimate in [559, 709, 759]]
    assert differences == [-100, 50, 100]
    assert "$559 - 659 = -100$, $709 - 659 = 50$ i $759 - 659 = 100$" in section
    assert abs(-100) == 100 and "`abs(-100)` daje `100`" in section

    distance = (jar - TRUTH).abs()
    assert printed_text(notebook, "distance-column-code") == f"{distance.median()}\n" == "266.0\n"
    after = text(notebook, "distance-interpretation")
    assert sorted(distance)[300:302] == [263, 269] and "oddalone od prawdy o 263 i 269 przedmiotów" in after
    assert (distance > 266).sum() == len(jar) // 2 == 301 and "Połowa osób, 301," in after

    closer = distance < median_distance
    printed = printed_text(notebook, "closer-than-crowd-code").split()
    assert printed[0] == str(closer.sum()) == "114" and float(printed[1]) == pytest.approx(closer.mean(), abs=1e-12)
    assert f"Pojawi się `114` i liczba bliska {polish(closer.mean(), 3)}." in text(notebook, "closer-than-crowd")
    assert closer.equals(closer_than_median(jar, TRUTH))
    interpretation = text(notebook, "closer-interpretation")
    assert f"Tylko 114 z 602 osób, czyli ok. {polish(100 * closer.mean(), 1)}%" in interpretation
    assert f"Pozostałe ok. {polish(100 * (1 - closer.mean()), 1)}%" in interpretation
    ties = jar[distance == median_distance]
    assert len(ties) == 9 and set(ties) == {550} and "9 osób, które podały dokładnie 550" in interpretation


def test_lab04_summary_matches_the_data(jar, notebook):
    distance = (jar - TRUTH).abs()
    closer = closer_than_median(jar, TRUTH)
    summary = text(notebook, "summary")
    assert f"({jar.median():.0f}) była o {TRUTH - jar.median():.0f} przedmiotów za mała" in summary
    assert f"tylko {closer.sum()} osób, ok. {polish(100 * closer.mean(), 1)}%" in summary
    assert f"wyniosła {distance.median():.0f}" in summary
    assert f"ok. {round(100 * (jar < 1000).mean())}% oszacowań jest mniejszych niż 1000" in summary
    assert f"średnia (ok. {jar.mean():.0f}) jest większa od mediany ({jar.median():.0f})" in summary
    without = jar[jar < jar.max()]
    assert f"(ok. {jar.std():.0f})" in summary and f"podnosi je o ok. {jar.std() - without.std():.0f}" in summary
    individual = text(notebook, "aggregation-vs-individual")
    assert "połowa osób pomyliła się o więcej niż 266 przedmiotów" in individual
    assert 0.8 < (~closer).mean() < 0.85 and "ponad 80% osób było od prawdy dalej niż mediana tłumu albo tak samo daleko" in individual
    assert (jar < TRUTH).any() and (jar > TRUTH).any(), "the text says the estimates lie on both sides of the truth"
    assert 0.5 < (jar < TRUTH).mean() < 0.65 and (jar < jar.median()).mean() < 0.5 < (jar <= jar.median()).mean()
    assert "Prawdziwa liczba też leży w środkowej części rozkładu, niedaleko mediany." in individual


def test_lab04_checks_are_for_tasks_b1_b2_and_b3():
    notebook = read(LAB04)
    checks = checks_in(notebook)
    assert [arguments["task"] for arguments in checks.values()] == ["B1", "B2", "B3"]
    for arguments in checks.values():
        assert text(notebook, arguments["value"].replace("_", "-")) == f"{arguments['value']} = None"
        assert arguments["hint"]
    assert "zadań B1, B2 i B3" in text(notebook, "check-function-intro")


def test_lab04_expected_results_follow_from_the_tasks(table):
    notebook = read(LAB04)
    checks = {arguments["task"]: arguments for arguments in checks_in(notebook).values()}

    b1 = checks["B1"]
    assert abs(b1["expected"] - sample_sd([3, 5, 7])) < b1["tolerance"] / 10
    assert abs(b1["expected"] - pd.Series([3, 5, 7]).std()) < b1["tolerance"] / 10
    for mistake in [
        pd.Series([3, 5, 7]).std(ddof=0),  # dividing by n
        sum((value - 5) ** 2 for value in [3, 5, 7]) / 2,  # without the square root
        sum((value - 5) ** 2 for value in [3, 5, 7]),  # the sum of squares
    ]:
        assert abs(mistake - b1["expected"]) > b1["tolerance"], mistake

    jar_139 = table.loc[table["true_count"] == 139, "estimate"]
    b2 = checks["B2"]
    assert abs(b2["expected"] - jar_139.median()) < b2["tolerance"] / 10
    assert abs(jar_139.mean() - b2["expected"]) > b2["tolerance"], "the mean instead of the median"

    b3 = checks["B3"]
    closer = closer_than_median(jar_139, 139)
    assert abs(b3["expected"] - closer.mean()) < b3["tolerance"] / 2
    distance = (jar_139 - 139).abs()
    median_distance = abs(jar_139.median() - 139)
    for mistake in [
        (distance <= median_distance).mean(),  # counting the people as far as the median
        closer.sum(),  # the number of people instead of the proportion
        ((jar_139 - 139) < (jar_139.median() - 139)).mean(),  # signed differences instead of distances
    ]:
        assert abs(mistake - b3["expected"]) > b3["tolerance"], mistake
    assert (closer.sum(), len(jar_139)) == (7, 51)


def test_lab04_b4_and_part_c_numbers_match_the_data(table, jar):
    notebook = read(LAB04)
    shares = {true_count: closer_than_median(estimates, true_count) for true_count, estimates in table.groupby("true_count")["estimate"]}
    task = text(notebook, "task-crowd-comparison")
    assert f"ok. {polish(100 * shares[TRUTH].mean(), 1)}% osób" in task
    answer = text(notebook, "crowd-comparison-answer")
    assert f"ok. {round(100 * shares[TRUTH].mean())}% osób przy słoiku z 659" in answer
    assert f"ok. {round(100 * shares[139].mean())}% ({shares[139].sum()} z {len(shares[139])})" in answer
    assert round(1 / len(shares[139]), 2) == 0.02 and "zmienia proporcję o ok. 0,02" in answer

    questions = text(notebook, "crowd-questions")
    share = shares[54]
    assert f"z 54 przedmiotami ok. {polish(100 * share.mean(), 1)}% osób ({share.sum()} z {len(share)})" in questions
    for true_count, name in [(5897, "5897"), (27852, "27 852")]:
        share = shares[true_count]
        assert f"słoiku z {name} — ok. {polish(100 * share.mean(), 1)}% ({share.sum()} z {len(share)})" in questions, true_count
    assert all(share.mean() < 0.5 for share in shares.values()), "the answer says a minority in every jar"
    assert f"(ok. {polish(100 * shares[139].mean(), 1)}%)" in questions

    below = (jar < TRUTH).sum()
    assert f"Ok. {polish(100 * below / len(jar), 1)}% osób ({below} z {len(jar)})" in questions and (jar == TRUTH).sum() == 0

    big = table.loc[table["true_count"] == 27852, "estimate"]
    mean, median = big.mean(), big.median()
    assert f"średnia wynosi ok. {polish_spaced(mean, 1)}" in questions and polish_spaced(mean, 1) == "66 983,6"
    assert round(mean - 27852) == 39132 and round(100 * (mean - 27852) / 27852) == 140
    assert "za duża o ok. 39 132 przedmioty (to ok. 140% prawdziwej liczby)" in questions
    assert big.max() == 1_200_000 and 40 < big.max() / 27852 < 45 and "ponad 40 razy większe" in questions
    assert sorted(big)[-4:] == [240000, 400001, 598900, 1200000], "the text says several very large estimates raise the mean"
    assert median == 19850 and 27852 - median == 8002 and round(100 * (27852 - median) / 27852) == 29
    assert "za mała o 8002 przedmioty (ok. 29% prawdziwej liczby)" in questions
    farther = (big - 27852).abs() < abs(mean - 27852)
    assert f"ok. {polish(100 * farther.mean(), 1)}% osób ({farther.sum()} z {len(big)})" in questions
    assert "średnia była bliżej prawdy w trzech (ze 139, 659 i 5897 przedmiotami), a mediana w dwóch (z 54 i 27 852)" in questions


def test_lab04_demonstration_draws_the_stated_number_of_dots(notebook):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    source = text(read(LAB04), "estimation-demo-code")
    positions = []
    for _ in range(2):
        plt.close("all")
        exec(source.replace("plt.show()", ""), {})
        positions.append(plt.gca().collections[0].get_offsets().tolist())
    plt.close("all")
    assert positions[0] == positions[1], "the text says the drawing is the same every time"
    dots = positions[0]
    assert len(dots) == 230 and "Na rysunku jest 230 kropek." in text(notebook, "estimation-demo-answer")
    closest = min(math.dist(a, b) for number, a in enumerate(dots) for b in dots[number + 1 :])
    assert closest > 0.03, "the text says the dots do not overlap"
    assert any("image/png" in output.get("data", {}) for output in cell_by_id(notebook, "estimation-demo-code").outputs)
