"""Przygotowanie danych laboratorium: pobranie i sprawdzenie plików z wydania danych kursu.

To kod techniczny, który uruchamia komórka z sekcji „Przygotowanie danych”
w notebooku laboratorium. Nie trzeba go czytać ani zmieniać.

Osoba prowadząca zajęcia może przygotować dane przed zajęciami, w katalogu
kursu, poleceniem:

    uv run python labs/course_data.py lab08

a sprawdzić je, bez internetu i bez zmieniania plików, poleceniem:

    uv run python labs/course_data.py lab08 --check

Notes for the authors of the materials
--------------------------------------

labs/data-manifest.json lists the data files of every lab. For a lab, this
module prepares the files whose location is the address of a file in a data
release of the course with a fixed tag (RELEASES + "data-labNN-vK/NAME").
Any other address, the latest release, an archive to unpack or a path outside
labs/labNN/data is a mistake in the manifest: it is refused before any
network, with a message for the person running the class. Lab06 downloads
from the publisher after a question (labs/lab06/words_data.py), so this
module does not prepare it.

prepare() does, for each file, in this order:

1. It removes leftovers of interrupted downloads (NAME.<process>.part).
   A leftover that cannot be removed (on Windows, another download in
   progress) is left alone; it is never used as data. On Linux and macOS the
   removal succeeds even while another download writes the file; that
   download then cannot rename its file and stops, unless the file is ready
   by then.
2. If the file is there with the expected size and SHA-256, it does nothing
   more, without the network. The checksum is computed every time.
3. If a file with the expected size and SHA-256 is in the data folder under
   another name (downloaded by hand, e.g. "circle (1).ndjson", or copied from
   a USB stick), it gets the expected name, without the network.
4. A different file under the expected name is kept until its successor has
   been checked; if the download fails, it stays and the message says so.
5. It checks the free space (the file and 10% more).
6. It downloads over HTTPS only: the certificate of the server is always
   verified (Python's default TLS settings, no option to turn this off), and
   a redirect to an address without https is refused before anything is
   sent there. Proxies come from the environment, as urllib does it. The
   file is written to NAME.<process>.part in blocks of 1 MiB, with the
   SHA-256 computed on the way; more bytes than the manifest says stop the
   download. The read timeout is TIMEOUT seconds.
7. Only a file with the expected size and SHA-256 gets the expected name, by
   one Path.replace in the same folder, so an incomplete file never appears
   under that name. The .part file is removed in every other case.

Errors are raised as DataNotReady with a message in Polish; IPython shows
only the message, without a traceback, and the error stops Run All. Every
error message, except the one after an interruption, ends with one line of
details for the person running the class. A message about the download also
gives the manual way, except where it would not help (too little space, a
file that cannot be written or replaced); after an error of the address (4xx
other than 403 and 429, a different file, a redirect to http) the manual way
does not send the student to the same address in a browser. Nothing is
retried or resumed.

check() only reports the state of the files: it uses no network and changes
no file or folder.
"""

import argparse
import glob
import hashlib
import http.client
import json
import os
import re
import shutil
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = "labs/data-manifest.json"
# Files are downloaded only from the data releases of the course, each with a fixed tag.
RELEASES = "https://github.com/michalmaj/cognitive-big-data/releases/download/"
RELEASE_FILE = re.compile(r"data-(?P<lab>lab\d\d)-v\d+/[^/?#]+")
# A file name that means the same on Linux, macOS and Windows: no separators, drives or streams.
SAFE_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
TIMEOUT = 60  # seconds to wait for the server before giving up
BLOCK = 1024 * 1024  # bytes read and written at a time
SPARE = 0.1  # free space needed beyond the size of the file, as a part of it
DETAILS = "Szczegóły dla osoby prowadzącej zajęcia: "


class DataNotReady(Exception):
    """The data cannot be prepared; the message says why and what to do next, in Polish."""

    def _render_traceback_(self):
        # IPython shows these lines instead of a traceback.
        return str(self).splitlines()


class InsecureRedirect(Exception):
    """The server redirected the download to an address without https."""


class HttpsOnlyRedirects(urllib.request.HTTPRedirectHandler):
    """Follow redirects only to https addresses."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if urllib.parse.urlsplit(newurl).scheme != "https":
            fp.close()
            raise InsecureRedirect(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def https_context():
    """The TLS settings of downloads: Python's defaults, which always verify the certificate of the server."""
    return ssl.create_default_context()


def megabytes(size):
    return f"{size / 1_000_000:.1f} MB".replace(".", ",")


def two_sizes(first, second):
    """Both sizes in MB, or in bytes when they would look the same in MB."""
    if megabytes(first) != megabytes(second):
        return megabytes(first), megabytes(second)
    return tuple(f"{size:,} B".replace(",", " ") for size in (first, second))


def sha256(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def is_expected(path, entry):
    return path.is_file() and path.stat().st_size == entry["bytes"] and sha256(path) == entry["sha256"]


# The manifest.


def manifest_error(details):
    return DataNotReady(
        f"Opis danych w materiałach kursu (plik {MANIFEST}) nie pozwala przygotować tych danych, więc niczego nie pobrano ani nie zmieniono.\n"
        "To nie jest problem tego komputera. Jeśli ten komunikat pojawia się w notebooku, zgłoś to osobie prowadzącej zajęcia.\n\n"
        + DETAILS
        + details
    )


def entries(lab, root):
    """The files of lab to download, from the manifest; a mistake in the manifest raises DataNotReady."""
    path = root / MANIFEST
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
        if manifest["format"] != 1:
            raise manifest_error(f"plik {path} ma format {manifest['format']!r}, a ten moduł zna tylko format 1.")
        files = [item for item in manifest["files"] if item["lab"] == lab and item["location"] not in ("repository", "local")]
        if not files:
            raise manifest_error(
                f"w pliku {path} nie ma plików do pobrania z wydania danych kursu dla {lab} (sprawdź nazwę laboratorium, np. lab08)."
            )
        for item in files:
            check_entry(lab, item)
    except (OSError, ValueError, LookupError, TypeError, AttributeError) as error:
        raise manifest_error(f"nie udało się odczytać pliku {path} ({error!r}).") from None
    return files


def check_entry(lab, entry):
    location = entry["location"]
    found = RELEASE_FILE.fullmatch(location.removeprefix(RELEASES)) if location.startswith(RELEASES) else None
    if found is None or found["lab"] != lab:
        raise manifest_error(
            f"adres {location} nie wskazuje pliku z wydania danych kursu o stałej wersji ({RELEASES}data-{lab}-vN/NAZWA). "
            "Laboratorium, które pobiera dane w inny sposób, opisuje to w swoim notebooku."
        )
    if entry["unpack"] != "none" or entry["unpack_to"] is not None:
        raise manifest_error(f"{entry['path']}: ten moduł nie rozpakowuje archiwów (unpack: {entry['unpack']!r}).")
    parts = PurePosixPath(entry["path"]).parts
    if len(parts) != 4 or parts[:3] != ("labs", lab, "data") or not SAFE_NAME.fullmatch(parts[3]):
        raise manifest_error(
            f"ścieżka {entry['path']} nie wskazuje pliku w katalogu labs/{lab}/data o nazwie z liter, cyfr, kropek, - i _."
        )
    size, checksum = entry["bytes"], entry["sha256"]
    if isinstance(size, bool) or not isinstance(size, int) or size <= 0 or not re.fullmatch(r"[0-9a-f]{64}", str(checksum)):
        raise manifest_error(f"{entry['path']}: rozmiar albo suma SHA-256 mają zły zapis ({size!r}, {checksum!r}).")


# Messages.


def manual(entry, folder, browser=True):
    """How to get the file by hand, as the notebook also describes it; without the browser when the address itself fails."""
    if browser:
        first = (
            f"1. Otwórz w przeglądarce adres poniżej. Przeglądarka pobierze plik ({megabytes(entry['bytes'])})\n"
            "   i zapisze go, zwykle w katalogu Pobrane:\n"
            f"   {entry['location']}\n"
            "   Plik można też dostać od osoby prowadzącej zajęcia, np. na pendrivie.\n"
        )
    else:
        first = f"1. Poproś osobę prowadzącą zajęcia o plik ({megabytes(entry['bytes'])}), np. na pendrivie.\n"
    return (
        "Jak przygotować plik samodzielnie:\n"
        + first
        + f"2. Przenieś plik do katalogu {PurePosixPath(entry['path']).parent} w Eksploratorze plików (Windows)\n"
        "   albo w menedżerze plików (Linux). Pełna ścieżka tego katalogu:\n"
        f"   {folder}\n"
        "   Nazwy pliku nie trzeba zmieniać.\n"
        "3. Uruchom tę komórkę ponownie. Sprawdzi ona, czy to właściwy plik.\n"
        "Jeśli i to się nie uda, zgłoś to osobie prowadzącej zajęcia."
    )


def failure(entry, folder, text, details, kept=None, browser=True):
    """A message about the download: what happened, the file that stays, the manual way and the details."""
    parts = [text, kept, manual(entry, folder, browser), DETAILS + details]
    return DataNotReady("\n\n".join(part for part in parts if part))


def certificate_not_verified(error):
    """Whether the download failed because the certificate of the server could not be verified."""
    reason = error.reason if isinstance(error, urllib.error.URLError) else error
    return isinstance(reason, ssl.SSLCertVerificationError)


def certificate_settings():
    """Where this Python looks for trusted certificates, for the person running the class."""
    paths = ssl.get_default_verify_paths()
    return (
        f"{ssl.OPENSSL_VERSION}; plik certyfikatów: {paths.cafile or paths.openssl_cafile}; "
        f"katalog certyfikatów: {paths.capath or paths.openssl_capath}."
    )


def different_file(target, entry):
    """A sentence about a file under the expected name that is not the expected one, or None if there is no file."""
    if not target.is_file():
        return None
    size = target.stat().st_size
    how = "ma {} zamiast {}".format(*two_sizes(size, entry["bytes"])) if size != entry["bytes"] else "ma inną sumę kontrolną"
    return f"Plik {entry['path']}, który jest już na dysku, jest inny niż wymagany ({how})."


# Preparing the files.


def prepare(lab, root=None):
    """Prepare the data files of lab (e.g. "lab08") from the data release of the course."""
    root = ROOT if root is None else Path(root)
    for entry in entries(lab, root):
        prepare_file(entry, root)


def prepare_file(entry, root):
    target = root.joinpath(*PurePosixPath(entry["path"]).parts)
    folder = target.parent
    folder.mkdir(parents=True, exist_ok=True)
    for leftover in leftovers(target):
        try:
            leftover.unlink()
        except OSError:
            pass  # another download may be writing it; it is never used as data
    if is_expected(target, entry):
        print(f"Plik {entry['path']} jest już gotowy (suma kontrolna się zgadza). Internet nie jest potrzebny.")
        return
    by_hand, skipped = find_by_hand(target, entry)
    for path in skipped:
        print(f"Plik {path.name} ma taki sam rozmiar jak wymagany plik {target.name}, ale inną zawartość, więc go pomijam.")
    if by_hand is not None:
        replace(by_hand, target, entry)
        print(
            f"W katalogu {folder.relative_to(root).as_posix()} był plik {by_hand.name} o właściwej zawartości; "
            f"ma teraz nazwę {target.name}. Dane są gotowe; internet nie jest potrzebny."
        )
        return
    different = different_file(target, entry)
    kept = different and f"{different} Ten plik zostaje bez zmian."
    if different:
        print(f"{different} Pobieram właściwy; obecny plik zostanie zastąpiony dopiero po sprawdzeniu nowego.")
    check_space(folder, entry, kept)
    part = folder / f"{target.name}.{os.getpid()}.part"
    print(f"Pobieram plik {target.name} ({megabytes(entry['bytes'])}) z wydania danych kursu…", flush=True)
    try:
        download(entry, part, kept)
        replace(part, target, entry, kept)
    finally:
        try:
            part.unlink(missing_ok=True)
        except OSError:
            pass  # removed at the next run
    print(f"Pobrano i sprawdzono plik {entry['path']} ({megabytes(entry['bytes'])}). Dane są gotowe; dalsza praca nie wymaga internetu.")


def leftovers(target):
    """Files left by interrupted downloads of target (NAME.<process>.part)."""
    return sorted(target.parent.glob(f"{glob.escape(target.name)}.*.part")) if target.parent.is_dir() else []


def find_by_hand(target, entry):
    """A file with the expected size and SHA-256 under another name in the data folder (or None), and the files of that size that are not it."""
    if not target.parent.is_dir():
        return None, []
    excluded = {target, *leftovers(target)}
    same_size = [
        path
        for path in sorted(target.parent.iterdir())
        if path not in excluded and path.is_file() and path.stat().st_size == entry["bytes"]
    ]
    for path in same_size:
        if sha256(path) == entry["sha256"]:
            return path, []
    return None, same_size


def check_space(folder, entry, kept=None):
    needed = round(entry["bytes"] * (1 + SPARE))
    free = shutil.disk_usage(folder).free
    if free < needed:
        raise DataNotReady(
            f"Za mało miejsca na dysku, więc niczego nie pobrano. Potrzeba ok. {megabytes(needed)} wolnego miejsca, a jest {megabytes(free)}.\n"
            "Zwolnij miejsce na dysku (np. opróżnij Kosz albo usuń niepotrzebne duże pliki z katalogu Pobrane)\n"
            "i uruchom tę komórkę ponownie. Jeśli to niemożliwe, zgłoś to osobie prowadzącej zajęcia.\n\n"
            + (f"{kept}\n\n" if kept else "")
            + DETAILS
            + f"wolne {free} B w {folder}, potrzebne {needed} B."
        )


def show_progress(received, size, shown):
    """Print a line at every further tenth of the file; return the number of tenths shown."""
    tenths = received * 10 // size
    if tenths > shown:
        print(f"Pobrano {tenths * 10}% ({megabytes(received)} z {megabytes(size)}).", flush=True)
    return max(tenths, shown)


def download(entry, part, kept):
    """Download the file of entry to part; raise DataNotReady unless it has the expected size and SHA-256."""
    url, size, folder = entry["location"], entry["bytes"], part.parent
    opener = urllib.request.build_opener(urllib.request.HTTPSHandler(context=https_context()), HttpsOnlyRedirects())
    digest = hashlib.sha256()
    received = shown = 0
    disk = True  # whether an OSError now would come from the file on the disk rather than from the network
    try:
        with part.open("wb") as file:
            disk = False
            with opener.open(url, timeout=TIMEOUT) as response:
                while block := response.read(BLOCK):
                    received += len(block)
                    if received > size:
                        break
                    digest.update(block)
                    disk = True
                    file.write(block)
                    disk = False
                    shown = show_progress(received, size, shown)
            disk = True  # closing the file writes the rest of its buffer
    except InsecureRedirect as error:
        raise failure(
            entry,
            folder,
            "Serwer z danymi wskazał adres bez szyfrowania (http), więc niczego z niego nie pobrano.\n"
            "Bez szyfrowania nie da się potwierdzić, że plik pochodzi z właściwego serwera. Zgłoś to osobie prowadzącej zajęcia.",
            f"przekierowanie z {url} na {error}.",
            kept,
            browser=False,
        ) from None
    except urllib.error.HTTPError as error:
        error.close()
        temporary = error.code in (403, 429) or error.code >= 500
        raise failure(entry, folder, http_error_text(error.code), f"pobieranie {url}: {error}.", kept, browser=temporary) from None
    except KeyboardInterrupt:
        raise DataNotReady(
            "Pobieranie przerwano. Niepełny plik usunięto. Aby pobrać plik, uruchom tę komórkę ponownie."
            + (f"\n\n{kept}" if kept else "")
        ) from None
    except (OSError, http.client.HTTPException) as error:
        if disk and isinstance(error, OSError):
            raise DataNotReady(
                f"Nie udało się zapisać pobieranego pliku w katalogu {PurePosixPath(entry['path']).parent}.\n"
                "Możliwe przyczyny: za mało miejsca na dysku albo brak prawa do zapisu w katalogu kursu.\n"
                "Sprawdź to i uruchom tę komórkę ponownie. Jeśli to się powtarza, zgłoś to osobie prowadzącej zajęcia."
                + (f"\n\n{kept}" if kept else "")
                + f"\n\n{DETAILS}zapis {part}: {error!r}."
            ) from None
        if certificate_not_verified(error):
            raise failure(
                entry,
                folder,
                "Pliku nie pobrano, bo nie udało się potwierdzić certyfikatu bezpieczeństwa serwera z danymi.\n"
                "Certyfikat pozwala sprawdzić, że połączenie prowadzi do właściwego serwera. Bez tego potwierdzenia plik nie jest pobierany.\n"
                "Ponowne uruchomienie komórki nie pomoże. Pobierz plik w przeglądarce według opisu niżej;\n"
                "nie trzeba niczego zmieniać w ustawieniach komputera.",
                f"nie udało się zweryfikować certyfikatu TLS przy pobieraniu {url} ({error}). {certificate_settings()}",
                kept,
            ) from None
        if received == 0:
            raise failure(
                entry,
                folder,
                "Nie udało się połączyć z serwerem z danymi. Możliwe przyczyny: brak połączenia z internetem albo ustawienia sieci.\n"
                "Uruchom tę komórkę ponownie za chwilę. Jeśli to nie pomoże, przygotuj plik samodzielnie (opis niżej).",
                f"pobieranie {url}: {error!r}.",
                kept,
            ) from None
        raise broken(entry, folder, received, f"pobieranie {url}: {error!r}.", kept) from None
    if received < size:
        raise broken(entry, folder, received, f"pobieranie {url}: dotarło {received} z {size} B.", kept)
    if received > size or digest.hexdigest() != entry["sha256"]:
        got = f"ponad {size} B" if received > size else f"{received} B, SHA-256 {digest.hexdigest()}"
        raise failure(
            entry,
            folder,
            "Pobrany plik jest inny niż ten, którego wymagają materiały (ma inny rozmiar albo inną sumę kontrolną), więc go usunięto.\n"
            "Ponowne pobieranie nie pomoże. Zgłoś to osobie prowadzącej zajęcia.",
            f"pobieranie {url}: {got}; oczekiwane {size} B, SHA-256 {entry['sha256']}.",
            kept,
            browser=False,
        )


def http_error_text(code):
    if code in (403, 429):
        return (
            f"Serwer z danymi tymczasowo odmówił pobrania (błąd {code}), np. gdy wiele osób pobiera dane naraz.\n"
            "Spróbuj ponownie za kilka minut albo poproś osobę prowadzącą zajęcia o plik."
        )
    if code >= 500:
        return f"Serwer z danymi ma chwilowy problem (błąd {code}). Uruchom tę komórkę ponownie za kilka minut."
    return (
        f"Plik pod adresem z materiałów kursu jest inny niż ten, którego wymagają materiały, albo go nie ma (błąd {code}).\n"
        "Ponowne pobieranie nie pomoże. Zgłoś to osobie prowadzącej zajęcia."
    )


def broken(entry, folder, received, details, kept):
    return failure(
        entry,
        folder,
        "Pobieranie zostało przerwane: dotarło {} z {}. Niepełny plik usunięto.\n".format(*two_sizes(received, entry["bytes"]))
        + "Sprawdź połączenie z internetem i uruchom tę komórkę ponownie.",
        details,
        kept,
    )


def replace(source, target, entry, kept=None):
    """Give the checked file its expected name; a file that cannot be replaced gives a message, with a possible cause for PermissionError."""
    try:
        source.replace(target)
    except OSError as error:
        if is_expected(target, entry):
            return  # another run has put the checked file in place meanwhile
        if isinstance(error, PermissionError):
            advice = (
                "Możliwa przyczyna: plik jest otwarty w innym programie, np. w innym notebooku tego laboratorium.\n"
                "Jeśli tak jest, zamknij go (albo zatrzymaj jego jądro) i uruchom tę komórkę ponownie."
            )
        else:
            advice = "Uruchom tę komórkę ponownie; jeśli błąd się powtarza, zgłoś to osobie prowadzącej zajęcia."
        raise DataNotReady(
            f"Nie udało się zapisać sprawdzonego pliku pod nazwą {entry['path']}.\n"
            + advice
            + (f"\n\n{kept}" if kept else "")
            + f"\n\n{DETAILS}{error!r}."
        ) from None


# Checking without changes.


def check(lab, root=None):
    """Report the state of the data files of lab, without the network and without changing anything; True if all are ready."""
    root = ROOT if root is None else Path(root)
    ready = True
    for entry in entries(lab, root):
        target = root.joinpath(*PurePosixPath(entry["path"]).parts)
        for leftover in leftovers(target):
            print(f"Pozostałość po przerwanym pobieraniu: {leftover.name}. Polecenie bez --check ją usunie.")
        if is_expected(target, entry):
            print(f"Gotowe: {entry['path']} (rozmiar i suma kontrolna się zgadzają).")
            continue
        ready = False
        different = different_file(target, entry)
        by_hand, _ = find_by_hand(target, entry)
        print(different or f"Brak pliku: {entry['path']} ({megabytes(entry['bytes'])}).")
        if by_hand is not None:
            print(f"W katalogu jest plik {by_hand.name} o właściwej zawartości. Polecenie bez --check nada mu nazwę {target.name}.")
        else:
            print("Polecenie bez --check pobierze właściwy plik.")
    print(f"Dane {lab} są gotowe." if ready else f"Dane {lab} nie są gotowe.")
    return ready


def main(argv=None, root=None):
    parser = argparse.ArgumentParser(
        prog="course_data.py", description="Przygotowanie danych laboratorium z wydania danych kursu."
    )
    parser.add_argument("lab", help="laboratorium, np. lab08")
    parser.add_argument("--check", action="store_true", help="tylko sprawdź pliki: bez internetu i bez zmieniania plików")
    for stream in (sys.stdout, sys.stderr):
        # An output without Polish letters (e.g. cp1252 when redirected on Windows) gets escapes instead of an error.
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    arguments = parser.parse_args(argv)
    try:
        if arguments.check:
            return 0 if check(arguments.lab, root) else 1
        prepare(arguments.lab, root)
    except DataNotReady as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
