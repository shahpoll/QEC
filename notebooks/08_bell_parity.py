import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium", app_title="What can two Bell-pair checks tell us?")


@app.cell
def _():
    from math import isclose, sqrt
    import marimo as mo

    return isclose, mo, sqrt


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Lesson 8 · What can two Bell-pair checks tell us?

    A Hadamard on wire 1 followed by a CNOT from wire 1 to wire 2 takes
    $|00\rangle$ to the known Bell pair
    $|\Phi^+\rangle=(|00\rangle+|11\rangle)/\sqrt{2}$. Wire 1 is the left digit.
    This pair gives matching readings in the 0/1 basis and in the
    plus/minus basis. Can we check both agreements on the same pair?

    **ZZ** asks about agreement in 0/1. **XX** asks about agreement in
    plus/minus. Each has its own helper. A helper reads **0** for agreement
    (check value $+1$) or **1** for disagreement (check value $-1$).
    We call the two bits the *syndrome* and always report $ZZ$ first.
    **No error (I)** gives two agreements. A phase flip, **Z on 1**,
    changes the sign of the 11 term. Which helper can see that change?
    """)
    return


@app.cell
def _(sqrt):
    s = 1 / sqrt(2)
    bell_states = {
        "Φ+": (s, 0, 0, s),
        "Φ−": (s, 0, 0, -s),
        "Ψ+": (0, s, s, 0),
        "Ψ−": (0, s, -s, 0),
    }
    bell_forms = {
        "Φ+": r"(|00\rangle+|11\rangle)/\sqrt{2}",
        "Φ−": r"(|00\rangle-|11\rangle)/\sqrt{2}",
        "Ψ+": r"(|01\rangle+|10\rangle)/\sqrt{2}",
        "Ψ−": r"(|01\rangle-|10\rangle)/\sqrt{2}",
    }
    errors = ["No error (I)", "X on 1", "Z on 1", "Y on 1", "X on 2"]
    orders = {"ZZ then XX": ("ZZ", "XX"), "XX then ZZ": ("XX", "ZZ")}
    return bell_forms, bell_states, errors, orders


@app.cell(hide_code=True)
def _(errors, mo, orders):
    error = mo.ui.dropdown(
        errors, value="No error (I)", allow_select_none=False, label="Error on the Bell pair"
    )
    order = mo.ui.radio(list(orders), value="ZZ then XX", label="Physical check order")
    reveal = mo.ui.checkbox(label="Reveal helper readings and Bell state")
    mo.vstack([error, order, reveal])
    return error, order, reveal


@app.cell
def _(isclose):
    def disturb(state, error_name):
        # Coefficients are ordered as 00, 01, 10, 11.
        a, b, c, d = state
        if error_name == "X on 1":
            return c, d, a, b
        if error_name == "Z on 1":
            return a, b, -c, -d
        if error_name == "Y on 1":
            return -1j * c, -1j * d, 1j * a, 1j * b
        if error_name == "X on 2":
            return b, a, d, c
        if error_name != "No error (I)":
            raise ValueError(f"Unknown error: {error_name}")
        return state

    def measure_parity(state, check):
        a, b, c, d = state
        if check == "ZZ":
            acted = (a, -b, -c, d)
        elif check == "XX":
            acted = (d, c, b, a)
        else:
            raise ValueError(f"Unknown parity: {check}")
        # Adding O|ψ> to |ψ> selects agreement. Subtracting selects disagreement.
        for bit, sign in ((0, 1), (1, -1)):
            branch = tuple((v + sign * w) / 2 for v, w in zip(state, acted))
            chance = sum(abs(v) ** 2 for v in branch)
            if isclose(chance, 1.0):
                return bit, branch
        raise ValueError("This lesson expects a definite parity for each Bell state.")

    return disturb, measure_parity


@app.cell
def _(bell_states, disturb, isclose, measure_parity, orders):
    def bell_experiment(error_name, order_name):
        state = disturb(bell_states["Φ+"], error_name)
        readings = {}
        for check in orders[order_name]:
            readings[check], state = measure_parity(state, check)
        # A squared overlap of one also recognizes a Bell state with an overall phase.
        for name, reference in bell_states.items():
            overlap = sum(a.conjugate() * b for a, b in zip(reference, state))
            if isclose(abs(overlap) ** 2, 1.0):
                return readings, name
        raise ValueError("Expected a Bell state after these checks.")

    return (bell_experiment,)


@app.cell(hide_code=True)
def _(bell_experiment, bell_forms, error, mo, order, orders, reveal):
    _first, _second = orders[order.value]
    _parts = [mo.md(
        f"**Selected circuit:** {error.value}, then measure {_first} followed by {_second}. "
        "The result keeps the column labels (ZZ, XX) for either circuit order."
    )]
    if reveal.value:
        _bits, _name = bell_experiment(error.value, order.value)
        _formula = "$" + bell_forms[_name] + "$"
        _parts.append(mo.md(
            f"First helper ({_first}): {_bits[_first]}. "
            f"Second helper ({_second}): {_bits[_second]}.\n\n"
            f"**Syndrome (ZZ, XX): {_bits['ZZ']}{_bits['XX']}** · **Bell state: {_name}**\n\n"
            f"After both checks the state is {_formula}, up to an overall phase. "
            "Both helper outcomes are certain for this preparation and chosen error."
        ))
        if error.value == "Y on 1":
            _parts.append(mo.md(r"""
            $Y|0\rangle=i|1\rangle$ and $Y|1\rangle=-i|0\rangle$.
            The two output terms combine as
            $i(|10\rangle-|01\rangle)/\sqrt{2}=-i|\Psi^-\rangle$.
            That common factor has magnitude one, so all readout probabilities
            match those of $|\Psi^-\rangle$.
            """))
    mo.vstack(_parts)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Why can we switch the order?

    Both checks leave the clean Bell pair unchanged. Operators with that
    property are called *stabilizers* of the state. For $ZZ$, each data wire
    controls a CNOT onto a helper prepared in zero, which we then read in
    0/1. For $XX$, we first apply $H$ to both data wires, run the same check
    with a fresh helper, and undo the two Hadamards. Each helper reads only
    a joint parity. The error occurs after preparation. The checks and
    readout are ideal.

    Exchanging $X$ and $Z$ on a single wire introduces a minus sign.
    Exchanging $XX$ and $ZZ$ does that on both wires. The signs cancel, so
    the checks commute and either can go first. For **Y on 1**, which
    disagreements survive the reversal? [Roffe, Appendix D, Eq. (D2), p. 29](https://arxiv.org/pdf/1907.11157v1#page=29)

    **Which changes can we distinguish?** With **X on 1** and **X on 2**,
    what happens to the 00 and 11 terms? Why do these errors on different
    wires give the same Bell state? Two agreements, on the other hand,
    identify one fixed Bell state. How much room does that leave for an
    unknown message? [Devitt et al., §VII, Eqs. (46) to (47), p. 13](https://arxiv.org/pdf/0905.2794v4#page=13)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    <nav aria-label="Lesson navigation">
        <a href="http://127.0.0.1:2724/" rel="prev" target="_self">Previous lesson (7)</a>
        <span aria-hidden="true"> · </span>
        <a href="http://127.0.0.1:2726/" rel="next" target="_self">Next lesson (9)</a>
    </nav>
    """)
    return


if __name__ == "__main__":
    app.run()
