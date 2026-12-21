"""Smoke tests for the student environment defined in pyproject.toml.

They check that the locked dependencies import and work together on the
current operating system: data round trips between pandas, PyArrow and DuckDB
on paths with spaces and Polish characters, plotting without a display, and a
Jupyter kernel that runs in this environment.
"""

import importlib
import shutil
import subprocess
import sys
import warnings
from pathlib import Path

import pytest

STUDENT_PACKAGES = ["duckdb", "jupyterlab", "matplotlib", "numpy", "pandas", "pyarrow"]


def test_python_version_matches_project():
    assert sys.version_info[:2] == (3, 14)


@pytest.mark.parametrize("name", STUDENT_PACKAGES)
def test_student_package_imports(name):
    module = importlib.import_module(name)
    assert module.__version__


def test_pandas_pyarrow_duckdb_round_trip(tmp_path):
    import duckdb
    import pandas as pd
    import pyarrow.parquet as pq

    folder = tmp_path / "dane ćwiczeń zażółć gęślą jaźń"
    folder.mkdir()
    frame = pd.DataFrame(
        {
            "participant": ["p01", "p02", "p03", "p04"],
            "condition": ["zgodny", "niezgodny", "zgodny", "niezgodny"],
            "rt_ms": [512.0, 634.5, 498.25, 701.0],
        }
    )
    csv_path = folder / "próba.csv"
    parquet_path = folder / "próba.parquet"
    frame.to_csv(csv_path, index=False, encoding="utf-8")
    frame.to_parquet(parquet_path)

    pd.testing.assert_frame_equal(pd.read_csv(csv_path, encoding="utf-8"), frame)
    assert pq.read_table(parquet_path).num_rows == len(frame)

    expected = [("niezgodny", 667.75), ("zgodny", 505.125)]
    query = "SELECT condition, avg(rt_ms) FROM {} GROUP BY condition ORDER BY condition"
    with duckdb.connect() as con:
        assert con.execute(query.format("read_csv(?)"), [str(csv_path)]).fetchall() == expected
        assert con.execute(query.format("read_parquet(?)"), [str(parquet_path)]).fetchall() == expected
        con.register("trials", frame)
        assert con.execute(query.format("trials")).fetchall() == expected
        result = con.execute(query.format("trials")).df()
    assert list(result.columns) == ["condition", "avg(rt_ms)"]


def test_matplotlib_saves_polish_text_without_display(tmp_path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    output = tmp_path / "wykres próby.png"
    fig, ax = plt.subplots()
    ax.plot([1, 2, 3], [512, 634, 498], marker="o")
    ax.set_title("Czas reakcji w kolejnych próbach — zażółć gęślą jaźń")
    ax.set_xlabel("Numer próby")
    ax.set_ylabel("Czas reakcji [ms]")
    with warnings.catch_warnings():
        warnings.simplefilter("error")  # a missing glyph for a Polish letter fails the test
        fig.savefig(output)
    plt.close(fig)
    assert output.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_jupyter_command_reports_jupyterlab_version():
    import jupyterlab

    jupyter = shutil.which("jupyter", path=str(Path(sys.executable).parent))
    assert jupyter, "the jupyter command is missing from the environment"
    result = subprocess.run(
        [jupyter, "lab", "--version"], capture_output=True, text=True, timeout=120, check=True
    )
    assert result.stdout.strip() == jupyterlab.__version__


def test_python_kernel_runs_in_this_environment():
    from jupyter_client.manager import start_new_kernel

    kernel_manager, client = start_new_kernel(kernel_name="python3", startup_timeout=120)
    try:
        output = []

        def collect(message):
            if message["msg_type"] == "stream":
                output.append(message["content"]["text"])

        code = "import sys, duckdb, pandas\nprint(sys.executable)"
        reply = client.execute_interactive(code, timeout=120, output_hook=collect)
    finally:
        client.stop_channels()
        kernel_manager.shutdown_kernel(now=True)

    assert reply["content"]["status"] == "ok"
    assert Path("".join(output).strip()).resolve() == Path(sys.executable).resolve()
