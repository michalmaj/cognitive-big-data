"""Find broken links between notebooks, without a browser (proof of concept).

Experiment only: it shows that broken links can be detected automatically,
not how the final check must work. It checks the link form proposed by this
experiment, a link to a cell by its id:

    [mediana](../lab02/02_descriptive_statistics.ipynb#cell-id=median-definition)
    [podsumowanie](#cell-id=summary)

For every link in a Markdown cell (Markdown [text](target) or href="target")
that does not point to a web address it reports:

- a missing notebook or file;
- a #cell-id=<id> fragment whose id is not a cell id of the target notebook;
- any other fragment (#median, #heading=...), because JupyterLab 4.7 does not
  open those reliably (see README.md).

    uv run --locked python experiments/notebook-links/check_links.py [folder]
"""

import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

MARKDOWN_LINK = re.compile(r"\]\(([^()\s]*(?:\([^()\s]*\)[^()\s]*)*)\)")
HREF = re.compile(r"href=\"([^\"]+)\"")
CODE = re.compile(r"```.*?```|`[^`\n]*`", re.DOTALL)  # examples, not real links
CELL_ID = "cell-id="


def read(notebook):
    return json.loads(notebook.read_text(encoding="utf-8"))["cells"]


def links_in(cells):
    for cell in cells:
        if cell["cell_type"] == "markdown":
            text = CODE.sub("", "".join(cell["source"]))
            yield from MARKDOWN_LINK.findall(text) + HREF.findall(text)


def problem(source, target, cell_ids):
    parts = urlsplit(target)
    if parts.scheme or parts.netloc:
        return None  # a web address, not a link between notebooks
    path = (source.parent / unquote(parts.path)).resolve() if parts.path else source
    if not path.exists():
        return "points to a missing file"
    if not parts.fragment or path.suffix != ".ipynb":
        return None
    fragment = unquote(parts.fragment)
    if not fragment.startswith(CELL_ID):
        return f"does not link to a cell (#{CELL_ID}<cell id>)"
    if path not in cell_ids:
        cell_ids[path] = {cell.get("id") for cell in read(path)}
    if fragment.removeprefix(CELL_ID) not in cell_ids[path]:
        return "points to a cell id that the notebook does not have"
    return None


def main(folder):
    notebooks = sorted(
        p for p in folder.rglob("*.ipynb") if ".ipynb_checkpoints" not in p.parts
    )
    cell_ids, count, problems = {}, 0, []
    for notebook in notebooks:
        for target in links_in(read(notebook)):
            count += 1
            found = problem(notebook, target, cell_ids)
            if found:
                source = notebook.relative_to(folder).as_posix()
                problems.append(f"{source}: link {target!r} {found}")

    print(f"{len(notebooks)} notebooks, {count} links, {len(problems)} problems")
    for line in problems:
        print("-", line)
    return 1 if problems else 0


if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    sys.exit(main(folder.resolve()))
