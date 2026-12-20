"""Verify the freshly exported guide and run its packaged notebook code locally."""

import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile

from build_site import ASSETS, PUBLIC_SITE, ROOT, chapters


class Links(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.urls = []
        self.ids = set()
        self.feed(page.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in ("href", "src"):
                self.urls.append(value)
            elif key == "id":
                self.ids.add(value)


def check_link(site, page, href):
    url = urlsplit(href)
    if url.hostname in ("127.0.0.1", "localhost"):
        raise ValueError(f"Local server link in {page}: {href}")
    if href.startswith(PUBLIC_SITE):
        return check_link(site, site / "index.html", href.removeprefix(PUBLIC_SITE) or "index.html")
    if url.hostname == "github.com" and "/QEC/blob/" in url.path:
        path = unquote(url.path.split("/QEC/blob/", 1)[1].partition("/")[2])
        if not path or not (ROOT / path).is_file():
            raise ValueError(f"Missing source for {href}")
    if url.scheme or url.netloc:
        return
    target = (page.parent / unquote(url.path)).resolve() if url.path else page
    if target.is_dir():
        target /= "index.html"
    if not target.is_relative_to(site) or not target.is_file():
        raise ValueError(f"Missing or misplaced target in {page}: {href}")
    if url.fragment and unquote(url.fragment) not in Links(target).ids:
        raise ValueError(f"Missing anchor in {page}: {href}")


def check_notebook(site, page):
    # In the pinned marimo export the code is a JSON string in the HTML.
    payload = page.read_text(encoding="utf-8").split("notebookCode: ", 1)[1]
    code, _ = json.JSONDecoder().raw_decode(payload)
    for href in re.findall(r'href="([^"]+)"', code):
        check_link(site, page, href)
    wheels = []
    for name in re.findall(r'\.\./public/wheels/([^"]+\.whl)', code):
        path = page.parent / "public" / "wheels" / unquote(name)
        with ZipFile(path) as wheel:
            for member in wheel.namelist():
                if member.endswith(".py"):
                    if wheel.read(member) != (ROOT / "notebooks" / member).read_bytes():
                        raise ValueError(f"Stale module {member} in {page}")
        wheels.append(path)

    # Each experiment gets a new interpreter. Only its own wheels can provide
    # local imports. A previous experiment must not populate the module cache.
    with TemporaryDirectory() as folder:
        notebook = Path(folder) / (page.stem + ".py")
        notebook.write_text(code, encoding="utf-8")
        runner = (
            "import runpy, sys\n"
            "sys.path[:0] = sys.argv[2:]\n"
            "runpy.run_path(sys.argv[1])['app'].run()\n"
        )
        subprocess.run([sys.executable, "-I", "-c", runner, notebook, *wheels],
                       cwd=folder, check=True, timeout=60)


def check_document(source, site):
    """Check relative Markdown targets and guide links as seen from GitHub."""
    text = source.read_text(encoding="utf-8")
    for href in re.findall(r'\]\(([^)]+)\)', text):
        if href.startswith(PUBLIC_SITE):
            check_link(site, site / "index.html", href)
            continue
        url = urlsplit(href)
        if url.scheme or url.netloc:
            continue
        target = (source.parent / unquote(url.path)).resolve() if url.path else source
        if not target.is_relative_to(ROOT) or not target.exists():
            raise ValueError(f"Missing target in {source}: {href}")
        if url.fragment and target.suffix == ".md":
            headings = re.findall(r"^#+ +(.+)$", target.read_text(encoding="utf-8"), re.M)
            slugs = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}
            if unquote(url.fragment) not in slugs:
                raise ValueError(f"Missing heading in {source}: {href}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", type=Path, default=ROOT / "_site")
    site = parser.parse_args().site.resolve()
    home = site / "index.html"
    items = list(chapters().values())
    readings = [site / lesson.reading for lesson in items]
    experiments = [site / lesson.experiment for lesson in items if lesson.number]
    actual = set(site.glob("lessons/*.html")) | set(site.glob("investigations/*/index.html"))
    if set(readings) != actual or set(experiments) != set(site.glob("experiments/*.html")):
        raise ValueError("Reading or experiment paths do not match the current chapters.")
    for page in [home, *readings, *site.glob("sources/*/*.html")]:
        for href in Links(page).urls:
            check_link(site, page, href)
    for source in [ROOT / "README.md", ROOT / "STUDY_PLAN.md", *(item.source for item in items)]:
        check_document(source, site)
    for item in items:
        if item.investigation:
            for name in ASSETS:
                if (site / item.reading).with_name(name).read_bytes() != (item.source.parent / name).read_bytes():
                    raise ValueError(f"Stale asset: {item.investigation}/{name}")
    for page in experiments:
        check_notebook(site, page)
    print(f"Verified links for {len(readings)} readings and ran {len(experiments)} exported notebooks.")


if __name__ == "__main__":
    main()
