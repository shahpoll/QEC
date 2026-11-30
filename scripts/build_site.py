"""Build the shareable QEC readings and browser-based marimo experiments."""

import argparse
import asyncio
import os
import posixpath
import re
import shutil
from dataclasses import dataclass
from html import escape
from pathlib import Path
from urllib.parse import quote, urlsplit

import markdown
from markdown.extensions import Extension
from markdown.treeprocessors import Treeprocessor
from marimo._export.exporter import ROOT as MARIMO_ASSETS
from marimo._export.file import export_wasm
from marimo._export.local_modules import LocalModule
from marimo._export.local_wheels import (
    auto_wheel_dependencies,
    build_local_module_wheels,
    copy_local_wheels,
    with_wheel_dependencies,
)
from marimo._export.requests import WASMFileExportRequest
from marimo._schemas.export_options import WASMExportOptions
from marimo._utils.marimo_path import MarimoPath


ROOT = Path(__file__).resolve().parents[1]
FIRST_PORT = 2717
LOCAL_URL = re.compile(r"https?://(?:127\.0\.0\.1|localhost):(\d+)/?")
MATH_OR_CODE = re.compile(
    r"^(?P<fence>`{3,}|~{3,})[^\n]*\n.*?^(?P=fence)[ \t]*$"
    r"|(?P<ticks>`+)[^\n]*?(?P=ticks)"
    r"|\$\$(?P<display>.*?)\$\$"
    r"|\$(?P<inline>[^\n$]+?)\$",
    re.MULTILINE | re.DOTALL,
)

STYLE = """
:root { color-scheme: light dark; font: 1.05rem/1.65 system-ui, sans-serif; }
body { margin: 0 auto; max-width: 50rem; padding: 1.25rem clamp(1rem, 4vw, 3rem) 4rem; }
nav { display: flex; flex-wrap: wrap; gap: .5rem 1.25rem; }
h1, h2, h3 { line-height: 1.25; margin-top: 1.5em; }
a { color: LinkText; text-underline-offset: .15em; }
pre { padding: .8rem; border: 1px solid GrayText; overflow-x: auto; }
table { display: block; overflow-x: auto; border-collapse: collapse; }
th, td { padding: .35rem .65rem; border: 1px solid GrayText; text-align: left; }
mjx-container[display="true"] { overflow-x: auto; overflow-y: hidden; padding: .35rem 0; }
"""


@dataclass
class Lesson:
    source: Path
    text: str
    title: str
    number: int

    @property
    def reading(self):
        return f"lessons/{self.source.stem}.html" if self.number else "index.html"

    @property
    def experiment(self):
        return f"experiments/{self.source.stem}.html" if self.number else "index.html"


def relative(target, current):
    return posixpath.relpath(target, start=posixpath.dirname(current) or ".")


class SiteLinks(Treeprocessor):
    def __init__(self, lesson, lessons, github):
        super().__init__()
        self.lesson = lesson
        self.lessons = lessons
        self.github = github

    def run(self, root):
        for anchor in root.iter("a"):
            href = anchor.get("href", "")
            local = LOCAL_URL.fullmatch(href)
            if local:
                target = self.lessons[int(local[1]) - FIRST_PORT].experiment
                anchor.set("href", relative(target, self.lesson.reading))
                anchor.text = "Interactive experiment"
                continue
            url = urlsplit(href)
            if url.scheme or url.netloc or not url.path:
                continue
            path = (self.lesson.source.parent / url.path).resolve()
            if not path.is_file():
                raise ValueError(f"Missing link target in {self.lesson.source.name}: {href}")
            if path.parent == ROOT / "lessons" and path.suffix == ".md":
                target = self.lessons[int(path.name[:2])].reading
                href = relative(target, self.lesson.reading)
            elif path == ROOT / "README.md" and url.fragment == "reading-together":
                href = relative("index.html", self.lesson.reading)
            else:
                href = self.github + quote(path.relative_to(ROOT).as_posix())
            if url.fragment:
                href += "#" + url.fragment
            anchor.set("href", href)


class ReadingLinks(Extension):
    def __init__(self, processor):
        self.processor = processor
        super().__init__()

    def extendMarkdown(self, md):
        md.treeprocessors.register(self.processor, "reading-links", 0)


def render_markdown(lesson, lessons, github):
    # Protect TeX from Markdown table separators, emphasis and backslash escapes.
    # The first two alternatives skip fenced and inline code unchanged.
    equations = []

    def protect(match):
        if match.lastgroup not in ("display", "inline"):
            return match[0]
        tex = escape(match[match.lastgroup], quote=False)
        opening, closing = (r"\[", r"\]") if match.lastgroup == "display" else (r"\(", r"\)")
        equations.append(opening + tex + closing)
        return f"QECMATH{len(equations) - 1}END"

    body = markdown.markdown(
        MATH_OR_CODE.sub(protect, lesson.text),
        extensions=[
            "fenced_code", "tables", "sane_lists",
            ReadingLinks(SiteLinks(lesson, lessons, github)),
        ],
    )
    return re.sub(r"QECMATH(\d+)END", lambda tag: equations[int(tag[1])], body)


def link(label, target, current):
    return f'<a href="{escape(relative(target, current), quote=True)}">{escape(label)}</a>'


def write_reading(lesson, lessons, github, output):
    current = lesson.reading
    navigation = []
    if lesson.number:
        navigation.extend([
            link("Guide home", "index.html", current),
            link("Open experiment", lesson.experiment, current),
            link("Previous lesson", lessons[lesson.number - 1].reading, current),
        ])
    if lesson.number + 1 in lessons:
        navigation.append(link("Next lesson", lessons[lesson.number + 1].reading, current))
    body = render_markdown(lesson, lessons, github)
    if lesson.number == 0:
        items = "".join(
            f"<li>{link(item.title, item.reading, current)}</li>"
            for item in lessons.values() if item.number
        )
        body += f'<section id="reading-together"><h2>Lesson index</h2><ul>{items}</ul></section>'
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(lesson.title)} | Quantum Error Correction</title>
<link rel="icon" href="{relative('experiments/favicon.ico', current)}">
<link rel="stylesheet" href="{relative('readings.css', current)}">
<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-chtml.js"></script>
</head><body><nav aria-label="Guide navigation">{' '.join(navigation)}</nav>
<main>{body}</main></body></html>
"""
    (output / current).write_text(page, encoding="utf-8")


def prepare_notebook(code, lesson, lessons):
    def replace_local(match):
        numbered = lessons[int(match[1]) - FIRST_PORT]
        return relative(numbered.experiment, lesson.experiment)

    code = LOCAL_URL.sub(replace_local, code)
    nav = '<nav aria-label="Lesson navigation">'
    if code.count(nav) != 1:
        raise ValueError(f"Could not find lesson navigation in {lesson.source.stem}")
    reading = relative(lesson.reading, lesson.experiment)
    companion = f'<a href="{reading}" target="_self">Read this lesson</a> ·'
    return code.replace(nav, nav + "\n        " + companion)


async def write_experiments(lessons, output):
    # Use the same exporter and wheel builder as marimo's pinned html-wasm CLI.
    # The only notebook-local import is known, so no external import scanner
    # or package manager is needed to reproduce this build.
    destination = output / "experiments"
    shutil.copytree(
        MARIMO_ASSETS, destination, dirs_exist_ok=True,
        ignore=shutil.ignore_patterns("index.html", "*.md"),
    )
    helper = ROOT / "notebooks" / "shor_code.py"
    module = LocalModule(name=helper.stem, path=helper, kind="module")
    with build_local_module_wheels([module]) as wheels:
        copy_local_wheels(destination, wheels)
        dependencies = auto_wheel_dependencies(wheels)
        for lesson in lessons.values():
            if not lesson.number:
                continue
            notebook = ROOT / "notebooks" / (lesson.source.stem + ".py")

            def transform(code):
                code = prepare_notebook(code, lesson, lessons)
                if re.search(r"^\s*import shor_code$", code, re.MULTILINE):
                    code = with_wheel_dependencies(code, dependencies)
                return code

            result = await export_wasm(WASMFileExportRequest(
                path=MarimoPath(str(notebook)),
                options=WASMExportOptions(mode="run", show_code=False),
                code_transform=transform,
            ))
            if result.did_error:
                raise RuntimeError(f"Could not export {notebook.name}")
            (output / lesson.experiment).write_bytes(result.bytez)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "_site")
    parser.add_argument("--repository", default=os.getenv("GITHUB_REPOSITORY", "shahpoll/QEC"))
    parser.add_argument("--ref", default="main", help="Git ref used for source links")
    args = parser.parse_args()
    output = args.output.resolve()
    if output == ROOT or output in ROOT.parents or any(
        output.is_relative_to(ROOT / folder) for folder in ("lessons", "notebooks", "scripts", ".git")
    ):
        parser.error("Choose a separate site output directory.")
    lessons = {}
    for source in sorted((ROOT / "lessons").glob("[0-9][0-9]_*.md")):
        text = source.read_text(encoding="utf-8")
        title = text.splitlines()[0].removeprefix("# ")
        number = int(source.stem[:2])
        if number in lessons:
            raise ValueError(f"Duplicate lesson number {number} in {source.name}")
        lessons[number] = Lesson(source, text, title, number)
    if not lessons or list(lessons) != list(range(len(lessons))):
        raise ValueError("Written lessons must be numbered consecutively starting at 00.")
    github = f"https://github.com/{args.repository}/blob/{quote(args.ref, safe='')}/"
    (output / "lessons").mkdir(parents=True, exist_ok=True)
    (output / "readings.css").write_text(STYLE.strip() + "\n", encoding="utf-8")
    (output / ".nojekyll").touch()
    for lesson in lessons.values():
        write_reading(lesson, lessons, github, output)
    asyncio.run(write_experiments(lessons, output))
    print(f"Built {len(lessons)} readings and {len(lessons) - 1} interactive notebooks in {output}")


if __name__ == "__main__":
    main()
