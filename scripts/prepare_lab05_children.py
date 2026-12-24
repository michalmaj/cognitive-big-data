"""Prepare the Lab05 data file from the Polish vocabulary data of Wordbank.

The table labs/lab05/data/children.csv is made from the file polish_ws.parquet
of the Wordbank data page (https://langcog.github.io/wordbank-datapage/), in
the data release v3.5. The file holds the answers of parents who filled in the
Polish IRMIK form "Słowa i zdania" (Words and Sentences) about their child:
one row per form and word, for 2586 forms and 670 words. The data were
contributed to Wordbank as the dataset Polish_Norming (contributor
G. Krajewski) and are licensed under CC BY 4.0.

The original file is not stored in this repository: it is a binary Parquet
file that students do not need. Download it from the address printed by

    uv run --locked python scripts/prepare_lab05_children.py --help

into a folder outside the course folder, then run

    uv run --locked python scripts/prepare_lab05_children.py --data PATH

The script checks the SHA-256 checksum of the file and stops if it is missing
or differs from the published version. It checks that every form has one
answer for each of the 670 words, that the age, sex and birth order of the
child are the same in all rows of a form, and that the numbers of forms in and
outside the norming sample are the ones the lab's DATASET.md gives. For each
form it counts the words that the parent marked as said by the child
(column "produces"). It writes one row per form, in the order of the form
identifiers: the age in months, the sex, the birth order (first, second,
third_or_later, or empty when not given) and the number of words. The form
identifiers, the words, the caregiver's education and the norming-sample flag
are not copied. Running the script again gives the same bytes.
"""

import argparse
import hashlib
import io
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PREPARED = ROOT / "labs" / "lab05" / "data" / "children.csv"

ORIGINAL = {
    "name": "polish_ws.parquet",
    "url": "https://github.com/langcog/wordbank-datapage/raw/66c669c520122d4947093f366d1cef1c0f3949cd/slices/responses/polish_ws.parquet",
    "bytes": 302370,
    "sha256": "0408c8efcf1c975873b4a4c177687b84a0d416cf44d52c8fe2d19b46c6bd90cf",
}
FORMS = 2586
WORDS = 670
NORMING = {True: 2297, False: 289}
SEX = {"Female": "female", "Male": "male"}
BIRTH_ORDER = {
    "First": "first",
    "Second": "second",
    **{name: "third_or_later" for name in ["Third", "Fourth", "Fifth", "Sixth", "Seventh", "Eighth", "Ninth"]},
}
NEEDED = ["data_id", "item_id", "age", "sex", "birth_order", "produces", "is_norming"]
COLUMNS = ["age", "sex", "birth_order", "words"]


def expected_files():
    return (
        "Expected original file (Wordbank data page, data release v3.5):\n"
        f"  --data: {ORIGINAL['name']}  {ORIGINAL['url']}  {ORIGINAL['bytes']} bytes  sha256 {ORIGINAL['sha256']}"
    )


def read_original(path):
    """Return the bytes of the original file, or stop with a message if it is not the expected one."""
    if path is None or not path.is_file():
        sys.exit(f"--data: file not found: {path}\n{expected_files()}")
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != ORIGINAL["sha256"]:
        sys.exit(f"--data: {path} is not the published {ORIGINAL['name']} (SHA-256 differs).\n{expected_files()}")
    return content


def prepare(answers, forms=FORMS, words=WORDS, norming=NORMING):
    """Return the Lab05 table, as CSV text, from the answers (one row per form and word)."""
    missing = [column for column in NEEDED if column not in answers.columns]
    if missing:
        raise ValueError(f"the answers have no columns {missing}")
    if answers["produces"].isna().any() or not set(answers["produces"].unique()) <= {True, False}:
        raise ValueError("column produces must hold only True or False")
    by_form = answers.groupby("data_id", sort=True)
    if by_form.ngroups != forms:
        raise ValueError(f"expected {forms} forms, found {by_form.ngroups}")
    if answers["item_id"].nunique() != words or not (by_form["item_id"].nunique() == words).all() or not (by_form.size() == words).all():
        raise ValueError(f"every form must have exactly one answer for each of the {words} words")
    for column in ["age", "sex", "birth_order", "is_norming"]:
        if not (by_form[column].nunique(dropna=False) == 1).all():
            raise ValueError(f"column {column} differs between the rows of a form")
    children = by_form.agg(
        age=("age", "first"),
        sex=("sex", "first"),
        birth_order=("birth_order", "first"),
        is_norming=("is_norming", "first"),
        words=("produces", "sum"),
    )
    if children["is_norming"].value_counts().to_dict() != norming:
        raise ValueError(f"expected forms in and outside the norming sample {norming}")
    unexpected_sex = set(children["sex"]) - set(SEX)
    unexpected_order = set(children["birth_order"].dropna()) - set(BIRTH_ORDER)
    if unexpected_sex or unexpected_order:
        raise ValueError(f"unexpected values: sex {unexpected_sex}, birth order {unexpected_order}")
    lines = [",".join(COLUMNS)]
    for child in children.itertuples():
        birth_order = "" if pd.isna(child.birth_order) else BIRTH_ORDER[child.birth_order]
        lines.append(f"{int(child.age)},{SEX[child.sex]},{birth_order},{int(child.words)}")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(
        description=__doc__.splitlines()[0],
        epilog=expected_files(),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--data", type=Path, help="the original polish_ws.parquet")
    parser.add_argument("--output", type=Path, default=PREPARED, help="file to write (default: %(default)s)")
    args = parser.parse_args()
    answers = pd.read_parquet(io.BytesIO(read_original(args.data)), columns=NEEDED)
    text = prepare(answers)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {args.output} ({len(text.encode('utf-8'))} bytes)")


if __name__ == "__main__":
    main()
