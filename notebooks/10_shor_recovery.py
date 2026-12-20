import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium", app_title="How precisely must we locate an error?")


@app.cell
def _():
    from math import sqrt

    import marimo as mo
    import shor_code

    return mo, shor_code, sqrt


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Lesson 10 · How precisely must we locate an error to repair it?

    We encode one qubit across wires **1 to 3**, **4 to 6**, and **7 to 9**. Within a
    clean block only the words 000 and 111 occur. The relative sign between
    them distinguishes $G_+$ from $G_-$, the two block states from Lesson 9.
    Neighboring blocks agree in sign for either logical basis state.

    Eight helpers check those agreements. The first setting, the identity
    ($I$), leaves the encoded minus input untouched. What readings should a
    clean channel give? Then try one **Pauli error** on wire 5 before the
    ideal checks. A bit flip $X$ changes a digit, a phase flip $Z$ changes
    a block sign and $Y=iXZ$ does both. Which helpers will respond?

    | Block 1 | Block 2 | Block 3 | Signs of blocks |
    | --- | --- | --- | --- |
    | wires 1/2, 2/3 | wires 4/5, 5/6 | wires 7/8, 8/9 | blocks 1/2, 2/3 |

    A 0 means agreement and a 1 means disagreement. Each of the last
    two checks measures one joint product of six $X$ operators. A
    pair of plus blocks and a pair of minus blocks give the same reading,
    so these helpers preserve the superposition of the two logical states.
    Reading a single block's sign separately would measure the logical qubit
    and collapse that superposition.
    """)
    return


@app.cell
def _(sqrt):
    inputs = {
        "Zero": (1, 0),
        "One": (0, 1),
        "Plus": (1 / sqrt(2), 1 / sqrt(2)),
        "Minus": (1 / sqrt(2), -1 / sqrt(2)),
        "Unequal with a minus sign": (sqrt(3) / 2, -0.5),
    }
    return (inputs,)


@app.cell(hide_code=True)
def _(inputs, mo):
    input_state = mo.ui.radio(list(inputs), value="Minus", label="Input state")
    error = mo.ui.radio(["I", "X", "Z", "Y"], value="I", inline=True, label="Error after encoding")
    wire = mo.ui.dropdown(
        [str(i) for i in range(1, 10)], value="5", allow_select_none=False, label="Data wire"
    )
    reveal = mo.ui.checkbox(label="Reveal syndrome and recovery")
    mo.vstack([input_state, error, wire, reveal])
    return error, input_state, reveal, wire


@app.cell(hide_code=True)
def _(error, input_state, inputs, mo, reveal, shor_code, wire):
    _alpha, _beta = inputs[input_state.value]
    _parts = [mo.md(f"**Input amplitudes:** α = {_alpha:.3f}, β = {_beta:.3f} (rounded).")]
    if reveal.value:
        _encoded = shor_code.encode(_alpha, _beta)
        _damaged = shor_code.pauli(_encoded, error.value, int(wire.value))
        # A definite single-wire Pauli selects exactly one syndrome.
        ((_bits, (_probability, _branch)),) = shor_code.measure_syndromes(_damaged).items()
        _groups = [_bits[start:start + 2] for start in (0, 2, 4, 6)]
        _steps = shor_code.recovery_steps(_bits)
        _action = " then ".join(f"{gate} on wire {number}" for gate, number in _steps)
        _repaired = shor_code.recover(_branch, _bits)
        _fidelity = shor_code.fidelity(_encoded, _repaired)
        _z0, _z1 = shor_code.decoded_readout(_repaired, "Z")
        _x0, _x1 = shor_code.decoded_readout(_repaired, "X")
        _parts.extend([
            mo.md(f"**Syndrome:** `{' '.join(_groups)}` · **Probability:** {_probability:.0%}"),
            mo.md(
                f"| Block 1 | Block 2 | Block 3 | Sign comparisons |\n"
                f"| --- | --- | --- | --- |\n"
                f"| {_groups[0]} | {_groups[1]} | {_groups[2]} | {_groups[3]} |"
            ),
            mo.md(
                f"**Recovery from these readings:** {_action or 'leave all wires alone'}.\n\n"
                "Within a block, 10 selects its left wire, 11 its middle wire, and "
                "01 its right wire for an X repair. The same rule on the last pair "
                "selects the block for a Z repair. We use its first wire. "
                "When a pair reads 00, the corresponding agreement still holds."
            ),
            mo.md(
                f"**Fidelity with the clean encoded state:** {_fidelity:.6f}.\n\n"
                "Fidelity is the squared overlap of two states. A value of 1 means "
                "they agree up to an overall phase, including the relative sign "
                "that distinguishes a plus message from a minus message."
            ),
            mo.md(
                "### What would the final detector read?\n\n"
                "After undoing the encoder, we can read the message directly. On "
                "another fresh preparation, H before the detector tests its relative "
                "sign. The table gives the probabilities for each setting.\n\n"
                "| Measurement on decoded qubit | Detector 0 | Detector 1 |\n"
                "| --- | ---: | ---: |\n"
                f"| 0/1 basis | {_z0:.2%} | {_z1:.2%} |\n"
                f"| Plus/minus basis | {_x0:.2%} | {_x1:.2%} |"
            ),
        ])
    else:
        _parts.append(mo.md("Which pair of readings would locate a bit flip? Which pair could locate a block with a changed sign?"))
    mo.vstack(_parts)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Two errors, one repair

    A $Z$ on wire 4 and a $Z$ on wire 5 give identical helper readings.
    What happens to 000 and 111 if each gets both $Z_5$ and $Z_4$? That
    explains why $Z_4$ can repair either error.

    What if one of us picks $Y$ on wire 5 and shares only the four pairs?
    Could the other find both recovery gates? Roffe tabulates the $X$ and
    $Z$ errors. The $Y$ case combines their two kinds of disagreement.
    [Roffe, §4.6, Eqs. (43) to (44), p. 15](https://arxiv.org/pdf/1907.11157v1#page=15)
    · [Table 4 and recovery example, p. 16](https://arxiv.org/pdf/1907.11157v1#page=16)

    **Beyond one wire.** The code distance is the fewest wires a Pauli
    error must affect to change a logical state while passing every check.
    This notebook lets us disturb one wire at a time. On paper, try
    flipping all three digits of the first block. What happens to $G_+$
    and $G_-$? How could a plus input reveal a change that zero hides?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    <nav aria-label="Lesson navigation">
        <a href="http://127.0.0.1:2726/" rel="prev" target="_self">Previous lesson (9)</a>
        <span aria-hidden="true"> · </span>
        <a href="http://127.0.0.1:2728/" rel="next" target="_self">Next lesson (11)</a>
    </nav>
    """)
    return


if __name__ == "__main__":
    app.run()
