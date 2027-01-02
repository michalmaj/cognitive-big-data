"""Prepare the Lab09 data files from the Confidence Database.

The Confidence Database (Rahnev et al., 2020; https://osf.io/s46pr/, dedicated
to the public domain under CC0 1.0) has one data file and one readme file
for each study, and a table of all studies, Database_Information.xlsx. Lab09
uses ten studies:

- Part A: Faivre_2018_bioRxiv, Kvam_2016, Schmidt_2019_perception, Hu_2017,
  Kantner_2012_E1, Schmidt_2019_memory;
- Part B: Palser_2018, Mazancieux_2018;
- Part C: Gherman_2018, Rouault_2020.

Download the 20 files (data_STUDY.csv and readme_STUDY.txt for each study)
and Database_Information.xlsx from the addresses printed by

    uv run --locked python scripts/prepare_lab09_confidence.py --help

keeping their names, the 20 files into one folder outside the course folder,
then run

    uv run --locked --with openpyxl==3.1.5 python scripts/prepare_lab09_confidence.py --source FOLDER --metadata PATH

openpyxl reads the Excel workbook. It is needed only here, so it is not part
of the course environment.

The script checks the size and the SHA-256 checksum of every file against
version 1 of the file on OSF and stops, writing nothing, if a file is
missing or differs. Then it writes into labs/lab09/data:

1. studies/STUDY.csv for the six studies of Part A and other_studies/STUDY.csv
   for the four studies of Parts B and C: the data files with the same bytes
   as on OSF, only without the prefix data_ in the name, so that the name of
   a file without its extension is the name of the study. The files keep
   their line endings (CRLF; Rouault_2020 uses CR), so .gitattributes marks
   them as not to be converted;
2. readme/readme_STUDY.txt: the readme files with the same text, converted
   to UTF-8 from the encoding in which each one is stored (UTF-8, Windows-1252
   or GBK; see READMES below) and with LF line endings. The encodings were
   found by reading the bytes of the characters outside ASCII: in
   readme_Hu_2017.txt the bytes A1 B0 and A1 B1 are the quotation marks
   “ and ” in GBK;
3. database_information.csv: the only sheet of Database_Information.xlsx as
   a CSV file in UTF-8 with LF line endings, with the same columns and
   values. Empty cells become empty fields; labels are not changed (some
   end with a space).

Running the script again gives the same bytes.
"""

import argparse
import csv
import hashlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PREPARED = ROOT / "labs" / "lab09" / "data"

# Study name and the folder in labs/lab09/data for its data file.
STUDIES = {
    "Faivre_2018_bioRxiv": "studies",
    "Kvam_2016": "studies",
    "Schmidt_2019_perception": "studies",
    "Hu_2017": "studies",
    "Kantner_2012_E1": "studies",
    "Schmidt_2019_memory": "studies",
    "Palser_2018": "other_studies",
    "Mazancieux_2018": "other_studies",
    "Gherman_2018": "other_studies",
    "Rouault_2020": "other_studies",
}

# Version 1 of every file on OSF (project s46pr): download address, size and SHA-256.
ORIGINALS = {
    "data_Faivre_2018_bioRxiv.csv": ("https://osf.io/download/w4rux/", 218399, "0fa810e0fbc257b38ba8339f7a862b1e4e2cbf5b507bbab1b15a92ba25078d83"),
    "data_Kvam_2016.csv": ("https://osf.io/download/pm6yu/", 118739, "1707baca10539f142858b5efc136d330b04847bb043c5b2234f33a0aee9e6d53"),
    "data_Schmidt_2019_perception.csv": ("https://osf.io/download/zx5mn/", 536999, "14ac78bc5b4aad9cbd823b6b05d377dd24e3eacf32638041efd28599ffba8a9b"),
    "data_Hu_2017.csv": ("https://osf.io/download/zkswc/", 123610, "28017be8996597363cefd022276b43ec639c2ba2e1269c2342b6784ef8851185"),
    "data_Kantner_2012_E1.csv": ("https://osf.io/download/w6h5r/", 194469, "09b2006168f68fbb4748f75ac2a12feebb80455ed50fdd0dab24a746b84717c8"),
    "data_Schmidt_2019_memory.csv": ("https://osf.io/download/r9p27/", 311729, "6f50e7428b7f8b492bf83a35f60ef3043aab8302dfd58da76a3d29cf92987d2d"),
    "data_Palser_2018.csv": ("https://osf.io/download/zyjxe/", 312212, "30ca6337846aa5265293a04b282b9618c3e233dea72de15acc6e5012e3f4f922"),
    "data_Mazancieux_2018.csv": ("https://osf.io/download/s23de/", 741493, "d0d5d112355a0554a2ee2fb8991898bd828a6f8ce4cda5b9eee478f58edd7be8"),
    "data_Gherman_2018.csv": ("https://osf.io/download/ky523/", 217613, "278bec7b354a7ec82ee618cef1564be021b67b480c11ae348ee70498a6a6f232"),
    "data_Rouault_2020.csv": ("https://osf.io/download/9bsp3/", 393847, "ceb1321115e28510ba4039fdf675d5fc820e0a1a89dd3cb410543ddf92676017"),
    "readme_Faivre_2018_bioRxiv.txt": ("https://osf.io/download/hbxg8/", 1100, "5b217ab6480805c61a586e560cbaa8fe27dcd0a57435d68723f8d22856b46aaa"),
    "readme_Kvam_2016.txt": ("https://osf.io/download/4rhxa/", 1914, "004ed8a01993bf0872489a29aabf8803bb34e4e9ffc13a42581d622b1927d29d"),
    "readme_Schmidt_2019_perception.txt": ("https://osf.io/download/cuabh/", 2489, "c3cb07a409d75fd92a772a26b0e783f494355a943267d65ecfd9d6f4a5907e70"),
    "readme_Hu_2017.txt": ("https://osf.io/download/8wu6t/", 2792, "a9b07fd998562ca72ff8883faf6c089a057aee27f89f241ffd9fde2c17be2325"),
    "readme_Kantner_2012_E1.txt": ("https://osf.io/download/fvdx2/", 1755, "352d0efc424d56901dbf6108d8689f2884d8e5da0033631835c0bce1556f3d85"),
    "readme_Schmidt_2019_memory.txt": ("https://osf.io/download/sm9jk/", 2325, "de7d74fd67a1538886c2962afe3f23d8ded1826c7d4e434f9c4511dd04eb43d7"),
    "readme_Palser_2018.txt": ("https://osf.io/download/qydvx/", 2054, "48a46b562a2e8335620a2575ba7f4ce08a6f199c57395ffa276273d210dd4d0b"),
    "readme_Mazancieux_2018.txt": ("https://osf.io/download/zs4rk/", 2111, "55a0135bcd595d8a50836228c455c75e63991c7253cf5e346345c1be349940d7"),
    "readme_Gherman_2018.txt": ("https://osf.io/download/bs75p/", 2702, "48747b41099679102e9dada705769bfa0e194d05ef6f543636c7f209669e6366"),
    "readme_Rouault_2020.txt": ("https://osf.io/download/3sn94/", 2058, "4207302ffd5e9507c8adce80b3c6fab8dcb2b7fd1461082ae2008e6ee222d8c0"),
}
METADATA = ("Database_Information.xlsx", "https://osf.io/download/xkc7b/", 33468, "ce89c9cb3001a7f75cd80b43edd6c547daa985846db4081a12cec7ac0fafcab5")

# Encoding in which each readme file is stored.
READMES = {
    "Faivre_2018_bioRxiv": "utf-8",
    "Kvam_2016": "utf-8",
    "Schmidt_2019_perception": "cp1252",
    "Hu_2017": "gbk",
    "Kantner_2012_E1": "utf-8",
    "Schmidt_2019_memory": "cp1252",
    "Palser_2018": "utf-8",
    "Mazancieux_2018": "cp1252",
    "Gherman_2018": "utf-8",
    "Rouault_2020": "utf-8",
}
METADATA_COLUMNS = [
    "Category",
    "Name_in_database",
    "Authors",
    "Journal",
    "Year",
    "Expt_in_paper",
    "Stimuli",
    "Num_subjects",
    "Min_trials_per_subject",
    "Max_trials_per_subject",
    "Num_tasks_x_conditions",
    "Confidence_type",
    "Confidence_scale",
    "Conf_simultaneous_with_decision",
    "Manipulations",
    "Notes",
]


def expected_files():
    lines = ["Expected original files (OSF project s46pr, The Confidence Database, version 1 of each file):"]
    for name, (url, size, digest) in ORIGINALS.items():
        lines.append(f"  {name}  {url}  {size} bytes  sha256 {digest}")
    name, url, size, digest = METADATA
    lines.append(f"  --metadata: {name}  {url}  {size} bytes  sha256 {digest}")
    return "\n".join(lines)


def checked(path, name, size, digest):
    """Return the bytes of an original file, or stop with a message if it is not the expected one."""
    if not path.is_file():
        sys.exit(f"{path}: file not found.\n{expected_files()}")
    content = path.read_bytes()
    if len(content) != size or hashlib.sha256(content).hexdigest() != digest:
        sys.exit(f"{path}: size or SHA-256 differs from version 1 of {name} on OSF.\n{expected_files()}")
    return content


def read_originals(source):
    """Return {name: bytes} of the 20 original data and readme files in the folder source."""
    return {name: checked(source / name, name, size, digest) for name, (_, size, digest) in ORIGINALS.items()}


def read_sheet(content):
    """Return the rows of the only sheet of Database_Information.xlsx as tuples of cell values."""
    try:
        import openpyxl
    except ImportError:
        sys.exit(
            "This script needs openpyxl, which is not part of the course environment. Run it with:\n"
            "  uv run --locked --with openpyxl==3.1.5 python scripts/prepare_lab09_confidence.py --source FOLDER --metadata PATH"
        )
    workbook = openpyxl.load_workbook(io.BytesIO(content), read_only=True, data_only=True)
    if workbook.sheetnames != ["Database_Information"]:
        raise ValueError(f"Database_Information.xlsx: unexpected sheets {workbook.sheetnames}")
    return list(workbook["Database_Information"].iter_rows(values_only=True))


def readme_text(content, encoding):
    """The text of a readme file in UTF-8 with LF line endings."""
    text = content.decode(encoding).replace("\r\n", "\n")
    if "\r" in text:
        raise ValueError("a readme file has a line ending other than CRLF or LF")
    return text.encode("utf-8")


def metadata_csv(rows):
    """The rows of the sheet of Database_Information.xlsx as CSV text in UTF-8."""
    if list(rows[0]) != METADATA_COLUMNS:
        raise ValueError(f"Database_Information.xlsx: unexpected columns {rows[0]}")
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    for row in rows:
        if len(row) != len(METADATA_COLUMNS):
            raise ValueError(f"Database_Information.xlsx: a row has {len(row)} cells, not {len(METADATA_COLUMNS)}")
        fields = []
        for value in row:
            if value is None:
                fields.append("")
            elif isinstance(value, (str, int)) and not isinstance(value, bool):
                fields.append(str(value))
            else:
                raise ValueError(f"Database_Information.xlsx: unexpected value {value!r}")
        writer.writerow(fields)
    return output.getvalue().encode("utf-8")


def prepare(originals, metadata_rows):
    """Return {path relative to labs/lab09/data: bytes} for every prepared file.

    originals: {name: bytes} of the 20 original files; metadata_rows: the rows
    of the sheet of Database_Information.xlsx.
    """
    files = {}
    for study, folder in STUDIES.items():
        files[f"{folder}/{study}.csv"] = originals[f"data_{study}.csv"]
        readme_name = f"readme_{study}.txt"
        files[f"readme/{readme_name}"] = readme_text(originals[readme_name], READMES[study])
    files["database_information.csv"] = metadata_csv(metadata_rows)
    return files


def main():
    parser = argparse.ArgumentParser(
        description="Prepare the Lab09 data files from the Confidence Database.",
        epilog=expected_files(),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--source", type=Path, required=True, help="folder with the 20 data and readme files from OSF")
    parser.add_argument("--metadata", type=Path, required=True, help="Database_Information.xlsx from OSF")
    parser.add_argument("--output", type=Path, default=PREPARED, help="folder to write into (default: labs/lab09/data)")
    arguments = parser.parse_args()
    originals = read_originals(arguments.source)
    name, _, size, digest = METADATA
    metadata = checked(arguments.metadata, name, size, digest)
    files = prepare(originals, read_sheet(metadata))
    for relative, content in files.items():
        path = arguments.output / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        print(f"{path}: {len(content)} bytes")


if __name__ == "__main__":
    main()
