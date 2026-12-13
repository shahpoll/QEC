import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium", app_title="Did we repair the data or read the right message?")


@app.cell
def _():
    import marimo as mo
    import readout

    return readout, mo


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Investigation 4 · Did we repair the data or read the right message?

    Return to the three wires of Lesson 6. Prepare 000. Leave it alone
    or flip one data wire. Measure A on (1, 2) and B on (2, 3). A 1 marks
    disagreement. With ideal records, both one round and three rounds
    recover 000 exactly.

    Now independently reverse each **recorded bit** with probability $q$.
    The data stay fixed between rounds. For three rounds vote separately
    on A and B. Repair once from the chosen pair, then read every data
    wire in the 0/1 basis. **Predict first.** Could a repair miss 000 and
    still leave a majority of zeros?
    """)
    return


@app.cell
def _(mo):
    error = mo.ui.radio({"None": 0, "Wire 1": 1, "Wire 2": 2, "Wire 3": 3},
                        value="None", inline=True, label="Initial data flip")
    percent = mo.ui.slider(0, 100, 1, value=0, show_value=True, include_input=True,
                           label="Chance of reversing each record (%)")
    reveal = mo.ui.checkbox(label="Compare one round and three rounds")
    mo.vstack([error, percent, reveal])
    return error, percent, reveal


@app.cell(hide_code=True)
def _(error, mo, percent, readout, reveal):
    q = percent.value / 100
    one = readout.calculate(error.value, q, 1)
    three = readout.calculate(error.value, q, 3)
    if reveal.value:
        _panel = mo.md(f"""
        | All possible records | Miss 000 | Wrong final majority |
        | --- | ---: | ---: |
        | One round · 4 records | {one[0]:.4%} | {one[1]:.4%} |
        | Three rounds · 64 records | {three[0]:.4%} | {three[1]:.4%} |

        One remaining flip misses 000. Two or more ones give the wrong majority.
        Compare wire 2 with wire 1 at 10%. What changes at 50% or 100%?
        """)
    else:
        _panel = mo.md("The repair flips wire 1 for 10, wire 2 for 11, wire 3 for 01 and no wire for 00.")
    _panel
    return one, q, three


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    These are model probabilities for a known zero. Waiting for three readings
    costs time, which is harmless only in this fixed-data model.
    [Roffe, §6.3, noisy ancilla example, p. 21](https://arxiv.org/pdf/1907.11157v1#page=21)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    <nav aria-label="Lesson navigation">
        <a href="http://127.0.0.1:2731/" rel="prev" target="_self">Previous investigation (3)</a>
        <span aria-hidden="true"> · </span>
        <a href="http://127.0.0.1:2733/" rel="next" target="_self">Next investigation (5)</a>
    </nav>
    """)
    return


if __name__ == "__main__":
    app.run()
