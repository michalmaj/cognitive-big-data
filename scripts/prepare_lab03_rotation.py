"""Prepare the Lab03 data file from the original mental rotation data.

The table labs/lab03/data/rotation.csv is made from the file
Behavioural_data.zip (the newer of the two files with this name, figshare
file 3702010) of the dataset by G. Ganis and R. Kievit (Journal of Open
Psychology Data, 2015, doi:10.5334/jopd.ai), published on figshare
(doi:10.6084/m9.figshare.1045385.v13). The archive holds one Excel workbook
per participant, sub1.xlsx to sub54.xlsx, each with 96 trials.

The original archive is not stored in this repository (it is larger than
1 MB). Download it from the address printed by

    uv run --locked python scripts/prepare_lab03_rotation.py --help

into a folder outside the course folder, then run

    uv run --locked --with openpyxl==3.1.5 python scripts/prepare_lab03_rotation.py --data PATH

openpyxl reads the Excel workbooks. It is needed only here, so it is not part
of the course environment.

The script checks the SHA-256 checksum of the archive and stops if it is
missing or differs from the published version. In each workbook it finds the
row of column names, takes the 96 trial rows below it and leaves out the
summary rows under the trials. It names the columns by their content: the
column that the authors' description calls the actual response holds the
expected key, and the other way round, so the script checks which column
holds the expected key ("[b]" for a pair of the same figure, "[n]" for a
mirror pair). It writes one row per trial: the participant number (from the
file name), the trial number, the pair type, the angle, the reaction time in
milliseconds (empty when none was recorded) and whether the response was
correct (1) or not (0). Stimulus file names, pressed keys and the
demographic information are not copied. Running the script again gives the
same bytes.
"""

import argparse
import hashlib
import io
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PREPARED = ROOT / "labs" / "lab03" / "data" / "rotation.csv"

ORIGINAL = {
    "name": "Behavioural_data.zip",
    "url": "https://ndownloader.figshare.com/files/3702010",
    "bytes": 1747699,
    "sha256": "3b56dde3defc36d54c85b671f83ade2f7ded685b326be973583ad115bb994e03",
}
PEOPLE = 54
TRIALS = 96
HEADER = ("Trial", "Condition", "Time", "response", "correct", "angle", "correct/incorrect")
# Stimulus file names, e.g. "R2_3_3_2_0Y150.pct": "R" marks a mirror pair,
# then the cube sequence, the orientation, and after "Y" the angle.
STIMULUS = re.compile(r"(R?)\d(?:_\d){3}_\d+Y(\d+)\.pct")
KEYS = {"same": "[b]", "mirror": "[n]"}
NO_RESPONSE = "[N/A]"
NO_TIME = "N/A"
COLUMNS = ["participant", "trial", "pair_type", "angle", "rt_ms", "correct"]


def expected_files():
    return (
        "Expected original file (figshare, doi:10.6084/m9.figshare.1045385.v13; the record has two files named "
        f"{ORIGINAL['name']}, use file 3702010):\n"
        f"  --data: {ORIGINAL['name']}  {ORIGINAL['url']}  {ORIGINAL['bytes']} bytes  sha256 {ORIGINAL['sha256']}"
    )


def read_original(path):
    """Return the bytes of the original archive, or stop with a message if it is not the expected one."""
    if path is None or not path.is_file():
        sys.exit(f"--data: file not found: {path}\n{expected_files()}")
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != ORIGINAL["sha256"]:
        sys.exit(f"--data: {path} is not the published {ORIGINAL['name']} (SHA-256 differs).\n{expected_files()}")
    return content


def read_workbooks(archive):
    """Rows (values of columns A to G) of the first sheet of each subN.xlsx, by participant number."""
    try:
        import openpyxl
    except ImportError:
        sys.exit(
            "This script needs openpyxl, which is not part of the course environment. Run it with:\n"
            "  uv run --locked --with openpyxl==3.1.5 python scripts/prepare_lab03_rotation.py --data PATH"
        )
    sheets = {}
    with zipfile.ZipFile(io.BytesIO(archive)) as files:
        for name in files.namelist():
            found = re.fullmatch(r"Behavioural_data/sub(\d+)\.xlsx", name)
            if found:
                workbook = openpyxl.load_workbook(io.BytesIO(files.read(name)), read_only=True, data_only=True)
                sheet = workbook[workbook.sheetnames[0]]
                sheets[int(found.group(1))] = list(sheet.iter_rows(min_col=1, max_col=7, values_only=True))
                workbook.close()
    return sheets


def trial_rows(participant, rows):
    """The 96 trial rows of one participant's sheet, as rows of the prepared table."""
    headers = [number for number, row in enumerate(rows) if row[0] == "Trial"]
    if len(headers) != 1 or tuple(rows[headers[0]]) != HEADER:
        raise ValueError(f"participant {participant}: no single row of column names {HEADER}")
    start = headers[0] + 1
    trials = rows[start : start + TRIALS]
    if [row[0] for row in trials] != list(range(1, TRIALS + 1)):
        raise ValueError(f"participant {participant}: the rows under the column names are not trials 1 to {TRIALS}")
    for row in rows[start + TRIALS :]:
        if any(value is not None for value in row[:6]):
            raise ValueError(f"participant {participant}: unexpected values under the trials: {row}")
    prepared = []
    for trial, stimulus, time, response, expected_key, angle, correct in trials:
        found = STIMULUS.fullmatch(str(stimulus))
        if not found:
            raise ValueError(f"participant {participant}, trial {trial}: unexpected stimulus name {stimulus!r}")
        pair_type = "mirror" if found.group(1) else "same"
        if int(found.group(2)) != angle:
            raise ValueError(f"participant {participant}, trial {trial}: angle {angle} differs from {stimulus}")
        if expected_key != KEYS[pair_type]:
            raise ValueError(f"participant {participant}, trial {trial}: expected key {expected_key!r} for a {pair_type} pair")
        if response not in (*KEYS.values(), NO_RESPONSE):
            raise ValueError(f"participant {participant}, trial {trial}: unexpected response {response!r}")
        if correct != int(response == expected_key):
            raise ValueError(f"participant {participant}, trial {trial}: correct/incorrect does not match the keys")
        if time == NO_TIME:
            time = ""
        elif response == NO_RESPONSE or not isinstance(time, int) or time < 0:
            raise ValueError(f"participant {participant}, trial {trial}: unexpected time {time!r} for response {response!r}")
        prepared.append(f"{participant},{trial},{pair_type},{angle},{time},{correct}")
    return prepared


def prepare(sheets, people=PEOPLE):
    """Return the Lab03 table, as CSV text, from the rows of each participant's sheet."""
    if sorted(sheets) != list(range(1, people + 1)):
        raise ValueError(f"expected sheets of participants 1 to {people}, found {sorted(sheets)}")
    lines = [",".join(COLUMNS)]
    for participant in range(1, people + 1):
        lines.extend(trial_rows(participant, sheets[participant]))
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(
        description=__doc__.splitlines()[0],
        epilog=expected_files(),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--data", type=Path, help="the original Behavioural_data.zip")
    parser.add_argument("--output", type=Path, default=PREPARED, help="file to write (default: %(default)s)")
    args = parser.parse_args()
    text = prepare(read_workbooks(read_original(args.data)))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {args.output} ({len(text.encode('utf-8'))} bytes)")


if __name__ == "__main__":
    main()
