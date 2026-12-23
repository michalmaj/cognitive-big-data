"""Checks that apply to every notebook under labs/.

What a test can check is structure; whether the text is clear, natural and
in the right order for a beginner is a matter for review, not for a test.

- Every notebook in the repository (tracked, or not ignored by Git) is stored
  without outputs and execution counts, so diffs stay readable and no stale
  results are published.
- Every notebook runs from top to bottom in a fresh kernel, in its own folder,
  as Kernel > Restart Kernel and Run All Cells would run it, without errors and
  without unexpected messages on stderr (warnings). The results are not
  written back to the files.
- Links point to existing files, and links into a notebook point to an
  existing cell id (#cell-id=<id>), the only fragment form that JupyterLab
  opens reliably.
- The concept index (labs/concepts.ipynb) lists the cells that explain a
  concept. It is the only list of these stable link targets: a link from one
  lab to another must point to a cell in the index, and renaming an indexed
  cell id breaks the index link, which the link test reports.
- Headings form an outline: one level-1 heading, in the first cell, and no
  skipped levels, so the Table of Contents of JupyterLab nests correctly.
- Cell ids are readable: a random id means the cell was copied or created in
  JupyterLab, which breaks links to it.
- Collapsed code is technical code; its first line, the only one shown, is a
  comment that says what it does. Code that students learn from stays visible.
- A Markdown cell that students edit ends with a horizontal line (---), under
  which they write. It holds no model answer: the answer is in the next cell,
  so that double-clicking the cell does not show it.
- Every copy of the check_number cell is the one from Lab01, and every check
  reports an unsolved task in a fresh kernel.
- Part C of every lab after Lab00 needs new code cells, so it links to the
  one explanation of adding a code cell, in Lab00.

Facts that belong to one lab (numbers in the text, data excerpts, plots) are
tested in tests/test_labNN.py.
"""

import re
from urllib.parse import unquote, urlsplit

import nbformat
import pytest

from notebook_tools import (
    CONCEPT_INDEX,
    LAB01,
    LABS,
    cell_by_id,
    checks_in,
    executed,
    lab_notebooks,
    name,
    printed_text,
    read,
    repository_notebooks,
)

CELL_ID = "cell-id="

# Lines that the environment or a dependency may print to stderr in a cell,
# independently of the notebook's code. Each needs a reason; nothing else is
# silenced.
KNOWN_ENVIRONMENT_MESSAGES = {
    # matplotlib prints this once per computer, on the first import, if building
    # its font cache takes more than 5 seconds.
    "Matplotlib is building the font cache; this may take a moment.",
}

MARKDOWN_LINK = re.compile(r"\]\(([^()\s]*(?:\([^()\s]*\)[^()\s]*)*)\)")
HREF = re.compile(r"href=\"([^\"]+)\"")
CODE = re.compile(r"```.*?```|`[^`\n]*`", re.DOTALL)  # code examples, not links
HEADING = re.compile(r"^(#{1,6})\s", re.MULTILINE)
# JupyterLab gives a pasted or new cell a UUID; nbformat makes 8 hex digits.
GENERATED_ID = re.compile(r"^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$|^[0-9a-f]{8}$")


def test_lab_notebooks_exist():
    assert lab_notebooks()
    assert CONCEPT_INDEX in lab_notebooks()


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


@pytest.mark.parametrize("path", lab_notebooks(), ids=name)
def test_lab_notebook_prints_no_unexpected_messages_to_stderr(path):
    """A warning in a clean run would confuse students; fix its cause instead of hiding it."""
    unexpected = [
        f"cell {cell.id}: {line}"
        for cell in executed(path).cells
        if cell.cell_type == "code"
        for output in cell.outputs
        if output.output_type == "stream" and output.name == "stderr"
        for line in output.text.splitlines()
        if line.strip() and line.strip() not in KNOWN_ENVIRONMENT_MESSAGES
    ]
    assert unexpected == []


def cell_links(cell):
    if cell.cell_type == "markdown":
        text = CODE.sub("", cell.source)
        yield from MARKDOWN_LINK.findall(text) + HREF.findall(text)


def links_in(notebook):
    for cell in notebook.cells:
        for target in cell_links(cell):
            yield cell.id, target


def resolve(source, target):
    """The file and the cell id a link points to; None for a web address."""
    parts = urlsplit(target)
    if parts.scheme or parts.netloc:
        return None
    path = (source.parent / unquote(parts.path)).resolve() if parts.path else source
    return path, unquote(parts.fragment)


def link_problem(source, target):
    if not (resolved := resolve(source, target)):
        return None  # a web address
    path, fragment = resolved
    if not path.exists():
        return "points to a missing file"
    if not fragment or path.suffix != ".ipynb":
        return None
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


def index_entries():
    """Links in the lab sections of the concept index, one cell per lab after the introduction."""
    notebook = read(CONCEPT_INDEX)
    sections = notebook.cells[1:]
    assert [cell.id for cell in sections if not re.fullmatch(r"lab\d{2}-concepts", cell.id)] == []
    return [resolve(CONCEPT_INDEX, target) for cell in sections for target in cell_links(cell)]


def indexed_cells():
    """(notebook, cell id) of every entry in the concept index."""
    return {(path, fragment.removeprefix(CELL_ID)) for path, fragment in index_entries()}


def test_concept_index_entries_are_cells_of_lab_notebooks():
    entries = index_entries()
    assert entries
    wrong = [
        f"{path}#{fragment}"
        for path, fragment in entries
        if not (path.parent.parent == LABS and path.suffix == ".ipynb" and fragment.startswith(CELL_ID))
    ]
    assert wrong == [], "each entry links to a cell (#cell-id=) of a notebook in labs/labNN/"
    assert len(set(entries)) == len(entries), "each cell is listed once"


@pytest.mark.parametrize("path", [p for p in lab_notebooks() if p != CONCEPT_INDEX], ids=name)
def test_links_to_another_lab_point_to_cells_in_the_concept_index(path):
    """These cell ids are a stable interface between labs, so the index must list them."""
    indexed = indexed_cells()
    missing = []
    for cell_id, target in links_in(read(path)):
        resolved = resolve(path, target)
        if not resolved or resolved[0].parent == path.parent or not resolved[1].startswith(CELL_ID):
            continue
        target_cell = (resolved[0], resolved[1].removeprefix(CELL_ID))
        if target_cell not in indexed:
            missing.append(f"cell {cell_id}: {target!r}")
    assert missing == [], f"add these cells to {name(CONCEPT_INDEX)}"


@pytest.mark.parametrize("path", lab_notebooks(), ids=name)
def test_lab_notebook_starts_with_text_and_has_no_empty_text_cells(path):
    cells = read(path).cells
    assert cells[0].cell_type == "markdown"
    assert [cell.id for cell in cells if cell.cell_type == "markdown" and not cell.source.strip()] == []


@pytest.mark.parametrize("path", lab_notebooks(), ids=name)
def test_lab_cells_for_student_answers_hold_no_model_answer(path):
    answer_cells = [
        cell for cell in read(path).cells if cell.cell_type == "markdown" and cell.source.rstrip().endswith("\n---")
    ]
    assert [cell.id for cell in answer_cells if "<details>" in cell.source] == []


@pytest.mark.parametrize("path", lab_notebooks(), ids=name)
def test_lab_notebook_headings_form_an_outline(path):
    cells = read(path).cells
    headings = [
        (cell.id, len(match.group(1)))
        for cell in cells
        if cell.cell_type == "markdown"
        for match in HEADING.finditer(re.sub(r"```.*?```", "", cell.source, flags=re.DOTALL))
    ]
    assert headings[:1] == [(cells[0].id, 1)], "the first cell starts with the level-1 heading"
    assert [cell_id for cell_id, level in headings if level == 1] == [cells[0].id], "one level-1 heading"
    skipped = [
        f"cell {cell_id}: level {level} after level {previous}"
        for (_, previous), (cell_id, level) in zip(headings, headings[1:])
        if level > previous + 1
    ]
    assert skipped == []


@pytest.mark.parametrize("path", lab_notebooks(), ids=name)
def test_lab_cell_ids_are_not_generated(path):
    generated = [cell.id for cell in read(path).cells if GENERATED_ID.match(cell.id)]
    assert generated == [], "give the cell a readable id in the .ipynb file (copying a cell gives it a random one)"


@pytest.mark.parametrize("path", lab_notebooks(), ids=name)
def test_lab_collapsed_cells_start_with_a_comment(path):
    uncommented = [
        cell.id
        for cell in read(path).cells
        if cell.cell_type == "code"
        and cell.metadata.get("jupyter", {}).get("source_hidden") is True
        and not cell.source.startswith("# ")
    ]
    assert uncommented == [], "the first line, shown when collapsed, says what the cell is for"


@pytest.mark.parametrize("path", lab_notebooks(), ids=name)
def test_lab_check_number_cell_is_the_one_from_lab01(path):
    """Students meet the same checking cell in every lab; it changes in one place only."""
    reference = cell_by_id(read(LAB01), "check-function")
    copies = [cell for cell in read(path).cells if cell.cell_type == "code" and "def check_number(" in cell.source]
    for cell in copies:
        assert cell.id == "check-function"
        assert cell.source == reference.source
        assert cell.metadata.get("jupyter") == reference.metadata.get("jupyter")


NOTEBOOKS_WITH_CHECKS = [path for path in lab_notebooks() if checks_in(read(path))]


@pytest.mark.parametrize("path", NOTEBOOKS_WITH_CHECKS, ids=name)
def test_lab_checks_report_unsolved_tasks_in_a_fresh_kernel(path):
    """Run All does not stop at an unsolved task: its value is None and the check says so."""
    notebook = executed(path)
    for cell_id, arguments in checks_in(notebook).items():
        unsolved = f"{arguments['value']} = None"
        assert any(cell.source == unsolved for cell in notebook.cells), f"no cell {unsolved!r}"
        expected = f"Zadanie {arguments['task']}: jeszcze nierozwiązane."
        assert printed_text(notebook, cell_id).startswith(expected), cell_id


def test_some_lab_uses_checks():
    assert LAB01 in NOTEBOOKS_WITH_CHECKS


ADD_CODE_CELL = (LABS / "lab00" / "lab00.ipynb", f"{CELL_ID}add-code-cell")


@pytest.mark.parametrize("path", [p for p in lab_notebooks() if any(c.id == "part-c" for c in read(p).cells)], ids=name)
def test_part_c_links_to_adding_a_code_cell(path):
    """Part C needs new code cells; it links to the one explanation of adding them, in Lab00."""
    part_c = cell_by_id(read(path), "part-c")
    assert ADD_CODE_CELL in [resolve(path, target) for target in cell_links(part_c)]


def test_every_lab_after_lab00_has_part_c():
    labs = sorted(p for p in lab_notebooks() if p.parent.name.startswith("lab") and p.parent.name != "lab00")
    labs = [p for p in labs if p.name == f"{p.parent.name}.ipynb"]
    assert labs and all(any(c.id == "part-c" for c in read(p).cells) for p in labs)
