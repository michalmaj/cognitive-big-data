"""Helpers shared by the notebook tests: finding, reading and running notebooks."""

import ast
import functools
import subprocess
from pathlib import Path

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
LABS = ROOT / "labs"
CONCEPT_INDEX = LABS / "concepts.ipynb"
LAB00 = LABS / "lab00" / "lab00.ipynb"
LAB01 = LABS / "lab01" / "lab01.ipynb"
LAB02 = LABS / "lab02" / "lab02.ipynb"
LAB03 = LABS / "lab03" / "lab03.ipynb"
LAB04 = LABS / "lab04" / "lab04.ipynb"
LAB05 = LABS / "lab05" / "lab05.ipynb"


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
    """Every notebook under labs/: the labs and the concept index."""
    return notebooks_in(LABS)


def name(path):
    return path.relative_to(ROOT).as_posix()


def read(path):
    return nbformat.read(path, as_version=4)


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


def cell_by_id(notebook, cell_id):
    return next(cell for cell in notebook.cells if cell.id == cell_id)


def printed_text(notebook, cell_id):
    return "".join(output.get("text", "") for output in cell_by_id(notebook, cell_id).outputs)


def checks_in(notebook):
    """Cells that call check_number, with the keyword arguments of the call."""
    checks = {}
    for cell in notebook.cells:
        if cell.cell_type == "code" and cell.source.startswith("check_number("):
            call = ast.parse(cell.source).body[0].value
            checks[cell.id] = {
                keyword.arg: (keyword.value.id if isinstance(keyword.value, ast.Name) else ast.literal_eval(keyword.value))
                for keyword in call.keywords
            }
    return checks
