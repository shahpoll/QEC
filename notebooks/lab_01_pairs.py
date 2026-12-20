import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium", app_title="Can every check pass after a bad repair?")


@app.cell
def _():
    import marimo as mo
    import bit_flips

    return bit_flips, mo


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Investigation 1 · Can every check pass after a bad repair?

    Encode one message on wires **1 to 3, 4 to 6, 7 to 9**. Start clean. Add $X$ flips
    after encoding and keep every check ideal. For each block compare left
    with middle, then middle with right. The final two bits compare block
    signs. A 1 means disagreement.

    **Predict first.** Compare wires 1 and 2 with wires 1 and 4. What will
    the eight bits say after repair? For a plus input we undo the encoder,
    apply $H$ and measure 0/1. For zero we omit $H$. Both clean inputs
    should give detector 0.
    """)
    return


@app.cell
def _(bit_flips, mo):
    from itertools import combinations as _combinations

    _cases = {"Clean": (), "Wire 1 only": (1,)}
    _cases.update({f"Wires {a} and {b}": (a, b) for a, b in _combinations(bit_flips.WIRES, 2)})
    pattern = mo.ui.dropdown(_cases, value="Clean", allow_select_none=False, label="Apply X")
    probe = mo.ui.radio(["Plus", "Zero"], value="Plus", inline=True, label="Input state")
    reveal = mo.ui.checkbox(label="Reveal checks and final detector")
    mo.vstack([pattern, probe, reveal])
    return pattern, probe, reveal


@app.cell(hide_code=True)
def _(bit_flips, mo, pattern, probe, reveal):
    def blocks(wires):
        return "   ".join(" ".join(f"[{w}]" if w in wires else f" {w} " for w in block)
                          for block in ((1, 2, 3), (4, 5, 6), (7, 8, 9)))

    def pairs(bits):
        return " ".join(bits[i:i+2] for i in range(0, 8, 2))

    _message = bit_flips.PLUS if probe.value == "Plus" else bit_flips.ZERO
    result = bit_flips.trial(pattern.value, _message)
    detector = result.p_x_minus if probe.value == "Plus" else result.p_z_minus
    if reveal.value:
        _residual = set(pattern.value) ^ set(result.correction)
        _panel = mo.md(f"""
        Brackets mark wires carrying an $X$ in each row.

        ~~~text
        Applied    {blocks(pattern.value)}
        Repair     {blocks(result.correction)}
        Remaining  {blocks(_residual)}
        ~~~

        | Before repair | After repair | Fidelity | P(detector 1) |
        | --- | --- | ---: | ---: |
        | `{pairs(result.syndrome)}` | `{pairs(result.after)}` | {result.fidelity:.6f} | {detector:.2%} |

        **{("A full block remains flipped. Its two signs respond differently." if _residual else "The repair cancels each applied flip.")}**
        Try the same placement with the other input. Which preparation can hide a sign change?
        """)
    else:
        _panel = mo.md("A block reading 10, 11 or 01 calls for a flip on its left, middle or right wire. Try that rule by hand.")
    _panel
    return detector, result


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    We score a known message only after choosing the repair from the syndrome.
    The fidelity is the squared overlap with the original encoded state.
    [Roffe, §4.6, Eq. (43) and Table 4, pp. 15 and 16](https://arxiv.org/pdf/1907.11157v1#page=15)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    <nav aria-label="Lesson navigation">

        <a href="http://127.0.0.1:2730/" rel="next" target="_self">Next investigation (2)</a>
    </nav>
    """)
    return


if __name__ == "__main__":
    app.run()
