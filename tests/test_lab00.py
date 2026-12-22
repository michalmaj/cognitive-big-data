"""Facts of Lab00: the environment check prints what the notebook describes."""

import sys
from pathlib import Path

from notebook_tools import LAB00, cell_by_id, executed, read


def test_lab00_environment_check_prints_what_the_notebook_describes():
    notebook = executed(LAB00)
    cell = cell_by_id(notebook, "environment-check")
    lines = "".join(output.get("text", "") for output in cell.outputs).splitlines()
    version = lines[0].removeprefix("Wersja Pythona: ")
    prefix = lines[1].removeprefix("Środowisko Pythona: ")
    assert version.startswith("3.14"), lines
    assert Path(prefix) == Path(sys.prefix), lines
    assert Path(prefix).name == ".venv", lines


def test_lab00_environment_check_is_collapsed_technical_code():
    cell = cell_by_id(read(LAB00), "environment-check")
    assert cell.metadata.get("jupyter", {}).get("source_hidden") is True
    assert cell.source.startswith("# "), "the first line, shown when collapsed, says what the cell is"
