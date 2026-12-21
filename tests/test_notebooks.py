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
- Every code cell in a lab notebook follows a Markdown cell that says what the
  student should do with it.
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
ACTIVITY_LABELS = ("**Uruchom**", "**Wykonaj samodzielnie**")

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
        "method-definition",
        "scatter-plot",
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
def test_lab_code_cells_follow_an_activity_label(path):
    unlabelled = []
    last_markdown = ""
    for cell in read(path).cells:
        if cell.cell_type == "markdown":
            last_markdown = cell.source
        elif cell.cell_type == "code" and not any(
            label in last_markdown for label in ACTIVITY_LABELS
        ):
            unlabelled.append(cell.id)
    assert unlabelled == []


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
    stated = [f"{polish(value)} s" for value in means.values()]
    assert stated == ["15,1 s", "23,0 s", "7,9 s"]
    for cell_id in ["means-interpretation", "summary"]:
        text = cell_by_id(notebook, cell_id).source
        assert all(value in text for value in stated), cell_id

    above = int((table["Incongruent"] > table["Congruent"]).sum())
    below = int((table["Incongruent"] < table["Congruent"]).sum())
    assert above + below == len(table)
    interpretation = cell_by_id(notebook, "scatter-interpretation").source
    assert f"{above} ze {len(table)}" in interpretation
    assert f"{below} punkty" in interpretation
    assert f"{above} ze {len(table)}" in cell_by_id(notebook, "summary").source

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
