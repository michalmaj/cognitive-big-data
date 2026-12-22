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
- prepared_from, prepared_by: for a file made from another data file listed
  here, that file and the script that makes it. Such a script accepts
  --raw PATH (the file it reads) and --output PATH (the file it writes), and
  writes the same bytes on every run and every operating system, also when
  the file it reads has Windows line endings (CRLF). For a file made from
  original files that this repository does not store (for example because
  they are larger than 1 MB), prepared_from is null and prepared_by names the
  script; the lab's DATASET.md says where to download the original files and
  gives their checksums. For an original file, both are null.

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
        if entry["prepared_from"] is not None:
            assert entry["prepared_by"], entry
            assert entry["prepared_from"] in paths, entry
        if entry["prepared_by"] is not None:
            assert (ROOT / entry["prepared_by"]).is_file(), entry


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
    """Files made from another file of this repository, so the tests can make them again."""
    return [entry for entry in in_repository() if entry["prepared_from"]]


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


LAB02_SCRIPT = ROOT / "scripts" / "prepare_lab02_drm.py"


def lab02_script():
    """The Lab02 preparation script as a module (scripts/ is not a package)."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("prepare_lab02_drm", LAB02_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_lab02_drm_table():
    table = pd.read_csv(ROOT / "labs" / "lab02" / "data" / "drm.csv")
    assert list(table.columns) == ["person", "group", "lures_recalled", "studied_recalled"]
    assert len(table) == 488
    assert table.notna().all().all()
    assert list(table["person"]) == list(range(1, 489))
    assert table["group"].value_counts().to_dict() == {"immediate_am": 124, "immediate_pm": 124, "sleep": 120, "wake": 120}
    assert table["lures_recalled"].between(0, 20).all()
    assert table["studied_recalled"].between(0, 160).all()


def test_lab02_notes_match_the_data_and_the_script():
    data = ROOT / "labs" / "lab02" / "data"
    table = pd.read_csv(data / "drm.csv")
    notes = (data / "DATASET.md").read_text(encoding="utf-8")
    assert f"W pliku jest {len(table)} wierszy z danymi" in notes
    for column in ["lures_recalled", "studied_recalled"]:
        assert f"od {table[column].min()} do {table[column].max()}" in notes, column
    groups = table["group"].value_counts()
    assert f"`immediate_am` ({groups['immediate_am']} osoby), `immediate_pm` ({groups['immediate_pm']})" in notes
    assert f"`sleep` ({groups['sleep']}), `wake` ({groups['wake']})" in notes
    assert (table["studied_recalled"] < 20).mean() > 0.5, "the notes say most people wrote fewer than 20 words"
    for original in lab02_script().ORIGINALS.values():
        assert original["name"] in notes
        assert original["url"] in notes
        assert f"`{original['sha256']}`" in notes


def drm_original(kind, rows):
    """A small file in the format of lure_final.csv or studied_final.csv.

    rows: (participant ID, Delay, Test.Time, list of 0/1 for each word).
    """
    word, recalled = {"lures": ("lure_word", "lure_recalled"), "studied": ("studied_word", "studied_recalled")}[kind]
    lines = [f"order,Delay,Test.Time,Participant.Private.ID,{word},original_response,{recalled}"]
    for participant, delay, test_time, answers in rows:
        for number, answer in enumerate(answers):
            response = f"w{number}" if answer else "NA"
            lines.append(f"{len(lines)},{delay},{test_time},{participant},w{number},{response},{answer}")
    return ("\n".join(lines) + "\n").encode("utf-8")


def test_lab02_preparation_counts_words_per_person():
    """The script runs in CI without the original files, on a small example in their format."""
    script = lab02_script()
    lures = drm_original(
        "lures",
        [(900, "delay", "PM", [1] * 3 + [0] * 17), (700, "control", "AM", [0] * 20), (800, "delay", "AM", [1] * 20)],
    )
    studied = drm_original(
        "studied",
        [(700, "control", "AM", [1] * 5 + [0] * 155), (900, "delay", "PM", [0] * 160), (800, "delay", "AM", [1] * 160)],
    )
    assert script.prepare(lures, studied, people=3) == (
        "person,group,lures_recalled,studied_recalled\n"
        "1,immediate_am,0,5\n"
        "2,sleep,20,160\n"
        "3,wake,3,0\n"
    )
    assert script.prepare(lures.replace(b"\n", b"\r\n"), studied, people=3) == script.prepare(lures, studied, people=3)
    with pytest.raises(ValueError, match="exactly 20 words"):
        script.prepare(drm_original("lures", [(700, "control", "AM", [0] * 19)]), studied, people=1)
    with pytest.raises(ValueError, match="same participants"):
        script.prepare(drm_original("lures", [(700, "control", "PM", [0] * 20)]), drm_original("studied", [(700, "control", "AM", [0] * 160)]), people=1)


def test_lab02_preparation_stops_without_the_published_files(tmp_path):
    wrong = tmp_path / "lure_final.csv"
    wrong.write_bytes(drm_original("lures", [(700, "control", "AM", [0] * 20)]))
    result = subprocess.run(
        [sys.executable, str(LAB02_SCRIPT), "--lures", str(wrong), "--studied", str(tmp_path / "missing.csv"), "--output", str(tmp_path / "drm.csv")],
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert result.returncode != 0
    assert "SHA-256 differs" in result.stderr
    for original in lab02_script().ORIGINALS.values():
        assert original["url"] in result.stderr
    assert not (tmp_path / "drm.csv").exists()
