import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium", app_title="What reaches the detector?")


@app.cell
def _():
    import marimo as mo
    from math import sqrt

    return mo, sqrt


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # What reaches the detector?

    We prepare one qubit in the state called *ket zero*, $|0\rangle$, send
    it along an undisturbed wire, and measure it at the other end. If we
    leave it alone, **could the detector ever read 1?**

    Each circuit starts again from $|0\rangle$. The detector measures once,
    at the end, in the 0/1 basis. A *gate* is an operation we apply along
    the way. The identity gate ($I$) leaves the state alone. A bit flip ($X$)
    exchanges $|0\rangle$ and $|1\rangle$.

    ### What does it mean to apply H?

    $H$ stands for the *Hadamard gate*. We can describe the qubit by two
    numbers, the *amplitudes* for 0 and 1. The Hadamard takes their sum
    and their difference, dividing each by $\sqrt{2}$. Squaring the
    magnitude of each new amplitude gives the chance of its detector reading.
    What happens if the gate acts twice before the detector gets a turn?
    """)
    return


@app.cell
def _():
    circuits = {
        "Do nothing (I)": ("I",),
        "Flip once (X)": ("X",),
        "Apply H once": ("H",),
        "Apply H twice": ("H", "H"),
    }
    return (circuits,)


@app.cell(hide_code=True)
def _(circuits, mo):
    experiment = mo.ui.radio(
        list(circuits), value="Do nothing (I)", label="Choose a circuit"
    )
    reveal = mo.ui.checkbox(label="Show the calculation")
    mo.vstack([experiment, reveal])
    return experiment, reveal


@app.cell
def _(sqrt):
    def state_history(gates):
        # The pair (a, b) stands for a|0⟩ + b|1⟩.
        a, b = 1, 0
        history = [("Preparation", a, b)]
        for gate in gates:
            if gate == "H":
                a, b = (a + b) / sqrt(2), (a - b) / sqrt(2)
            elif gate == "X":
                a, b = b, a
            elif gate != "I":
                raise ValueError(f"Unknown gate: {gate}")
            history.append((gate, a, b))
        return history

    return (state_history,)


@app.cell(hide_code=True)
def _(circuits, experiment, mo, reveal, state_history):
    _prompts = {
        "Do nothing (I)": "The wire carries the state we prepared. Which reading can occur?",
        "Flip once (X)": "X exchanges the two basis states. Where does the starting state go?",
        "Apply H once": "Starting from amplitudes 1 and 0, what are their sum and difference? What chances follow?",
        "Apply H twice": "One H gives equal chances. Would a second H leave those chances equal?",
    }
    _circuit = circuits[experiment.value]
    _lines = [
        "**Our circuit, from left to right**  ",
        "Prepare |0⟩ → " + " → ".join(_circuit) + " → measure",
        "",
        _prompts[experiment.value],
    ]
    if reveal.value:
        _history = state_history(_circuit)
        _a, _b = _history[-1][1:]
        _lines.extend([
            "",
            "| Step | Amplitude of 0 | Amplitude of 1 |",
            "| --- | ---: | ---: |",
        ])
        for _step, _a_step, _b_step in _history:
            _lines.append(f"| {_step} | {_a_step:.4f} | {_b_step:.4f} |")
        _lines.extend([
            "",
            f"**Chance of reading 0:** {abs(_a)**2:.1%}  ",
            f"**Chance of reading 1:** {abs(_b)**2:.1%}",
            "",
            "The amplitudes above are rounded. The percentages come from "
            "squaring the magnitudes before rounding. They give the chances "
            "on one run. Each individual measurement returns a single bit.",
        ])
        if _circuit == ("H", "H"):
            _lines.extend([
                "",
                "After the first H the two amplitudes are equal. The second H "
                "adds them for outcome 0 and subtracts them for outcome 1. "
                "The subtraction gives zero. This cancellation is interference.",
            ])
    mo.md("\n".join(_lines))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### What does the second Hadamard do to two equal amplitudes?

    The **Apply H once** and **Apply H twice** circuits agree up to the first
    gate. At that point both amplitudes are $1/\sqrt{2}$. In the longer
    circuit the second gate takes their sum for 0 and their difference for 1.
    Where does the amplitude for 1 go? Would the same reasoning work if
    we had measured the qubit between the gates?

    In the code, `a, b = b, a` swaps the amplitudes, and `abs(a)**2` gives the
    probability of reading 0. The Hadamard rule used here is written out in
    Roffe’s [Appendix C.1, Eq. (C3)](https://arxiv.org/pdf/1907.11157v1#page=28).
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    <nav aria-label="Lesson navigation">
        <a href="http://127.0.0.1:2717/" rel="prev" target="_self">Previous lesson (0)</a>
        <span aria-hidden="true"> · </span>
        <a href="http://127.0.0.1:2719/" rel="next" target="_self">Next lesson (2)</a>
    </nav>
    """)
    return


if __name__ == "__main__":
    app.run()
