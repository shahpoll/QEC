import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium", app_title="Which paths leave a logical error?")


@app.cell
def _():
    import marimo as mo
    import lattice

    return lattice, mo


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Investigation 5 · Which paths leave a logical error?

    Draw a 3 × 3 grid with opposite sides joined. A qubit lives on each
    edge. Start in the toric code, with every check positive. Apply $Z$ to
    the chosen edges. A vertex with an odd number of those edges gives a
    negative $X$ check. The receiver sees just these vertices and repairs
    along a shortest set of edges with the same endpoints.

    **Predict first.** Compare one edge, a detour around a square and the
    other way around the row. Will the shortest repair always preserve
    the stored state?
    """)
    return


@app.cell
def _(lattice, mo):
    path = mo.ui.dropdown(list(lattice.EXAMPLES), value="Clean lattice",
                          allow_select_none=False, label="Path of phase flips")
    reveal = mo.ui.checkbox(label="Reveal endpoints and repair")
    mo.vstack([path, reveal])
    return (path, reveal)


@app.cell(hide_code=True)
def _(lattice, mo):
    def diagram(edges, vertices, title, color):
        # Draw seam edges in two pieces. The far ends of each row or column meet.
        summary = f"{title}. Edges " + (", ".join(edges) or "none") + "."
        if vertices:
            summary += " Negative checks at " + ", ".join(map(str, vertices)) + "."
        heading = title.replace(" Z", ' <tspan font-style="italic">Z</tspan>')
        parts = [
            '<svg viewBox="0 0 258 271" width="100%" role="img" '
            f'aria-label="{summary}" xmlns="http://www.w3.org/2000/svg" '
            'font-family="STIX Two Text, Times New Roman, serif" text-anchor="middle">',
            f'<title>{summary}</title>',
            '<rect width="258" height="271" fill="white"/>',
            f'<text x="129" y="24" fill="#192a38" font-size="20">{heading}</text>',
        ]
        for edge in lattice.EDGES:
            (x, y), _end = lattice.endpoints(edge)
            left, top = 59 + x * 70, 75 + y * 70
            if edge[0] == "h":
                d = f"M{left} {top}h70" if x < 2 else f"M{left} {top}h37 M59 {top}h-37"
            else:
                d = f"M{left} {top}v70" if y < 2 else f"M{left} {top}v37 M{left} 75v-37"
            ink, width = (color, 6) if edge in edges else ("#94a6b2", 1.5)
            parts.append(f'<path d="{d}" stroke="{ink}" stroke-width="{width}" stroke-linecap="round"/>')
        for x, y in lattice.VERTICES:
            cx, cy = 59 + 70 * x, 75 + 70 * y
            if (x, y) in vertices:
                shape = (f'<polygon points="{cx},{cy-24} {cx+24},{cy} {cx},{cy+24} {cx-24},{cy}" '
                         'fill="#b64725" stroke="white" stroke-width="2"/>')
                text = "white"
            else:
                shape = (f'<circle cx="{cx}" cy="{cy}" r="15" fill="white" '
                         'stroke="#192a38" stroke-width="1.6"/>')
                text = "#192a38"
            parts.extend([
                shape,
                f'<text x="{cx}" y="{cy + 5}" font-size="16" fill="{text}">{x},{y}</text>',
            ])
        parts.append("</svg>")
        return mo.Html('<div style="flex:1 1 185px;max-width:300px">' + "".join(parts) + "</div>")

    return (diagram,)


@app.cell(hide_code=True)
def _(diagram, lattice, mo, path, reveal):
    errors = lattice.EXAMPLES[path.value]
    result = lattice.analyze(errors)
    _defects = result["syndrome"] if reveal.value else ()
    _views = [diagram(errors, _defects, "Applied Z", "#b64725")]
    if reveal.value:
        _views.extend([
            diagram(result["correction"], _defects, "Repair", "#175b91"),
            diagram(result["residual"], (), "Edges left", "#192a38"),
        ])
        _outcome = ("A nontrivial logical Z remains." if result["logical"] else
                    "The remaining operation preserves every encoded state.")
        _text = mo.md(f"""
        - **Negative vertices** · {", ".join(map(str, _defects)) or "none"}
        - **Repair edges** · {", ".join(result["correction"]) or "none"}
        - **Winding parities (x, y)** · {result["winding"]}

        All final checks pass. **{_outcome}**
        """)
    else:
        _text = mo.md("Which vertices will report a negative sign?")
    mo.vstack([
        mo.md("Each vertex shows its coordinates $(x,y)$. Opposite edge stubs join across "
              "the boundary. Diamonds mark negative checks after you reveal the readings."),
        mo.hstack(_views, wrap=True, justify="start"),
        _text,
    ])
    return errors, result


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Winding parities count crossings of the two seams modulo two after
    repair. Every square has zero winding. Can a closed row do the same?
    [Kitaev, §1, Eqs. (1) and (2)](https://arxiv.org/pdf/quant-ph/9707021v1#page=2)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    <nav aria-label="Lesson navigation">
        <a href="http://127.0.0.1:2732/" rel="prev" target="_self">Previous investigation (4)</a>
    </nav>
    """)
    return


if __name__ == "__main__":
    app.run()
