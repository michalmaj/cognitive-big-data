"""Checks for the course notebooks.

- Every notebook in the repository (tracked, or not ignored by Git) is stored
  without outputs and execution counts, so diffs stay readable and no stale
  results are published.
- Every lab notebook runs from top to bottom in a fresh kernel, in its own
  folder, as Kernel > Restart Kernel and Run All Cells would run it. The
  results are not written back to the files.
- Links in lab notebooks point to existing files, and links into a notebook
  point to an existing cell id (#cell-id=<id>), the only fragment form that
  JupyterLab opens reliably.
- Every code cell in a lab notebook follows Markdown text: directly, or after
  one other code cell. Whether that text says clearly what to do is a matter
  for review, not for a test.
- Technical code, which students run but need not read, is collapsed.
- Cells that explain a concept keep their ids, because other notebooks link to
  them.
- Numbers and data excerpts stated in the text of a notebook match the data
  and what the code computes.
"""

import functools
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

import nbformat
import pytest
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
LABS = ROOT / "labs"
CELL_ID = "cell-id="

# Cells with the explanation of a concept. Links from other notebooks point to
# these ids, so an id may change only together with every link to it.
CANONICAL_CELLS = {
    "labs/lab00/lab00.ipynb": [
        "title",
        "activity-labels",
        "notebook-cells",
        "run-cell",
        "environment-check-intro",
        "kernel-definition",
        "variable-definition",
        "execution-order",
        "edit-cell",
        "kernel-restart",
        "error-message",
        "save-notebook",
        "file-location",
        "notebook-links",
    ],
    "labs/lab01/lab01.ipynb": [
        "stroop-task",
        "condition-definition",
        "data-description",
        "csv-definition",
        "function-call",
        "dataframe-definition",
        "column-selection",
        "mean-definition",
        "example-mean-intro",
        "method-definition",
        "scatter-plot",
        "effect-column-intro",
        "positive-count-intro",
        "observation-vs-conclusion",
        "operationalization",
        "cannot-conclude",
    ],
}

MARKDOWN_LINK = re.compile(r"\]\(([^()\s]*(?:\([^()\s]*\)[^()\s]*)*)\)")
HREF = re.compile(r"href=\"([^\"]+)\"")
CODE = re.compile(r"```.*?```|`[^`\n]*`", re.DOTALL)  # code examples, not links


def notebooks_in(folder):
    return sorted(
        path
        for path in folder.rglob("*.ipynb")
        if ".ipynb_checkpoints" not in path.parts and ".venv" not in path.parts
    )


def repository_notebooks():
    """Notebooks that Git tracks or would add; ignored files are never published."""
    listed = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", "*.ipynb"],
        cwd=ROOT,
        capture_output=True,
        check=True,
    ).stdout.decode("utf-8")
    return sorted(ROOT / name for name in listed.split("\0") if name and (ROOT / name).exists())


def lab_notebooks():
    return notebooks_in(LABS)


def name(path):
    return path.relative_to(ROOT).as_posix()


def read(path):
    return nbformat.read(path, as_version=4)


def test_lab_notebooks_exist():
    assert lab_notebooks()


@pytest.mark.parametrize("path", repository_notebooks(), ids=name)
def test_notebook_is_stored_without_outputs(path):
    notebook = read(path)
    nbformat.validate(notebook)
    with_results = [
        cell.id
        for cell in notebook.cells
        if cell.cell_type == "code" and (cell.outputs or cell.execution_count is not None)
    ]
    assert with_results == [], "clear the outputs (Edit > Clear Outputs of All Cells) and save"


@functools.cache
def executed(path):
    """Run a notebook in a fresh kernel in its own folder; the file is not changed."""
    notebook = read(path)
    client = NotebookClient(
        notebook,
        timeout=600,
        kernel_name="python3",
        resources={"metadata": {"path": str(path.parent)}},
    )
    client.execute()  # raises CellExecutionError if any cell fails
    return notebook


@pytest.mark.parametrize("path", lab_notebooks(), ids=name)
def test_lab_notebook_runs_in_a_fresh_kernel(path):
    notebook = executed(path)
    errors = [
        output
        for cell in notebook.cells
        if cell.cell_type == "code"
        for output in cell.outputs
        if output.output_type == "error"
    ]
    assert errors == []


def test_lab00_environment_check_prints_what_the_notebook_describes():
    notebook = executed(LABS / "lab00" / "lab00.ipynb")
    cell = next(cell for cell in notebook.cells if cell.id == "environment-check")
    lines = "".join(output.get("text", "") for output in cell.outputs).splitlines()
    version = lines[0].removeprefix("Wersja Pythona: ")
    prefix = lines[1].removeprefix("Środowisko Pythona: ")
    assert version.startswith("3.14"), lines
    assert Path(prefix) == Path(sys.prefix), lines
    assert Path(prefix).name == ".venv", lines


def test_lab00_environment_check_is_collapsed_technical_code():
    cell = cell_by_id(read(LABS / "lab00" / "lab00.ipynb"), "environment-check")
    assert cell.metadata.get("jupyter", {}).get("source_hidden") is True
    assert cell.source.startswith("# "), "the first line, shown when collapsed, says what the cell is"


def links_in(notebook):
    for cell in notebook.cells:
        if cell.cell_type == "markdown":
            text = CODE.sub("", cell.source)
            for target in MARKDOWN_LINK.findall(text) + HREF.findall(text):
                yield cell.id, target


def link_problem(source, target):
    parts = urlsplit(target)
    if parts.scheme or parts.netloc:
        return None  # a web address
    path = (source.parent / unquote(parts.path)).resolve() if parts.path else source
    if not path.exists():
        return "points to a missing file"
    if not parts.fragment or path.suffix != ".ipynb":
        return None
    fragment = unquote(parts.fragment)
    if not fragment.startswith(CELL_ID):
        return f"must link to a cell as #{CELL_ID}<cell id>"
    if fragment.removeprefix(CELL_ID) not in {cell.id for cell in read(path).cells}:
        return "points to a cell id that the notebook does not have"
    return None


@pytest.mark.parametrize("path", lab_notebooks(), ids=name)
def test_lab_notebook_links_resolve(path):
    problems = [
        f"cell {cell_id}: {target!r} {problem}"
        for cell_id, target in links_in(read(path))
        if (problem := link_problem(path, target))
    ]
    assert problems == []


@pytest.mark.parametrize("path", lab_notebooks(), ids=name)
def test_lab_code_cells_follow_markdown_text(path):
    cells = read(path).cells
    assert cells[0].cell_type == "markdown"
    assert all(cell.source.strip() for cell in cells if cell.cell_type == "markdown")
    too_far_from_text = []
    code_in_a_row = 0
    for cell in cells:
        code_in_a_row = code_in_a_row + 1 if cell.cell_type == "code" else 0
        if code_in_a_row > 2:
            too_far_from_text.append(cell.id)
    assert too_far_from_text == [], "at most two code cells in a row"


@pytest.mark.parametrize("notebook", sorted(CANONICAL_CELLS))
def test_canonical_cells_keep_their_ids(notebook):
    ids = {cell.id for cell in read(ROOT / notebook).cells}
    assert [cell_id for cell_id in CANONICAL_CELLS[notebook] if cell_id not in ids] == []


def cell_by_id(notebook, cell_id):
    return next(cell for cell in notebook.cells if cell.id == cell_id)


def printed_text(notebook, cell_id):
    return "".join(output.get("text", "") for output in cell_by_id(notebook, cell_id).outputs)


def polish(number, decimals=1):
    return f"{number:.{decimals}f}".replace(".", ",")


def test_lab01_text_matches_the_data_and_computed_results():
    import pandas as pd

    data = LABS / "lab01" / "data" / "stroop.csv"
    table = pd.read_csv(data)
    notebook = executed(LABS / "lab01" / "lab01.ipynb")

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
    assert f"pojawi się `{above} {below}`" in cell_by_id(notebook, "positive-count-intro").source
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
    assert excerpt.splitlines() == data.read_text(encoding="utf-8").splitlines()[:3]

    plot = cell_by_id(notebook, "scatter-plot-code")
    assert any("image/png" in output.get("data", {}) for output in plot.outputs)


def test_lab01_scatter_plot_has_equal_axes():
    """Both axes have the same range and the same scale, so the diagonal is at 45 degrees."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import pandas as pd

    source = cell_by_id(read(LABS / "lab01" / "lab01.ipynb"), "scatter-plot-code").source
    namespace = {"stroop": pd.read_csv(LABS / "lab01" / "data" / "stroop.csv")}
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
    source = cell_by_id(read(LABS / "lab01" / "lab01.ipynb"), "stroop-demo").source
    _, list_a, list_b = re.split(r"\*\*Lista [AB]\*\*", source)

    def words(text):
        return re.findall(r'<span style="color: (#[0-9a-f]{6})">\*\*(\w+)\*\*</span>', text)

    assert len(words(list_a)) == len(words(list_b)) == 8
    assert all(colours[colour] == name for colour, name in words(list_a))
    assert all(colours[colour] != name and name in colours.values() for colour, name in words(list_b))


def lab01_checks():
    """The check cells of Lab01 and the keyword arguments of their check_number call."""
    import ast

    checks = {}
    for cell in read(LABS / "lab01" / "lab01.ipynb").cells:
        if cell.cell_type == "code" and cell.source.startswith("check_number("):
            call = ast.parse(cell.source).body[0].value
            checks[cell.id] = {
                keyword.arg: (keyword.value.id if isinstance(keyword.value, ast.Name) else ast.literal_eval(keyword.value))
                for keyword in call.keywords
            }
    return checks


def test_lab01_checks_report_unsolved_tasks_in_a_fresh_kernel():
    notebook = executed(LABS / "lab01" / "lab01.ipynb")
    checks = lab01_checks()
    assert [arguments["task"] for arguments in checks.values()] == ["B1", "B2", "B4"]
    for cell_id, arguments in checks.items():
        task_cell = cell_by_id(notebook, arguments["value"].replace("_", "-"))
        assert task_cell.source == f"{arguments['value']} = None"
        expected = f"Zadanie {arguments['task']}: jeszcze nierozwiązane."
        assert printed_text(notebook, cell_id).startswith(expected), cell_id


def test_lab01_expected_results_follow_from_the_tasks():
    import pandas as pd

    checks = {arguments["task"]: arguments for arguments in lab01_checks().values()}
    assert checks["B1"]["expected"] == (18 + 22 + 29) / 3
    table = pd.read_csv(LABS / "lab01" / "data" / "stroop.csv")
    person_1 = table[table["PPNR"] == 1].iloc[0]
    assert abs(checks["B2"]["expected"] - (person_1["Incongruent"] - person_1["Congruent"])) < 1e-9
    effect_mean = (table["Incongruent"] - table["Congruent"]).mean()
    assert abs(checks["B4"]["expected"] - effect_mean) < 0.001
    for arguments in checks.values():
        assert 0 < arguments["tolerance"] <= 0.01
        assert arguments["hint"]


def check_number_from_lab01():
    source = cell_by_id(read(LABS / "lab01" / "lab01.ipynb"), "check-function").source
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


@pytest.mark.parametrize("path", lab_notebooks(), ids=name)
def test_lab_cells_that_define_functions_are_collapsed_technical_code(path):
    """Students use functions but do not write them yet; code that defines one is technical."""
    import ast

    shown = []
    for cell in read(path).cells:
        if cell.cell_type != "code":
            continue
        nodes = ast.walk(ast.parse(cell.source))
        defines = any(isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.Lambda)) for node in nodes)
        collapsed = cell.metadata.get("jupyter", {}).get("source_hidden") is True
        if defines and not (collapsed and cell.source.startswith("# ")):
            shown.append(cell.id)
    assert shown == [], "collapse the cell and start it with a comment that says what it does"

