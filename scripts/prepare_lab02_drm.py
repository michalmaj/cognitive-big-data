"""Prepare the Lab02 data file from the original DRM recall data.

The table labs/lab02/data/drm.csv is made from two files of the dataset by
M. H. C. Mak (Journal of Open Psychology Data, 2024, doi:10.5334/jopd.98),
published on OSF (doi:10.17605/OSF.IO/P5JRH) in the folder "2. Recall data":

- lure_final.csv: for each participant and each of the 20 critical lures,
  whether the participant wrote the lure in free recall (1) or not (0);
- studied_final.csv: the same for each of the 160 studied words.

The original files are not stored in this repository (studied_final.csv is
larger than 1 MB). Download both files from the addresses printed by

    uv run --locked python scripts/prepare_lab02_drm.py --help

into a folder outside the course folder, then run

    uv run --locked python scripts/prepare_lab02_drm.py --lures PATH --studied PATH

The script checks the SHA-256 checksums of both files and stops if a file is
missing or differs from the published version. It then counts, for each
participant, the lures and the studied words written in free recall, and
writes one row per participant: a number from 1 (in the order of the
participant IDs in the original files, which the table does not contain), the
group, and both counts. Responses, word lists and demographic information are
not copied. Running the script again gives the same bytes.
"""

import argparse
import hashlib
import io
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PREPARED = ROOT / "labs" / "lab02" / "data" / "drm.csv"

ORIGINALS = {
    "lures": {
        "name": "lure_final.csv",
        "url": "https://osf.io/download/9rdn3/",
        "sha256": "a5687882d05a245e06f62fb1ae4addd48cb34bd0566484fb323b968547070aca",
        "word": "lure_word",
        "recalled": "lure_recalled",
        "words": 20,
    },
    "studied": {
        "name": "studied_final.csv",
        "url": "https://osf.io/download/e825h/",
        "sha256": "878465adbf66cebabe2f8e5430d773335678a9149b2b29155649cdcda26503fe",
        "word": "studied_word",
        "recalled": "studied_recalled",
        "words": 160,
    },
}
ID = "Participant.Private.ID"
# Delay and Test.Time in the original files; the authors' README for the
# recall data says "delay_AM = Sleep; delay_PM= Wake".
GROUPS = {
    ("control", "AM"): "immediate_am",
    ("control", "PM"): "immediate_pm",
    ("delay", "AM"): "sleep",
    ("delay", "PM"): "wake",
}
PEOPLE = 488
COLUMNS = ["person", "group", "lures_recalled", "studied_recalled"]


def expected_files():
    lines = ["Expected original files (OSF, doi:10.17605/OSF.IO/P5JRH, folder '2. Recall data', version 1):"]
    for option, original in ORIGINALS.items():
        lines.append(f"  --{option}: {original['name']}  {original['url']}  sha256 {original['sha256']}")
    return "\n".join(lines)


def read_original(path, option):
    """Return the bytes of an original file, or stop with a message if it is not the expected one."""
    original = ORIGINALS[option]
    if path is None or not path.is_file():
        sys.exit(f"--{option}: file not found: {path}\n{expected_files()}")
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != original["sha256"]:
        sys.exit(f"--{option}: {path} is not the published {original['name']} (SHA-256 differs).\n{expected_files()}")
    return content


def counts(table, option):
    """Number of recalled words per participant, with the participant's group."""
    original = ORIGINALS[option]
    expected = ["order", "Delay", "Test.Time", ID, original["word"], "original_response", original["recalled"]]
    if list(table.columns) != expected:
        raise ValueError(f"{option}: unexpected columns {list(table.columns)}")
    if not table[original["recalled"]].isin([0, 1]).all():
        raise ValueError(f"{option}: {original['recalled']} is not always 0 or 1")
    per_person = table.groupby(ID).agg(
        rows=(original["word"], "size"),
        words=(original["word"], "nunique"),
        delays=("Delay", "nunique"),
        test_times=("Test.Time", "nunique"),
        delay=("Delay", "first"),
        test_time=("Test.Time", "first"),
        recalled=(original["recalled"], "sum"),
    )
    if not ((per_person["rows"] == original["words"]) & (per_person["words"] == original["words"])).all():
        raise ValueError(f"{option}: a participant does not have exactly {original['words']} words")
    if not ((per_person["delays"] == 1) & (per_person["test_times"] == 1)).all():
        raise ValueError(f"{option}: a participant is in more than one group")
    groups = [GROUPS.get(key) for key in zip(per_person["delay"], per_person["test_time"])]
    if None in groups:
        raise ValueError(f"{option}: unexpected Delay or Test.Time values")
    return pd.DataFrame({"group": groups, "recalled": per_person["recalled"]}, index=per_person.index)


def prepare(lures_csv, studied_csv, people=PEOPLE):
    """Return the Lab02 table, as CSV text, from the contents of the two original files."""
    lures = counts(pd.read_csv(io.BytesIO(lures_csv)), "lures")
    studied = counts(pd.read_csv(io.BytesIO(studied_csv)), "studied")
    if not lures.index.equals(studied.index) or not lures["group"].equals(studied["group"]):
        raise ValueError("the two files do not have the same participants in the same groups")
    if len(lures) != people:
        raise ValueError(f"expected {people} participants, found {len(lures)}")
    table = pd.DataFrame(
        {
            "person": range(1, len(lures) + 1),
            "group": lures["group"].to_numpy(),
            "lures_recalled": lures["recalled"].to_numpy(),
            "studied_recalled": studied["recalled"].to_numpy(),
        },
        columns=COLUMNS,
    )
    return table.to_csv(index=False, lineterminator="\n")


def main():
    parser = argparse.ArgumentParser(
        description=__doc__.splitlines()[0],
        epilog=expected_files(),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--lures", type=Path, help="the original lure_final.csv")
    parser.add_argument("--studied", type=Path, help="the original studied_final.csv")
    parser.add_argument("--output", type=Path, default=PREPARED, help="file to write (default: %(default)s)")
    args = parser.parse_args()
    text = prepare(read_original(args.lures, "lures"), read_original(args.studied, "studied"))
    args.output.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {args.output} ({len(text.encode('utf-8'))} bytes)")


if __name__ == "__main__":
    main()
