"""Facts of Lab01, computed independently from the data file.

Numbers and data excerpts stated in the text match the data and what the code
computes; the plot has equal axes; the demonstration lists are what the text
says; the expected results of the tasks follow from the data; check_number
prints its four messages.
"""

import re

from notebook_tools import LAB01, LABS, cell_by_id, checks_in, executed, printed_text, read

DATA = LABS / "lab01" / "data" / "stroop.csv"


def polish(number, decimals=1):
    return f"{number:.{decimals}f}".replace(".", ",")


def test_lab01_text_matches_the_data_and_computed_results():
    import pandas as pd

    table = pd.read_csv(DATA)
    notebook = executed(LAB01)

    means = {
        "congruent-mean": table["Congruent"].mean(),
        "incongruent-mean": table["Incongruent"].mean(),
        "mean-difference": table["Incongruent"].mean() - table["Congruent"].mean(),
    }
    for cell_id, value in means.items():
        assert round(float(printed_text(notebook, cell_id)), 9) == round(value, 9), cell_id
    assert "48 / 3 = 16" in cell_by_id(notebook, "mean-definition").source
    assert printed_text(notebook, "example-mean") == "16.0\n"
    stated = [f"{polish(value)} s" for value in means.values()]
    assert stated == ["15,1 s", "23,0 s", "7,9 s"]
    for cell_id in ["means-interpretation", "summary"]:
        text = cell_by_id(notebook, cell_id).source
        assert all(value in text for value in stated), cell_id

    above = int((table["Incongruent"] > table["Congruent"]).sum())
    below = int((table["Incongruent"] < table["Congruent"]).sum())
    assert above + below == len(table)
    assert (table["Incongruent"] == table["Congruent"]).sum() == 0
    assert printed_text(notebook, "positive-count") == f"{above} {below}\n"
    assert f"`{above} {below}`" in cell_by_id(notebook, "positive-count-intro").source
    interpretation = cell_by_id(notebook, "positive-count-interpretation").source
    assert f"{above} ze {len(table)}" in interpretation
    assert f"{below} osoby" in interpretation
    assert f"{above} + {below} = {len(table)}" in interpretation
    assert f"{above} ze {len(table)}" in cell_by_id(notebook, "summary").source
    assert f"{below} punktom" in cell_by_id(notebook, "below-diagonal-question").source
    assert str(above) not in cell_by_id(notebook, "scatter-interpretation").source

    person_2 = table[table["PPNR"] == 2].iloc[0]
    scatter = cell_by_id(notebook, "scatter-plot").source
    for column in ["Congruent", "Incongruent"]:
        assert f"{person_2[column]:g}".replace(".", ",") + " s" in scatter, column
    effect_2 = person_2["Incongruent"] - person_2["Congruent"]
    assert f"`{effect_2:.3f}` u osoby nr 2" in cell_by_id(notebook, "effect-sign").source

    description = cell_by_id(notebook, "data-description").source
    assert f"Tabela ma {len(table)} wierszy" in description
    assert f"od {table['PPNR'].min()} do {table['PPNR'].max()}" in description
    for column in ["Congruent", "Incongruent"]:
        lowest, highest = polish(table[column].min()), polish(table[column].max())
        assert f"od ok. {lowest} do ok. {highest}" in description, column
    years = " albo ".join(str(year) for year in sorted(table["Year"].unique()))
    assert years in description
    assert table.notna().all().all(), "the text says the table has no empty fields"

    excerpt = cell_by_id(notebook, "csv-definition").source.split("```text\n")[1].split("```")[0]
    assert excerpt.splitlines() == DATA.read_text(encoding="utf-8").splitlines()[:3]

    plot = cell_by_id(notebook, "scatter-plot-code")
    assert any("image/png" in output.get("data", {}) for output in plot.outputs)


def test_lab01_scatter_plot_has_equal_axes():
    """Both axes have the same range and the same scale, so the diagonal is at 45 degrees."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import pandas as pd

    source = cell_by_id(read(LAB01), "scatter-plot-code").source
    namespace = {"stroop": pd.read_csv(DATA)}
    exec(source.replace("plt.show()", ""), namespace)
    axes = plt.gca()
    axes.figure.canvas.draw()
    box = axes.get_window_extent()
    plt.close("all")
    assert axes.get_xlim() == axes.get_ylim() == (0.0, 40.0)
    assert axes.get_aspect() == 1.0
    assert abs(box.width - box.height) < 1


def test_lab01_stroop_demo_lists_are_congruent_and_incongruent():
    colours = {"#d62728": "CZERWONY", "#1f77b4": "NIEBIESKI", "#2ca02c": "ZIELONY", "#ff7f0e": "POMARAŃCZOWY"}
    source = cell_by_id(read(LAB01), "stroop-demo").source
    _, list_a, list_b = re.split(r"\*\*Lista [AB]\*\*", source)

    def words(text):
        return re.findall(r'<span style="color: (#[0-9a-f]{6})">\*\*(\w+)\*\*</span>', text)

    assert len(words(list_a)) == len(words(list_b)) == 8
    assert all(colours[colour] == name for colour, name in words(list_a))
    assert all(colours[colour] != name and name in colours.values() for colour, name in words(list_b))


def test_lab01_checks_are_for_tasks_b1_b2_and_b4():
    checks = checks_in(read(LAB01))
    assert [arguments["task"] for arguments in checks.values()] == ["B1", "B2", "B4"]
    for arguments in checks.values():
        assert cell_by_id(read(LAB01), arguments["value"].replace("_", "-")).source == f"{arguments['value']} = None"


def test_lab01_expected_results_follow_from_the_tasks():
    import pandas as pd

    checks = {arguments["task"]: arguments for arguments in checks_in(read(LAB01)).values()}
    assert checks["B1"]["expected"] == (18 + 22 + 29) / 3
    table = pd.read_csv(DATA)
    person_1 = table[table["PPNR"] == 1].iloc[0]
    assert abs(checks["B2"]["expected"] - (person_1["Incongruent"] - person_1["Congruent"])) < 1e-9
    effect_mean = (table["Incongruent"] - table["Congruent"]).mean()
    assert abs(checks["B4"]["expected"] - effect_mean) < 0.001
    for arguments in checks.values():
        assert 0 < arguments["tolerance"] <= 0.01
        assert arguments["hint"]


def check_number_from_lab01():
    source = cell_by_id(read(LAB01), "check-function").source
    namespace = {}
    exec(source, namespace)
    return namespace["check_number"]


def test_lab01_check_number_messages(capsys):
    import numpy as np
    import pandas as pd

    check_number = check_number_from_lab01()

    def message(value, expected=23.0, tolerance=0.01):
        check_number(task="B1", value=value, expected=expected, tolerance=tolerance, hint="Podpowiedź.")
        return capsys.readouterr().out

    assert message(None) == (
        "Zadanie B1: jeszcze nierozwiązane. Zastąp None obliczeniem i uruchom komórkę zadania.\n"
    )
    for correct in [(18 + 22 + 29) / 3, 23, 23.004, np.float64(23.0), np.int64(23)]:
        assert message(correct) == "Zadanie B1: wynik poprawny.\n", correct
    assert message(22.0) == "Zadanie B1: wynik niepoprawny (otrzymano 22). Podpowiedź.\n"
    assert message(-0.103, expected=0.103, tolerance=0.001).startswith("Zadanie B1: wynik niepoprawny")
    assert message(0.1, expected=0.103, tolerance=0.001).startswith("Zadanie B1: wynik niepoprawny")
    assert message(21.974 - 21.871, expected=0.103, tolerance=0.001) == "Zadanie B1: wynik poprawny.\n"
    for not_a_number in ["23", True, pd.Series([23.0]), [23.0]]:
        assert message(not_a_number).startswith("Zadanie B1: wynik nie jest liczbą."), not_a_number
