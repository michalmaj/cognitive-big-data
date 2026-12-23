"""Prepare the Lab04 data file from the original jar estimation data.

The table labs/lab04/data/estimates.csv is made from the five data files of
the electronic supplementary material of A. B. Kao et al. (Journal of the
Royal Society Interface, 2018, doi:10.1098/rsif.2018.0130), published on
figshare (collection doi:10.6084/m9.figshare.c.4064342.v2). Each file holds
the estimates of the number of objects in one jar, one estimate per
participant; each participant saw one jar.

Four files contain only a column of estimates. They are stored unchanged in
labs/lab04/data/raw/, with the authors' description of the files
(rsif20180130_si_002.txt). The file of the jar with 659 objects,
rsif20180130_si_005.csv, also contains the participants' age, gender and
education and the answers of a later part of that study, so it is not stored
in this repository. Download it from the address printed by

    uv run --locked python scripts/prepare_lab04_estimates.py --help

into a folder outside the course folder, then run

    uv run --locked python scripts/prepare_lab04_estimates.py --jar659 PATH

The script checks the SHA-256 checksums of all five files and stops if a file
is missing or differs from the published version. figshare renamed the files,
so their names no longer give the true number of objects, as the authors'
description says; the script assigns it by the number of estimates in each
file, which the preprint of the article (bioRxiv doi:10.1101/288191) gives for
every jar. From the file of the jar with 659 objects it takes only the first
estimate (column GUESS 1). It writes one row per estimate: the true number of
objects and the estimate, jar by jar from the smallest number of objects, in
the order of the original files. Running the script again gives the same
bytes.
"""

import argparse
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "labs" / "lab04" / "data" / "raw"
PREPARED = ROOT / "labs" / "lab04" / "data" / "estimates.csv"

# True number of objects -> original file. "estimates" is the number of
# estimates the preprint gives for the jar ("54 (n = 36), 139 (n = 51),
# 659 (n = 602), 5897 (n = 69), or 27852 (n = 54)").
JARS = {
    54: {
        "name": "rsif20180130_si_003.csv",
        "record": "10.6084/m9.figshare.6120680.v2",
        "url": "https://ndownloader.figshare.com/files/11094632",
        "bytes": 114,
        "sha256": "ab0bf5cfead93e6114a3e1d0ebbb2402c4a8afb6f9f412e91022b7d0ab2ab12c",
        "estimates": 36,
        "stored": True,
    },
    139: {
        "name": "rsif20180130_si_004.csv",
        "record": "10.6084/m9.figshare.6120674.v2",
        "url": "https://ndownloader.figshare.com/files/11094626",
        "bytes": 191,
        "sha256": "e88c9f6e2c4f518d93c2d5439dbb1c940fcc2b916a19f83c1135923f18d54b3f",
        "estimates": 51,
        "stored": True,
    },
    659: {
        "name": "rsif20180130_si_005.csv",
        "record": "10.6084/m9.figshare.6120683.v2",
        "url": "https://ndownloader.figshare.com/files/11094635",
        "bytes": 17047,
        "sha256": "8a4cf280ba235939f4dd7fd61420486ba35532b05b64292011a3b0182909dd8d",
        "estimates": 602,
        "stored": False,
    },
    5897: {
        "name": "rsif20180130_si_006.csv",
        "record": "10.6084/m9.figshare.6120665.v2",
        "url": "https://ndownloader.figshare.com/files/11094617",
        "bytes": 348,
        "sha256": "796d987ad7a9719a12b20931e83f9892299bb64271a5538fcf7d7f1ff15b95d2",
        "estimates": 69,
        "stored": True,
    },
    27852: {
        "name": "rsif20180130_si_007.csv",
        "record": "10.6084/m9.figshare.6120677.v2",
        "url": "https://ndownloader.figshare.com/files/11094629",
        "bytes": 309,
        "sha256": "0688057a3e03324142278c756113a8004eb97f6d04b07d66c651ef1f2c436f4e",
        "estimates": 54,
        "stored": True,
    },
}
# Columns of the file of the jar with 659 objects; GUESS 1 is the estimate
# made before the participant saw any information about other estimates.
JAR659_HEADER = ["AGE", "GENDER", "EDUCATION", "GUESS 1", "N", "S", "GUESS 2", "TIME1", "TIME2"]
JAR659_ESTIMATE = "GUESS 1"
WHOLE_NUMBER = re.compile(r"[1-9][0-9]*")
COLUMNS = ["true_count", "estimate"]


def expected_file():
    jar = JARS[659]
    return (
        "Expected original file (figshare, doi:" + jar["record"] + "):\n"
        f"  --jar659: {jar['name']}  {jar['url']}  {jar['bytes']} bytes  sha256 {jar['sha256']}"
    )


def check(content, true_count, where):
    """Return content, or stop with a message if it is not the published file."""
    jar = JARS[true_count]
    if hashlib.sha256(content).hexdigest() != jar["sha256"]:
        sys.exit(f"{where} is not the published {jar['name']} (SHA-256 differs).\n{expected_file()}")
    return content


def read_originals(jar659):
    """Return the contents of the five original files, keyed by the true number of objects."""
    contents = {}
    for true_count, jar in JARS.items():
        if jar["stored"]:
            path = RAW / jar["name"]
            if not path.is_file():
                sys.exit(f"file not found: {path}")
            contents[true_count] = check(path.read_bytes(), true_count, path)
        else:
            if jar659 is None or not jar659.is_file():
                sys.exit(f"--jar659: file not found: {jar659}\n{expected_file()}")
            contents[true_count] = check(jar659.read_bytes(), true_count, f"--jar659: {jar659}")
    return contents


def lines(content, name):
    """Lines of a file with any line endings (the originals end lines with CR only)."""
    text = content.decode("ascii")
    result = text.splitlines()
    if any(not line.strip() for line in result):
        raise ValueError(f"{name}: unexpected empty line")
    return result


def whole_number(value, name, line_number):
    value = value.strip()
    if not WHOLE_NUMBER.fullmatch(value):
        raise ValueError(f"{name}, line {line_number}: expected a positive whole number, found {value!r}")
    return int(value)


def estimates(content, true_count):
    """Estimates in one original file, in the order of the file."""
    jar = JARS[true_count]
    rows = lines(content, jar["name"])
    if true_count == 659:
        header = [column.strip() for column in rows[0].split(",")]
        if header != JAR659_HEADER:
            raise ValueError(f"{jar['name']}: unexpected columns {header}")
        column = JAR659_HEADER.index(JAR659_ESTIMATE)
        values = []
        for number, row in enumerate(rows[1:], start=2):
            fields = row.split(",")
            if len(fields) != len(JAR659_HEADER):
                raise ValueError(f"{jar['name']}, line {number}: expected {len(JAR659_HEADER)} values, found {len(fields)}")
            values.append(whole_number(fields[column], jar["name"], number))
    else:
        values = [whole_number(row, jar["name"], number) for number, row in enumerate(rows, start=1)]
    if len(values) != jar["estimates"]:
        raise ValueError(f"{jar['name']}: expected {jar['estimates']} estimates, found {len(values)}")
    return values


def prepare(contents):
    """Return the Lab04 table, as CSV text, from the contents of the five original files."""
    if sorted(contents) != sorted(JARS):
        raise ValueError(f"expected the files of the jars {sorted(JARS)}, found {sorted(contents)}")
    output = [",".join(COLUMNS)]
    for true_count in sorted(JARS):
        output.extend(f"{true_count},{value}" for value in estimates(contents[true_count], true_count))
    return "\n".join(output) + "\n"


def main():
    parser = argparse.ArgumentParser(
        description=__doc__.splitlines()[0],
        epilog=expected_file(),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--jar659", type=Path, help=f"the original {JARS[659]['name']}")
    parser.add_argument("--output", type=Path, default=PREPARED, help="file to write (default: %(default)s)")
    args = parser.parse_args()
    text = prepare(read_originals(args.jar659))
    args.output.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {args.output} ({len(text.encode('utf-8'))} bytes)")


if __name__ == "__main__":
    main()
