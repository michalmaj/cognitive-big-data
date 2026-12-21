"""Click the experiment's links in a real JupyterLab and report where they lead.

Experiment only, not a course tool. The script copies this folder to a
temporary directory, starts JupyterLab there, opens the notebooks in Chromium
and Firefox (Playwright), clicks each link and checks that the target section
heading is on screen in the expected notebook tab. Requests to hosts other
than 127.0.0.1 are blocked, so every run also shows whether the links work
without internet access.

    uv run --locked --with playwright python -m playwright install chromium firefox
    uv run --locked --with playwright python experiments/notebook-links/verify_ui.py

Results are printed as a table; screenshots of every case go to --out.
"""

import argparse
import json
import os
import platform
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

from playwright.sync_api import TimeoutError as PlaywrightTimeout
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
TOKEN = "notebook-links-experiment"
LAB02 = "lab02/02_descriptive_statistics.ipynb"
EXERCISES = "lab02/02_exercises.ipynb"
LAB07 = "lab07/07_group_comparison.ipynb"

MEDIAN = "2.1. Mediana — definicja, wzór i przykład"
MEDIAN_RENAMED = "2.1. Mediana: definicja i przykład"
QUARTILES = "2.6. Kwartyle - definicja (naglowek bez polskich znakow)"
QUARTILES_RENAMED = (
    "2.6. Kwartyle - definicja i przyklad (naglowek bez polskich znakow)"
)
TARGETS = {  # link label -> heading of the section it should open
    "L1": MEDIAN,
    "L2": "2.2. Średnia arytmetyczna",
    "L3": "2.3. Dominanta",
    "L4": "2.4. Rozstęp",
    "L5": MEDIAN,
    "L6": MEDIAN,
    "L7": MEDIAN,
    "L8": MEDIAN,
    "L9": QUARTILES,
    "L10": QUARTILES,
}
LAB07_SUMMARY = "7.3. Podsumowanie notebooka Lab07"

STATE_JS = """(heading) => {
  const current = document.querySelector(
    '.lm-DockPanel-tabBar .lm-TabBar-tab.lm-mod-current');
  const tab = current ? current.querySelector('.lm-TabBar-tabLabel').textContent : null;
  const panel = current ? document.getElementById(current.dataset.id) : null;
  if (!panel) return {tab, visible: false, scrollTop: null, offset: null};
  const scroller = panel.querySelector('.jp-WindowedPanel-outer');
  const box = scroller.getBoundingClientRect();
  const h = heading && [...panel.querySelectorAll('h1, h2, h3')]
    .find(el => el.textContent.startsWith(heading));
  const r = h ? h.getBoundingClientRect() : null;
  return {
    tab,
    scrollTop: Math.round(scroller.scrollTop),
    visible: !!r && r.top >= box.top - 1 && r.bottom <= box.bottom + 1,
    offset: r ? Math.round(r.top - box.top) : null,
  };
}"""


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class JupyterLab:
    """A JupyterLab server with its own settings, so user settings do not interfere."""

    def __init__(self, root_dir, home):
        self.port = free_port()
        self.base = f"http://127.0.0.1:{self.port}"
        env = {
            "JUPYTER_CONFIG_DIR": home / "config",
            "JUPYTERLAB_SETTINGS_DIR": home / "settings",
            "JUPYTERLAB_WORKSPACES_DIR": home / "workspaces",
            "JUPYTER_RUNTIME_DIR": home / "runtime",
        }
        self.log = open(home / f"server-{self.port}.log", "w", encoding="utf-8")
        self.process = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "jupyterlab",
                "--no-browser",
                f"--port={self.port}",
                f"--ServerApp.token={TOKEN}",
                f"--ServerApp.root_dir={root_dir}",
            ],
            env={**os.environ, **{k: str(v) for k, v in env.items()}},
            stdout=self.log,
            stderr=subprocess.STDOUT,
        )
        for _ in range(120):
            try:
                self.api("GET", "status")
                return
            except OSError:
                time.sleep(0.5)
        raise RuntimeError("JupyterLab did not start; see " + self.log.name)

    def api(self, method, path):
        request = urllib.request.Request(
            f"{self.base}/api/{path}",
            method=method,
            headers={"Authorization": f"token {TOKEN}"},
        )
        with urllib.request.urlopen(request, timeout=10) as response:
            body = response.read()
        return json.loads(body) if body else None

    def stop_kernels(self):
        for session in self.api("GET", "sessions"):
            self.api("DELETE", f"sessions/{session['id']}")

    def url(self, path):
        return f"{self.base}/lab/tree/{urllib.parse.quote(path)}?reset&token={TOKEN}"

    def close(self):
        self.process.terminate()
        self.process.wait(30)
        self.log.close()


class Run:
    def __init__(self, browser, lab, prefix, shots, blocked):
        self.browser, self.lab, self.prefix, self.shots = browser, lab, prefix, shots
        self.context = browser.new_context(viewport={"width": 1280, "height": 800})
        self.context.route("**/*", self._only_local)
        self.blocked = blocked

    def _only_local(self, route):
        host = urllib.parse.urlsplit(route.request.url).hostname
        if host in ("127.0.0.1", "localhost"):
            route.continue_()
        else:
            self.blocked.add(route.request.url)
            route.abort()

    def open(self, notebook, wait_for="L1:"):
        page = self.context.new_page()
        page.goto(self.lab.url(self.prefix + notebook))
        self.link(page, wait_for).wait_for(timeout=60000)
        time.sleep(1.0)  # let MathJax and layout settle
        return page

    @staticmethod
    def link(page, label):
        """The first link with this text in the notebook of the current tab."""
        panel = page.evaluate(
            "() => document.querySelector("
            "'.lm-DockPanel-tabBar .lm-TabBar-tab.lm-mod-current')?.dataset.id ?? ''"
        )
        selector = (
            f'[id="{panel}"] .jp-RenderedMarkdown a'
            if panel
            else ".jp-RenderedMarkdown a"
        )
        return page.locator(selector, has_text=label).first

    @staticmethod
    def state(page, heading=""):
        return page.evaluate(STATE_JS, heading)

    def wait_for(self, page, heading, tab, timeout=5000):
        try:
            page.wait_for_function(
                f"([h, t]) => {{ const s = ({STATE_JS})(h);"
                " return s.visible && s.tab === t; }",
                arg=[heading, tab],
                timeout=timeout,
            )
        except PlaywrightTimeout:
            pass
        return self.state(page, heading)

    def finish(self, page, name):
        page.screenshot(path=str(self.shots / f"{name}.png"))
        page.close()
        self.lab.stop_kernels()

    def click_link(self, name, source, label, heading, tab):
        """Click a link; for another notebook, click it again once that one is open."""
        page = self.open(source)
        attempts = ["target not open yet", "target already open"]
        if source == LAB02:
            attempts = [""]
        results = {}
        for attempt in attempts:
            if attempt == "target already open":
                page.locator(
                    ".lm-DockPanel-tabBar .lm-TabBar-tab", has_text=Path(source).name
                ).click()
                time.sleep(1.0)
            link = self.link(page, label + ":")
            link.scroll_into_view_if_needed()
            link.click()
            s = self.wait_for(page, heading, tab)
            page.screenshot(path=str(self.shots / f"{name} {attempt}.png"))
            ok = s["visible"] and s["tab"] == tab
            results[attempt] = {
                "ok": ok,
                "detail": f"tab={s['tab']}, heading offset={s['offset']}",
            }
        page.close()
        self.lab.stop_kernels()
        return results

    def return_by_tab(self):
        page = self.open(LAB07)
        link = self.link(page, "L1:")
        link.scroll_into_view_if_needed()
        before = self.state(page)["scrollTop"]
        link.click()
        self.wait_for(page, MEDIAN, Path(LAB02).name)
        tabs = page.locator(
            ".lm-DockPanel-tabBar .lm-TabBar-tabLabel"
        ).all_inner_texts()
        page.locator(
            ".lm-DockPanel-tabBar .lm-TabBar-tab", has_text=Path(LAB07).name
        ).click()
        time.sleep(1.0)
        after = self.state(page)
        self.finish(page, "return-by-tab")
        ok = after["tab"] == Path(LAB07).name and after["scrollTop"] == before
        return {
            "ok": ok,
            "detail": f"tabs={tabs}, scroll before={before}, "
            f"after={after['scrollTop']}",
        }

    def return_by_back(self, source, label, heading):
        page = self.open(source)
        link = self.link(page, label + ":")
        link.scroll_into_view_if_needed()
        before = self.state(page)
        link.click()
        self.wait_for(page, heading, Path(LAB02).name)
        page.go_back(timeout=5000)
        time.sleep(2.0)
        alive = page.locator(".jp-LabShell").count() == 1
        after = self.state(page) if alive else {"tab": None, "scrollTop": None}
        url = urllib.parse.unquote(page.url.split("?")[0].removeprefix(self.lab.base))
        name = "back-same-notebook" if source == LAB02 else "back-other-notebook"
        self.finish(page, name)
        ok = (
            alive
            and after["tab"] == before["tab"]
            and after["scrollTop"] == before["scrollTop"]
        )
        return {
            "ok": ok,
            "detail": f"url={url}, tab={after['tab']}, "
            f"scroll before={before['scrollTop']}, after={after['scrollTop']}",
        }

    def modifier_click(self):
        """Ctrl/Cmd+click: does the student stay in JupyterLab, at the target?"""
        page = self.open(LAB07)
        link = self.link(page, "L8:")
        link.scroll_into_view_if_needed()
        modifier = "Meta" if platform.system() == "Darwin" else "Control"
        pages_before = len(self.context.pages)
        downloads = []
        page.on("download", downloads.append)
        link.click(modifiers=[modifier])
        s = self.wait_for(page, MEDIAN, Path(LAB02).name)
        extra_tabs = len(self.context.pages) - pages_before
        self.finish(page, "modifier-click")
        ok = s["visible"] and not extra_tabs and not downloads
        return {
            "ok": ok,
            "detail": f"tab={s['tab']}, heading offset={s['offset']}, "
            f"extra browser tabs left open={extra_tabs}, downloads={len(downloads)}",
        }

    def first_open_repeat(self, label, times):
        """Open the target notebook through the link several times from scratch."""
        hits = 0
        for attempt in range(times):
            page = self.open(LAB07)
            link = self.link(page, label + ":")
            link.scroll_into_view_if_needed()
            link.click()
            s = self.wait_for(page, TARGETS[label], Path(LAB02).name)
            hits += bool(s["visible"] and s["tab"] == Path(LAB02).name)
            if attempt == 0:
                page.screenshot(path=str(self.shots / f"repeat {label}.png"))
            page.close()
            self.lab.stop_kernels()
        return {
            "ok": hits == times,
            "detail": f"{hits}/{times} first openings on target",
        }

    def collision(self, label, lab02_open_first):
        if lab02_open_first:
            page = self.open(LAB02, wait_for="S0:")
            self.link(page, "S0:").click()
            page.wait_for_function(
                f"() => ({STATE_JS})('').tab === '{Path(LAB07).name}'"
            )
            self.link(page, label + ":").wait_for(timeout=30000)
            time.sleep(1.0)
        else:
            page = self.open(LAB07, wait_for=label + ":")
        link = self.link(page, label + ":")
        link.scroll_into_view_if_needed()
        link.click()
        s = self.wait_for(page, LAB07_SUMMARY, Path(LAB07).name)
        name = f"collision {label} " + ("lab02-open" if lab02_open_first else "alone")
        self.finish(page, name)
        return {
            "ok": s["visible"],
            "detail": f"tab={s['tab']}, heading offset={s['offset']}",
        }

    def close(self):
        self.context.close()


def guarded(check, *args):
    """Run one case; an error in it is reported instead of stopping the run."""
    try:
        return check(*args)
    except Exception as error:  # noqa: BLE001 - any failure is a result here
        first_line = str(error).splitlines()[0] if str(error) else type(error).__name__
        return {"ok": False, "detail": f"error: {first_line}"}


def link_cases(kind):
    """All links from all three notebooks ("full"), or the main subset."""
    renamed = {MEDIAN: MEDIAN_RENAMED, QUARTILES: QUARTILES_RENAMED}
    targets = {
        k: renamed.get(v, v) if kind == "renamed" else v for k, v in TARGETS.items()
    }
    sources = [
        (LAB02, "same notebook"),
        (EXERCISES, "other notebook, same folder"),
        (LAB07, "other folder"),
    ]
    for source, where in sources:
        if kind != "full" and source == EXERCISES:
            continue
        labels = TARGETS if kind == "full" or source == LAB07 else ["L1", "L5", "L9"]
        for label in labels:
            yield f"{label} {where}", source, label, targets[label]


def scenarios(work):
    """Yield (name, JupyterLab root folder, notebook path prefix, kind of run)."""
    repo = work / "repository" / "notebook-links"
    shutil.copytree(
        HERE, repo, ignore=shutil.ignore_patterns("__pycache__", ".ipynb_checkpoints")
    )
    yield "repository", repo, "", "full"

    archive = work / "notebook-links.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zf:
        for file in sorted(repo.rglob("*")):
            zf.write(file, Path("notebook-links") / file.relative_to(repo))
    downloads = work / "Pobrane materiały" / "zajęcia 7 — próba ąćęłńóśźż"
    with zipfile.ZipFile(archive) as zf:
        zf.extractall(downloads)
    yield (
        "zip: started in the extracted folder",
        downloads / "notebook-links",
        "",
        "main",
    )
    yield (
        "zip: started two folders above",
        work,
        "Pobrane materiały/zajęcia 7 — próba ąćęłńóśźż/notebook-links/",
        "main",
    )

    renamed = work / "renamed" / "notebook-links"
    shutil.copytree(repo, renamed)
    target = renamed / LAB02
    text = target.read_text(encoding="utf-8")
    text = text.replace(f"## {MEDIAN}", f"## {MEDIAN_RENAMED}")
    text = text.replace(f"## {QUARTILES}", f"## {QUARTILES_RENAMED}")
    target.write_text(text, encoding="utf-8")
    yield "section title changed", renamed, "", "renamed"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--browsers", nargs="+", default=["chromium", "firefox"])
    parser.add_argument(
        "--repeat", type=int, default=10, help="first openings per link"
    )
    parser.add_argument(
        "--out", type=Path, default=Path(tempfile.mkdtemp(prefix="notebook-links-"))
    )
    args = parser.parse_args()

    import jupyterlab

    results, blocked = {}, set()
    with (
        tempfile.TemporaryDirectory(
            prefix="notebook links ", ignore_cleanup_errors=True
        ) as tmp,
        sync_playwright() as pw,
    ):
        work = Path(tmp)
        for scenario, root, prefix, kind in scenarios(work):
            home = Path(tempfile.mkdtemp(prefix="jlab-home-", dir=work))
            lab = JupyterLab(root, home)
            try:
                for browser_name in args.browsers:
                    browser = getattr(pw, browser_name).launch()
                    column = f"{browser_name} {browser.version}"
                    shots = args.out / browser_name / scenario.replace(":", "")
                    shots.mkdir(parents=True, exist_ok=True)
                    run = Run(browser, lab, prefix, shots, blocked)
                    for name, source, label, heading in link_cases(kind):
                        tab = Path(LAB02).name
                        clicks = guarded(
                            run.click_link, name, source, label, heading, tab
                        )
                        if "detail" in clicks:  # the whole case failed with an error
                            clicks = {"": clicks}
                        for attempt, result in clicks.items():
                            case = f"{name}, {attempt}" if attempt else name
                            results.setdefault((scenario, case), {})[column] = result
                    if kind == "full":
                        extra = [
                            ("return: click the source tab", run.return_by_tab, ()),
                            (
                                "return: browser Back, other folder",
                                run.return_by_back,
                                (LAB07, "L1", MEDIAN),
                            ),
                            (
                                "return: browser Back, same notebook",
                                run.return_by_back,
                                (LAB02, "L1", MEDIAN),
                            ),
                            (
                                "Ctrl/Cmd+click L8 (link to another notebook)",
                                run.modifier_click,
                                (),
                            ),
                            (
                                "S1 #summary, only Lab07 open",
                                run.collision,
                                ("S1", False),
                            ),
                            (
                                "S1 #summary, Lab02 (same id) opened first",
                                run.collision,
                                ("S1", True),
                            ),
                            (
                                "S2 #cell-id=summary, only Lab07 open",
                                run.collision,
                                ("S2", False),
                            ),
                            (
                                "S2 #cell-id=summary, Lab02 (same id) opened first",
                                run.collision,
                                ("S2", True),
                            ),
                        ]
                        extra += [
                            (
                                f"{label} other folder, first opening x{args.repeat}",
                                run.first_open_repeat,
                                (label, args.repeat),
                            )
                            for label in ("L1", "L8", "L9")
                        ]
                        for name, check, check_args in extra:
                            results.setdefault((scenario, name), {})[column] = guarded(
                                check, *check_args
                            )
                    run.close()
                    browser.close()
            finally:
                lab.close()

    columns = sorted({c for row in results.values() for c in row})
    print(
        f"JupyterLab {jupyterlab.__version__}, Python {platform.python_version()}, "
        f"{platform.system()} {platform.machine()}"
    )
    print("| Scenario | Case | " + " | ".join(columns) + " |")
    print("|---|---|" + "---|" * len(columns))
    for (scenario, name), row in results.items():
        cells = ["OK" if row[c]["ok"] else "fails" for c in columns]
        print(f"| {scenario} | {name} | " + " | ".join(cells) + " |")
    print("\nDetails:")
    for (scenario, name), row in results.items():
        for column in columns:
            print(f"- {scenario} / {name} / {column}: {row[column]['detail']}")
    print(f"\nBlocked requests to other hosts: {len(blocked)}")
    for url in sorted(blocked):
        print("  ", url)
    print("Screenshots:", args.out)


if __name__ == "__main__":
    main()
