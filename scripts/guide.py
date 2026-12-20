"""Presentation shared by the static index, readings and local source views."""

from html import escape
from math import cos, pi, sin, tau
from posixpath import dirname, relpath


def relative(target, current):
    return relpath(target, start=dirname(current) or ".")


def link(label, target, current, css=""):
    href = escape(relative(target, current), quote=True)
    style = f' class="{css}"' if css else ""
    return f'<a href="{href}"{style}>{escape(label)}</a>'


def torus():
    """Orthographic schematic of trivial and nontrivial cycles, independent of code size."""
    paths = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 354" role="img" '
        'aria-label="A blue contractible loop and an orange winding loop on a torus">',
        '<g fill="none" stroke-linecap="round" stroke-linejoin="round" '
        'transform="translate(250,177) rotate(-12)">',
    ]

    def trace(points, color, width, opacity=1):
        segments = []
        started = False
        for u, v in points:
            # Only the side whose normal points toward the observer is visible.
            normal = sin(u)*cos(v)*.8 + sin(v)*.6
            if normal < 0:
                started = False
                continue
            r = 3 + cos(v)
            x = 58 * r * cos(u)
            y = 58 * (.6 * r * sin(u) - .8 * sin(v))
            segments.append(f'{"M" if not started else ""}{x:.1f},{y:.1f}')
            started = True
        if segments:
            d = " ".join(segments)
            paths.append(f'<path d="{d}" stroke="{color}" stroke-width="{width}" opacity="{opacity}"/>')

    for i in range(52):
        trace(((tau*i/52, j*tau/120) for j in range(121)), "#174e6d", .9, .68)
    for i in range(22):
        trace(((j*tau/216, tau*i/22) for j in range(217)), "#174e6d", .9, .68)
    # Each trace is on the surface. The mesh illustrates geometry, not qubit count.
    winding = [(j*tau/300, pi/2) for j in range(301)]
    local = [(1.15+.23*cos(j*tau/128), .69+.55*sin(j*tau/128)) for j in range(129)]
    for points, color in [(winding, "#b64725"), (local, "#144f8f")]:
        trace(points, "white", 7)
        trace(points, color, 4.3)
    return "\n".join(paths + ['</g></svg>']) + "\n"


def shell(title, current, body, repo, math=False):
    def url(path):
        return escape(relative(path, current), quote=True)
    mathjax = ('<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-chtml.js"></script>'
               if math else '')
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} | Quantum Error Correction</title>
<link rel="icon" href="{url('experiments/favicon.ico')}">
<link rel="stylesheet" href="{url('readings.css')}">{mathjax}
</head><body>
<a class="skip" href="#main">Skip to content</a>
<header><div class="bar wrap">
<a class="brand" href="{url('index.html')}"><svg viewBox="0 0 40 34" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2">
<path d="M0 5h40M0 17h40M0 29h40M10 5v12M29 17v12"/>
<circle cx="10" cy="5" r="3" fill="currentColor"/><circle cx="10" cy="17" r="5" fill="white"/>
<path d="M5 17h10m-5-5v10"/><circle cx="29" cy="17" r="3" fill="currentColor"/>
<circle cx="29" cy="29" r="4" fill="white"/><path d="M25 29h8m-4-4v8"/></svg>Quantum Error Correction</a>
<nav aria-label="Guide navigation">
{link('Lessons','index.html#reading-together',current)}
{link('Investigations','index.html#investigations',current)}
<a href="{repo}">GitHub ↗</a>
</nav></div></header>
<main id="main">{body}</main>
<footer class="wrap"><a href="{url('index.html')}">Guide home</a><a href="{repo}">Source and setup ↗</a>
<a href="{repo}/issues">Questions and corrections ↗</a></footer>
</body></html>
"""


def index(lessons, repo):
    home = "index.html"
    rows = []
    for entry in lessons.values():
        title = entry.title.partition(". ")[2]
        no = int(entry.investigation[:2]) if entry.investigation else entry.number
        run = (link("Run", entry.experiment, home, "run")
               if entry.number else '<span class="intro">Intro</span>')
        rows.append(f'<li><span class="number">{no:02d}</span>'
                    f'{link(title,entry.reading,home,"title")}{run}</li>')

    def group(start, stop, title):
        return f'<h3>{title}</h3><ol>{"".join(rows[start:stop])}</ol>'

    investigations = []
    for i, subtitle in enumerate((
        "Nine qubits, two bit flips",
        "Independent bit flips",
        "Coherent and stochastic noise",
        "Noisy measurements",
        "Toric code",
    ), 12):
        title = lessons[i].title.partition(". ")[2]
        investigations.append(
            f'<li><div><span class="field">{i-11:02d} / {subtitle}</span>'
            f'{link(title,lessons[i].reading,home,"title")}</div>'
            f'{link("Run",lessons[i].experiment,home,"run")}</li>'
        )
    body = f"""
<div class="hero"><div class="cover wrap">
<div class="lead"><p class="eyebrow">12 lessons &nbsp; / &nbsp; 5 investigations</p>
<h1>Can every check pass and the message still change?</h1>
<p>Follow a qubit from its first measurement to Shor’s nine-qubit code. Make a prediction by hand, then test it in a Python notebook in your browser.</p>
<div class="paths">{link("Start learning →",lessons[0].reading,home,"primary")}
<a class="secondary" href="#investigations">Explore investigations ↓</a></div></div>
<figure><a href="{lessons[16].reading}"><img src="torus.svg" alt="Two closed loops on a torus. The small blue loop contracts to a point. The orange loop winds around the hole."></a>
<figcaption><span>Two closed paths. Only one winds around the torus.</span>
{link("Investigation 5 →",lessons[16].reading,home)}</figcaption></figure>
</div></div>
<div class="contents wrap">
<section id="reading-together"><h2>Lessons</h2>
{group(0,4,"States, gates and measurements")}
{group(4,7,"Detecting and correcting bit flips")}
{group(7,12,"Phase, parity and Shor’s code")}</section>
<section id="investigations"><h2>Investigations</h2>
<ol>{''.join(investigations)}</ol>
<p class="note">Choose a title for the derivation, figures and data. Select <b>Run</b> to open the experiment. The first run downloads Python and may take a moment.</p>
</section></div>"""
    return shell("Interactive guide", home, body, repo)


def article(lesson, lessons, rendered, repo):
    current = lesson.reading
    kind = lesson.kind
    number = int(lesson.investigation[:2]) if lesson.investigation else lesson.number
    idx = "investigations" if lesson.investigation else "reading-together"
    label = f'{kind.capitalize()} {number:02d}'
    title = escape(lesson.title.partition(". ")[2])
    if not title:
        raise ValueError(f"Missing reading title for {lesson.source}")
    run = (link("Run experiment →", lesson.experiment, current, "primary")
           if lesson.number else link("Next lesson →", lessons[1].reading, current, "primary"))
    nav = []
    for step, word in ((-1, "Previous"), (1, "Next")):
        item = lessons.get(lesson.number + step)
        if item:
            name = f"{word} {item.kind}"
            nav.append(link("← " + name if step < 0 else name + " →", item.reading, current))
    if not lesson.number:
        nav.insert(0, link("← Lesson index", "index.html#reading-together", current))
    if lesson.number == max(lessons):
        nav.append(link("Investigation index →", "index.html#investigations", current))
    body = f"""<article class="reading">
<div class="utility">{link(label,"index.html#"+idx,current,"eyebrow")}{run}</div>
<h1>{title}</h1>
{rendered}
<nav class="pager" aria-label="Previous and next">{''.join(nav)}</nav>
</article>"""
    return shell(lesson.title, current, body, repo, math=True)
