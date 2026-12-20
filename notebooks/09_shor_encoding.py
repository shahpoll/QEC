import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium", app_title="How does one qubit fit into nine wires?")


@app.cell
def _():
    from itertools import product
    from math import sqrt

    import marimo as mo
    import shor_code

    return mo, product, shor_code, sqrt


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Lesson 9 · How does one qubit fit into nine wires?

    Can a nine-wire encoder carry the relative sign that distinguishes a plus
    input from a minus input? The message starts on wire 1, with eight other
    wires in zero. Every gate and the channel are ideal.

    First, CNOTs from wire 1 to wires 4 and 7, followed by a Hadamard on
    each of those three wires, give the phase-flip encoding from Lesson 7.
    Each of the three wires now **leads** a block, acting as the control of
    two CNOTs within it.

    | | Block 1 | Block 2 | Block 3 |
    | --- | --- | --- | --- |
    | Wires | 1, 2, 3 | 4, 5, 6 | 7, 8, 9 |
    | Leader → targets | 1 → 2 and 3 | 4 → 5 and 6 | 7 → 8 and 9 |

    Logical zero and logical one need orthogonal states, meaning a suitable
    measurement could distinguish them with certainty. A plus leader gives
    the block state $G_+=(|000\rangle+|111\rangle)/\sqrt{2}$.
    For a minus leader the sign changes, giving $G_-=(|000\rangle-|111\rangle)/\sqrt{2}$.
    What happens to the amplitude for nine zeros when the original message
    changes from plus to minus?
    """)
    return


@app.cell
def _(sqrt):
    inputs = {
        "Zero": (1, 0),
        "One": (0, 1),
        "Plus": (1 / sqrt(2), 1 / sqrt(2)),
        "Minus": (1 / sqrt(2), -1 / sqrt(2)),
    }
    return (inputs,)


@app.cell(hide_code=True)
def _(inputs, mo):
    input_state = mo.ui.radio(list(inputs), value="Zero", label="Input state", inline=True)
    show_words = mo.ui.checkbox(label="Reveal encoded amplitudes")
    mo.vstack([input_state, show_words])
    return input_state, show_words


@app.cell
def _(input_state, inputs, shor_code):
    alpha, beta = inputs[input_state.value]
    encoded = shor_code.encode(alpha, beta)
    return alpha, beta, encoded


@app.cell(hide_code=True)
def _(alpha, beta, encoded, mo, product, show_words):
    mo.stop(not show_words.value)
    _rows = [
        "| Block 1 | Block 2 | Block 3 | Encoded amplitude |",
        "| --- | --- | --- | ---: |",
    ]
    for _blocks in product(("000", "111"), repeat=3):
        _word = "".join(_blocks)
        _amplitude = encoded[int(_word, 2)].real
        _rows.append("| " + " | ".join(_blocks) + f" | {_amplitude:.3f} |")
    mo.vstack([
        mo.md(
            r"The encoded state is $\alpha\,G_+G_+G_+ + \beta\,G_-G_-G_-$."
            f" For this input, **α = {alpha:.3f}** and **β = {beta:.3f}**."
            " Each term extends across all three blocks."
        ),
        mo.md("\n".join(_rows)),
        mo.md(
            "The table shows all eight combinations of 000 and 111 blocks, with "
            "amplitudes rounded to three decimals. Every other nine-bit word has "
            "zero amplitude. In the first row the two logical terms add for **Plus** "
            "and cancel for **Minus**."
        ),
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    basis = mo.ui.radio(["Z", "X"], value="X", inline=True, label="Decoded readout basis")
    show_decoded = mo.ui.checkbox(label="Reveal decoded readout")
    mo.vstack([
        mo.md(r"""
        ### Which measurement reads the sign?

        Reversing the gate order undoes the encoder. We can then measure
        wire 1 directly (Z basis) or apply $H$ before the detector (X basis).
        Which choice distinguishes a plus input from a minus input on a single run?
        """),
        basis, show_decoded,
    ])
    return basis, show_decoded


@app.cell(hide_code=True)
def _(basis, encoded, mo, shor_code, show_decoded):
    mo.stop(not show_decoded.value)
    _p0, _p1 = shor_code.decoded_readout(encoded, basis.value)
    _decoded = shor_code.decode(encoded)
    # With the eight other wires zero, only words 000000000 and 100000000 occur.
    _rest_zero = abs(_decoded[0]) ** 2 + abs(_decoded[256]) ** 2
    mo.md(
        f"**Decoded wire 1 in the {basis.value} basis**\n\n"
        f"**P(0) = {_p0:.1%}** · **P(1) = {_p1:.1%}**\n\n"
        f"The probability that wires 2 to 9 return to zero is **{_rest_zero:.1%}**. "
        "Each readout assumes a fresh preparation."
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Where did the minus sign go?

    How would the expression for the encoded minus input change if the
    encoder made three independent copies? Which combinations of block
    signs would appear in that product? The circuit here produces only
    the all-plus and all-minus block combinations.
    [Roffe, §4.6, Eqs. (41) to (43), p. 15](https://arxiv.org/pdf/1907.11157v1#page=15)
    · [Spencer et al., §3.3, Fig. 4 and Eqs. (3.24) to (3.25), pp. 22 to 23](https://arxiv.org/pdf/2605.29137v1#page=22)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    <nav aria-label="Lesson navigation">
        <a href="http://127.0.0.1:2725/" rel="prev" target="_self">Previous lesson (8)</a>
        <span aria-hidden="true"> · </span>
        <a href="http://127.0.0.1:2727/" rel="next" target="_self">Next lesson (10)</a>
    </nav>
    """)
    return


if __name__ == "__main__":
    app.run()
