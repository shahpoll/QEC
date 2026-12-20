import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium", app_title="What do the helpers see when a wire rotates only partway?")


@app.cell
def _():
    import marimo as mo
    import math
    import random
    import shor_code

    return math, mo, random, shor_code


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Lesson 11 · What do the helpers see when a wire rotates only partway?

    A clean channel gives eight zeros on the Shor-code helpers. A $Y$ error
    on **wire 5** breaks both digit agreements inside block 2 and both
    sign agreements between neighboring blocks. What could the helpers see
    for a partial turn?

    We encode the known minus state $|-\rangle=(|0\rangle-|1\rangle)/\sqrt{2}$
    and rotate wire 5 about the $Y$ axis. The other gates and checks are
    ideal. At **0°** the state stays clean, and at **180°** the rotation
    has the effect of a full $Y$ error. At **60°**, which whole records
    could appear, and with what probabilities?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    angle = mo.ui.slider(
        0, 180, 1, value=0, show_value=True, include_input=True,
        label="Rotation angle (degrees)",
    )
    reveal = mo.ui.checkbox(label="Reveal probabilities and recovery")
    mo.vstack([angle, reveal])
    return angle, reveal


@app.cell
def _(math, shor_code):
    clean_bits = "00000000"
    y_bits = "00110011"

    def grouped(bits):
        return " ".join(bits[i:i + 2] for i in range(0, len(bits), 2))

    def run_rotation(degrees):
        minus = shor_code.encode(1 / math.sqrt(2), -1 / math.sqrt(2))
        after_y = shor_code.pauli(minus, "Y", 5)
        half_angle = math.radians(degrees) / 2
        # Use the exact endpoint coefficient to avoid roundoff from cos(pi/2).
        identity_weight = 0.0 if degrees == 180 else math.cos(half_angle)
        y_weight = -1j * math.sin(half_angle)
        rotated = [
            identity_weight * original + y_weight * flipped
            for original, flipped in zip(minus, after_y)
        ]
        branches = shor_code.measure_syndromes(rotated)
        return minus, branches

    return clean_bits, grouped, run_rotation, y_bits


@app.cell
def _(angle, run_rotation):
    original, branches = run_rotation(angle.value)
    return branches, original


@app.cell(hide_code=True)
def _(angle, branches, clean_bits, grouped, math, mo, original, reveal, shor_code, y_bits):
    if reveal.value:
        _half = math.radians(angle.value) / 2
        _paper = (math.cos(_half) ** 2, math.sin(_half) ** 2)
        _rows = [
            "| Helper reading | Squared amplitude by hand | Probability from the encoded state |",
            "| --- | ---: | ---: |",
        ]
        _recovery = [
            "| Reading | Action chosen from the bits | State overlap squared | P(0) after decoding + H | P(1) after decoding + H |",
            "| --- | --- | ---: | ---: | ---: |",
        ]
        for _bits, _predicted in zip((clean_bits, y_bits), _paper):
            _chance = branches[_bits][0] if _bits in branches else 0
            _rows.append(f"| {grouped(_bits)} | {_predicted:.4%} | {_chance:.4%} |")
            if _bits in branches:
                _branch_state = branches[_bits][1]
                _corrected = shor_code.recover(_branch_state, _bits)
                _steps = shor_code.recovery_steps(_bits)
                _action = " then ".join(f"{gate} on {wire}" for gate, wire in _steps) or "No gate"
                _overlap = shor_code.fidelity(original, _corrected)
                _p0, _p1 = shor_code.decoded_readout(_corrected, "X")
                _recovery.append(
                    f"| {grouped(_bits)} | {_action} | {_overlap:.6f} | {_p0:.1%} | {_p1:.1%} |"
                )
        _parts = [
            mo.md(f"### Probabilities at {angle.value}°"),
            mo.md(r"""
            The rotated state is a superposition of the clean and $Y_5$-flipped
            encoded states. Their amplitudes are $\cos(\theta/2)$ and
            $-i\sin(\theta/2)$, where $i^2=-1$. The two components give
            distinct helper records, so squaring each amplitude's magnitude
            gives the chance of that record. The table compares this hand
            calculation with measurement on the full simulated state.
            Percentages are rounded.
            """),
            mo.md("\n".join(_rows)),
            mo.md("### Which recovery follows each reading?"),
            mo.md("\n".join(_recovery)),
            mo.md(r"""
            Each row follows one possible outcome and its data state, called
            a **branch**. A squared overlap of 1 means the recovered state
            agrees with the clean encoded state up to an overall phase.
            To check the original sign, we undo the encoder and apply $H$ to
            the decoded qubit. A 0/1 measurement on that wire should give 1.
            """),
        ]
        _display = mo.vstack(_parts)
    else:
        _display = mo.md("After recovery, which final detector reading would show that the minus sign survived?")
    _display
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### How much can a sample vary?

    Every trial begins with a fresh encoded qubit. The sample uses the
    angle selected above. To reproduce the worked example, set **Rotation
    angle (degrees)** to **60**, **Number of trials** to **100** and
    **Sample seed** to **7**. How many $Y_5$ records do you expect on average?

    The seed starts a reproducible sequence of simulated trials. Keep the
    angle and trial count fixed and change the seed. Which column should
    stay the same?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    trials = mo.ui.dropdown(
        ["20", "100", "1000"], value="100", allow_select_none=False,
        label="Number of trials",
    )
    seed = mo.ui.dropdown(
        ["7", "11", "42"], value="7", allow_select_none=False, label="Sample seed",
    )
    show_counts = mo.ui.checkbox(label="Show sampled counts")
    mo.vstack([trials, seed, show_counts])
    return seed, show_counts, trials


@app.cell(hide_code=True)
def _(angle, branches, clean_bits, grouped, mo, random, seed, show_counts, trials, y_bits):
    if show_counts.value:
        _n = int(trials.value)
        _rng = random.Random(int(seed.value))
        _possible = sorted(branches)
        _weights = [branches[bits][0] for bits in _possible]
        _sample = _rng.choices(_possible, weights=_weights, k=_n)
        _rows = [
            "| Helper reading | Expected count (average) | Observed simulated count |",
            "| --- | ---: | ---: |",
        ]
        for _bits in (clean_bits, y_bits):
            _chance = branches[_bits][0] if _bits in branches else 0
            _rows.append(f"| {grouped(_bits)} | {_n * _chance:.2f} | {_sample.count(_bits)} |")
        _display = mo.vstack([
            mo.md(f"### Sample at {angle.value}°\n\n{_n} simulated trials, seed {seed.value}."),
            mo.md("\n".join(_rows)),
        ])
    else:
        _display = mo.md(f"The current angle is **{angle.value}°**. How close will this sample come to the average?")
    _display
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The wire-5 calculation applies the Pauli expansion and syndrome
    measurement from the papers to a rotation of one chosen qubit.
    [Roffe, §2.2, Eqs. (6) to (8), p. 4](https://arxiv.org/pdf/1907.11157v1#page=4)
    · [Devitt, Munro and Nemoto, §IX.A, Eqs. (59) to (60), p. 17](https://arxiv.org/pdf/0905.2794v4#page=17)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    <nav aria-label="Lesson navigation">
        <a href="http://127.0.0.1:2727/" rel="prev" target="_self">Previous lesson (10)</a>
    </nav>
    """)
    return


if __name__ == "__main__":
    app.run()
