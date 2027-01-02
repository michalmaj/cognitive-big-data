"""Checks for the course data and the data manifest (labs/data-manifest.json).

Manifest format 1: {"about": text, "format": 1, "files": [entry, ...]}, where
each entry describes one data file:

- lab: the lab folder, e.g. "lab01";
- path: where the file is in the course folder, relative to the repository
  root, with forward slashes;
- location: "repository" for a file stored in this repository; the https URL
  to download it from, for a file that a lab downloads to the student's
  computer; or "local" for a file that a lab makes on the student's computer
  from another file listed here. Files that are not stored in the repository
  are ignored by Git, so that they are never committed;
- bytes, sha256: size and SHA-256 checksum of the file as stored or downloaded;
- unpack: "none", "zip", "gzip" or "tar.gz"; unpack_to: the folder to unpack
  into, or null when unpack is "none";
- license: SPDX identifier of the data licence, or NOASSERTION when the
  repository states no licence for the data (the lab's DATASET.md says why);
- source: where the original data comes from (URL or DOI);
- prepared_from, prepared_by: for a file made from another data file listed
  here, that file and the script that makes it. Such a script accepts
  --raw PATH (the file it reads) and --output PATH (the file it writes), and
  writes the same bytes on every run and every operating system. When the
  file it reads is stored in this repository, the script writes the same
  bytes also when that file has Windows line endings (CRLF); a file that is
  downloaded is checked against its SHA-256 instead. For a file made from
  original files that this manifest does not list (for example because
  they are larger than 1 MB), prepared_from is null and prepared_by names the
  script; the lab's DATASET.md says where to download the original files and
  gives their checksums. For a file with location "local", prepared_by is the
  module that the lab notebook runs to make it. For an original file, both
  are null.

Files stored in the repository stay small: at most 1 MB each and 10 MB in
total, so the repository and its history stay light. Every lab data folder
has DATASET.md; a lab whose data files are stored in the repository also
has the data licence in LICENSE. Git ignores none of these files.

Files that a lab downloads or makes on the student's computer are checked
against the manifest only where they exist, e.g. after running the lab.
CI downloads the files of the course data releases in the integration tests
of the labs that use them (tests/test_lab08_data.py).
"""

import csv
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
        assert entry["location"] in ("repository", "local") or entry["location"].startswith("https://")
        if entry["location"] == "local":
            assert entry["prepared_from"] and entry["prepared_by"], entry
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
    assert not ignored_by_git(entry["path"]), "a file stored in the repository is not ignored by git"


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
    stored = [entry for entry in in_repository() if entry["lab"] == lab]
    assert (folder / "LICENSE").is_file() == bool(stored), "LICENSE goes with data stored in the repository"
    for name in ["DATASET.md", "LICENSE"] if stored else ["DATASET.md"]:
        assert not ignored_by_git(f"labs/{lab}/data/{name}"), f"git does not ignore {name}"


def not_in_repository():
    return [entry for entry in entries() if entry["location"] != "repository"]


def ignored_by_git(path):
    return subprocess.run(["git", "check-ignore", "-q", "--no-index", path], cwd=ROOT).returncode == 0


@pytest.mark.parametrize("entry", not_in_repository(), ids=lambda entry: entry["path"])
def test_downloaded_and_local_files_are_ignored_by_git(entry):
    assert ignored_by_git(entry["path"])
    assert ignored_by_git(entry["path"] + ".part"), "an unfinished download is not committed either"
    assert not ignored_by_git(str(Path(entry["path"]).parent / "DATASET.md"))


@pytest.mark.parametrize("entry", not_in_repository(), ids=lambda entry: entry["path"])
def test_downloaded_and_local_files_match_manifest_where_they_exist(entry):
    path = ROOT / entry["path"]
    if not path.exists():
        pytest.skip(f"{entry['path']} is made on the student's computer by the lab; it is not here")
    assert path.stat().st_size == entry["bytes"]
    assert sha256(path) == entry["sha256"]


def prepared_entries():
    """Files made from another file stored in this repository, so the tests can make them again."""
    stored = {entry["path"] for entry in in_repository()}
    return [entry for entry in in_repository() if entry["prepared_from"] in stored]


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


LAB03_SCRIPT = ROOT / "scripts" / "prepare_lab03_rotation.py"


def lab03_script():
    """The Lab03 preparation script as a module (scripts/ is not a package)."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("prepare_lab03_rotation", LAB03_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_lab03_rotation_table():
    table = pd.read_csv(ROOT / "labs" / "lab03" / "data" / "rotation.csv")
    assert list(table.columns) == ["participant", "trial", "pair_type", "angle", "rt_ms", "correct"]
    assert len(table) == 54 * 96
    assert list(table["participant"]) == [person for person in range(1, 55) for _ in range(96)]
    assert list(table["trial"]) == list(range(1, 97)) * 54
    assert set(table["pair_type"]) == {"same", "mirror"}
    assert set(table["angle"]) == {0, 50, 100, 150}
    assert set(table["correct"]) == {0, 1}
    assert table.drop(columns="rt_ms").notna().all().all()
    times = table["rt_ms"].dropna()
    assert (times == times.round()).all() and times.between(0, 7500).all()
    assert (table.loc[table["rt_ms"].isna(), "correct"] == 0).all()


def test_lab03_notes_match_the_data_and_the_script():
    data = ROOT / "labs" / "lab03" / "data"
    table = pd.read_csv(data / "rotation.csv")
    notes = (data / "DATASET.md").read_text(encoding="utf-8")
    assert f"W pliku są {len(table)} wiersze z danymi" in notes
    pairs = table["pair_type"].value_counts()
    assert f"`same` ({pairs['same']} próby), `mirror` ({pairs['mirror']})" in notes
    assert set(table["angle"].value_counts()) == {1296} and "(po 1296 prób)" in notes
    times = table["rt_ms"]
    assert f"od {times.min():.0f} do {times.max():.0f}; puste pole w {times.isna().sum()} próbach" in notes
    correct = table["correct"].value_counts()
    assert f"1 ({correct[1]} próby), 0 ({correct[0]})" in notes
    assert f"Wszystkie {times.isna().sum()} prób z pustym polem" in notes
    fast = table[times < 200]
    assert f"{len(fast)} prób ma czas krótszy niż 200 ms (od {fast['rt_ms'].min():.0f} do {fast['rt_ms'].max():.0f} ms)" in notes
    assert fast["correct"].sum() == 0
    no_response = table[times.isna() & ~((table["participant"] == 2) & (table["trial"] == 18))]
    assert f"Najwięcej takich prób ({(no_response['angle'] == 150).sum()} z {len(no_response)}) było przy kącie 150°" in notes
    assert no_response["angle"].value_counts().idxmax() == 150
    script = lab03_script()
    original = script.ORIGINAL
    assert original["url"] in notes and f"`{original['sha256']}`" in notes
    assert f"{original['bytes']:,} B".replace(",", " ") in notes
    for entry in entries():
        if entry["lab"] == "lab03" and entry["path"].endswith(".jpg"):
            assert f"`{entry['sha256']}`" in notes and f"{entry['bytes']:,} B".replace(",", " ") in notes
    assert f"--with openpyxl==3.1.5 python scripts/{LAB03_SCRIPT.name} --data" in notes


def rotation_sheet(trials, summary=True):
    """Rows of a sheet in the format of subN.xlsx: (stimulus, time, response, expected key, angle) per trial."""
    rows = [("Input devices active: MOUSE KEY ",) + (None,) * 6, ("Timing Device: Macintosh",) + (None,) * 6, (None,) * 7]
    rows.append(("Trial", "Condition", "Time", "response", "correct", "angle", "correct/incorrect"))
    for number, (stimulus, time, response, expected, angle) in enumerate(trials, start=1):
        rows.append((number, stimulus, time, response, expected, angle, int(response == expected)))
    if summary:
        rows += [(None,) * 6 + ("average",), (None,) * 6 + ("SD",), (None,) * 7, (None,) * 6 + ("errors",)]
    return rows


def rotation_trials():
    """96 trials: the first five are named, the rest repeat a correct same-pair trial."""
    first = [
        ("R2_3_3_2_0Y0.pct", 1355, "[n]", "[n]", 0),
        ("2_4_4_2_0Y150.pct", 1846, "[n]", "[b]", 150),
        ("R2_4_4_3_90Y100.pct", "N/A", "[N/A]", "[n]", 100),
        ("2_3_3_2_0Y150.pct", "N/A", "[n]", "[b]", 150),
        ("3_3_3_3_180Y50.pct", 18, "[n]", "[b]", 50),
    ]
    return first + [("2_3_3_2_0Y0.pct", 1000, "[b]", "[b]", 0)] * 91


def test_lab03_preparation_reads_the_trials_of_each_sheet():
    """The script runs in CI without openpyxl and the original archive, on rows in the format of its sheets."""
    script = lab03_script()
    sheets = {2: rotation_sheet(rotation_trials()), 1: rotation_sheet(rotation_trials(), summary=False)}
    text = script.prepare(sheets, people=2)
    lines = text.splitlines()
    assert lines[0] == "participant,trial,pair_type,angle,rt_ms,correct"
    assert len(lines) == 1 + 2 * 96 and text.endswith("\n")
    assert lines[1:7] == [
        "1,1,mirror,0,1355,1",
        "1,2,same,150,1846,0",
        "1,3,mirror,100,,0",
        "1,4,same,150,,0",
        "1,5,same,50,18,0",
        "1,6,same,0,1000,1",
    ]
    assert lines[97] == "2,1,mirror,0,1355,1"


@pytest.mark.parametrize(
    "change, message",
    [
        (lambda trials: trials.__setitem__(1, ("2_4_4_2_0Y150.pct", 1846, "[n]", "[b]", 100)), "angle 100 differs"),
        (lambda trials: trials.__setitem__(1, ("2_4_4_2_0Y150.pct", 1846, "[n]", "[n]", 150)), "expected key"),
        (lambda trials: trials.__setitem__(2, ("R2_4_4_3_90Y100.pct", 2000, "[N/A]", "[n]", 100)), "unexpected time"),
        (lambda trials: trials.pop(), "not trials 1 to 96"),
    ],
)
def test_lab03_preparation_stops_at_unexpected_rows(change, message):
    script = lab03_script()
    trials = rotation_trials()
    change(trials)
    with pytest.raises(ValueError, match=message):
        script.prepare({1: rotation_sheet(trials)}, people=1)


def test_lab03_preparation_stops_at_values_under_the_trials():
    script = lab03_script()
    rows = rotation_sheet(rotation_trials()) + [(97, "2_3_3_2_0Y0.pct", 1000, "[b]", "[b]", 0, 1)]
    with pytest.raises(ValueError, match="unexpected values under the trials"):
        script.prepare({1: rows}, people=1)
    with pytest.raises(ValueError, match="participants 1 to 2"):
        script.prepare({1: rotation_sheet(rotation_trials())}, people=2)


def test_lab03_preparation_stops_without_the_published_file(tmp_path):
    wrong = tmp_path / "Behavioural_data.zip"
    wrong.write_bytes(b"not the archive")
    result = subprocess.run(
        [sys.executable, str(LAB03_SCRIPT), "--data", str(wrong), "--output", str(tmp_path / "rotation.csv")],
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert result.returncode != 0
    assert "SHA-256 differs" in result.stderr
    assert lab03_script().ORIGINAL["url"] in result.stderr
    assert not (tmp_path / "rotation.csv").exists()


LAB04_SCRIPT = ROOT / "scripts" / "prepare_lab04_estimates.py"
LAB04_DATA = ROOT / "labs" / "lab04" / "data"


def lab04_script():
    """The Lab04 preparation script as a module (scripts/ is not a package)."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("prepare_lab04_estimates", LAB04_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_lab04_estimates_table():
    table = pd.read_csv(LAB04_DATA / "estimates.csv")
    assert list(table.columns) == ["true_count", "estimate"]
    assert len(table) == 812
    assert table.notna().all().all()
    assert list(table["true_count"].drop_duplicates()) == [54, 139, 659, 5897, 27852]
    assert table["true_count"].is_monotonic_increasing
    assert table["estimate"].dtype == "int64" and (table["estimate"] > 0).all()


def test_lab04_stored_originals_give_the_rows_of_their_jars():
    """The rows of the four jars whose original files are stored here can be rebuilt in CI."""
    script = lab04_script()
    table = pd.read_csv(LAB04_DATA / "estimates.csv")
    stored = [true_count for true_count, jar in script.JARS.items() if jar["stored"]]
    assert stored == [54, 139, 5897, 27852]
    for true_count in stored:
        name = script.JARS[true_count]["name"]
        original = pd.read_csv(LAB04_DATA / "raw" / name, header=None)[0]
        assert list(table.loc[table["true_count"] == true_count, "estimate"]) == list(original), name
        assert (LAB04_DATA / "raw" / name).read_bytes().count(b"\n") == 0, "the originals end lines with CR only"
    assert not (LAB04_DATA / "raw" / script.JARS[659]["name"]).exists(), "the file with demographics is not stored"
    assert len(table[table["true_count"] == 659]) == script.JARS[659]["estimates"]


def test_lab04_notes_match_the_data_and_the_script():
    table = pd.read_csv(LAB04_DATA / "estimates.csv")
    notes = (LAB04_DATA / "DATASET.md").read_text(encoding="utf-8")
    script = lab04_script()
    assert f"W pliku jest {len(table)} wierszy z danymi" in notes
    sizes = table["true_count"].value_counts()
    assert "54 (36 oszacowań), 139 (51), 659 (602), 5897 (69), 27852 (54)" in notes
    assert [sizes[true_count] for true_count in [54, 139, 659, 5897, 27852]] == [36, 51, 602, 69, 54]
    assert {true_count: jar["estimates"] for true_count, jar in script.JARS.items()} == sizes.to_dict()
    assert "54 (n = 36), 139 (n = 51), 659 (n = 602), 5897 (n = 69), or 27852 (n = 54)" in notes
    assert "(36, 51, 602, 69 i 54)" in notes and len(set(sizes)) == 5
    estimate = table["estimate"]
    assert f"liczby całkowite od {estimate.min()} do {estimate.max():,}".replace(",", " ") in notes
    assert "od 54 do 27 852" in notes and "(od 36 do 69)" in notes
    assert min(sizes[true_count] for true_count in [54, 139, 5897, 27852]) == 36
    assert max(sizes[true_count] for true_count in [54, 139, 5897, 27852]) == 69
    ordered = [t for t, g in table.groupby("true_count") if g["estimate"].is_monotonic_increasing]
    assert ordered == [54, 659, 5897] and "W plikach słoików z 54, 659 i 5897 przedmiotami oszacowania są uporządkowane" in notes
    means = table.groupby("true_count")["estimate"].mean()
    medians = table.groupby("true_count")["estimate"].median()
    assert [t for t in means.index if means[t] <= t] == [139] and "wszystkich poza słoikiem ze 139 przedmiotami" in notes
    assert [t for t in medians.index if medians[t] >= t] == [54] and "wszystkich poza słoikiem z 54 przedmiotami" in notes
    for jar in script.JARS.values():
        assert jar["url"] in notes and f"`{jar['sha256']}`" in notes and jar["record"] in notes
        assert f"{jar['bytes']:,} B".replace(",", " ") in notes
    for entry in entries():
        if entry["lab"] == "lab04" and "/raw/" in entry["path"]:
            assert f"`{entry['sha256']}`" in notes
    assert f"python scripts/{LAB04_SCRIPT.name} --jar659" in notes


def lab04_originals():
    """Contents in the format of the five original files: four columns of estimates and the file of jar 659."""
    def column(values):
        return "\r".join(str(value) for value in values).encode("ascii")

    header = "AGE,GENDER,EDUCATION,GUESS 1,N,S,GUESS 2,TIME1,TIME2"
    jar659 = [header] + [f"20,-1,3,{guess},2,66,{guess + 1},25,24" for guess in range(100, 702)]
    return {
        54: column(range(1, 37)),
        139: column(range(1, 52)),
        659: "\r".join(jar659).encode("ascii"),
        5897: column(range(1, 70)),
        27852: column(range(1, 55)),
    }


def test_lab04_preparation_combines_the_jars():
    """The script runs in CI without the file of jar 659, on contents in the format of the originals."""
    script = lab04_script()
    text = script.prepare(lab04_originals())
    lines = text.splitlines()
    assert lines[0] == "true_count,estimate" and text.endswith("\n") and "\r" not in text
    assert len(lines) == 1 + 812
    assert lines[1] == "54,1" and lines[36] == "54,36" and lines[37] == "139,1"
    assert lines[88] == "659,100", "the first estimate (GUESS 1), not the second"
    assert lines[-1] == "27852,54"
    windows = {true_count: content.replace(b"\r", b"\r\n") for true_count, content in lab04_originals().items()}
    assert script.prepare(windows) == text


@pytest.mark.parametrize(
    "jar, content, message",
    [
        (54, b"1\r2", "expected 36 estimates"),
        (139, b"\r".join([b"5"] * 50 + [b"-1"]), "positive whole number"),
        (5897, b"\r".join([b"5"] * 68 + [b"5.5"]), "positive whole number"),
        (659, b"AGE,GENDER,EDUCATION,GUESS,N,S,GUESS 2,TIME1,TIME2\r1,1,1,1,1,1,1,1,1", "unexpected columns"),
    ],
)
def test_lab04_preparation_stops_at_unexpected_contents(jar, content, message):
    script = lab04_script()
    originals = lab04_originals()
    originals[jar] = content
    with pytest.raises(ValueError, match=message):
        script.prepare(originals)


def test_lab04_preparation_stops_without_the_published_file(tmp_path):
    missing = subprocess.run(
        [sys.executable, str(LAB04_SCRIPT), "--output", str(tmp_path / "estimates.csv")],
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert missing.returncode != 0 and "file not found" in missing.stderr
    wrong = tmp_path / "rsif20180130_si_005.csv"
    wrong.write_bytes(b"not the file")
    result = subprocess.run(
        [sys.executable, str(LAB04_SCRIPT), "--jar659", str(wrong), "--output", str(tmp_path / "estimates.csv")],
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert result.returncode != 0
    assert "SHA-256 differs" in result.stderr
    assert lab04_script().JARS[659]["url"] in result.stderr
    assert not (tmp_path / "estimates.csv").exists()


LAB05_SCRIPT = ROOT / "scripts" / "prepare_lab05_children.py"
LAB05_DATA = ROOT / "labs" / "lab05" / "data"


def lab05_script():
    """The Lab05 preparation script as a module (scripts/ is not a package)."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("prepare_lab05_children", LAB05_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_lab05_children_table():
    script = lab05_script()
    table = pd.read_csv(LAB05_DATA / "children.csv")
    assert list(table.columns) == script.COLUMNS == ["age", "sex", "birth_order", "words"]
    assert len(table) == script.FORMS
    assert table["age"].dtype == "int64" and sorted(table["age"].unique()) == list(range(18, 37))
    assert set(table["sex"]) == {"female", "male"}
    assert set(table["birth_order"].dropna()) == set(script.BIRTH_ORDER.values()) == {"first", "second", "third_or_later"}
    assert table.drop(columns="birth_order").notna().all().all()
    assert table["words"].dtype == "int64" and table["words"].between(0, script.WORDS).all()


def test_lab05_notes_match_the_data_and_the_script():
    script = lab05_script()
    table = pd.read_csv(LAB05_DATA / "children.csv")
    notes = (LAB05_DATA / "DATASET.md").read_text(encoding="utf-8")
    assert f"W pliku jest {len(table)} wierszy z danymi" in notes
    sex = table["sex"].value_counts()
    assert f"`female` ({sex['female']} dzieci), `male` ({sex['male']})" in notes
    order = table["birth_order"].value_counts()
    missing = table["birth_order"].isna().sum()
    assert f"`first` ({order['first']} dzieci), `second` ({order['second']}), `third_or_later` ({order['third_or_later']}); puste pole u {missing} dzieci" in notes
    assert f"U {missing} dzieci nie ma informacji o kolejności urodzenia." in notes
    sizes = table["age"].value_counts()
    assert f"liczby całkowite od 18 do 36 ({table['age'].nunique()} wartości); w każdym wieku od {sizes.min()} do {sizes.max()} dzieci" in notes
    assert f"liczby całkowite od {table['words'].min()} do {table['words'].max()}" in notes and table["words"].max() == script.WORDS
    assert f"{script.FORMS} formularzy po {script.WORDS} słów" in notes and f"listę {script.WORDS} słów" in notes
    assert script.NORMING == {True: 2297, False: 289} and sum(script.NORMING.values()) == script.FORMS
    assert "2297 formularzy jako należące do próby normalizacyjnej" in notes and "a 289 jako spoza niej" in notes
    assert [name for name, value in script.BIRTH_ORDER.items() if value == "third_or_later"][-1] == "Ninth"
    assert "aż do dziewiątego" in notes and "od `First` do `Ninth`" in notes
    per_month = table[table["birth_order"] == "third_or_later"].groupby("age").size()
    assert len(per_month) == table["age"].nunique()
    assert f"liczy w jednym miesiącu wieku od {per_month.min()} do {per_month.max()} dzieci" in notes
    original = script.ORIGINAL
    assert original["url"] in notes and f"`{original['sha256']}`" in notes
    assert f"{original['bytes']:,} B".replace(",", " ") in notes
    entry = next(entry for entry in entries() if entry["path"] == "labs/lab05/data/children.csv")
    assert entry["source"] == original["url"] and entry["prepared_by"] == f"scripts/{LAB05_SCRIPT.name}"
    assert f"uv run --locked python scripts/{LAB05_SCRIPT.name} --data" in notes


def lab05_answers():
    """Answers in the format of polish_ws.parquet: three forms of two words, the forms out of order."""
    return pd.DataFrame(
        {
            "data_id": [3, 3, 1, 1, 2, 2],
            "item_id": ["item_1", "item_2"] * 3,
            "age": [20, 20, 18, 18, 36, 36],
            "sex": ["Female", "Female", "Male", "Male", "Female", "Female"],
            "birth_order": ["Third", "Third", "First", "First", None, None],
            "produces": [True, False, True, True, False, False],
            "is_norming": [True, True, True, True, False, False],
        }
    )


def test_lab05_preparation_counts_words_per_form():
    """The script runs in CI without the original file, on answers in its format."""
    script = lab05_script()
    text = script.prepare(lab05_answers(), forms=3, words=2, norming={True: 2, False: 1})
    assert text == "age,sex,birth_order,words\n18,male,first,2\n36,female,,0\n20,female,third_or_later,1\n"


@pytest.mark.parametrize(
    "change, message",
    [
        (lambda answers: answers.drop(columns="is_norming"), "no columns"),
        (lambda answers: answers.assign(produces=[True, False, None, True, False, False]), "only True or False"),
        (lambda answers: answers.drop(index=3), "exactly one answer for each of the 2 words"),
        (lambda answers: answers.assign(item_id=["item_1", "item_2", "item_1", "item_1", "item_1", "item_2"]), "exactly one answer"),
        (lambda answers: answers.assign(age=[20, 21, 18, 18, 36, 36]), "column age differs"),
        (lambda answers: answers.assign(is_norming=[True] * 6), "norming sample"),
        (lambda answers: answers.assign(sex=["Female", "Female", "Other", "Other", "Female", "Female"]), "unexpected values"),
    ],
)
def test_lab05_preparation_stops_at_unexpected_answers(change, message):
    script = lab05_script()
    with pytest.raises(ValueError, match=message):
        script.prepare(change(lab05_answers()), forms=3, words=2, norming={True: 2, False: 1})
    with pytest.raises(ValueError, match="expected 4 forms"):
        script.prepare(lab05_answers(), forms=4, words=2, norming={True: 2, False: 1})


def test_lab05_preparation_stops_without_the_published_file(tmp_path):
    missing = subprocess.run(
        [sys.executable, str(LAB05_SCRIPT), "--output", str(tmp_path / "children.csv")],
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert missing.returncode != 0 and "file not found" in missing.stderr
    wrong = tmp_path / "polish_ws.parquet"
    wrong.write_bytes(b"not the file")
    result = subprocess.run(
        [sys.executable, str(LAB05_SCRIPT), "--data", str(wrong), "--output", str(tmp_path / "children.csv")],
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert result.returncode != 0
    assert "SHA-256 differs" in result.stderr
    assert lab05_script().ORIGINAL["url"] in result.stderr
    assert not (tmp_path / "children.csv").exists()


LAB06_DATA = ROOT / "labs" / "lab06" / "data"
LAB06_MODULE = ROOT / "labs" / "lab06" / "words_data.py"


def lab06_module():
    """labs/lab06/words_data.py, which the Lab06 notebook runs to download and prepare the data."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("words_data", LAB06_MODULE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def lab06_entries():
    return {Path(entry["path"]).name: entry for entry in entries() if entry["lab"] == "lab06"}


def lab06_table():
    """words.csv as the notebook makes it; the test is skipped where it has not been made (e.g. in CI)."""
    path = LAB06_DATA / "words.csv"
    if not path.exists():
        pytest.skip("labs/lab06/data/words.csv is made by the Lab06 notebook; it is not in the repository")
    assert sha256(path) == lab06_module().WORDS_SHA256, "words.csv differs from the table the notebook makes"
    return pd.read_csv(path)


def test_lab06_manifest_matches_the_data_module():
    module = lab06_module()
    sheet, words = lab06_entries()[module.SHEET_NAME], lab06_entries()[module.WORDS_NAME]
    assert list(lab06_entries()) == [module.SHEET_NAME, module.WORDS_NAME]
    assert (sheet["location"], sheet["bytes"], sheet["sha256"]) == (module.SHEET_URL, module.SHEET_BYTES, module.SHEET_SHA256)
    assert (words["location"], words["bytes"], words["sha256"]) == ("local", module.WORDS_BYTES, module.WORDS_SHA256)
    assert words["prepared_from"] == sheet["path"] and words["prepared_by"] == "labs/lab06/words_data.py"
    assert sheet["license"] == words["license"] == "NOASSERTION"
    assert sheet["source"] == words["source"] == "https://doi.org/10.3389/fpsyg.2021.707540.s001"
    assert module.SHEET_URL == "https://ndownloader.figshare.com/files/30470925" and module.SHEET_PAGE.endswith("/16451367")


def test_lab06_notes_match_the_data_module_and_the_manifest():
    module = lab06_module()
    notes = (LAB06_DATA / "DATASET.md").read_text(encoding="utf-8")
    assert "**Repozytorium kursu nie zawiera i nie rozpowszechnia kopii tego zbioru**" in notes
    assert "nie przypisujemy danym żadnej licencji" in notes and "`NOASSERTION`" in notes
    assert "nie udostępnia ich także w wydaniach (GitHub Releases)" in notes
    assert "Ten opis nie jest licencją ani zgodą na dalsze rozpowszechnianie" in notes
    assert "Kamil K. Imbir, Wydział Psychologii, Uniwersytet Warszawski" in notes
    for doi in ["10.3389/fpsyg.2016.01081", "10.3389/fpsyg.2021.707540", "10.3389/fpsyg.2021.707540.s001"]:
        assert f"<https://doi.org/{doi}>" in notes
    assert f"<{module.SHEET_URL}>" in notes and f"<{module.SHEET_PAGE}>" in notes
    for entry in lab06_entries().values():
        name = Path(entry["path"]).name
        row = next(line for line in notes.splitlines() if line.startswith(f"| `{name}` |"))
        assert row.endswith(f"| {entry['bytes']:,} B | `{entry['sha256']}` |".replace(",", " ")), name
    assert "[`labs/lab06/words_data.py`](../words_data.py)" in notes
    assert f"zmienia nazwę na `{module.SHEET_NAME}`" in notes and "z końcówką `.part`" in notes
    assert f"Lista {module.WORDS} słów" in notes and "od 1 do 9, a dla wieku nabycia od 3 do 18" in notes
    assert set(module.SCALE.values()) == {(1, 9), (3, 18)} and module.SCALE["age_of_acquisition"] == (3, 18)
    means = f"{module.WORDS * len(module.MEANS):,}".replace(",", " ")
    assert f"z {means} średnich w arkuszu" in notes


def test_lab06_words_table():
    module = lab06_module()
    table = lab06_table()
    assert list(table.columns) == module.COLUMNS
    assert len(table) == module.WORDS and table["word_pl"].is_unique
    assert table.notna().all().all()
    assert set(module.ADDED_BY_CORRIGENDUM) <= set(table["word_pl"])
    for column in ["word_pl", "word_en"]:
        assert (table[column] == table[column].str.strip()).all()
    for column, (low, high) in module.SCALE.items():
        assert table[column].dtype == "float64" and table[column].between(low, high).all()
    written = pd.read_csv(LAB06_DATA / "words.csv", dtype=str)
    assert written[list(module.SCALE)].apply(lambda column: column.str.fullmatch(r"\d+\.\d\d")).all().all()


def polish_number(value):
    return f"{value:.2f}".replace(".", ",")


def test_lab06_notes_match_the_data():
    table = lab06_table()
    notes = (LAB06_DATA / "DATASET.md").read_text(encoding="utf-8")
    assert f"W pliku jest {len(table)} wierszy z danymi" in notes
    rows = {line.split("|")[1].strip(): line for line in notes.splitlines() if line.startswith("| `")}
    longer = table["word_pl"].str.contains(" ").sum()
    assert f"| {table['word_pl'].nunique()} różnych; {longer} wyrażenia mają więcej niż jedno słowo |" in rows["`word_pl`"]
    assert f"| {table['word_en'].nunique()} różnych;" in rows["`word_en`"]
    for column in lab06_module().SCALE:
        low, high = table[column].min(), table[column].max()
        assert rows[f"`{column}`"].endswith(f"| od {polish_number(low)} do {polish_number(high)} |")
    stripped = ["blef", "Bośnia", "cisnąć się", "ćwiczenie", "godny podziwu", "huśtać", "narkotyczny", "ustawiony w szyku"]
    assert f"ma je {len(stripped)} słów polskich (" + ", ".join(f"„{word}”" for word in stripped) + ")" in notes
    assert set(stripped) <= set(table["word_pl"])
    words = table.set_index("word_pl")
    spoon, hope = words.loc["łyżka"], words.loc["nadzieja"]
    assert f"„łyżka” ma `concreteness` {polish_number(spoon['concreteness'])} i `imageability` {polish_number(spoon['imageability'])}" in notes
    assert f"„nadzieja” {polish_number(hope['concreteness'])} i {polish_number(hope['imageability'])}" in notes
    assert spoon["concreteness"] == table["concreteness"].min()


LAB07_SCRIPT = ROOT / "scripts" / "prepare_lab07_provo.py"
LAB07_DATA = ROOT / "labs" / "lab07" / "data"


def lab07_script():
    """The Lab07 preparation script as a module (scripts/ is not a package)."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("prepare_lab07_provo", LAB07_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def lab07_tables():
    return pd.read_csv(LAB07_DATA / "words.csv"), pd.read_csv(LAB07_DATA / "fixations.csv")


def test_lab07_tables_match_the_script():
    script = lab07_script()
    words, fixations = lab07_tables()
    assert list(words.columns) == script.WORD_COLUMNS and list(fixations.columns) == script.FIXATION_COLUMNS
    assert not script.TEXT_COLUMNS & (set(words.columns) | set(fixations.columns))
    assert words["word_id"].is_unique and words["word_id"].str.fullmatch(script.WORD_ID).all()
    assert words.notna().all().all() and words["cloze"].between(0, 1).all()
    assert (words["cloze"] == words["cloze"].round(4)).all()
    assert set(fixations["word_id"].dropna()) <= set(words["word_id"])
    assert sorted(fixations["participant"].unique()) == list(range(1, script.PARTICIPANTS + 1))
    assert set(fixations.groupby("participant").size()) == {2743}
    assert set(fixations["skipped"]) == {0, 1}
    written = pd.read_csv(LAB07_DATA / "fixations.csv", dtype=str)["first_fixation_ms"].dropna()
    assert written.str.fullmatch(r"\d+").all(), "durations are written as whole milliseconds, without .0"
    lab07 = {Path(entry["path"]).name: entry for entry in entries() if entry["lab"] == "lab07"}
    assert list(lab07) == ["words.csv", "fixations.csv"]
    for entry in lab07.values():
        assert (entry["location"], entry["license"], entry["source"]) == ("repository", "CC-BY-4.0", "https://osf.io/sjefs/")
        assert entry["prepared_from"] is None and entry["prepared_by"] == f"scripts/{LAB07_SCRIPT.name}"
    assert (LAB07_DATA / "LICENSE").read_text(encoding="utf-8").startswith("Attribution 4.0 International")


def test_lab07_notes_match_the_data_and_the_script():
    script = lab07_script()
    words, fixations = lab07_tables()
    notes = (LAB07_DATA / "DATASET.md").read_text(encoding="utf-8")
    for original in script.ORIGINALS.values():
        assert f"| `{original['name']}` | <{original['url']}> | {original['bytes']:,} B | `{original['sha256']}` |".replace(",", " ") in notes
    assert f"W pliku `words.csv` jest {len(words)} wierszy z danymi" in notes
    long_ids = words["word_id"].str.startswith("QID")
    short = sorted(words.loc[~long_ids, "word_id"], key=lambda word_id: int(word_id[1:]))
    assert short == [f"Q{number}" for number in range(2684, 2697) if number != 2687]
    assert f"{len(words)} różnych; {long_ids.sum()} w postaci `QID` i liczba, np. `QID4`, a {len(short)} w postaci `Q` i liczba, od `Q2684` do `Q2696` (bez `Q2687`)" in notes
    rows = {line.split("|")[1].strip(): line for line in notes.splitlines() if line.startswith("| `")}
    for column in ["text_id", "word_number", "word_length"]:
        assert rows[f"`{column}`"].endswith(f"| liczby całkowite od {words[column].min()} do {words[column].max()} |")
    assert f"; {(words['cloze'] >= 0.5).sum()} słów ma co najmniej 0,5 |" in rows["`cloze`"]
    assert f"W pliku `fixations.csv` jest {len(fixations):,} wierszy z danymi".replace(",", " ") in notes
    assert f"Każda z {script.PARTICIPANTS} osób ma 2743 wiersze" in notes
    ids = fixations["word_id"]
    assert set(ids.value_counts()) == {script.PARTICIPANTS}
    assert f"| {ids.nunique()} różnych, każdy w {script.PARTICIPANTS} wierszach; puste pole w {ids.isna().sum()} wierszach |" in rows["`word_id`"]
    assert f"| 0 albo 1; 1 w {fixations['skipped'].sum():,} wierszach |".replace(",", " ") in rows["`skipped`"]
    times = fixations["first_fixation_ms"]
    assert f"| liczby całkowite od {times.min():.0f} do {times.max():.0f}; puste pole w {times.isna().sum():,} wierszach |".replace(",", " ") in rows["`first_fixation_ms`"]
    assert f"czasy pierwszej fiksacji leżą między {times.min():.0f} a {times.max():.0f} ms" in notes
    unread = sorted(set(words["word_id"]) - set(ids.dropna()), key=lambda word_id: int(word_id[3:]))
    assert unread == ["QID2694", "QID2745", "QID2746"] and "Trzy słowa z `words.csv` (`QID2694`, `QID2745` i `QID2746`)" in notes
    dotted = words.set_index("word_id").loc[["QID1305", "QID1678", "QID1975"], "cloze"]
    assert (dotted == 0).all() and "Trzy słowa zapisane w normach z kropką mają przewidywalność 0 bez względu na kropkę" in notes
    assert set(script.NOT_COUNTED.strip("[]")) == set(',.";:')
    assert "po usunięciu pięciu znaków: kropki (`.`), przecinka (`,`), cudzysłowu (`\"`), średnika (`;`) i dwukropka (`:`). Apostrofy, łączniki, ukośniki i cyfry są liczone." in notes
    assert f"Dla {len(words) - 30} słów długość jest wartością ze źródła" in notes and "Dla 30 słów, którym źródło jej nie podaje, odtwarzamy ją" in notes
    assert words.set_index("word_id").loc["QID1305", "word_length"] == 2 and "Reguła zastosowana do zapisu `0.9` daje długość 2." in notes
    assert "Luke'a" not in notes and "zostawili" not in notes and "nadaliśmy" not in notes
    known = fixations[ids.notna()]
    assert ((known["skipped"] == 1) & known["first_fixation_ms"].notna()).sum() == 6106
    assert "W `fixations.csv` 6106 pominiętych czytań słów z `words.csv` ma czas pierwszej fiksacji." in notes
    assert ((fixations["skipped"] == 0) <= times.notna()).all()
    assert set(fixations[ids.isna()].groupby("participant").size()) == {58} and 55 + 2 + 1 == 58
    assert "każda osoba ma 58 wierszy bez identyfikatora: 55 pierwszych słów tekstów, 2 słowa bez identyfikatora w źródle (w tekstach 36 i 55) i 1 wiersz" in notes
    assert f"dane {script.PARTICIPANTS} z 84 osób" in notes and f"osób `Sub01`–`Sub{script.PARTICIPANTS}`" in notes
    assert f"uv run --locked python scripts/{LAB07_SCRIPT.name} --norms ŚCIEŻKA/{script.ORIGINALS['norms']['name']} --eyetracking ŚCIEŻKA/{script.ORIGINALS['eyetracking']['name']}" in notes
    assert f"uv run --locked python scripts/{LAB07_SCRIPT.name} --help" in notes


def lab07_originals():
    """Small tables in the format of the two original files (texts replaced by made-up words)."""
    norms = pd.DataFrame(
        [
            ["QID1", 1, 2, "cat", "cat", 3, 4],
            ["QID1", 1, 2, "cat", "dog", 1, 4],
            ["QID2", 1, 3, "Sat.", "sat.", 2, 4],
            ["QID2", 1, 3, "Sat.", "Sat.", 1, 4],
            ["QID2", 1, 3, "Sat.", "on", 1, 4],
            ["QID3", 1, 4, "on", "on", 4, 4],
            ["Q4", 2, 2, "mat.", "mat.", 2, 4],
            ["Q4", 2, 2, "mat.", "hat", 2, 4],
            [None, None, None, None, None, None, None],
        ],
        columns=lab07_script().NORM_COLUMNS,
    )
    rows = []
    for person in ["Sub02", "Sub03", "Sub01"]:
        rows += [
            [person, None, 1, 1, "The", 3, None, 0, 200.0],
            [person, "QID1", 1, 2, "cat,", 3, 0.7, 0, 210.0],
            [person, "QID2", 1, 3, "Sat's;", None, None, 1, None],
            [person, "QID3", 1, 4, "on", 2, 1.0, 1, 180.0],
            [person, "QID1", 2, 3, "mat's,", 5, 0.1, 0, 250.0],
        ]
    eyetracking = pd.DataFrame(rows, columns=lab07_script().EYETRACKING_COLUMNS)
    return norms, eyetracking


def test_lab07_preparation_joins_the_two_files():
    """The script runs in CI without the original files, on tables in their format."""
    script = lab07_script()
    words, fixations = script.prepare(*lab07_originals(), participants=2)
    # QID1: the authors' cloze (0.7), not the computed one (3 / 4). QID2: no measures, so the length is the
    # rule applied to the word of the eye-tracking data ("Sat's;" -> 5: the apostrophe counts, the semicolon
    # does not), not to the word of the norms ("Sat." -> 3), and the cloze sums the answers that differ only
    # in letter case ((2 + 1) / 4). Q4: never read, so the rule is applied to the word of the norms ("mat." -> 3).
    assert words == "word_id,text_id,word_number,word_length,cloze\nQID1,1,2,3,0.7\nQID2,1,3,5,0.75\nQID3,1,4,2,1.0\nQ4,2,2,3,0.5\n"
    readings = ",,0,200\n{0},QID1,0,210\n{0},QID2,1,\n{0},QID3,1,180\n{0},,0,250\n"
    # Sub03 is left out, the order of the file is kept, the row of QID1 in text 2 loses its identifier.
    assert fixations == "participant,word_id,skipped,first_fixation_ms\n" + "2" + readings.format(2) + "1" + readings.format(1)


def lab07_change(table, column, row, value):
    changed = table.copy()
    changed.loc[row, column] = value
    return changed


@pytest.mark.parametrize(
    "change, message",
    [
        (lambda norms, eye: (norms.drop(columns="Response"), eye), "the norms have no columns"),
        (lambda norms, eye: (norms, eye.drop(columns="IA_SKIP")), "the eye-tracking data have no columns"),
        (lambda norms, eye: (lab07_change(norms, "Word_Number", 1, 3), eye), "norms: column Word_Number differs"),
        (lambda norms, eye: (norms, lab07_change(eye, "Word_Length", 1, 4)), "eye-tracking data: column Word_Length differs"),
        (lambda norms, eye: (norms, eye.assign(Word=eye["Word"].replace("cat,", "cats"))), "the length rule does not give Word_Length"),
        (lambda norms, eye: (norms, lab07_change(eye, "Word_Unique_ID", 0, "QID9")), "identifiers that the norms do not have"),
        (lambda norms, eye: (norms, eye.assign(OrthographicMatch=eye["OrthographicMatch"].replace(1.0, 1.5))), "between 0 and 1"),
        (lambda norms, eye: (norms, lab07_change(eye, "Participant_ID", 0, "P02")), "Sub followed by a number"),
        (lambda norms, eye: (norms, lab07_change(eye, "IA_SKIP", 0, 2)), "IA_SKIP must be 0 or 1"),
        (lambda norms, eye: (norms, lab07_change(eye, "IA_FIRST_FIXATION_DURATION", 0, 200.5)), "whole milliseconds"),
    ],
)
def test_lab07_preparation_stops_at_unexpected_data(change, message):
    script = lab07_script()
    with pytest.raises(ValueError, match=message):
        script.prepare(*change(*lab07_originals()), participants=2)


def test_lab07_preparation_stops_without_the_published_files(tmp_path):
    output = tmp_path / "data"
    missing = subprocess.run(
        [sys.executable, str(LAB07_SCRIPT), "--output", str(output)],
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert missing.returncode != 0 and "--norms: file not found" in missing.stderr
    wrong = tmp_path / "norms.csv"
    wrong.write_bytes(b"not the file")
    result = subprocess.run(
        [sys.executable, str(LAB07_SCRIPT), "--norms", str(wrong), "--eyetracking", str(wrong), "--output", str(output)],
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert result.returncode != 0 and "SHA-256 differs" in result.stderr
    for original in lab07_script().ORIGINALS.values():
        assert original["url"] in result.stderr and original["sha256"] in result.stderr
    assert not output.exists()


LAB09_SCRIPT = ROOT / "scripts" / "prepare_lab09_confidence.py"
LAB09_DATA = ROOT / "labs" / "lab09" / "data"
LAB09_COMMON = ["Subj_idx", "Stimulus", "Response", "Confidence"]


def lab09_script():
    """The Lab09 preparation script as a module (scripts/ is not a package)."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("prepare_lab09_confidence", LAB09_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def lab09_study(study):
    script = lab09_script()
    return pd.read_csv(LAB09_DATA / script.STUDIES[study] / f"{study}.csv")


def lab09_metadata():
    with (LAB09_DATA / "database_information.csv").open(encoding="utf-8", newline="") as file:
        return list(csv.reader(file))


def thousands(number):
    """A whole number as the notes write it: groups of three digits separated by spaces from 10 000 up."""
    return f"{number:,}".replace(",", " ") if number >= 10_000 else str(number)


def test_lab09_study_files_have_the_bytes_published_on_osf():
    script = lab09_script()
    assert sorted(path.name for path in (LAB09_DATA / "studies").iterdir()) == sorted(
        f"{study}.csv" for study, folder in script.STUDIES.items() if folder == "studies"
    ), "the folder studies has exactly the six studies of Part A"
    assert sorted(path.name for path in (LAB09_DATA / "other_studies").iterdir()) == sorted(
        f"{study}.csv" for study, folder in script.STUDIES.items() if folder == "other_studies"
    )
    for study, folder in script.STUDIES.items():
        content = (LAB09_DATA / folder / f"{study}.csv").read_bytes()
        _, size, digest = script.ORIGINALS[f"data_{study}.csv"]
        assert len(content) == size and hashlib.sha256(content).hexdigest() == digest, study
        assert list(lab09_study(study).columns[:4]) == LAB09_COMMON, study


def test_lab09_git_keeps_the_line_endings_of_the_study_files():
    script = lab09_script()
    paths = [f"labs/lab09/data/{folder}/{study}.csv" for study, folder in script.STUDIES.items()]
    result = subprocess.run(["git", "check-attr", "text", "--", *paths], cwd=ROOT, capture_output=True, text=True, check=True)
    assert result.stdout.splitlines() == [f"{path}: text: unset" for path in paths]
    readme = subprocess.run(
        ["git", "check-attr", "text", "--", "labs/lab09/data/readme/readme_Hu_2017.txt"], cwd=ROOT, capture_output=True, text=True, check=True
    )
    assert readme.stdout.strip().endswith("text: auto"), "the prepared text files get LF line endings like the rest of the course"


def test_lab09_readme_files_are_utf8_text_of_the_originals():
    script = lab09_script()
    assert sorted(path.name for path in (LAB09_DATA / "readme").iterdir()) == sorted(f"readme_{study}.txt" for study in script.STUDIES)
    texts = {study: (LAB09_DATA / "readme" / f"readme_{study}.txt").read_bytes() for study in script.STUDIES}
    for study, content in texts.items():
        assert b"\r" not in content, study
        assert content.decode("utf-8").count("\n") > 10, study
    # One sentence with characters outside ASCII for each encoding: read in the wrong encoding, they would differ.
    assert "(“old”)" in texts["Hu_2017"].decode("utf-8")
    assert "Jérôme Sackur" in texts["Schmidt_2019_memory"].decode("utf-8")
    assert "Jérôme Sackur" in texts["Schmidt_2019_perception"].decode("utf-8")
    assert "Céline Souchay" in texts["Mazancieux_2018"].decode("utf-8")
    assert "Laurène Vuillaume" in texts["Faivre_2018_bioRxiv"].decode("utf-8")
    assert "These were discarded in our analyses." in texts["Palser_2018"].decode("utf-8")


def test_lab09_metadata_table_has_the_columns_of_the_sheet():
    script = lab09_script()
    rows = lab09_metadata()
    assert rows[0] == script.METADATA_COLUMNS
    assert len(rows) == 181 and {len(row) for row in rows} == {16}
    names = [row[1] for row in rows[1:]]
    assert len(set(names)) == 180 and set(script.STUDIES) <= set(names)
    categories = [row[0] for row in rows[1:]]
    assert categories.count("Perception") == 112 and categories.count("Perception ") == 7
    assert categories.count("Cognitive") == 16 and categories.count("Cognition") == 1
    assert (LAB09_DATA / "database_information.csv").read_bytes().count(b"\r") == 0


def test_lab09_manifest_and_licence():
    script = lab09_script()
    lab09 = [entry for entry in entries() if entry["lab"] == "lab09"]
    expected = [f"labs/lab09/data/{folder}/{study}.csv" for study, folder in script.STUDIES.items()]
    expected += [f"labs/lab09/data/readme/readme_{study}.txt" for study in script.STUDIES]
    expected += ["labs/lab09/data/database_information.csv"]
    assert sorted(entry["path"] for entry in lab09) == sorted(expected)
    for entry in lab09:
        assert (entry["location"], entry["license"], entry["source"]) == ("repository", "CC0-1.0", "https://osf.io/s46pr/")
        assert entry["prepared_from"] is None and entry["prepared_by"] == f"scripts/{LAB09_SCRIPT.name}"
    assert (LAB09_DATA / "LICENSE").read_text(encoding="utf-8").startswith("Creative Commons Legal Code\n\nCC0 1.0 Universal")


def test_lab09_notes_match_the_data_and_the_script():
    script = lab09_script()
    notes = (LAB09_DATA / "DATASET.md").read_text(encoding="utf-8")
    for name, (url, size, digest) in script.ORIGINALS.items():
        assert f"| `{name}` | <{url}> | {thousands(size)} B | `{digest}` |" in notes, name
    name, url, size, digest = script.METADATA
    assert f"| `{name}` | <{url}> | {thousands(size)} B | `{digest}` |" in notes
    for study, folder in script.STUDIES.items():
        table = lab09_study(study)
        others = ", ".join(f"`{column}`" for column in table.columns[4:])
        assert f"| {study} | `{folder}` | {thousands(len(table))} | {table['Subj_idx'].nunique()} | {others} |" in notes, study
    for study in ["Faivre_2018_bioRxiv", "Hu_2017", "Kantner_2012_E1", "Kvam_2016", "Schmidt_2019_memory", "Schmidt_2019_perception", "Mazancieux_2018"]:
        assert lab09_study(study)[["Stimulus", "Response", "Confidence"]].notna().all().all(), study
    palser = lab09_study("Palser_2018")
    assert palser["Response"].isna().sum() == 64 and palser["Confidence"].isna().sum() == 107
    assert palser.loc[palser["Response"].isna(), "Confidence"].isna().all()
    assert "Palser_2018: 64 próby bez odpowiedzi i 107 prób bez oceny pewności. Każda próba bez odpowiedzi nie ma też oceny pewności." in notes
    above = palser[palser["Confidence"] > 99]
    assert (len(above), above["Subj_idx"].nunique(), palser["Confidence"].max()) == (32, 16, 109)
    assert "32 oceny pewności większe niż 99, u 16 osób; największa wynosi 109." in notes
    gherman = lab09_study("Gherman_2018")
    assert (gherman["Response"].isna().sum(), gherman["Confidence"].isna().sum()) == (187, 370)
    assert "Gherman_2018: 187 prób bez odpowiedzi i 370 prób bez oceny pewności." in notes
    assert sorted(gherman.loc[gherman["Excluded_subj"] == 1, "Subj_idx"].unique()) == [2, 16, 18, 22, 26, 27]
    rouault = lab09_study("Rouault_2020")
    assert rouault["Response"].isna().sum() == 87 and (rouault["Response"].isna() == rouault["Confidence"].isna()).all()
    assert "Rouault_2020: 87 prób bez odpowiedzi i bez oceny pewności, w tych samych wierszach." in notes
    code = rouault[rouault["Confidence"] == 999]
    assert (len(code), code["Subj_idx"].nunique(), code["RT_conf"].max() <= 0) == (19, 12, True)
    assert "wartość 999 w kolumnie `Confidence` w 19 wierszach, u 12 osób." in notes
    mazancieux = lab09_study("Mazancieux_2018")
    assert sorted(mazancieux["Confidence"].unique()) == list(range(11))
    names = [row[1] for row in lab09_metadata()[1:]]
    prefixed = [name for name in names if name.startswith("data_")]
    assert len(prefixed) == 4 and "data_Rahnev_2021" in prefixed
    assert f"W {len(names) - len(prefixed)} wierszach jest to nazwa pliku badania bez przedrostka `data_`" in notes
    assert "112 wartości `Perception` i 7 wartości `Perception ` ze spacją na końcu" in notes
    assert f"uv run --locked --with openpyxl==3.1.5 python scripts/{LAB09_SCRIPT.name} --source ŚCIEŻKA --metadata ŚCIEŻKA/Database_Information.xlsx" in notes
    assert f"uv run --locked python scripts/{LAB09_SCRIPT.name} --help" in notes
    assert "openpyxl==3.1.5" in LAB09_SCRIPT.read_text(encoding="utf-8")


def test_lab09_readme_text_changes_only_the_encoding_and_the_line_endings():
    script = lab09_script()
    text = "Stimulus (“old”)\r\nCéline\nend\r\n"
    assert script.readme_text(text.encode("utf-8"), "utf-8") == "Stimulus (“old”)\nCéline\nend\n".encode("utf-8")
    assert script.readme_text("(“old”)\r\n".encode("gbk"), "gbk") == "(“old”)\n".encode("utf-8")
    assert script.readme_text("Jérôme\r\n".encode("cp1252"), "cp1252") == "Jérôme\n".encode("utf-8")
    with pytest.raises(ValueError, match="line ending other than CRLF or LF"):
        script.readme_text(b"old\rnew\n", "utf-8")


def lab09_sheet():
    script = lab09_script()
    row = ["Perception ", "Kvam_2016", "Kvam, P. D., & Pleskac, T. J.", "Cognition", 2016, None] + ["x"] * 10
    return [tuple(script.METADATA_COLUMNS), tuple(row)]


def test_lab09_metadata_csv_keeps_the_values_of_the_sheet():
    script = lab09_script()
    written = script.metadata_csv(lab09_sheet()).decode("utf-8")
    assert written == ",".join(script.METADATA_COLUMNS) + "\n" + 'Perception ,Kvam_2016,"Kvam, P. D., & Pleskac, T. J.",Cognition,2016,' + ",x" * 10 + "\n"


@pytest.mark.parametrize(
    "change, message",
    [
        (lambda rows: [rows[0][:-1] + ("Comments",)] + rows[1:], "unexpected columns"),
        (lambda rows: rows + [rows[1][:-1]], "a row has 15 cells, not 16"),
        (lambda rows: rows + [rows[1][:4] + (2016.5,) + rows[1][5:]], "unexpected value 2016.5"),
        (lambda rows: rows + [rows[1][:4] + (True,) + rows[1][5:]], "unexpected value True"),
    ],
)
def test_lab09_metadata_csv_stops_at_unexpected_cells(change, message):
    script = lab09_script()
    with pytest.raises(ValueError, match=message):
        script.metadata_csv(change(lab09_sheet()))


def test_lab09_preparation_copies_the_study_files_and_converts_the_readme_files():
    script = lab09_script()
    # The encodings found in the original readme files, stated here independently of the script.
    encodings = {study: "utf-8" for study in script.STUDIES}
    encodings |= {"Hu_2017": "gbk", "Schmidt_2019_memory": "cp1252", "Schmidt_2019_perception": "cp1252", "Mazancieux_2018": "cp1252"}
    originals = {}
    for study in script.STUDIES:
        originals[f"data_{study}.csv"] = f"Subj_idx,Stimulus\r\n1,{study}\r\n".encode("utf-8")
        special = "(“old”)" if study == "Hu_2017" else "Jérôme"
        originals[f"readme_{study}.txt"] = f"{study} {special}\r\nend\n".encode(encodings[study])
    files = script.prepare(originals, lab09_sheet())
    assert len(files) == 21
    for study, folder in script.STUDIES.items():
        assert files[f"{folder}/{study}.csv"] == originals[f"data_{study}.csv"], "the bytes of a study file do not change"
        special = "(“old”)" if study == "Hu_2017" else "Jérôme"
        assert files[f"readme/readme_{study}.txt"] == f"{study} {special}\nend\n".encode("utf-8"), study
    assert files["database_information.csv"] == script.metadata_csv(lab09_sheet())


def test_lab09_preparation_stops_without_the_published_files(tmp_path):
    output = tmp_path / "data"
    source = tmp_path / "source"
    source.mkdir()
    metadata = tmp_path / "Database_Information.xlsx"
    missing = subprocess.run(
        [sys.executable, str(LAB09_SCRIPT), "--source", str(source), "--metadata", str(metadata), "--output", str(output)],
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert missing.returncode != 0 and "data_Faivre_2018_bioRxiv.csv: file not found" in missing.stderr
    script = lab09_script()
    for name in script.ORIGINALS:
        (source / name).write_bytes(b"not the file")
    metadata.write_bytes(b"not the file")
    result = subprocess.run(
        [sys.executable, str(LAB09_SCRIPT), "--source", str(source), "--metadata", str(metadata), "--output", str(output)],
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert result.returncode != 0 and "SHA-256 differs" in result.stderr
    for url, _, digest in script.ORIGINALS.values():
        assert url in result.stderr and digest in result.stderr
    assert script.METADATA[1] in result.stderr and script.METADATA[3] in result.stderr
    assert not output.exists()
