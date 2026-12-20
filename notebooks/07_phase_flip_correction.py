import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium", app_title="How can two helpers see a phase flip?")


@app.cell
def _():
    from itertools import product
    from math import sqrt
    import marimo as mo

    return mo, product, sqrt


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Lesson 7 · How can two helpers see a phase flip?

    A phase flip passed both checks in Lesson 6. This time we encode the
    qubit in the same way and then apply a Hadamard ($H$) to each data wire.
    The resulting state is
    $\alpha|+++\rangle+\beta|---\rangle$. Wire 1 is on the left.
    Each sign inside a ket names a wire's basis state. The number in
    front gives the amplitude of the whole string.

    The first helper compares wires **1 and 2** and the second compares
    **2 and 3**. Each reports 0 for agreement and 1 for disagreement.
    Their ordered readings form the *syndrome*. With **No error**, the
    signs match in both terms and both helpers read 0. A phase flip ($Z$)
    exchanges $|+\rangle$ and $|-\rangle$ on one wire. With **Plus** and
    **Z on 2**, which neighboring pairs now disagree?
    """)
    return


@app.cell
def _(product, sqrt):
    inputs = {
        "Zero": (1, 0),
        "One": (0, 1),
        "Plus": (1 / sqrt(2), 1 / sqrt(2)),
        "Unequal with a minus sign": (sqrt(3) / 2, -0.5),
    }
    z_errors = {"No error": None, "Z on 1": 1, "Z on 2": 2, "Z on 3": 3}
    sign_words = tuple("".join(signs) for signs in product("+-", repeat=3))
    return inputs, sign_words, z_errors


@app.cell(hide_code=True)
def _(inputs, mo, z_errors):
    input_state = mo.ui.radio(list(inputs), value="Plus", label="Input state")
    error = mo.ui.dropdown(
        [*z_errors, "X on 1"], value="No error", allow_select_none=False,
        label="Error after encoding",
    )
    reveal = mo.ui.checkbox(label="Reveal syndrome and recovery")
    mo.vstack([input_state, error, reveal])
    return error, input_state, reveal


@app.cell
def _(sign_words, z_errors):
    def encode(alpha, beta):
        state = dict.fromkeys(sign_words, 0)
        state["+++"] = alpha
        state["---"] = beta
        return state

    def apply_z(state, wire):
        if wire is None:
            return state.copy()
        index = wire - 1
        result = {}
        for word, amplitude in state.items():
            opposite = "-" if word[index] == "+" else "+"
            new_word = word[:index] + opposite + word[index + 1:]
            result[new_word] = amplitude
        return result

    def apply_error(state, error_name):
        if error_name == "X on 1":
            # X|+> = |+> and X|-> = -|->.
            return {word: a if word[0] == "+" else -a for word, a in state.items()}
        return apply_z(state, z_errors[error_name])

    return apply_error, apply_z, encode


@app.cell
def _(apply_z, sqrt):
    def measure_syndrome(data):
        chances = {"00": 0.0, "10": 0.0, "11": 0.0, "01": 0.0}
        for word, amplitude in data.items():
            first = int(word[0] != word[1])
            second = int(word[1] != word[2])
            chances[f"{first}{second}"] += abs(amplitude) ** 2
        # For these preparations and errors every occupied word agrees on the reading.
        (reading,) = [bits for bits, chance in chances.items() if chance > 0]
        return reading

    def recover(data, syndrome):
        wire = {"00": None, "10": 1, "11": 2, "01": 3}[syndrome]
        return wire, apply_z(data, wire)

    def decoded_readout(data):
        a, b = data["+++"], data["---"]
        return abs((a + b) / sqrt(2)) ** 2, abs((a - b) / sqrt(2)) ** 2

    return decoded_readout, measure_syndrome, recover


@app.cell(hide_code=True)
def _(
    apply_error, decoded_readout, encode, error, input_state, inputs,
    measure_syndrome, mo, recover, reveal, sign_words,
):
    _a, _b = inputs[input_state.value]
    _parts = [mo.md(f"**Input amplitudes:** α = {_a:.3f}, β = {_b:.3f} (rounded).")]
    if reveal.value:
        _encoded = encode(_a, _b)
        _damaged = apply_error(_encoded, error.value)
        _reading = measure_syndrome(_damaged)
        _wire, _restored = recover(_damaged, _reading)
        _action = "leave the wires as they are" if _wire is None else f"Z on wire {_wire}"
        _parts.append(mo.md(
            f"**Syndrome: {_reading}** · **Recovery: {_action}**\n\n"
            f"Helper (1, 2) reads {_reading[0]}. Helper (2, 3) reads {_reading[1]}. "
            "Each sign string with nonzero amplitude gives these same two readings."
        ))
        _rows = [
            "| Sign word | Encoded | After error | After recovery |",
            "| --- | ---: | ---: | ---: |",
        ]
        for _word in sign_words:
            _rows.append(
                f"| <code>{_word}</code> | {_encoded[_word]:.3f} | "
                f"{_damaged[_word]:.3f} | {_restored[_word]:.3f} |"
            )
        _parts.extend([
            mo.md("**Simulator amplitudes in the plus/minus basis.** Each row follows one sign string through the error and recovery."),
            mo.md("\n".join(_rows)),
        ])
        _plus, _minus = decoded_readout(_restored)
        _parts.append(mo.md(
            "### What does the decoded qubit tell us?\n\n"
            "Undoing the encoder returns the message to wire 1. Applying H before "
            "a 0/1 measurement on that wire lets detector 0 identify plus and detector "
            "1 identify minus. The calculated probabilities for this separate test are "
            f"**P(+) = {_plus:.1%}** and **P(−) = {_minus:.1%}**."
        ))
    mo.vstack(_parts)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### How do the helpers compare signs?

    A Hadamard on each data wire converts the signs to 0/1 digits. Each
    helper starts in zero. Wires 1 and 2 each control a CNOT into the first
    helper. Wires 2 and 3 do the same for the second helper. We read the
    helpers in 0/1 and apply $H$ again to each data wire to restore the sign
    basis. These are measurements of $X_1X_2$ and $X_2X_3$. The receiver
    chooses a recovery from their readings alone. The selected error takes
    place after encoding. All gates and readouts are ideal.
    [Roffe, §4.6, Eqs. (39) to (40), p. 15](https://arxiv.org/pdf/1907.11157v1#page=15)

    **What can two agreements miss?** With a plus input, **No error** and
    **X on 1** both give 00. Compare their amplitudes and the final
    plus/minus readout. What changed in the message? How does that compare
    with the recovered message after a single $Z$?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    <nav aria-label="Lesson navigation">
        <a href="http://127.0.0.1:2723/" rel="prev" target="_self">Previous lesson (6)</a>
        <span aria-hidden="true"> · </span>
        <a href="http://127.0.0.1:2725/" rel="next" target="_self">Next lesson (8)</a>
    </nav>
    """)
    return


if __name__ == "__main__":
    app.run()
