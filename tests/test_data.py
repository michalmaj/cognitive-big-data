"""Checks for the course data and the data manifest (labs/data-manifest.json).

Manifest format 1: {"about": text, "format": 1, "files": [entry, ...]}, where
each entry describes one data file:

- lab: the lab folder, e.g. "lab01";
- path: where the file is in the course folder, relative to the repository
  root, with forward slashes;
- location: "repository" for a file stored in this repository, otherwise the
  https URL to download it from;
- bytes, sha256: size and SHA-256 checksum of the file as stored or downloaded;
- unpack: "none", "zip", "gzip" or "tar.gz"; unpack_to: the folder to unpack
  into, or null when unpack is "none";
- license: SPDX identifier of the data licence;
- source: where the original data comes from (URL or DOI);
- prepared_from, prepared_by: for a file made from another data file, that
  file and the script that makes it; otherwise null. A preparation script
  accepts --raw PATH (the file it reads) and --output PATH (the file it
  writes), and writes the same bytes on every run and every operating system,
  also when the file it reads has Windows line endings (CRLF).

Files stored in the repository stay small: at most 1 MB each and 10 MB in
total, so the repository and its history stay light.
"""

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "labs" / "data-manifest.json"
FIELDS = [
    "lab",
    "path",
    "location",
    "bytes",
    "sha256",
    "unpack",
    "unpack_to",
    "license",
    "source",
    "prepared_from",
    "prepared_by",
]
UNPACK = {"none", "zip", "gzip", "tar.gz"}
MAX_FILE_BYTES = 1_000_000
MAX_TOTAL_BYTES = 10_000_000
NOT_DATA = {"DATASET.md", "LICENSE"}


def entries():
    return json.loads(MANIFEST.read_text(encoding="utf-8"))["files"]


def in_repository():
    return [entry for entry in entries() if entry["location"] == "repository"]


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_manifest_format():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert manifest["format"] == 1
    assert isinstance(manifest["about"], str)
    paths = [entry["path"] for entry in manifest["files"]]
    assert len(paths) == len(set(paths)), "a path is listed twice"
    for entry in manifest["files"]:
        assert list(entry) == FIELDS, entry["path"]
        assert re.fullmatch(r"lab\d\d", entry["lab"]), entry
        assert entry["path"].startswith(f"labs/{entry['lab']}/data/"), entry
        assert entry["location"] == "repository" or entry["location"].startswith("https://")
        assert isinstance(entry["bytes"], int) and entry["bytes"] > 0
        assert re.fullmatch(r"[0-9a-f]{64}", entry["sha256"])
        assert entry["unpack"] in UNPACK
        assert (entry["unpack"] == "none") == (entry["unpack_to"] is None), entry
        assert entry["license"] and entry["source"]
        assert (entry["prepared_from"] is None) == (entry["prepared_by"] is None), entry


@pytest.mark.parametrize("entry", in_repository(), ids=lambda entry: entry["path"])
def test_repository_file_matches_manifest(entry):
    path = ROOT / entry["path"]
    assert path.is_file()
    assert path.stat().st_size == entry["bytes"]
    assert sha256(path) == entry["sha256"]


def test_repository_data_stays_small():
    sizes = {entry["path"]: entry["bytes"] for entry in in_repository()}
    assert {path: size for path, size in sizes.items() if size > MAX_FILE_BYTES} == {}
    assert sum(sizes.values()) <= MAX_TOTAL_BYTES


def test_every_data_file_is_in_the_manifest():
    listed = {entry["path"] for entry in entries()}
    found = {
        path.relative_to(ROOT).as_posix()
        for path in (ROOT / "labs").glob("*/data/**/*")
        if path.is_file() and path.name not in NOT_DATA
    }
    assert found - listed == set()


@pytest.mark.parametrize("lab", sorted({entry["lab"] for entry in entries()}))
def test_lab_data_folder_has_notes_and_licence(lab):
    folder = ROOT / "labs" / lab / "data"
    assert (folder / "DATASET.md").is_file()
    assert (folder / "LICENSE").is_file()


def prepared_entries():
    return [entry for entry in in_repository() if entry["prepared_by"]]


def prepare(entry, raw, output):
    subprocess.run(
        [sys.executable, str(ROOT / entry["prepared_by"]), "--raw", str(raw), "--output", str(output)],
        check=True,
        capture_output=True,
        timeout=300,
    )


@pytest.mark.parametrize("entry", prepared_entries(), ids=lambda entry: entry["path"])
def test_prepared_file_is_reproducible(entry, tmp_path):
    output = tmp_path / Path(entry["path"]).name
    prepare(entry, ROOT / entry["prepared_from"], output)
    assert output.read_bytes() == (ROOT / entry["path"]).read_bytes()


@pytest.mark.parametrize("entry", prepared_entries(), ids=lambda entry: entry["path"])
def test_prepared_file_does_not_depend_on_line_endings(entry, tmp_path):
    raw = (ROOT / entry["prepared_from"]).read_bytes()
    assert b"\r" not in raw, "store data files with LF line endings"
    windows_raw = tmp_path / "raw-crlf"
    windows_raw.write_bytes(raw.replace(b"\n", b"\r\n"))
    output = tmp_path / Path(entry["path"]).name
    prepare(entry, windows_raw, output)
    assert output.read_bytes() == (ROOT / entry["path"]).read_bytes()


def test_lab01_stroop_table():
    data = ROOT / "labs" / "lab01" / "data"
    table = pd.read_csv(data / "stroop.csv")
    assert list(table.columns) == ["PPNR", "Congruent", "Incongruent", "Year"]
    assert len(table) == 131
    assert table.notna().all().all()
    assert sorted(table["PPNR"]) == list(range(1, 132))
    assert set(table["Year"]) == {2013, 2014}
    assert (table[["Congruent", "Incongruent"]] > 0).all().all()
    original = pd.read_csv(data / "raw" / "stroop.csv", sep=" ")
    pd.testing.assert_frame_equal(table, original)


def test_lab01_notes_match_the_data():
    data = ROOT / "labs" / "lab01" / "data"
    table = pd.read_csv(data / "stroop.csv", dtype=str)
    notes = (data / "DATASET.md").read_text(encoding="utf-8")
    for column in ["Congruent", "Incongruent"]:
        lowest = min(table[column], key=float).replace(".", ",")
        highest = max(table[column], key=float).replace(".", ",")
        assert f"od {lowest} do {highest}" in notes, column
    years = table["Year"].value_counts()
    assert f"2013 ({years['2013']} osoby) albo 2014 ({years['2014']} osób)" in notes
    decimals = {len(value.partition(".")[2]) for column in ["Congruent", "Incongruent"] for value in table[column]}
    assert f"od {min(decimals)} do {max(decimals)} miejsc po przecinku" in notes
