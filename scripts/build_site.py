"""Build the shareable QEC readings and browser-based marimo experiments."""

import argparse
import asyncio
import os
import re
import shutil
from dataclasses import dataclass
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

from guide import article, index, relative, shell, torus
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
PUBLIC_SITE = "https://shahpoll.github.io/QEC/"
FIRST_PORT = 2717
# These follow lessons 0 to 11 on ports 2729 to 2733, in the order shown.
# Include indirect imports, such as shor_code in the bit_flips module.
INVESTIGATIONS = {
    "01_pairs": ("shor_code", "bit_flips"),
    "02_rates": ("shor_code", "bit_flips"),
    "03_coherence": ("shor_code", "coherence"),
    "04_readout": ("readout",),
    "05_lattice": ("lattice",),
}
ASSETS = ("results.csv", "figure.svg")
LOCAL_URL = re.compile(r"https?://(?:127\.0\.0\.1|localhost):(\d+)/?")
MATH_OR_CODE = re.compile(
    r"^(?P<fence>`{3,}|~{3,})[^\n]*\n.*?^(?P=fence)[ \t]*$"
    r"|(?P<ticks>`+)[^\n]*?(?P=ticks)"
    r"|\$\$(?P<display>.*?)\$\$"
    r"|\$(?P<inline>[^\n$]+?)\$",
    re.MULTILINE | re.DOTALL,
)

@dataclass
class Lesson:
    source: Path
    text: str
    title: str
    number: int
    investigation: str | None = None

    @property
    def kind(self):
        return "investigation" if self.investigation else "lesson"

    @property
    def notebook(self):
        stem = f"lab_{self.investigation}" if self.investigation else self.source.stem
        return ROOT / "notebooks" / f"{stem}.py"

    @property
    def helpers(self):
        if self.investigation:
            return INVESTIGATIONS[self.investigation]
        return ("shor_code",) if self.number in (9, 10, 11) else ()

    @property
    def reading(self):
        if self.investigation:
            return f"investigations/{self.investigation}/index.html"
        return f"lessons/{self.source.stem}.html"

    @property
    def experiment(self):
        return f"experiments/{self.notebook.stem}.html" if self.number else "index.html"


class SiteLinks(Treeprocessor):
    def __init__(self, lesson, lessons, github):
        super().__init__()
        self.lesson = lesson
        self.lessons = lessons
        self.github = github
        self.targets = {item.source: item.reading for item in lessons.values()}
        for item in lessons.values():
            if item.investigation:
                for filename in ASSETS:
                    path = item.source.parent / filename
                    self.targets[path] = path.relative_to(ROOT).as_posix()

    def run(self, root):
        # The site has its own chapter heading and pager. Keep notebook links
        # from the Markdown footer if that is the only source link.
        if len(root) and root[0].tag == "h1":
            root.remove(root[0])
        if len(root) and root[-1].tag == "p" and any(
            a.get("href", "").endswith(("README.md#reading-together", "README.md#investigations"))
            for a in root[-1].findall("a")
        ):
            footer = root[-1]
            root.remove(footer)
            for a in footer.findall("a"):
                if a.get("href", "").endswith(".py"):
                    a.tail = None
                    ET.SubElement(root, "p").append(a)
        # Turn each plate and its description into an accessible, zoomable figure.
        for i, paragraph in enumerate(list(root)):
            img = paragraph.find("img")
            if img is None or img.get("src") != "figure.svg":
                continue
            if i + 1 >= len(root) or root[i+1].find("em") is None:
                raise ValueError(f"Missing figure caption in {self.lesson.source}")
            caption = root[i+1]
            root.remove(caption)
            caption.tag = "figcaption"
            paragraph.tag = "figure"
            paragraph.remove(img)
            ET.SubElement(paragraph, "a", {"href": "figure.svg"}).append(img)
            paragraph.append(caption)
        for element in root.iter():
            if element.tag not in ("a", "img"):
                continue
            attribute = "href" if element.tag == "a" else "src"
            href = element.get(attribute, "")
            if href.startswith(PUBLIC_SITE):
                # GitHub Markdown opens the hosted notebook. A preview uses its own copy.
                if href != PUBLIC_SITE + self.lesson.experiment:
                    raise ValueError(f"Unexpected experiment link in {self.lesson.source}: {href}")
                element.set(attribute, relative(self.lesson.experiment, self.lesson.reading))
                continue
            url = urlsplit(href)
            if url.scheme or url.netloc or not url.path:
                continue
            path = (self.lesson.source.parent / url.path).resolve()
            if path.is_dir():
                path = path / "README.md"
            if not path.is_file():
                raise ValueError(f"Missing link target in {self.lesson.source}: {href}")
            if path in self.targets:
                href = relative(self.targets[path], self.lesson.reading)
            elif self.github is None and path.suffix == ".py" and path.parent in (
                ROOT / "notebooks", ROOT / "tests"
            ):
                target = "sources/" + path.relative_to(ROOT).as_posix() + ".html"
                href = relative(target, self.lesson.reading)
            elif path == ROOT / "README.md" and url.fragment in ("reading-together", "investigations"):
                href = relative("index.html", self.lesson.reading)
            else:
                if self.github is None:
                    raise ValueError(f"Missing local preview for {path.name}")
                href = self.github + quote(path.relative_to(ROOT).as_posix())
            if url.fragment:
                href += "#" + url.fragment
            element.set(attribute, href)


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


def write_reading(lesson, lessons, github, output, repo):
    rendered = render_markdown(lesson, lessons, github)
    page = article(lesson, lessons, rendered, repo)
    current = lesson.reading
    folder = (output / current).parent
    folder.mkdir(parents=True, exist_ok=True)
    if lesson.investigation:
        for filename in ASSETS:
            source = lesson.source.parent / filename
            if source.is_file():
                shutil.copyfile(source, folder / filename)
    (output / current).write_text(page, encoding="utf-8")


def prepare_notebook(code, lesson, lessons):
    def replace_local(match):
        numbered = lessons[int(match[1]) - FIRST_PORT]
        return relative(numbered.experiment, lesson.experiment)

    code = LOCAL_URL.sub(replace_local, code)
    nav = '<nav aria-label="Lesson navigation">'
    if code.count(nav) != 1:
        raise ValueError(f"Could not find lesson navigation in {lesson.notebook.name}")
    reading = relative(lesson.reading, lesson.experiment)
    companion = f'<a href="{reading}" target="_self">Read this {lesson.kind}</a> ·'
    # The two notebook groups launch independently on a computer. On the site
    # both are present, so a reader finishing Lesson 11 can continue directly.
    following = lessons.get(lesson.number + 1)
    if following is None or following.kind != lesson.kind:
        target = following.reading if following else "index.html#investigations"
        label = "Start Investigation 1" if following else "Investigation index"
        onward = f' · <a href="{relative(target, lesson.experiment)}" target="_self">{label}</a>'
        code = code.replace("</nav>", onward + "\n        </nav>")
    return code.replace(nav, nav + "\n        " + companion)


async def write_experiments(lessons, output):
    # Use the same exporter and wheel builder as marimo's pinned html-wasm CLI.
    destination = output / "experiments"
    shutil.copytree(
        MARIMO_ASSETS, destination, dirs_exist_ok=True,
        ignore=shutil.ignore_patterns("index.html", "*.md"),
    )
    helper_names = {name for lesson in lessons.values() for name in lesson.helpers}
    modules = [
        LocalModule(name=name, path=ROOT / "notebooks" / f"{name}.py", kind="module")
        for name in sorted(helper_names)
    ]
    with build_local_module_wheels(modules) as wheels:
        copy_local_wheels(destination, wheels)
        dependencies = {dep.name: dep for dep in auto_wheel_dependencies(wheels)}
        for lesson in lessons.values():
            if not lesson.number:
                continue
            notebook = lesson.notebook
            selected = [dependencies[name] for name in lesson.helpers]

            def transform(code):
                code = prepare_notebook(code, lesson, lessons)
                return with_wheel_dependencies(code, selected)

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
    parser.add_argument("--local-sources", action="store_true",
                        help="Render the guide's Python sources locally for unpublished work")
    args = parser.parse_args()
    output = args.output.resolve()
    if args.output.is_symlink() or (output.exists() and not output.is_dir()):
        parser.error("Choose a dedicated output directory.")
    if output == ROOT or output in ROOT.parents or any(
        output.is_relative_to(ROOT / folder)
        for folder in ("lessons", "investigations", "notebooks", "scripts", "tests", ".git")
    ):
        parser.error("Choose a separate site output directory.")
    if output.exists() and any(output.iterdir()):
        manifest = output / ".qec-generated"
        if not manifest.is_file():
            parser.error("This folder predates managed builds or contains other files. "
                         "Choose an empty folder with --output.")
        expected = set(manifest.read_text(encoding="utf-8").splitlines())
        extra = generated_paths(output) - expected - {manifest.name}
        if extra:
            parser.error(f"Unrecognized file in output directory: {min(extra)}. "
                         "Choose an empty folder with --output.")
    lessons = chapters()
    # Keep the old guide intact until the new export is complete. Building in
    # an empty folder drops obsolete wheels and local-only source views.
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent, prefix=".guide-") as work:
        staging = Path(work) / "new"
        export(lessons, args, staging)
        (staging / ".qec-generated").write_text(
            "\n".join(sorted(generated_paths(staging))) + "\n", encoding="utf-8")
        old = Path(work) / "previous"
        if output.exists():
            output.rename(old)
        try:
            staging.rename(output)
        except OSError:
            if old.exists():
                old.rename(output)
            raise
    print(f"Built the index, {len(lessons)} readings and {len(lessons)-1} interactive notebooks in {output}")


def generated_paths(root):
    return {p.relative_to(root).as_posix() for p in root.rglob("*")}


def chapters():
    lessons = {}
    for source in sorted((ROOT / "lessons").glob("[0-9][0-9]_*.md")):
        text = source.read_text(encoding="utf-8")
        title = text.splitlines()[0].removeprefix("# ")
        number = int(source.stem[:2])
        if number in lessons:
            raise ValueError(f"Duplicate lesson number {number} in {source.name}")
        lessons[number] = Lesson(source, text, title, number)
    if list(lessons) != list(range(12)):
        raise ValueError("Expected lessons 00 to 11 before the investigations on ports 2729 to 2733.")
    for slug in INVESTIGATIONS:
        source = ROOT / "investigations" / slug / "README.md"
        text = source.read_text(encoding="utf-8")
        title = text.splitlines()[0].removeprefix("# ")
        number = len(lessons)
        lessons[number] = Lesson(source, text, title, number, investigation=slug)
    return lessons


def export(lessons, args, output):
    repo = escape(f"https://github.com/{args.repository}")
    github = f"https://github.com/{args.repository}/blob/{quote(args.ref, safe='')}/"
    output.mkdir(parents=True, exist_ok=True)
    if args.local_sources:
        # Only include modules used by the guide and its checks.
        sources = {entry.notebook for entry in lessons.values()}
        sources.update(ROOT / "notebooks" / f"{name}.py" for entry in lessons.values()
                       for name in entry.helpers)
        sources.update((ROOT / "tests").glob("test_*.py"))
        for path in sources:
            label = escape(path.relative_to(ROOT).as_posix())
            target = output / "sources" / path.parent.name / (path.name + ".html")
            target.parent.mkdir(parents=True, exist_ok=True)
            source = escape(path.read_text(encoding="utf-8"))
            body = f'<article class="source"><h1>{label}</h1><pre><code>{source}</code></pre></article>'
            target.write_text(shell(label, target.relative_to(output).as_posix(), body, repo),
                              encoding="utf-8")
        github = None
    shutil.copyfile(ROOT / "scripts" / "readings.css", output / "readings.css")
    (output / ".nojekyll").touch()
    (output / "torus.svg").write_text(torus(), encoding="utf-8")
    (output / "index.html").write_text(index(lessons, repo), encoding="utf-8")
    for lesson in lessons.values():
        write_reading(lesson, lessons, github, output, repo)
    asyncio.run(write_experiments(lessons, output))


if __name__ == "__main__":
    main()
