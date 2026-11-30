import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium", app_title="Before the detector")


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    # Lesson 0 · Before the detector

    The detector reads **1**. Did something go wrong?

    Suppose we prepared a qubit, one unit of quantum information, to give **0**
    with certainty on this detector. In our circuit diagram a wire follows that
    qubit from preparation to measurement. If nothing acts on it along the way
    and the detector works as intended, we should get 0. A reading of 1 gives
    us a reason to check what happened.

    Now suppose we prepared a qubit that gives **0 or 1 with equal probability**
    on that same detector. A reading of 1 is an ordinary outcome, even with a
    perfectly quiet wire. To interpret the click, we need to know how the qubit
    was prepared and what the detector measured.

    That leaves a puzzle when the qubit carries a message we hope to keep.
    Measuring it directly can change its state. **What could we measure about
    a possible error while preserving the quantum information we sent?** Our
    first step is to follow one qubit to the detector and see what its
    preparation lets us predict.
    [Spencer et al., §2.2, Example 2.3, p. 13](https://arxiv.org/pdf/2605.29137v1#page=13)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    <nav aria-label="Lesson navigation">
        <a href="http://127.0.0.1:2718/" rel="next" target="_self">Next lesson (1)</a>
    </nav>
    """)
    return


if __name__ == "__main__":
    app.run()
