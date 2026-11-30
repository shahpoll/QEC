import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium", app_title="Which wire should we flip back?")


@app.cell
def _():
    from math import sqrt
    import marimo as mo

    return mo, sqrt


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Lesson 6 · Which wire should we flip back?

    In Lesson 5 a flip on either data wire gave the same warning. With three
    data wires, two helpers can check two different pairs. What can we learn
    about an error from their readings?

    ### Which pairs disagree?

    Wire 1 holds $\alpha|0\rangle+\beta|1\rangle$, and wires 2 and 3 start
    in zero. A CNOT from wire 1 to wire 2, followed by one from wire 1 to
    wire 3, encodes the message as $\alpha|000\rangle+\beta|111\rangle$.
    Wire 1 is the leftmost digit. The message amplitudes are $\alpha$ and $\beta$.

    Each helper starts in 0. Each wire in its pair controls one CNOT onto
    that helper. A 0/1 readout after both gates gives **0 for agreement**
    and **1 for disagreement**. We write the readings for **(1, 2), then
    (2, 3)**. This two-bit record is the *syndrome*. All gates and measurements
    are ideal. The chosen error happens after encoding and before the checks.

    The initial **Plus** and **No error** settings give two agreeing pairs.
    Under **X on 2**, the middle digit flips in both 000 and 111. Which
    helpers would now report disagreement?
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
    x_errors = {
        "No error": (),
        "X on 1": (1,),
        "X on 2": (2,),
        "X on 3": (3,),
        "X on 1 and 2": (1, 2),
        "X on 1 and 3": (1, 3),
        "X on 2 and 3": (2, 3),
        "X on all three": (1, 2, 3),
    }
    words = tuple(f"{i:03b}" for i in range(8))
    return inputs, words, x_errors


@app.cell(hide_code=True)
def _(inputs, mo, x_errors):
    input_state = mo.ui.radio(list(inputs), value="Plus", label="Input state")
    error = mo.ui.dropdown(
        [*x_errors, "Z on 1"], value="No error", allow_select_none=False,
        label="Error after encoding",
    )
    reveal = mo.ui.checkbox(label="Reveal syndrome and recovery")
    mo.vstack([input_state, error, reveal])
    return error, input_state, reveal


@app.cell
def _(words, x_errors):
    def encode(alpha, beta):
        return (alpha, 0, 0, 0, 0, 0, 0, beta)

    def flip_wire(state, wire):
        # Flipping one binary digit exchanges the amplitudes of two basis words.
        digit = wire - 1
        result = [0] * 8
        for word, amplitude in zip(words, state):
            flipped_bit = "1" if word[digit] == "0" else "0"
            new_word = word[:digit] + flipped_bit + word[digit + 1:]
            result[int(new_word, 2)] = amplitude
        return tuple(result)

    def apply_error(state, error_name):
        if error_name == "Z on 1":
            return tuple(-a if word[0] == "1" else a for word, a in zip(words, state))
        for wire in x_errors[error_name]:
            state = flip_wire(state, wire)
        return state

    return apply_error, encode, flip_wire


@app.cell
def _(flip_wire, sqrt, words):
    recovery_wire = {"00": None, "10": 1, "11": 2, "01": 3}

    def check_and_recover(data):
        chances = dict.fromkeys(recovery_wire, 0.0)
        for word, amplitude in zip(words, data):
            first = int(word[0] != word[1])
            second = int(word[1] != word[2])
            chances[f"{first}{second}"] += abs(amplitude) ** 2
        # Every offered error gives a definite syndrome for the encoded data.
        (syndrome,) = [bits for bits, chance in chances.items() if chance > 0]
        wire = recovery_wire[syndrome]
        recovered = data if wire is None else flip_wire(data, wire)
        return syndrome, wire, recovered

    def plus_basis_readout(recovered):
        # After recovery only 000 and 111 can be occupied. Undoing the encoder
        # maps those to 000 and 100, so wire 1 carries these two amplitudes.
        a, b = recovered[0], recovered[7]
        return abs((a + b) / sqrt(2)) ** 2, abs((a - b) / sqrt(2)) ** 2

    return check_and_recover, plus_basis_readout


@app.cell(hide_code=True)
def _(
    apply_error, check_and_recover, encode, error, input_state, inputs,
    mo, plus_basis_readout, reveal, words,
):
    _alpha, _beta = inputs[input_state.value]
    _parts = [mo.md(f"**Input amplitudes:** α = {_alpha:.3f}, β = {_beta:.3f} (rounded).")]
    if reveal.value:
        _encoded = encode(_alpha, _beta)
        _damaged = apply_error(_encoded, error.value)
        _syndrome, _wire, _recovered = check_and_recover(_damaged)
        _action = "leave the wires as they are" if _wire is None else f"X on wire {_wire}"
        _parts.append(mo.md(
            f"**Syndrome: {_syndrome}** · **Recovery: {_action}**\n\n"
            f"Pair (1, 2) gives {_syndrome[0]}. Pair (2, 3) gives {_syndrome[1]}. "
            "Every term with a nonzero amplitude gives this same ordered pair. "
            "Measuring the helpers therefore preserves the relative amplitudes. "
            "The receiver chooses a gate using only these two bits."
        ))
        _rows = [
            "| Data word | Encoded | After error | After recovery |",
            "| --- | ---: | ---: | ---: |",
        ]
        for _word, _a, _b, _c in zip(words, _encoded, _damaged, _recovered):
            _rows.append(f"| {_word} | {_a:.3f} | {_b:.3f} | {_c:.3f} |")
        _parts.extend([
            mo.md("**Simulator amplitudes.** Each column gives the amplitudes at one stage of the circuit."),
            mo.md("\n".join(_rows)),
        ])
        _p_plus, _p_minus = plus_basis_readout(_recovered)
        _parts.append(mo.md(
            "### Plus-basis readout\n\n"
            "For a separate test of the recovered message, we undo the encoder, "
            "apply H to wire 1, and measure that wire in 0/1. Detector 0 labels "
            "the decoded plus state and detector 1 labels minus.\n\n"
            f"**P(+) = {_p_plus:.1%}** · **P(−) = {_p_minus:.1%}**"
        ))
    mo.vstack(_parts)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### When could the helpers give the same answer twice?

    **One flip or two?** For **Zero**, compare **X on 3** with **X on 1 and 2**.
    Both runs lead the receiver to wire 3. Which final amplitude tells us
    whether the repair restored 000? Why might **Plus** hide the mistake?

    **Did the relative sign survive?** A phase flip $Z$ changes the sign of
    the term with a 1 on that wire. For **Plus**, how do **No error** and
    **Z on 1** compare? Which measurement can distinguish the two results
    even if both helpers report agreement?

    Roffe uses the neighboring pairs in this notebook. Devitt, Munro and
    Nemoto use (1, 2) and (1, 3). For a flip on wire 1 their second pair also
    disagrees, so their table gives 11 where ours gives 10.
    [Roffe, §3.1, Fig. 3 and Table 2, p. 9](https://arxiv.org/pdf/1907.11157v1#page=9)
    · [Devitt et al., §IV, Fig. 3 and Table I, p. 8](https://arxiv.org/pdf/0905.2794v4#page=8)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    <nav aria-label="Lesson navigation">
        <a href="http://127.0.0.1:2722/" rel="prev" target="_self">Previous lesson (5)</a>
        <span aria-hidden="true"> · </span>
        <a href="http://127.0.0.1:2724/" rel="next" target="_self">Next lesson (7)</a>
    </nav>
    """)
    return


if __name__ == "__main__":
    app.run()
