import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium", app_title="Can the same records hide different noise?")


@app.cell
def _():
    import marimo as mo
    import coherence

    return coherence, mo


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Investigation 3 · Can the same records hide different noise?

    Encode plus on nine wires. Disturb only wires 1, 2 and 3 after encoding.
    In one experiment rotate each by the same fixed angle about $X$.
    In the other flip each independently with probability
    $p=\sin^2(\theta/2)$. Use the eight ideal checks and the same recovery
    in both experiments. At zero angle all checks pass and the decoded
    message gives $X=+1$.

    Measure $X$ with $H$ then 0/1. On a fresh copy, measure $Y$ with
    $S^\dagger$ then $H$ then 0/1. Detector 0 gives the positive outcome.
    **Predict first.** Which readings might change when you reverse the angle?
    """)
    return


@app.cell
def _(mo):
    angle = mo.ui.slider(-180, 180, step=1, value=0, show_value=True, include_input=True,
                         label="Rotation angle in degrees")
    reveal = mo.ui.checkbox(label="Compare the two noise models")
    mo.vstack([angle, reveal])
    return angle, reveal


@app.cell(hide_code=True)
def _(angle, coherence, mo, reveal):
    rotation, flips = coherence.compare(angle.value)
    if reveal.value:
        _table = [
            f"Chance of reading 1 on a separate wire prepared in zero, in either model **{coherence.flip_probability(angle.value):.4%}**",
            "",
            "| Measurement | Fixed rotation | Random flips |",
            "| --- | ---: | ---: |",
        ]
        for _bits in coherence.SYNDROMES:
            _table.append(f"| `{_bits}` | {rotation.syndromes[_bits]:.6f} | {flips.syndromes[_bits]:.6f} |")
        _table += [
            f"| P(X = −1) | {rotation.p_x_minus:.6f} | {flips.p_x_minus:.6f} |",
            f"| **P(Y = +1)** | **{rotation.p_y_plus:.6f}** | **{flips.p_y_plus:.6f}** |",
            "",
            "Compare +60° with −60°. Can the helper readings alone reveal the sign?",
        ]
        _panel = mo.md("\n".join(_table))
    else:
        _panel = mo.md("Try a 60° rotation. Which error patterns share a record with a single flip on wire 1?")
    _panel
    return flips, rotation


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    All probabilities include every possible syndrome, with each recovered
    branch weighted by its probability. The rotation sign stays fixed across trials.
    [Huang, Doherty and Flammia, §III, Eqs. (15) to (21)](https://arxiv.org/pdf/1805.08227v2#page=6)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    <nav aria-label="Lesson navigation">
        <a href="http://127.0.0.1:2730/" rel="prev" target="_self">Previous investigation (2)</a>
        <span aria-hidden="true"> · </span>
        <a href="http://127.0.0.1:2732/" rel="next" target="_self">Next investigation (4)</a>
    </nav>
    """)
    return


if __name__ == "__main__":
    app.run()
