# Links between notebooks (experiment)

This folder is a technical experiment, not course material. It answers one
question: how can a notebook link to the exact section of an earlier
notebook where a concept is explained, so that a student who meets the
median in Lab07 can jump straight to its definition, formula and example in
Lab02, and then come back?

Local JupyterLab is the main target. GitHub's notebook preview was checked
too.

## What is here

| File | Role |
|---|---|
| `lab02/02_descriptive_statistics.ipynb` | Target notebook. Its sections are far from the top, and each one is marked in a different way. It also links to its own sections. |
| `lab02/02_exercises.ipynb` | Links from another notebook in the same folder. |
| `lab07/07_group_comparison.ipynb` | Links from a notebook in another folder, including one sentence written the way course material would link a concept. |
| `verify_ui.py` | Opens the notebooks in a real JupyterLab, clicks every link in Chromium and Firefox, and checks where it lands. |
| `check_links.py` | Finds broken links by reading the notebook files, without a browser. |

The notebooks are in Polish, like the course. Headings contain Polish
letters, spaces and punctuation on purpose.

## Link forms tested

Each link has a label (L1, L2, ...) in the notebooks.

| Label | Link target in Lab02 | How the target is marked |
|---|---|---|
| L1 | `#median` | `<a id="median"></a>` on the line above the heading |
| L2 | `#mean` | `<a id="mean"></a>` inside the heading |
| L3 | `#mode` | HTML heading `<h2 id="mode">` |
| L4 | `#range` | `<a name="range"></a>` |
| L5 | `#2.1.-Mediana-—-definicja,-wzór-i-przykład` | heading text, as JupyterLab builds heading anchors |
| L6 | `#21-mediana--definicja-wzór-i-przykład` | heading text, as GitHub builds heading anchors |
| L7 | `#heading=2.1.-Mediana-—-definicja,-wzór-i-przykład` | JupyterLab's `#heading=` form |
| L8 | `#cell-id=median-definition` | the id of the cell that contains the section |
| L9 | `#2.6.-Kwartyle---definicja-(naglowek-bez-polskich-znakow)` | heading text without Polish letters |
| L10 | `#heading=2.6.-Kwartyle---definicja-(naglowek-bez-polskich-znakow)` | `#heading=` form, heading without Polish letters |

Lab07 also has two links to its own last section, S1 `#summary` and S2
`#cell-id=summary`; Lab02 has an anchor and a cell with the same names, to
see whether one notebook can jump into the other by mistake.

## Results

Setup:

- JupyterLab 4.7.0 (from `uv.lock`) and Python 3.14.
- Chromium 161 and Firefox 162, driven by Playwright 1.66.1 without a
  visible window.
- Systems: macOS (the development machine), plus the Windows and Linux
  runners of GitHub Actions, through a temporary workflow
  ([run 50824280139](https://github.com/michalmaj/cognitive-big-data/actions/runs/50824280139)).

Results were the same in both browsers and on all three systems, except
where noted.

### Following a link

| Link form | Same notebook | Other notebook, first opening | Other notebook, already open | After the section title changed |
|---|---|---|---|---|
| `#cell-id=…` (L8) | works | works (10 of 10) | works | works |
| `<a id>` anchor (L1, L2) | works¹ | opens at the top (0 of 10) | works | works |
| Heading text without Polish letters (L9, L10) | works¹ | works (10 of 10) | works | breaks |
| Heading text with Polish letters (L5, L6, L7) | does not work | does not work | does not work | breaks |
| `<h2 id>` (L3), `<a name>` (L4) | does not work | does not work | does not work | does not work |

- "Works" means the section heading ended up on screen, in the right
  notebook tab.
- "Other notebook" covers a notebook in the same folder and one in another
  folder; the results were the same for both.
- "10 of 10": the target notebook was opened through the link ten times
  from scratch (L1, L8 and L9 from Lab07).

¹ On the Windows runner, 3 of the 16 same-notebook jumps with these links
missed the section: L2 in Firefox stayed at the top, and L9 in Chromium
went 326 px past the heading, twice. They worked on macOS and Linux; the
cause was not investigated. `#cell-id=` links reached the section every
time on all three systems.

### Other conditions

- **ZIP archive.** The notebooks were packed into a ZIP archive and
  extracted into `Pobrane materiały/zajęcia 7 — próba ąćęłńóśźż/`.
  JupyterLab was started once in the extracted folder and once two folders
  above it. The results matched the run in the repository.
- **Offline.** The test blocks every request to a host other than
  127.0.0.1. No request was blocked in any run, so nothing tried to reach
  the internet.
- **Same anchor in two notebooks.** Lab07's `#summary` link went to the
  wrong place when Lab02, which also has a `summary` anchor, had been
  opened first. This happened in Chromium on all three systems and in
  Firefox on macOS. JupyterLab looks such anchors up in every open notebook.
  `#cell-id=summary` always opened Lab07's own cell.

### Getting back

| Action | Result |
|---|---|
| Click the tab of the notebook that had the link | works: back where you were (same scroll position, once 27 px off) |
| Browser Back button | does not work: after a link to another notebook the address changes, but JupyterLab stays on the target notebook, scrolled to its top; after a link within a notebook the browser reloads JupyterLab or stays where it is |
| Ctrl+click (Cmd+click on macOS) | the same as a plain click; no new browser tab |
| "Open link in new tab" from the browser's menu | downloads the `.ipynb` file instead of showing it (checked by opening the link's address directly, Chromium on macOS) |

Within one notebook there is no built-in way back to the link. The student
can use the table of contents in the left sidebar or scroll.

### Editing a notebook in JupyterLab

Checked on macOS in Chromium:

- Moving a cell (Ctrl+Shift+Down) keeps its id.
- Copy and paste, and also cut and paste, give the pasted cell a new random
  id, so links to it break. `check_links.py` reports such links.
- The Property Inspector (right sidebar) shows a cell's id, with buttons to
  copy it or a link to the cell. The id cannot be edited there; it has to
  be set in the `.ipynb` file.

### GitHub's notebook preview

Checked in Chromium on the pushed branch, without signing in:

- A link to another notebook opens the right notebook, but at the top, for
  every link form. GitHub does not scroll to the section even when an
  address with `#…` is opened directly.
- A link within a notebook opens the folder listing instead of the section.

### Why

From JupyterLab 4.7.0's code:

- **`<a name>` and `<h2 id>`.** The HTML sanitizer moves `id` attributes to
  `data-jupyter-id` and removes `name`. A same-notebook link such as
  `#median` looks for `data-jupyter-id="median"`, so `<a id>` works and
  `<a name>` does not. For `<h2 id>`, JupyterLab then replaces the moved id
  with an anchor made from the heading text.
- **`<a id>` in another notebook, first opening.** JupyterLab looks for the
  anchor before the new notebook's cells are rendered. It finds nothing and
  leaves the notebook at the top. A fix in 4.7.0 made this case work for
  heading links, not for anchors.
- **Polish letters.** Link fragments reach JupyterLab percent-encoded (`ó`
  becomes `%C3%B3`). They are compared with heading text without decoding,
  so headings with Polish letters never match.
- **`#cell-id=`.** These links are resolved in the notebook's data, not in
  the rendered page. That is why they work before the cells are rendered,
  and only in the notebook the link names. JupyterLab's documentation calls
  this form experimental: "not part of a formal Jupyter standard and
  subject to change".

## Proposal for the course notebooks (to be decided)

The simplest form that worked in every case:

```
Czasy reakcji porównujemy za pomocą
[mediany](../lab02/02_descriptive_statistics.ipynb#cell-id=median-definition).
```

- **Link to the cell.** Link to the Markdown cell that explains the
  concept: `#cell-id=<id>`, with a relative path for another notebook and
  without a path within the same notebook.
- **Readable ids.** Give that cell a readable id in the `.ipynb` file:
  - English, lowercase, with hyphens, for example `median-definition`;
  - unique within the notebook, which the notebook format requires
    anyway;
  - only letters, digits, `-` and `_`.
- **Titles can change.** Section titles can change without breaking links.
- **Getting back.** Lab00 tells students to come back by clicking the tab
  of the notebook they came from, not with the browser's Back button or
  "open in new tab".
- **Checks.** A check like `check_links.py` runs on the course notebooks,
  and `verify_ui.py` runs again before JupyterLab is updated, because the
  `#cell-id=` form is still marked experimental.

On GitHub such links open the right notebook at the top. No link form
tested here did better there.

## Running the checks

Both scripts run from the repository root with the course environment
(`uv sync --locked`).

Browser test (30 to 40 minutes for both browsers; Playwright is not a
project dependency, `uv run --with` adds it for this command only; the
results above come from `playwright==1.66.1`):

```
uv run --locked --with playwright python -m playwright install chromium firefox
uv run --locked --with playwright python experiments/notebook-links/verify_ui.py
```

On Linux, `playwright install --with-deps chromium firefox` also installs
the system libraries the browsers need. The script copies the notebooks to
a temporary folder, so it never changes the files here. It prints a table
of results and saves a screenshot of every case.

Check without a browser (a second or so):

```
uv run --locked python experiments/notebook-links/check_links.py
```

On this folder it reports problems on purpose: most test links do not use
the `#cell-id=` form.

## Checking by hand in JupyterLab

1. Start JupyterLab from the repository root: `uv run --locked jupyter lab`.
2. Open `experiments/notebook-links/lab07/07_group_comparison.ipynb` and
   scroll to the sentence about reaction times. Click the word "mediany".
   Lab02 opens in a new tab, scrolled to section "2.1. Mediana".
3. Click the `07_group_comparison.ipynb` tab. Lab07 is shown where you left
   it.
4. Click "mediany" again: JupyterLab switches to the Lab02 tab and scrolls
   to the section.
5. Close both tabs and repeat step 2 with link L1 in the list below the
   sentence: Lab02 opens at the top instead of at the section.
