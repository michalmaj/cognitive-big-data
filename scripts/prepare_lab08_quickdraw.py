"""Prepare the Lab08 data files from the Quick, Draw! dataset.

The Quick, Draw! Dataset (Google, https://github.com/googlecreativelab/quickdraw-dataset,
licensed under CC BY 4.0) has one file per category of drawings. Lab08 uses
the simplified drawings of the category "circle": circle.ndjson, one drawing
per line. Lab08 has two files of drawings:

- labs/lab08/data/circle.ndjson: the original file, unchanged. It has
  40.4 MB, more than the 1 MB that the course stores in the repository, so it
  is a file of the course data release data-lab08-v1 (RELEASE). The lab
  downloads it with labs/course_data.py from the address in
  labs/data-manifest.json and checks its size and SHA-256;
- labs/lab08/data/examples.ndjson: the eight records of circle.ndjson whose
  key_id is in KEY_IDS, in the order of KEY_IDS. Each record is the whole
  line of circle.ndjson, unchanged. Only these drawings are shown in the lab.

To check that the original file is still the one in the data release,
download it from Google Cloud Storage into a folder outside the course folder:

    uv run --locked python scripts/prepare_lab08_quickdraw.py --download PATH

The script stops if the size, the MD5 given by the server (header
x-goog-hash) or the SHA-256 of the file differ from ORIGINAL; the file is
kept only when all three match. Then

    uv run --locked python scripts/prepare_lab08_quickdraw.py --raw PATH/circle.ndjson

checks the size and SHA-256 of the file and writes examples.ndjson. Running
it again gives the same bytes.
"""

import argparse
import base64
import hashlib
import http.client
import json
import ssl
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "labs" / "lab08" / "data" / "circle.ndjson"
PREPARED = ROOT / "labs" / "lab08" / "data" / "examples.ndjson"

ORIGINAL = {
    "name": "circle.ndjson",
    "url": "https://storage.googleapis.com/quickdraw_dataset/full/simplified/circle.ndjson",
    "bytes": 40382508,
    "sha256": "242f91bee08313a2617d187049f88addeabcd0660af60c11934d5216807c0206",
    "md5": "7P4zhcAv7vkRlQLG0T45Sw==",  # base64, as the server gives it in x-goog-hash
}
RELEASE = "https://github.com/michalmaj/cognitive-big-data/releases/download/data-lab08-v1/circle.ndjson"

# The drawings shown in the lab, in the order of examples.ndjson. Each is the first record of
# circle.ndjson (in the order of the file) that has the features the lab needs: recognized drawings
# of one stroke, from PL and from JP one drawn in each direction and from US one; a recognized
# drawing of two strokes whose first stroke has at least three points; a recognized drawing whose
# first stroke has two points; a drawing of one stroke that the game did not recognize.
# All eight were looked at before publication.
KEY_IDS = [
    "6669922253930496",
    "4908864329744384",
    "5975890972377088",
    "5208457219145728",
    "5266005389475840",
    "4551501840121856",
    "4776405101445120",
    "4789990133334016",
]
TIMEOUT = 60
BLOCK = 1024 * 1024


def expected_file(original=ORIGINAL):
    return (
        f"Expected original file (The Quick, Draw! Dataset, simplified drawings): {original['name']}  {original['url']}  "
        f"{original['bytes']} bytes  sha256 {original['sha256']}  md5 (base64) {original['md5']}"
    )


def read_original(path):
    """Return the bytes of circle.ndjson, or stop with a message if it is not the original file."""
    if not path.is_file():
        sys.exit(f"--raw: file not found: {path}\n{expected_file()}")
    content = path.read_bytes()
    if len(content) != ORIGINAL["bytes"] or hashlib.sha256(content).hexdigest() != ORIGINAL["sha256"]:
        sys.exit(f"--raw: {path} is not the published circle.ndjson (size or SHA-256 differs).\n{expected_file()}")
    return content


def examples(content):
    """Return the lines of content (one record per line) whose key_id is in KEY_IDS, in the order of KEY_IDS.

    Every line is copied unchanged, without its line ending, and ends with a newline (LF).
    """
    found = {}
    for line in content.splitlines():
        key_id = json.loads(line)["key_id"]
        if key_id in KEY_IDS:
            if key_id in found:
                raise ValueError(f"key_id {key_id} is in the file twice")
            found[key_id] = line
    for key_id in KEY_IDS:
        if key_id not in found:
            raise ValueError(f"key_id {key_id} is not in the file")
    return b"".join(found[key_id] + b"\n" for key_id in KEY_IDS)


class HttpsOnlyRedirects(urllib.request.HTTPRedirectHandler):
    """Follow a redirect only to another https address."""

    def redirect_request(self, request, fp, code, message, headers, address):
        if not address.lower().startswith("https://"):
            fp.close()
            raise urllib.error.URLError(f"the server redirects to {address}, which is not an https address")
        return super().redirect_request(request, fp, code, message, headers, address)


def md5_from(headers):
    """The MD5 that Google Cloud Storage gives in x-goog-hash (e.g. 'crc32c=...', 'md5=...'), or None."""
    for header in headers.get_all("x-goog-hash") or []:
        for part in header.split(","):
            name, _, value = part.strip().partition("=")
            if name == "md5":
                return value
    return None


def download(folder, original=ORIGINAL, context=None):
    """Download the original file into folder and return its path; stop if it is not the original.

    The file is written to NAME.part and renamed to NAME only after its size, the MD5 given by the
    server and its SHA-256 match original. Nothing is kept otherwise. The server certificate is always
    verified (context: the TLS settings, by default those of Python).
    """
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / original["name"]
    part = folder / f"{original['name']}.part"
    opener = urllib.request.build_opener(urllib.request.HTTPSHandler(context=context or ssl.create_default_context()), HttpsOnlyRedirects)
    sha256, md5, received = hashlib.sha256(), hashlib.md5(), 0
    try:
        try:
            with opener.open(original["url"], timeout=TIMEOUT) as response, part.open("wb") as file:
                server_md5 = md5_from(response.headers)
                while block := response.read(BLOCK):
                    received += len(block)
                    if received > original["bytes"]:
                        break
                    sha256.update(block)
                    md5.update(block)
                    file.write(block)
        except urllib.error.HTTPError as error:
            sys.exit(f"{original['url']}: the server answered {error.code} {error.reason}.")
        except urllib.error.URLError as error:
            reason = error.reason
            if isinstance(reason, ssl.SSLCertVerificationError):
                sys.exit(f"{original['url']}: the server certificate could not be verified ({reason.verify_message}).")
            sys.exit(f"{original['url']}: {reason}")
        except (OSError, http.client.HTTPException) as error:
            sys.exit(f"{original['url']}: the download stopped ({type(error).__name__}: {error}).")
        if server_md5 is None:
            sys.exit(f"{original['url']}: the server gives no MD5 (header x-goog-hash).\n{expected_file(original)}")
        if server_md5 != original["md5"]:
            sys.exit(f"{original['url']}: the MD5 given by the server is {server_md5}, not {original['md5']}.\n{expected_file(original)}")
        if received != original["bytes"]:
            amount = f"more than {original['bytes']}" if received > original["bytes"] else str(received)
            sys.exit(f"{original['url']}: the size differs: received {amount} bytes, expected {original['bytes']}.\n{expected_file(original)}")
        downloaded_md5 = base64.b64encode(md5.digest()).decode("ascii")
        if downloaded_md5 != server_md5:
            sys.exit(f"{original['url']}: the MD5 of the downloaded file is {downloaded_md5}, not the {server_md5} given by the server.")
        if sha256.hexdigest() != original["sha256"]:
            sys.exit(f"{original['url']}: the SHA-256 differs: {sha256.hexdigest()}.\n{expected_file(original)}")
        part.replace(target)
    finally:
        part.unlink(missing_ok=True)
    return target


def main():
    parser = argparse.ArgumentParser(
        description=__doc__.splitlines()[0],
        epilog=expected_file(),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--download", type=Path, metavar="FOLDER", help="download the original file into FOLDER and check it")
    parser.add_argument("--raw", type=Path, default=RAW, help="the original circle.ndjson (default: %(default)s)")
    parser.add_argument("--output", type=Path, default=PREPARED, help="file to write examples.ndjson to (default: %(default)s)")
    args = parser.parse_args()
    if args.download:
        target = download(args.download)
        print(f"downloaded {target} ({ORIGINAL['bytes']} bytes, sha256 {ORIGINAL['sha256']}, md5 {ORIGINAL['md5']})")
        return
    content = examples(read_original(args.raw))
    args.output.write_bytes(content)
    print(f"wrote {args.output} ({len(content)} bytes, sha256 {hashlib.sha256(content).hexdigest()})")


if __name__ == "__main__":
    main()
