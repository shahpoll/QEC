import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium", app_title="What can a minus sign change?")


@app.cell
def _():
    from math import sqrt
    import marimo as mo

    return mo, sqrt


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Lesson 2 · What can a minus sign change?

    In Lesson 1, two Hadamard gates ($H$) in succession returned a qubit to
    zero. Between those gates we can insert a **phase flip**, $Z$. It reverses
    the sign of the amplitude for $|1\rangle$. Could that sign change which
    detector fires?

    ### Which readout can see the sign?

    Each run starts in $|0\rangle$. The first $H$ prepares
    $|+\rangle=(|0\rangle+|1\rangle)/\sqrt{2}$. With both optional gates
    switched off, the ideal 0/1 detector gives either outcome with equal
    probability. Switching on $Z$ gives
    $|-\rangle=(|0\rangle-|1\rangle)/\sqrt{2}$.
    What happens if we read it directly? What if we add the second $H$ just
    before the detector? All gates and measurements here are ideal.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    phase_flip = mo.ui.checkbox(label="Apply Z")
    change_basis = mo.ui.checkbox(label="Apply H before readout")
    show_phase = mo.ui.checkbox(label="Show the calculation")
    mo.vstack([phase_flip, change_basis, show_phase])
    return change_basis, phase_flip, show_phase


@app.cell
def _(sqrt):
    def hadamard(state):
        a, b = state
        return (a + b) / sqrt(2), (a - b) / sqrt(2)

    def probabilities(state):
        a, b = state
        return abs(a) ** 2, abs(b) ** 2

    plus = hadamard((1, 0))
    return hadamard, plus, probabilities


@app.cell(hide_code=True)
def _(change_basis, hadamard, mo, phase_flip, plus, probabilities, show_phase):
    _a, _b = plus
    _prepared = (_a, -_b) if phase_flip.value else plus
    _at_detector = hadamard(_prepared) if change_basis.value else _prepared
    _circuit = ["Prepare |0⟩", "H"]
    if phase_flip.value:
        _circuit.append("Z")
    if change_basis.value:
        _circuit.append("H")
    _circuit.append("measure 0/1")
    _parts = [mo.md("**Circuit:** " + " → ".join(_circuit))]
    if show_phase.value:
        _p0, _p1 = probabilities(_at_detector)
        _steps = [("After preparation H", plus)]
        if phase_flip.value:
            _steps.append(("After Z", _prepared))
        if change_basis.value:
            _steps.append(("After readout H", _at_detector))
        _table = [
            "| Step | Amplitude of 0 | Amplitude of 1 |",
            "| --- | ---: | ---: |",
        ]
        for _label, (_amp0, _amp1) in _steps:
            _table.append(f"| {_label} | {_amp0:.4f} | {_amp1:.4f} |")
        _parts.extend([
            mo.md("\n".join(_table)),
            mo.md(f"**P(0) = {_p0:.0%}** · **P(1) = {_p1:.0%}**"),
            mo.md(
                "The final H adds the incoming amplitudes for detector 0 and "
                "subtracts them for detector 1, then divides each result by √2. "
                "The zero in the last row shows where the two contributions cancel."
                if change_basis.value else
                "The two amplitudes have equal magnitudes. Squaring their magnitudes "
                "gives the same probabilities for either setting of Z."
            ),
        ])
    mo.vstack(_parts)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### What happens on a second reading of the same qubit?

    We start a separate experiment with a fresh $|+\rangle$. The first ideal
    0/1 measurement leaves the qubit in the state it records, $|0\rangle$ or
    $|1\rangle$. Both first readings are equally likely. Suppose the first
    reading was 1. With no gate, noise, or fresh preparation between readings,
    what chance does the **same qubit** have of giving 0 on the second?

    The selector lets us follow either possible first reading.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    first_readout = mo.ui.radio(
        ["0", "1"], value="0", inline=True, label="Suppose the first readout was"
    )
    show_repeat = mo.ui.checkbox(label="Show the second readout")
    mo.vstack([first_readout, show_repeat])
    return first_readout, show_repeat


@app.cell
def _(probabilities, sqrt):
    def measure_branch(state, outcome):
        # Keep the component the detector selected, then normalize it.
        chance = probabilities(state)[outcome]
        if chance == 0:
            raise ValueError("The selected outcome has zero probability.")
        a, b = state
        after = (a / sqrt(chance), 0) if outcome == 0 else (0, b / sqrt(chance))
        return chance, after

    return (measure_branch,)


@app.cell(hide_code=True)
def _(first_readout, measure_branch, mo, plus, probabilities, show_repeat):
    _choice = int(first_readout.value)
    _chance, _after = measure_branch(plus, _choice)
    _second = probabilities(_after)
    _parts = [mo.md("**Circuit:** Prepare |+⟩ → measure 0/1 → measure 0/1 again")]
    if show_repeat.value:
        _parts.append(mo.md(
            f"The first reading {_choice} occurs with probability {_chance:.0%}. "
            f"Immediately afterward the state is |{_choice}⟩.\n\n"
            f"**Second readout: {_choice} with probability {_second[_choice]:.0%}**, "
            f"given that first reading.\n\n"
            f"Across all fresh preparations, the chance of the pair "
            f"{_choice}{_choice} is {_chance:.0%} × {_second[_choice]:.0%} "
            f"= {_chance * _second[_choice]:.0%}."
        ))
        _rows = [
            "| First reading | Pair ends in 0 | Pair ends in 1 |",
            "| --- | ---: | ---: |",
        ]
        for _first in (0, 1):
            _weight, _collapsed = measure_branch(plus, _first)
            _p0, _p1 = probabilities(_collapsed)
            _rows.append(f"| {_first} | {_weight * _p0:.0%} | {_weight * _p1:.0%} |")
        _parts.extend([
            mo.md("**Probabilities of pairs across all fresh preparations**"),
            mo.md("\n".join(_rows)),
        ])
    mo.vstack(_parts)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### Which single reading settles the question?

    A source promises either a plus state or a minus state. Which readout
    distinguishes them in one ideal run? For a different test, suppose
    the first 0/1 reading of a plus state was 1. Would preparing a fresh
    plus state before the second reading change its chances?

    The percentages are predictions calculated from amplitudes. A finite
    set of fresh runs with 50% chances can give unequal counts.
    [Spencer et al., Example 2.3, p. 13](https://arxiv.org/pdf/2605.29137v1#page=13)
    · [§2.3, Eqs. (2.28) to (2.29), p. 14](https://arxiv.org/pdf/2605.29137v1#page=14)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    <nav aria-label="Lesson navigation">
        <a href="http://127.0.0.1:2718/" rel="prev" target="_self">Previous lesson (1)</a>
        <span aria-hidden="true"> · </span>
        <a href="http://127.0.0.1:2720/" rel="next" target="_self">Next lesson (3)</a>
    </nav>
    """)
    return


if __name__ == "__main__":
    app.run()
