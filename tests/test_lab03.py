"""Facts of Lab03, computed independently from the data file.

Numbers and examples stated in the text match the data and what the code
prints; the row selections of Part A give the tables the text describes; the
line plot shows the four means with the axes the text describes; the expected
results of the tasks follow from the data, and the tolerances reject the
mistakes the text names.
"""

import re

import pandas as pd
import pytest

from notebook_tools import LAB03, LABS, cell_by_id, checks_in, executed, printed_text, read

DATA = LABS / "lab03" / "data" / "rotation.csv"
ANGLES = [0, 50, 100, 150]


def polish(number, decimals):
    return f"{number:.{decimals}f}".replace(".", ",")


@pytest.fixture(scope="module")
def table():
    return pd.read_csv(DATA)


@pytest.fixture(scope="module")
def notebook():
    return executed(LAB03)


def text(notebook, cell_id):
    return cell_by_id(notebook, cell_id).source


def correct_means(table, pair_type):
    """Mean reaction time of correct responses for each angle, for one pair type."""
    rows = table[(table["pair_type"] == pair_type) & (table["correct"] == 1)]
    return [rows.loc[rows["angle"] == angle, "rt_ms"].mean() for angle in ANGLES]


def test_lab03_data_description_matches_the_data(table, notebook):
    description = text(notebook, "data-description")
    people = table["participant"].nunique()
    trials = table.groupby("participant").size()
    assert people == 54 and set(trials) == {96} and len(table) == 54 * 96
    assert f"na grupie {people} osób studiujących psychologię" in description
    assert f"Tabela ma {len(table)} wiersze i {len(table.columns)} kolumn" in description
    for column in table.columns:
        assert f"`{column}`" in description
    assert f"| od {table['participant'].min()} do {table['participant'].max()} |" in description
    assert f"| od {table['trial'].min()} do {table['trial'].max()} |" in description
    pairs = table["pair_type"].value_counts()
    assert f"`same` ({pairs['same']} próby), `mirror` ({pairs['mirror']} próby)" in description
    angles = table["angle"].value_counts()
    assert sorted(angles.index) == ANGLES and set(angles) == {1296}
    assert "0, 50, 100, 150 (po 1296 prób)" in description
    rt = table["rt_ms"]
    assert f"od {rt.min():.0f} do {rt.max():.0f}; w {rt.isna().sum()} próbach brak" in description
    assert (rt.dropna() == rt.dropna().round()).all(), "the text says the times are whole milliseconds"
    correct = table["correct"].value_counts()
    assert f"1 ({correct[1]} próby), 0 ({correct[0]} próby)" in description
    assert table.drop(columns="rt_ms").notna().all().all(), "the text says only rt_ms has missing values"
    assert f"W kolumnie `rt_ms` {rt.isna().sum()} pól jest pustych" in description
    assert rt.max() < 7500, "the text says no time is longer than the limit"
    # 12 figures, each at four angles in both pair types, make the 96 trials of each person.
    assert 12 * len(ANGLES) * 2 == 96 and "96 z nich, utworzonych z 12 figur" in description
    assert "96 prób w dwóch blokach po 48 prób" in description and 2 * 48 == 96
    # Two of the 12 figures, each at four angles, in the mirror pairs of each person.
    assert set(table[table["pair_type"] == "mirror"].groupby("participant").size()) == {48}
    assert "Dotyczy to 8 z 48 par lustrzanych u każdej osoby." in description and 2 * len(ANGLES) == 8


def test_lab03_trial_level_numbers(table, notebook):
    trial_level = text(notebook, "trial-level-data")
    assert f"54 × 96 = {54 * 96} wiersze" in trial_level and len(table) == 54 * 96
    assert "tutaj 5184 próby" in trial_level and "tutaj 54 osoby studiujące psychologię" in trial_level
    first = table.iloc[0]
    assert (first["participant"], first["trial"], first["pair_type"], first["angle"], first["rt_ms"], first["correct"]) == (1, 1, "mirror", 0, 1355, 1)
    description = text(notebook, "table-description")
    assert "para lustrzana (`mirror`) przy kącie 0°" in description and "po 1355 ms" in description
    assert f"od 0 do {len(table) - 1}" in description
    assert table.iloc[:5]["participant"].eq(1).all() and table.iloc[-5:]["participant"].eq(54).all()
    assert printed_text(notebook, "shape-code") == "" and cell_by_id(notebook, "shape-code").outputs[0]["data"]["text/plain"] == "(5184, 6)"
    reaction = text(notebook, "reaction-time")
    assert "1355 ms z pierwszego wiersza to więc 1,355 s" in reaction
    assert f"Najkrótszy zapisany czas wynosi {table['rt_ms'].min():.0f} ms, a najdłuższy {table['rt_ms'].max():.0f} ms" in reaction


def test_lab03_missing_values_match_the_data(table, notebook):
    missing = table[table["rt_ms"].isna()]
    assert printed_text(notebook, "missing-count-code") == f"{len(missing)}\n" == "91\n"
    raw_lines = DATA.read_text(encoding="utf-8").splitlines()
    assert "2,18,same,150,,0" in raw_lines
    assert "2,18,same,150,,0" in text(notebook, "missing-value-nan")
    interpretation = text(notebook, "missing-value-interpretation")
    # 90 trials without a response and 1 trial with a response but no time (participant 2, trial 18).
    assert "w 90 próbach" in interpretation and "w 1 próbie (osoba nr 2, próba nr 18)" in interpretation and 90 + 1 == len(missing)
    assert ((missing["participant"] == 2) & (missing["trial"] == 18)).sum() == 1
    assert (missing["correct"] == 0).all(), "the text says every trial without a time is recorded as incorrect"
    assert table["rt_ms"].dropna().max() < 7500, "the text says every unknown time would be longer than every recorded one"
    recorded = table["rt_ms"].count()
    assert f"Tabela ma {len(table)} wiersze, a w {len(missing)} z nich brakuje czasu" in interpretation
    assert f"5184 − 91 = {recorded} czasów" in interpretation and len(table) - len(missing) == recorded
    mean = table["rt_ms"].mean()
    assert mean == pytest.approx(table["rt_ms"].sum() / recorded)
    assert float(printed_text(notebook, "rt-mean-code")) == pytest.approx(mean, abs=1e-9)
    assert f"Pojawi się liczba bliska {polish(mean, 1)}." in interpretation
    mean_text = text(notebook, "rt-mean-interpretation")
    assert f"Średnia wynosi ok. {polish(mean, 1)} ms, czyli ok. {polish(mean / 1000, 1)} s" in mean_text
    assert f"bez komunikatu o pominięciu {len(missing)} braków" in mean_text
    errors = table.loc[table["correct"] == 0, "rt_ms"]
    assert errors.notna().any(), "the text says the mean includes the times of incorrect responses"
    assert table.loc[table["correct"] == 1, "rt_ms"].mean() != pytest.approx(mean, abs=0.05)


def test_lab03_accuracy_and_row_selection_match_the_data(table, notebook):
    accuracy = table["correct"].mean()
    assert float(printed_text(notebook, "accuracy-code")) == pytest.approx(accuracy, abs=1e-12)
    assert "Pojawi się liczba bliska 0,888." in text(notebook, "accuracy-definition") and polish(accuracy, 3) == "0,888"
    assert f"ok. {polish(100 * accuracy, 1)}% wszystkich prób" in text(notebook, "accuracy-interpretation")
    assert (1 + 0 + 1 + 1) / 4 == 0.75 and "$(1 + 0 + 1 + 1) / 4 = 3 / 4 = 0{,}75$" in text(notebook, "accuracy-definition")

    example = re.findall(r"^\| (same|mirror) \| `(True|False)` \|$", text(notebook, "row-filter"), flags=re.MULTILINE)
    first_five = table["pair_type"].iloc[:5].tolist()
    assert example == [(value, str(value == "same")) for value in first_five]

    same = table[table["pair_type"] == "same"]
    assert printed_text(notebook, "same-pairs-code") == f"{same.shape}\n" == "(2592, 6)\n"
    assert "każda osoba widziała 48 par tych samych figur i 48 par lustrzanych" in text(notebook, "same-pairs-show")
    assert set(table.groupby("participant")["pair_type"].value_counts()) == {48}
    index = list(same.index[:5])
    assert index[:4] == [2, 3, 4, 7] and table.loc[[0, 1, 5, 6], "pair_type"].eq("mirror").all()
    assert "Indeks po lewej zaczyna się od 2" in text(notebook, "same-pairs-index")
    assert "Wierszy 0 i 1 nie ma, bo to pary lustrzane" in text(notebook, "same-pairs-index")
    assert "po wierszu 4 następuje od razu wiersz 7" in text(notebook, "same-pairs-index")

    same_correct = same[same["correct"] == 1]
    assert printed_text(notebook, "same-correct-code") == f"{same_correct.shape}\n" == "(2296, 6)\n"
    assert "Pojawi się `(2296, 6)`" in text(notebook, "same-correct")
    assert printed_text(notebook, "same-correct-missing-code") == "0\n"

    same_0 = same[same["angle"] == 0]
    assert float(printed_text(notebook, "same-accuracy-0-code")) == pytest.approx(same_0["correct"].mean(), abs=1e-12)
    assert "Pojawi się liczba bliska 0,981." in text(notebook, "same-accuracy-0") and polish(same_0["correct"].mean(), 3) == "0,981"
    interpretation = text(notebook, "same-accuracy-0-interpretation")
    assert f"ok. {polish(100 * same_0['correct'].mean(), 1)}% odpowiedzi" in interpretation
    assert f"{same_0['correct'].sum()} z {len(same_0)} prób (54 osoby po 12 prób)" in interpretation and 54 * 12 == len(same_0)


def test_lab03_reaction_time_means_match_the_data(table, notebook):
    means = correct_means(table, "same")
    printed = [float(value) for value in printed_text(notebook, "rt-means-code").split()]
    assert printed == pytest.approx(means, abs=1e-9)
    assert "bliskie " + ", ".join(polish(mean, 1) for mean in means[:3]) + f" i {polish(means[3], 1)}" in text(notebook, "rt-means")
    interpretation = text(notebook, "rt-by-angle-interpretation")
    rounded = [f"{mean:.0f}" for mean in means]
    assert f"ok. {rounded[0]} ms przy kącie 0°, ok. {rounded[1]} ms przy 50°, ok. {rounded[2]} ms przy 100° i ok. {rounded[3]} ms przy 150°" in interpretation
    assert means == sorted(means), "the text says the mean time grows with the angle"

    same_correct = table[(table["pair_type"] == "same") & (table["correct"] == 1)]
    counts = same_correct[same_correct["angle"] == 150].groupby("participant").size().reindex(range(1, 55), fill_value=0)
    assert (counts.max(), counts.min()) == (12, 3)
    assert "jedna osoba ma ich 12, a inna tylko 3" in interpretation and "cztery razy większy udział" in interpretation and 12 / 3 == 4
    assert same_correct["rt_ms"].notna().all()

    increments = [later - earlier for earlier, later in zip(means, means[1:])]
    printed = [float(value) for value in printed_text(notebook, "increments-code").split()]
    assert printed == pytest.approx(increments, abs=1e-9)
    after = text(notebook, "increments-interpretation")
    assert f"ok. {increments[0]:.0f} ms (od 0° do 50°), ok. {increments[1]:.0f} ms (od 50° do 100°) i ok. {increments[2]:.0f} ms (od 100° do 150°)" in after
    assert increments == sorted(increments, reverse=True), "the text says each step adds less"
    total = means[3] - means[0]
    assert f"wzrósł o ok. {total:.0f} ms, czyli ok. {polish(total / 1000, 2)} s" in after
    assert f"od ok. {polish(means[0] / 1000, 1)} s przy 0° do ok. {polish(means[3] / 1000, 1)} s przy 150°" in text(notebook, "line-plot-interpretation")

    summary = text(notebook, "summary")
    assert f"ok. {rounded[0]}, {rounded[1]}, {rounded[2]} i {rounded[3]} ms" in summary
    assert f"ok. {polish(100 * table['correct'].mean(), 1)}%" in summary
    assert f"przy 150° o ok. {polish(total / 1000, 2)} s dłużej" in summary
    assert "5184 próbami 54 osób" in summary and "W 91 próbach" in summary


def test_lab03_line_plot_shows_the_four_means(table):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    means = correct_means(table, "same")
    namespace = dict(zip(["rt_mean_0", "rt_mean_50", "rt_mean_100", "rt_mean_150"], means))
    exec(text(read(LAB03), "line-plot-code").replace("plt.show()", ""), namespace)
    axes = plt.gca()
    lines = axes.get_lines()
    assert len(lines) == 1
    assert list(lines[0].get_xdata()) == ANGLES
    assert list(lines[0].get_ydata()) == pytest.approx(means)
    assert lines[0].get_marker() == "o"
    assert list(axes.get_xticks()) == ANGLES
    assert axes.get_ylim() == (0, 3500) and max(means) < 3500
    plt.close("all")

    # Without plt.xticks, matplotlib labels the x axis every 20 degrees, as the text says.
    plt.plot(ANGLES, means, marker="o")
    ticks = [tick for tick in plt.gca().get_xticks() if 0 <= tick <= 150]
    plt.close("all")
    assert ticks == list(range(0, 141, 20))
    assert "Bez tego matplotlib podpisałby oś co 20°" in text(read(LAB03), "line-plot")
    assert any("image/png" in output.get("data", {}) for output in cell_by_id(executed(LAB03), "line-plot-code").outputs)


def test_lab03_experiment_and_limits_match_the_data(table):
    notebook = read(LAB03)
    order = table.pivot(index="trial", columns="participant", values=["pair_type", "angle"])
    assert (order["pair_type"].nunique(axis=1) == 1).all() and (order["angle"].nunique(axis=1) == 1).all(), "the text says every person had the same order"
    first_person = table[table["participant"] == 1]
    halves = first_person.assign(half=first_person["trial"] > 48).groupby(["half", "pair_type", "angle"]).size()
    assert len(halves) == 2 * 2 * 4 and set(halves) == {6}
    assert "wystąpiło po 6 razy w pierwszej i w drugiej połowie sesji" in text(notebook, "experiment-manipulation")

    no_response = table[table["rt_ms"].isna() & ~((table["participant"] == 2) & (table["trial"] == 18))]
    at_angle = no_response["angle"].value_counts()
    assert len(no_response) == 90 and at_angle.idxmax() == 150 and at_angle[150] == 39
    assert "najwięcej prób bez odpowiedzi, 39 z 90, było przy kącie 150°" in text(notebook, "cannot-conclude")


def test_lab03_b1_interpretation_matches_the_data(table):
    notebook = read(LAB03)
    same = table[table["pair_type"] == "same"]
    at_0, at_150 = same[same["angle"] == 0], same[same["angle"] == 150]
    answer = text(notebook, "accuracy-150-interpretation").split("<summary>Sprawdź odpowiedź</summary>")[1]
    assert f"ok. {polish(100 * at_150['correct'].mean(), 1)}% odpowiedzi przy kącie 150° ({at_150['correct'].sum()} z {len(at_150)} prób)" in answer
    assert f"ok. {polish(100 * at_0['correct'].mean(), 1)}% przy kącie 0° ({at_0['correct'].sum()} z {len(at_0)} prób)" in answer
    assert round(len(at_150) / (len(at_150) - at_150["correct"].sum())) == 5, "the text says about one trial in five"
    assert "przy 150° mniej więcej co piąta próba" in answer
    assert f"przy kącie 150° pochodzi więc z {at_150['correct'].sum()} prób, a przy 0° z {at_0['correct'].sum()}" in answer
    # Trials without a response: no time, except participant 2, trial 18, which has a response.
    no_response = table["rt_ms"].isna() & ~((table["participant"] == 2) & (table["trial"] == 18))
    same_no_response = table[no_response & (table["pair_type"] == "same")]["angle"].value_counts()
    assert same_no_response.get(150, 0) == 22 and same_no_response.get(0, 0) == 0
    assert "przy 150° są 22 próby bez odpowiedzi w limicie 7,5 s" in answer and "przy 0° takich prób nie było" in answer


def test_lab03_checks_are_for_tasks_b1_b2_and_b3():
    notebook = read(LAB03)
    checks = checks_in(notebook)
    assert [arguments["task"] for arguments in checks.values()] == ["B1", "B2", "B3"]
    for arguments in checks.values():
        assert text(notebook, arguments["value"].replace("_", "-")) == f"{arguments['value']} = None"
        assert arguments["hint"]
    assert "zadań B1, B2 i B3" in text(notebook, "check-function-intro")


def test_lab03_expected_results_follow_from_the_tasks(table):
    notebook = read(LAB03)
    checks = {arguments["task"]: arguments for arguments in checks_in(notebook).values()}
    same = table[table["pair_type"] == "same"]
    mirror = table[table["pair_type"] == "mirror"]

    b1 = checks["B1"]
    accuracy_150 = same.loc[same["angle"] == 150, "correct"].mean()
    assert abs(b1["expected"] - accuracy_150) < b1["tolerance"] / 10
    for mistake in [
        mirror.loc[mirror["angle"] == 150, "correct"].mean(),  # mirror pairs
        table.loc[table["angle"] == 150, "correct"].mean(),  # both pair types
        1 - accuracy_150,  # proportion of errors
    ]:
        assert abs(mistake - b1["expected"]) > b1["tolerance"], mistake

    b2 = checks["B2"]
    mirror_means = correct_means(table, "mirror")
    assert abs(b2["expected"] - mirror_means[0]) < b2["tolerance"] / 10
    without_correct_selection = mirror.loc[mirror["angle"] == 0, "rt_ms"].mean()
    assert abs(without_correct_selection - b2["expected"]) > b2["tolerance"]
    assert abs(correct_means(table, "same")[0] - b2["expected"]) > b2["tolerance"]
    check_intro = text(notebook, "mirror-0-mean-check-intro")
    assert f"ok. {polish(without_correct_selection, 1)} ms, czyli o ok. {without_correct_selection - mirror_means[0]:.0f} ms więcej" in check_intro
    assert "Tolerancja wynosi tu 0,5 ms" in check_intro and b2["tolerance"] == 0.5

    b3 = checks["B3"]
    increase = mirror_means[3] - mirror_means[0]
    assert abs(b3["expected"] - increase) < b3["tolerance"] / 10
    same_means = correct_means(table, "same")
    for mistake in [
        mirror.loc[mirror["angle"] == 150, "rt_ms"].mean() - without_correct_selection,  # without the correct responses
        same_means[3] - same_means[0],  # pairs of the same figure
    ]:
        assert abs(mistake - b3["expected"]) > b3["tolerance"], mistake
    assert b3["tolerance"] == 0.5 and "0,5 ms, tak jak w zadaniu B2" in text(notebook, "mirror-increase-check-intro")
    assert b1["tolerance"] == 0.01


def test_lab03_b4_and_part_c_numbers_match_the_data(table):
    notebook = read(LAB03)
    same_means = correct_means(table, "same")
    mirror_means = correct_means(table, "mirror")
    same_increase = same_means[3] - same_means[0]
    mirror_increase = mirror_means[3] - mirror_means[0]

    task = text(notebook, "task-mirror-comparison")
    assert f"ok. {same_means[0]:.0f} ms przy kącie 0° i wzrost o ok. {same_increase:.0f} ms" in task
    assert f"ok. {mirror_means[0]:.0f} ms przy kącie 0° (wynik zadania B2) i wzrost o ok. {mirror_increase:.0f} ms" in task
    answer = text(notebook, "mirror-comparison-answer")
    assert f"ok. {polish(mirror_increase / 1000, 1)} s wobec ok. {polish(same_increase / 1000, 2)} s" in answer
    assert f"ok. {polish(mirror_means[0] / 1000, 1)} s wobec ok. {polish(same_means[0] / 1000, 1)} s" in answer
    assert mirror_increase < same_increase and mirror_means[0] > same_means[0] and mirror_means[3] > mirror_means[0]
    assert f"{table['participant'].nunique()} osób studiujących psychologię" in answer

    questions = text(notebook, "rotation-questions")
    fast = table[table["rt_ms"] < 200]
    assert "6 prób, od 18 do 145 ms, i wszystkie zakończyły się błędną odpowiedzią" in questions
    assert (len(fast), fast["rt_ms"].min(), fast["rt_ms"].max(), fast["correct"].sum()) == (6, 18, 145, 0)
    rounded = ", ".join(f"{mean:.0f}" for mean in mirror_means[:3]) + f" i {mirror_means[3]:.0f}"
    assert f"wynoszą ok. {rounded} ms" in questions
    assert f"ok. {mirror_means[3]:.0f} ms wobec ok. {same_means[3]:.0f} ms" in questions
    assert max(mirror_means) < 3500, "the question asks for the same y axis, up to 3500 ms"
    assert "Pojawi się liczba bliska 0,981." in text(notebook, "same-accuracy-0")


def test_lab03_demonstration_shows_both_images_with_attribution():
    demo = text(read(LAB03), "rotation-demo")
    assert demo.index("data/figure_pair_1.jpg") < demo.index("data/figure_pair_2.jpg") < demo.index("<summary>Sprawdź odpowiedź</summary>")
    attribution = demo.split("data/figure_pair_2.jpg)")[1].split("<details>")[0]
    for part in ["G. Ganis i R. Kievit", "doi:10.6084/m9.figshare.1045385.v13", "CC BY 4.0", "https://creativecommons.org/licenses/by/4.0/", "bez zmian"]:
        assert part in attribution, part
    answer = demo.split("<summary>Sprawdź odpowiedź</summary>")[1]
    assert "Obraz 1: to ta sama figura" in answer and "Obraz 2: to inna figura" in answer and "o 100°" in answer
