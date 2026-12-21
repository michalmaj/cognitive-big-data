"""Prepare the Lab01 data file from the original Stroop data.

The original file (labs/lab01/data/raw/stroop.csv, from
https://github.com/Lakens/Stroop) separates columns with spaces, although its
name ends in .csv. This script writes the same table with commas, so that the
notebook can read it with default settings. Values, column names and row
order are copied unchanged, as text, so no number is rounded or reformatted.

    uv run --locked python scripts/prepare_lab01_stroop.py

The script checks the shape of the original table and stops if it differs
from what the course expects.
"""

import argparse
import csv
import io
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "labs" / "lab01" / "data" / "raw" / "stroop.csv"
PREPARED = ROOT / "labs" / "lab01" / "data" / "stroop.csv"
HEADER = ["PPNR", "Congruent", "Incongruent", "Year"]
ROWS = 131


def prepare(raw_text):
    """Return the table from raw_text (space-separated) as comma-separated text."""
    rows = [line.split(" ") for line in raw_text.splitlines()]
    if rows[0] != HEADER:
        raise ValueError(f"unexpected header: {rows[0]}")
    if len(rows) != ROWS + 1:
        raise ValueError(f"expected {ROWS} data rows, found {len(rows) - 1}")
    for number, row in enumerate(rows[1:], start=2):
        if len(row) != len(HEADER) or not all(row):
            raise ValueError(f"line {number}: expected {len(HEADER)} values, found {row}")
    output = io.StringIO()
    csv.writer(output, lineterminator="\n").writerows(rows)
    return output.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--raw", type=Path, default=RAW, help="original file")
    parser.add_argument("--output", type=Path, default=PREPARED, help="file to write")
    args = parser.parse_args()
    text = prepare(args.raw.read_text(encoding="utf-8"))
    args.output.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {args.output} ({len(text.encode('utf-8'))} bytes)")


if __name__ == "__main__":
    main()
