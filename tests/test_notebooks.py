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
