import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium", app_title="Can we detect a flip without reading the data?")


@app.cell
def _():
    from math import sqrt
    import marimo as mo

    return mo, sqrt


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Lesson 5 · Can we detect a flip without reading the data?

    In Lesson 4 the receiver read every digit before taking a vote. Here
    the message can be a superposition. Could a third qubit tell us whether
    the two data wires agree while preserving the amplitudes on those wires?

    ### Where does each amplitude go?

    The message on wire 1 is $\alpha|0\rangle+\beta|1\rangle$ with amplitudes
    $\alpha$ and $\beta$. Wire 2 starts in $|0\rangle$. A CNOT from wire 1
    to wire 2 gives $\alpha|00\rangle+\beta|11\rangle$. The first digit is
    wire 1. In the clean state the two digits agree in each term.

    A bit flip ($X$) swaps 0 and 1 on the selected wire after encoding.
    Starting with the plus input, how would a flip on wire 1 change 00 and
    11? What if it happened on wire 2?
    """)
    return


@app.cell
def _(sqrt):
    inputs = {
        "Zero": (1, 0),
        "One": (0, 1),
        "Plus": (1 / sqrt(2), 1 / sqrt(2)),
        "Unequal with a minus sign": (sqrt(3) / 2, -0.5),
    }
    flips = {
        "None": (False, False),
        "Wire 1": (True, False),
        "Wire 2": (False, True),
        "Both wires": (True, True),
    }
    pairs = ("00", "01", "10", "11")
    return flips, inputs, pairs


@app.cell(hide_code=True)
def _(flips, inputs, mo):
    input_state = mo.ui.radio(list(inputs), value="Plus", label="Input state")
    error = mo.ui.radio(list(flips), value="None", label="Bit flip after encoding")
    mo.vstack([input_state, error])
    return error, input_state


@app.cell(hide_code=True)
def _(error, input_state, inputs, mo):
    _alpha, _beta = inputs[input_state.value]
    mo.md(f"""
    **Input amplitudes:** α = {_alpha:.3f}, β = {_beta:.3f} (rounded).
    **Selected flip:** {error.value}.

    ### What can the helper learn?

    A fresh helper starts in 0. Wire 1 controls a CNOT onto it, then wire 2
    controls another. Each data digit of 1 toggles the helper, so two
    matching digits leave it in 0. This comparison is a *parity check*.
    After the two gates we measure only the helper in the 0/1 basis.
    All gates and measurements are ideal.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    reveal = mo.ui.checkbox(label="Reveal the helper reading")
    reveal
    return (reveal,)


@app.cell
def _(pairs, sqrt):
    def encode(alpha, beta):
        # CNOT sends |00⟩ to |00⟩ and |10⟩ to |11⟩.
        return (alpha, 0, 0, beta)

    def flip_data(state, first, second):
        a00, a01, a10, a11 = state
        if first:
            a00, a01, a10, a11 = a10, a11, a00, a01
        if second:
            a00, a01, a10, a11 = a01, a00, a11, a10
        return (a00, a01, a10, a11)

    def check_parity(data):
        # branches[s] holds the four data amplitudes paired with helper |s⟩.
        branches = [[0] * 4, [0] * 4]
        for index, (pair, amplitude) in enumerate(zip(pairs, data)):
            helper = 0
            for digit in pair:
                if digit == "1":
                    helper = 1 - helper
            branches[helper][index] = amplitude
        probabilities = [sum(abs(a) ** 2 for a in branch) for branch in branches]
        # Each error pattern offered here puts all the weight in one branch.
        (reading,) = [s for s, chance in enumerate(probabilities) if chance > 0]
        after = tuple(a / sqrt(probabilities[reading]) for a in branches[reading])
        return probabilities, reading, after

    return check_parity, encode, flip_data


@app.cell(hide_code=True)
def _(
    check_parity, encode, error, flip_data, flips, input_state, inputs, mo, pairs, reveal
):
    _parts = []
    if reveal.value:
        _encoded = encode(*inputs[input_state.value])
        _damaged = flip_data(_encoded, *flips[error.value])
        _prob, _reading, _after = check_parity(_damaged)
        _parts.append(mo.md(
            f"**Helper reading: {_reading}** · "
            f"P(0) = {_prob[0]:.0%} · P(1) = {_prob[1]:.0%}"
        ))
        _parts.append(mo.md(
            "The digits disagree in every data term with a nonzero amplitude. "
            "This is **odd parity**. Either single flip gives this reading."
            if _reading else
            "The digits agree in every data term with a nonzero amplitude. "
            "This is **even parity**. The clean circuit and two flips give this reading."
        ))
        _rows = [
            "| Data pair | After encoding | After flips | After helper readout |",
            "| --- | ---: | ---: | ---: |",
        ]
        for _pair, _start, _before, _final in zip(pairs, _encoded, _damaged, _after):
            _rows.append(f"| {_pair} | {_start:.3f} | {_before:.3f} | {_final:.3f} |")
        _parts.extend([
            mo.md("\n".join(_rows)),
            mo.md(
                "The table shows the simulator's **data amplitudes**, rounded to three "
                "decimal places. The two right-hand columns agree because all occupied "
                "terms give the same helper reading. The receiver sees that single bit."
            ),
        ])
    else:
        _parts.append(mo.md("Do the occupied terms give the same helper bit?"))
    mo.vstack(_parts)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Which wire would we repair?

    **Unequal with a minus sign** prepares $(\sqrt{3}|0\rangle-|1\rangle)/2$.
    Where is the negative amplitude after a flip on wire 1? Where is it
    after a flip on wire 2? Given only the helper bit, what could go wrong
    if we always chose wire 1 for the repair?

    With **Both wires** flipped, compare the amplitudes to the clean run.
    What can we conclude from a helper reading of 0?
    [Spencer et al., §3.2, Fig. 3, p. 20](https://arxiv.org/pdf/2605.29137v1#page=20)
    · [Roffe, §3, Eq. (19) and Table 1, p. 7](https://arxiv.org/pdf/1907.11157v1#page=7)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    <nav aria-label="Lesson navigation">
        <a href="http://127.0.0.1:2721/" rel="prev" target="_self">Previous lesson (4)</a>
        <span aria-hidden="true"> · </span>
        <a href="http://127.0.0.1:2723/" rel="next" target="_self">Next lesson (6)</a>
    </nav>
    """)
    return


if __name__ == "__main__":
    app.run()
