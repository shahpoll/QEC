import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium", app_title="When does encoding help?")


@app.cell
def _():
    import marimo as mo
    import bit_flips

    return bit_flips, mo


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Investigation 2 · When does encoding help?

    Prepare $|{+i}\rangle=(|0\rangle+i|1\rangle)/\sqrt2$ on each trial.
    Use a bare wire or Shor's nine-wire code. With no noise both give
    $Y=+1$. After storage and any ideal recovery and decoding, apply
    $S^\dagger$ (multiply the 1 amplitude by $-i$), then $H$, then read 0/1.
    Detector 1 means $Y=-1$.

    Each wire flips independently with probability $p$. A bare $X$ and
    a logical $Z$ both change this input to the opposite $Y$ state.
    **Predict first.** Compare 1%, 10% and 20%. Which route wins?
    """)
    return


@app.cell
def _(bit_flips):
    counts = bit_flips.by_weight()
    return (counts,)


@app.cell
def _(mo):
    percent = mo.ui.slider(0, 50, step=0.5, value=0, show_value=True, include_input=True,
                           label="Flip probability per wire (%)")
    reveal = mo.ui.checkbox(label="Compare the two routes")
    mo.vstack([percent, reveal])
    return percent, reveal


@app.cell(hide_code=True)
def _(bit_flips, mo):
    def probability_plot(p, encoded):
        """Draw both model predictions and the two outcomes at the selected p."""
        ink, blue, red = "#192a38", "#175b91", "#b64725"
        left, top, width, height = 66, 49, 480, 294
        bottom, right = top + height, left + width

        def x(probability):
            return left + 2 * width * probability

        def y(probability):
            return bottom - 2 * height * probability

        def bare_marker(cx, cy):
            return (f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="7.5" fill="white" '
                    f'stroke="{red}" stroke-width="2.8"/>')

        def shor_marker(cx, cy):
            return (f'<path d="M{cx:.2f} {cy:.2f}m0 -6l6 6 -6 6 -6 -6Z" '
                    f'fill="{blue}" stroke="white" stroke-width="1.2"/>')

        summary = (f"At a flip probability of {p:.1%}, detector 1 has probability "
                   f"{p:.5%} on the bare wire and {encoded:.5%} with Shor recovery.")
        parts = [
            '<svg xmlns="http://www.w3.org/2000/svg" role="img" viewBox="0 0 570 410" '
            f'width="100%" aria-label="{summary}" font-family="STIX Two Text, Times New Roman, serif" '
            f'font-size="18" fill="{ink}">',
            '<title>Wrong Y outcome after one storage interval</title>',
            f'<desc>{summary} The open circle and solid diamond follow the slider.</desc>',
            '<rect width="570" height="410" fill="white"/>',
            f'<path d="M86 22h52" stroke="{red}" stroke-dasharray="7 5" stroke-width="2.4"/>',
            bare_marker(112, 22),
            '<text x="148" y="28">Bare wire</text>',
            f'<path d="M325 22h52" stroke="{blue}" stroke-width="2.8"/>',
            shor_marker(351, 22),
            '<text x="387" y="28">Shor code</text>',
        ]
        for tick in range(0, 51, 10):
            tx, ty = x(tick / 100), y(tick / 100)
            if 0 < tick < 50:
                parts.append(f'<path d="M{tx} {top}v{height} M{left} {ty}h{width}" '
                             'stroke="#dce4e9" fill="none"/>')
            parts.extend([
                f'<path d="M{tx} {bottom}v6 M{left} {ty}h-6" stroke="{ink}" stroke-width="1.4"/>',
                f'<text x="{tx}" y="{bottom + 25}" text-anchor="middle">{tick}</text>',
                f'<text x="{left - 12}" y="{ty + 6}" text-anchor="end">{tick}</text>',
            ])
        # Two hundred equal intervals include every half-percent slider setting.
        curve = " ".join(f"{x(i/400):.2f},{y(bit_flips.rate(i/400)):.2f}" for i in range(201))
        cross = bit_flips.crossing()
        parts.extend([
            f'<rect x="{left}" y="{top}" width="{width}" height="{height}" '
            f'fill="none" stroke="{ink}" stroke-width="1.3"/>',
            '<text x="306" y="398" font-size="20" text-anchor="middle">'
            'Flip probability per wire, <tspan font-style="italic">p</tspan> (%)</text>',
            '<text transform="translate(20 196) rotate(-90)" font-size="20" text-anchor="middle">'
            'Probability of <tspan font-style="italic">Y</tspan> = −1 (%)</text>',
            f'<path d="M{x(p):.2f} {top}V{bottom}" stroke="#637580" '
            'stroke-width="1.5" stroke-dasharray="3 4"/>',
            f'<path d="M{left} {bottom}L{right} {top}" stroke="{red}" '
            'stroke-width="2.5" stroke-dasharray="8 5"/>',
            f'<polyline points="{curve}" fill="none" stroke="{blue}" stroke-width="2.8"/>',
            f'<path d="M{x(cross)+5:.2f} {y(cross)+5:.2f}L240 301H259" '
            f'stroke="{ink}" stroke-width="1.3" fill="none"/>',
            '<text x="268" y="307" stroke="white" stroke-width="5" paint-order="stroke">'
            f'Equal risk at <tspan font-style="italic">p</tspan> ≈ {cross:.3%}</text>',
            bare_marker(x(p), y(p)),
            shor_marker(x(p), y(encoded)),
            '</svg>',
        ])
        return mo.Html('<div style="width:100%;max-width:570px;margin:auto">' + "".join(parts) + "</div>")

    return (probability_plot,)


@app.cell(hide_code=True)
def _(bit_flips, counts, mo, percent, probability_plot, reveal):
    p = percent.value / 100
    by_blocks = bit_flips.rate(p)
    by_patterns = bit_flips.weighted_rate(p, counts)
    if reveal.value:
        _verdict = ("The routes tie." if abs(by_patterns - p) < 1e-12 else
                    "Encoding reduces the risk." if by_patterns < p else "The bare wire has lower risk.")
        _panel = mo.vstack([
            mo.md(f"**{_verdict}** Detector 1 has probability **{p:.5%}** on the bare wire "
                  f"and **{by_patterns:.5%}** after Shor recovery."),
            probability_plot(p, by_patterns),
            mo.md(f"""
            Counting odd numbers of affected blocks gives **{by_blocks:.8%}**.
            Summing the weights of all 512 patterns gives **{by_patterns:.8%}**.

            Try 13.5% and 14%. Which route wins at each setting?
            """)
        ])
    else:
        _panel = mo.md("Count the chance of two or three flips in one block first. What if two blocks each reverse the sign?")
    _panel
    return by_blocks, by_patterns, p


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    These probabilities assume one storage interval and perfect checks.
    Which assumption would fail if gates could also cause errors?
    [Roffe, §4.6, Eqs. (43) and (44), p. 15](https://arxiv.org/pdf/1907.11157v1#page=15)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    <nav aria-label="Lesson navigation">
        <a href="http://127.0.0.1:2729/" rel="prev" target="_self">Previous investigation (1)</a>
        <span aria-hidden="true"> · </span>
        <a href="http://127.0.0.1:2731/" rel="next" target="_self">Next investigation (3)</a>
    </nav>
    """)
    return


if __name__ == "__main__":
    app.run()
