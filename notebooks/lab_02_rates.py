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
def _(bit_flips, counts, mo, percent, reveal):
    p = percent.value / 100
    by_blocks = bit_flips.rate(p)
    by_patterns = bit_flips.weighted_rate(p, counts)
    if reveal.value:
        _labels = [("Bare", p, "#b44c33"), ("Encoded", by_patterns, "#00847e")]
        _bars = "".join(
            f'<div style="display:grid;grid-template-columns:5em 1fr 7em;align-items:center;gap:.6em;margin:1em 0">'
            f'<b>{name}</b><div style="background:#8793a326;border-radius:4px">'
            f'<div style="background:{color};height:1em;width:{200*rate:.6f}%;border-radius:4px"></div>'
            f'</div><span>{rate:.5%}</span></div>'
            for name, rate, color in _labels
        )
        _verdict = ("The routes tie." if abs(by_patterns - p) < 1e-12 else
                    "Encoding reduces the risk." if by_patterns < p else "The bare wire has lower risk.")
        _panel = mo.vstack([
            mo.md("### Probability of detector 1 · scale from 0 to 50%"),
            mo.Html(_bars),
            mo.md(f"""
            **{_verdict}** Counting odd numbers of affected blocks gives **{by_blocks:.8%}**.
            Summing the weights of all 512 patterns gives **{by_patterns:.8%}**.

            Try 13.5% and 14%. Which route wins at each setting? The reading shows how to find the crossing more precisely.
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
    [Roffe, §4.6, Eqs. (43)–(44), p. 15](https://arxiv.org/pdf/1907.11157v1#page=15)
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
