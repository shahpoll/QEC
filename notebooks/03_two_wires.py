import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium", app_title="Two wires and a controlled gate")


@app.cell
def _():
    from math import sqrt
    import marimo as mo

    return mo, sqrt


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Lesson 3 · Two wires and a controlled gate

    Two qubits prepared in $|00\rangle$ both give 0 on a direct readout.
    How could we make each detector individually unpredictable while keeping
    their readings equal? We can start by connecting the wires with one gate.
    Preparation, gates, and 0/1 measurement are ideal.

    ### Which wire does the controlled-NOT flip?

    Read the circuit from left to right. In **10**, the first digit belongs
    to the upper wire, the **control** (filled dot). The second belongs to the
    lower wire, the **target** (circled plus). The controlled-NOT, or CNOT,
    flips the target when the control is 1. A control of 0 leaves the target
    alone. For these basis inputs the control keeps its value.

    ~~~text
    wire 1   ───●─── measure
                │
    wire 2   ───⊕─── measure
    ~~~

    The initial setting is **10**. Which digit changes? What changes for
    **11**, or for either input whose first digit is 0?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    outcomes = ("00", "01", "10", "11")
    cnot_input = mo.ui.radio(list(outcomes), value="10", inline=True, label="CNOT input")
    show_cnot = mo.ui.checkbox(label="Show CNOT output")
    mo.vstack([cnot_input, show_cnot])
    return cnot_input, outcomes, show_cnot


@app.cell
def _(outcomes, sqrt):
    def basis_state(label):
        # Entries always follow detector order 00, 01, 10, 11.
        return tuple(int(outcome == label) for outcome in outcomes)

    def cnot(state):
        a00, a01, a10, a11 = state
        return a00, a01, a11, a10

    def hadamard_pair(a, b):
        return (a + b) / sqrt(2), (a - b) / sqrt(2)

    def h_first(state):
        # Mix pairs that differ only in the first digit.
        a00, a01, a10, a11 = state
        b00, b10 = hadamard_pair(a00, a10)
        b01, b11 = hadamard_pair(a01, a11)
        return b00, b01, b10, b11

    def h_second(state):
        a00, a01, a10, a11 = state
        b00, b01 = hadamard_pair(a00, a01)
        b10, b11 = hadamard_pair(a10, a11)
        return b00, b01, b10, b11

    return basis_state, cnot, h_first, h_second


@app.cell(hide_code=True)
def _(basis_state, cnot, cnot_input, mo, outcomes, show_cnot):
    _input = cnot_input.value
    _parts = [mo.md(f"**Input:** {_input} · Control = {_input[0]}, target = {_input[1]}.")]
    if show_cnot.value:
        _out = outcomes[cnot(basis_state(_input)).index(1)]
        _parts.append(mo.md(f"**CNOT output: {_out}**"))
    mo.vstack(_parts)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### What if the control is in a superposition?

    Starting in $|00\rangle$, a Hadamard ($H$) on wire 1 makes
    $(|00\rangle+|10\rangle)/\sqrt{2}$. CNOT leaves the 00 term alone and
    takes 10 to 11. Together they form the **Bell pair**
    $(|00\rangle+|11\rangle)/\sqrt{2}$. There is no measurement between the gates.

    ~~~text
    wire 1   |0⟩ ──H──●──
                      │
    wire 2   |0⟩ ─────⊕──
    ~~~

    A second source tosses a fair coin to prepare either $|00\rangle$ or
    $|11\rangle$ on each run. With a direct 0/1 readout, could the detectors
    tell this source from the Bell pair? We can also apply $H$ to **both** wires
    before detection. As in Lesson 2, that measures each incoming wire in the
    plus/minus basis. Which source could now give **01**?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    preparation = mo.ui.radio(
        ["Bell pair", "Random 00 or 11"], value="Bell pair", label="Preparation"
    )
    rotate = mo.ui.checkbox(label="Apply H to both before readout")
    show_pair = mo.ui.checkbox(label="Show probabilities")
    mo.vstack([preparation, rotate, show_pair])
    return preparation, rotate, show_pair


@app.cell
def _(basis_state, cnot, h_first, h_second):
    bell = cnot(h_first(basis_state("00")))
    sources = {
        "Bell pair": [(1.0, bell)],
        "Random 00 or 11": [(0.5, basis_state("00")), (0.5, basis_state("11"))],
    }

    def read_pair(ensemble, apply_h_to_both):
        chances = [0.0] * 4
        for weight, state in ensemble:
            if apply_h_to_both:
                state = h_second(h_first(state))
            # Each coin-toss branch contributes its probability of this outcome.
            for index, amplitude in enumerate(state):
                chances[index] += weight * abs(amplitude) ** 2
        return chances

    return read_pair, sources


@app.cell(hide_code=True)
def _(mo, outcomes, preparation, read_pair, rotate, show_pair, sources):
    _basis = "plus/minus on each wire (H on both)" if rotate.value else "0/1 on each wire"
    _parts = [mo.md(f"**Source:** {preparation.value} · **Readout basis:** {_basis}.")]
    if show_pair.value:
        _chances = read_pair(sources[preparation.value], rotate.value)
        _rows = ["| Outcome | Probability |", "| --- | ---: |"]
        for _label, _chance in zip(outcomes, _chances):
            _rows.append(f"| {_label} | {_chance:.0%} |")
        _parts.append(mo.md("\n".join(_rows)))
        if rotate.value:
            _parts.append(mo.md(
                "Here each detector's 0 labels plus and its 1 labels minus in "
                "the state before the two readout gates."
            ))
            if preparation.value == "Bell pair":
                _parts.append(mo.md(
                    "The amplitudes for 01 from the two terms have opposite signs "
                    "and cancel. The same happens for 10. The two wires still agree."
                ))
            else:
                _parts.append(mo.md(
                    "Either coin choice gives four equally likely detector readings "
                    "after the gates. Averaging over the fair coin therefore gives 25% each."
                ))
        elif preparation.value == "Bell pair":
            _parts.append(mo.md(
                "CNOT keeps the 00 term and sends the 10 term to 11. Each surviving "
                "amplitude is 1/√2, so each corresponding reading has probability 1/2."
            ))
        else:
            _parts.append(mo.md(
                "On each run the coin chooses a definite pair. Half the probability "
                "belongs to 00 and half to 11."
            ))
    mo.vstack(_parts)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### What could a single 01 tell us?

    Two independent copies of $|+\rangle$ would each give 0 or 1 with equal
    probability. What chance would that give **01** in a direct readout?
    How does that compare with our Bell pair? For the Bell pair and the
    coin source, which readout setting would make a single **01** decisive?
    Could **00** settle the same question?

    The table gives the ideal model's probabilities. A single run gives
    one pair of digits.
    [Spencer et al., Bell circuit, Fig. 2, p. 15](https://arxiv.org/pdf/2605.29137v1#page=15)
    · [Mixtures, Definition 3.1, p. 24](https://arxiv.org/pdf/2605.29137v1#page=24)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    <nav aria-label="Lesson navigation">
        <a href="http://127.0.0.1:2719/" rel="prev" target="_self">Previous lesson (2)</a>
        <span aria-hidden="true"> · </span>
        <a href="http://127.0.0.1:2721/" rel="next" target="_self">Next lesson (4)</a>
    </nav>
    """)
    return


if __name__ == "__main__":
    app.run()
