"""Prepare the Lab07 data files from the Provo Corpus.

The Provo Corpus (Luke and Christianson, 2018; https://osf.io/sjefs/, licensed
under CC BY 4.0) has two files that Lab07 uses:

- Provo_Corpus-Predictability_Norms.csv: the answers of the cloze survey,
  one row per word and answer;
- Provo_Corpus-Eyetracking_Data.csv: one row per word read by one of the
  84 participants, with measures of the eye movements on that word.

Both files hold the words and the full texts of the 55 passages. The lab's
files hold only numbers and word identifiers, so that no text of the corpus
can be rebuilt from them:

- labs/lab07/data/words.csv: one row per word of the norms (2688 words): the
  identifier, the text number, the position of the word in the text, its
  length (for most words the number of letters; see step 3) and its cloze
  predictability;
- labs/lab07/data/fixations.csv: one row per word read by one participant,
  for the participants Sub01 to Sub20: the participant number, the word
  identifier, whether the word was skipped and the first fixation duration.

The original files are not stored in this repository: they are larger than
1 MB and hold the texts. Download them from the addresses printed by

    uv run --locked python scripts/prepare_lab07_provo.py --help

into a folder outside the course folder, then run

    uv run --locked python scripts/prepare_lab07_provo.py --norms PATH --eyetracking PATH

The script checks the SHA-256 checksums of both files and stops if one is
missing or differs from the published version. The norms are read with the
Mac Roman encoding, in which they are stored. Then:

1. the position (text and word number) of every word of the norms is taken
   from the norms, where each identifier has one position;
2. a row of the eye-tracking data whose identifier names another position
   than in the norms loses its identifier (in the published files: QID2687
   in text 55; that identifier belongs to text 18);
3. the length and the cloze predictability of a word are taken from the
   eye-tracking data (columns Word_Length and OrthographicMatch, the same in
   all rows of a word). The article describes Word_Length as the length of
   the word in letters, but not how it is computed. In the published files
   it is the number of characters of the column Word of the eye-tracking
   data after removing five characters: , . " ; : (apostrophes, hyphens,
   slashes and digits count). The script checks this
   rule against every word that has a length and stops if one differs. Where
   the data give no length, the length is this rule applied to Word, or to
   the word in the norms for the words that have no rows in the eye-tracking
   data. The norms write some words differently from the text (for example
   without an apostrophe), so the rule is applied to them only where nothing
   else is available. Where the data give no cloze value, the value is
   computed from the norms as the share of answers equal to the word,
   ignoring letter case, as the authors define it. Cloze values are rounded
   to four decimals and must lie between 0 and 1;
4. the rows of the participants Sub01 to Sub20 are kept, in the order of
   the eye-tracking file; IA_SKIP becomes skipped (0 or 1) and
   IA_FIRST_FIXATION_DURATION becomes first_fixation_ms (empty when the
   data hold no fixation on the word).

No column with text is copied (Text, Word, Response, Word_Cleaned, IA_LABEL,
ModalResponse). Running the script again gives the same bytes.
"""

import argparse
import hashlib
import io
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PREPARED = ROOT / "labs" / "lab07" / "data"

ORIGINALS = {
    "norms": {
        "name": "Provo_Corpus-Predictability_Norms.csv",
        "url": "https://osf.io/download/e4a2m/",
        "bytes": 14301138,
        "sha256": "965fb72eab55f51e08fc1b5622638b85b1085976ff513e2a7bee4adbbd4e6489",
    },
    "eyetracking": {
        "name": "Provo_Corpus-Eyetracking_Data.csv",
        "url": "https://osf.io/download/a32be/",
        "bytes": 69662713,
        "sha256": "38aedcb29bc9171009916eb2bcc2375729f104a2a1005c64a563da94b611b9e7",
    },
}
PARTICIPANTS = 20
NORM_COLUMNS = ["Word_Unique_ID", "Text_ID", "Word_Number", "Word", "Response", "Response_Count", "Total_Response_Count"]
EYETRACKING_COLUMNS = [
    "Participant_ID",
    "Word_Unique_ID",
    "Text_ID",
    "Word_Number",
    "Word",
    "Word_Length",
    "OrthographicMatch",
    "IA_SKIP",
    "IA_FIRST_FIXATION_DURATION",
]
WORD_COLUMNS = ["word_id", "text_id", "word_number", "word_length", "cloze"]
FIXATION_COLUMNS = ["participant", "word_id", "skipped", "first_fixation_ms"]
TEXT_COLUMNS = {"Text", "Word", "Response", "Word_Cleaned", "IA_LABEL", "ModalResponse"}
WORD_ID = r"Q(ID)?\d+"
NOT_COUNTED = r'[,.";:]'


def expected_files():
    lines = ["Expected original files (OSF project sjefs, The Provo Corpus):"]
    for option, original in ORIGINALS.items():
        lines.append(f"  --{option}: {original['name']}  {original['url']}  {original['bytes']} bytes  sha256 {original['sha256']}")
    return "\n".join(lines)


def read_original(option, path):
    """Return the bytes of an original file, or stop with a message if it is not the expected one."""
    original = ORIGINALS[option]
    if path is None or not path.is_file():
        sys.exit(f"--{option}: file not found: {path}\n{expected_files()}")
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != original["sha256"]:
        sys.exit(f"--{option}: {path} is not the published {original['name']} (SHA-256 differs).\n{expected_files()}")
    return content


def single_value(groups, column, name):
    """The one value of a column in each group of rows; an error if a group has two."""
    if (groups[column].nunique() > 1).any():
        raise ValueError(f"{name}: column {column} differs between the rows of a word")
    return groups[column].first()


def counted_length(words):
    """The number of characters of each word without the five characters of NOT_COUNTED (step 3)."""
    return words.str.strip().str.replace(NOT_COUNTED, "", regex=True).str.len()


def prepare(norms, eyetracking, participants=PARTICIPANTS):
    """Return the texts of words.csv and fixations.csv, from the norms and the eye-tracking data."""
    for name, table, columns in [("norms", norms, NORM_COLUMNS), ("eye-tracking data", eyetracking, EYETRACKING_COLUMNS)]:
        missing = [column for column in columns if column not in table.columns]
        if missing:
            raise ValueError(f"the {name} have no columns {missing}")

    answers = norms.dropna(subset=["Word_Unique_ID"])
    by_word = answers.groupby("Word_Unique_ID", sort=False)
    position = pd.DataFrame(
        {column: single_value(by_word, column, "norms") for column in ["Text_ID", "Word_Number", "Word", "Total_Response_Count"]}
    )

    eye = eyetracking.copy()
    known_id = eye["Word_Unique_ID"].notna()
    unknown = set(eye.loc[known_id, "Word_Unique_ID"]) - set(position.index)
    if unknown:
        raise ValueError(f"the eye-tracking data have word identifiers that the norms do not have: {sorted(unknown)}")
    norm_text = eye["Word_Unique_ID"].map(position["Text_ID"])
    norm_number = eye["Word_Unique_ID"].map(position["Word_Number"])
    elsewhere = known_id & ((eye["Text_ID"] != norm_text) | (eye["Word_Number"] != norm_number))
    eye.loc[elsewhere, "Word_Unique_ID"] = None

    measured = eye.dropna(subset=["Word_Unique_ID"]).groupby("Word_Unique_ID", sort=False)
    length = single_value(measured, "Word_Length", "eye-tracking data").reindex(position.index)
    eye_word = single_value(measured, "Word", "eye-tracking data").reindex(position.index)
    has_length = length.notna()
    if not (counted_length(eye_word[has_length]) == length[has_length]).all():
        raise ValueError("the length rule does not give Word_Length for every word that has one")
    filled_length = counted_length(eye_word.fillna(position["Word"]))
    authors_cloze = single_value(measured, "OrthographicMatch", "eye-tracking data").reindex(position.index)

    matching = answers["Response"].str.strip().str.lower() == answers["Word"].str.strip().str.lower()
    matched = answers["Response_Count"].where(matching, 0).groupby(answers["Word_Unique_ID"], sort=False).sum()
    computed_cloze = matched.reindex(position.index) / position["Total_Response_Count"]

    words = pd.DataFrame(
        {
            "word_id": position.index,
            "text_id": position["Text_ID"].astype(int).to_numpy(),
            "word_number": position["Word_Number"].astype(int).to_numpy(),
            "word_length": length.fillna(filled_length).astype(int).to_numpy(),
            "cloze": authors_cloze.fillna(computed_cloze).round(4).to_numpy(),
        }
    )
    if words["cloze"].isna().any() or not words["cloze"].between(0, 1).all():
        raise ValueError("every cloze value must lie between 0 and 1")

    number = eye["Participant_ID"].str.fullmatch(r"Sub\d+")
    if not number.all():
        raise ValueError("Participant_ID must be Sub followed by a number")
    participant = eye["Participant_ID"].str.removeprefix("Sub").astype(int)
    if not eye["IA_SKIP"].isin([0, 1]).all():
        raise ValueError("IA_SKIP must be 0 or 1")
    duration = eye["IA_FIRST_FIXATION_DURATION"]
    if not (duration.dropna() == duration.dropna().round()).all():
        raise ValueError("IA_FIRST_FIXATION_DURATION must be whole milliseconds")
    kept = participant <= participants
    fixations = pd.DataFrame(
        {
            "participant": participant[kept].to_numpy(),
            "word_id": eye.loc[kept, "Word_Unique_ID"].to_numpy(),
            "skipped": eye.loc[kept, "IA_SKIP"].astype(int).to_numpy(),
            "first_fixation_ms": duration[kept].astype("Int64").array,
        }
    )

    assert list(words.columns) == WORD_COLUMNS and list(fixations.columns) == FIXATION_COLUMNS
    assert not TEXT_COLUMNS & (set(words.columns) | set(fixations.columns))
    assert words["word_id"].str.fullmatch(WORD_ID).all() and words["word_id"].is_unique
    assert fixations["word_id"].dropna().str.fullmatch(WORD_ID).all()
    return words.to_csv(index=False, lineterminator="\n"), fixations.to_csv(index=False, lineterminator="\n")


def main():
    parser = argparse.ArgumentParser(
        description=__doc__.splitlines()[0],
        epilog=expected_files(),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--norms", type=Path, help="the original Provo_Corpus-Predictability_Norms.csv")
    parser.add_argument("--eyetracking", type=Path, help="the original Provo_Corpus-Eyetracking_Data.csv")
    parser.add_argument("--output", type=Path, default=PREPARED, help="folder to write words.csv and fixations.csv to (default: %(default)s)")
    args = parser.parse_args()
    norms = read_original("norms", args.norms)
    eyetracking = read_original("eyetracking", args.eyetracking)
    words, fixations = prepare(
        pd.read_csv(io.BytesIO(norms), encoding="mac_roman", usecols=NORM_COLUMNS),
        pd.read_csv(io.BytesIO(eyetracking), encoding="utf-8", usecols=EYETRACKING_COLUMNS),
    )
    args.output.mkdir(parents=True, exist_ok=True)
    for name, text in [("words.csv", words), ("fixations.csv", fixations)]:
        path = args.output / name
        path.write_text(text, encoding="utf-8", newline="\n")
        print(f"wrote {path} ({len(text.encode('utf-8'))} bytes)")


if __name__ == "__main__":
    main()
