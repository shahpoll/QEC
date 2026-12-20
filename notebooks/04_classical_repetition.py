import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium", app_title="Can three bits protect one message?")


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    # Lesson 4 · Can three bits protect one message?

    The message is one **classical bit**, a 0 or a 1. First we send it
    through a perfect channel and read it once. Both possible messages
    arrive unchanged. If a bit could flip on the way, would a received 1
    tell us which message was sent?

    ### A single bit on a perfect channel
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    message = mo.ui.radio(["0", "1"], value="0", inline=True, label="Message bit")
    message
    return (message,)


@app.cell
def _():
    def transmit(word, flipped_positions):
        # Position 1 is the leftmost digit of the transmitted word.
        received = []
        for position, bit in enumerate(word, start=1):
            if position in flipped_positions:
                bit = "1" if bit == "0" else "0"
            received.append(bit)
        return "".join(received)

    def majority(word):
        # A three-digit word always has a majority.
        return "1" if word.count("1") >= 2 else "0"

    return majority, transmit


@app.cell(hide_code=True)
def _(message, mo, transmit):
    _clean = transmit(message.value, ())
    mo.md(f"**Sent bit: {message.value}** → perfect channel → **Clean readout: {_clean}**")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### How many flips change the vote?

    The sender writes a 0 as **000** and a 1 as **111**. Those are the two
    allowed transmitted words. Each selected position flips once on the way
    to the receiver. Position 1 is on the left.

    The receiver sees the three arriving digits and chooses the value that
    appears at least twice. This rule is a **majority vote**. With a message
    of 0 and all flips switched off, all three zeros agree. What happens to
    the vote if the middle digit flips? What if the left digit also flips?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    flip_first = mo.ui.checkbox(label="Flip position 1")
    flip_middle = mo.ui.checkbox(label="Flip position 2")
    flip_last = mo.ui.checkbox(label="Flip position 3")
    show_vote = mo.ui.checkbox(label="Show the vote")
    mo.vstack([flip_first, flip_middle, flip_last, show_vote])
    return flip_first, flip_last, flip_middle, show_vote


@app.cell(hide_code=True)
def _(flip_first, flip_last, flip_middle, majority, message, mo, show_vote, transmit):
    _sent = message.value * 3
    _controls = (flip_first, flip_middle, flip_last)
    _flips = [
        position for position, control in enumerate(_controls, start=1) if control.value
    ]
    _received = transmit(_sent, _flips)
    _parts = [
        mo.md(f"**Encoded word: {_sent}** → channel → **Received word: {_received}**"),
    ]
    if show_vote.value:
        _decoded = majority(_received)
        _result = (
            "The vote recovers the sent bit."
            if _decoded == message.value
            else "The vote gives the opposite of the sent bit."
        )
        _parts.append(mo.md(
            f"Votes for 0: {_received.count('0')} · Votes for 1: {_received.count('1')}\n\n"
            f"**Decoded bit: {_decoded}**. {_result}"
        ))
    mo.vstack(_parts)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### Could 010 have started as 111?

    Now the only evidence at the receiver is **010**. The sender could have
    written **000** or **111**. Which positions must have flipped in each
    case? Would the receiver's vote distinguish the two histories?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    show_histories = mo.ui.checkbox(label="Show both histories")
    show_histories
    return (show_histories,)


@app.cell(hide_code=True)
def _(majority, mo, show_histories):
    _observed = "010"
    _parts = [mo.md(f"**Receiver's word: {_observed}**")]
    if show_histories.value:
        _table = [
            "| Possible sent word | Positions that flipped | Receiver's vote |",
            "| --- | --- | --- |",
        ]
        for _sent in ("000", "111"):
            _positions = [
                str(i) for i, (before, after) in enumerate(zip(_sent, _observed), start=1)
                if before != after
            ]
            _table.append(f"| {_sent} | {', '.join(_positions)} | {majority(_observed)} |")
        _parts.extend([
            mo.md("\n".join(_table)),
            mo.md(r"""
            **Why favor the one-flip history?** Suppose the two messages are
            equally likely and each position flips independently with the same
            probability $0<p<1/2$. From 000, getting exactly 010 requires the
            middle flip and two unchanged positions, with probability $p(1-p)^2$.
            From 111, it requires the two outer flips and one unchanged position,
            with probability $p^2(1-p)$.

            The first probability is larger because $1-p>p$. The receiver
            therefore favors 0 under these assumptions. Either history can
            still produce that same reading.
            """),
        ])
    mo.vstack(_parts)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### What would make the receiver certain?

    Can we make **010** arrive twice, once for each message? What promise
    about the number of flips would make the vote conclusive? If each
    position flips independently with probability 0.1, how much more likely
    is one history than the other when both messages start equally likely?
    [Roffe, §2, pp. 2 to 3](https://arxiv.org/pdf/1907.11157v1#page=2)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    <nav aria-label="Lesson navigation">
        <a href="http://127.0.0.1:2720/" rel="prev" target="_self">Previous lesson (3)</a>
        <span aria-hidden="true"> · </span>
        <a href="http://127.0.0.1:2722/" rel="next" target="_self">Next lesson (5)</a>
    </nav>
    """)
    return


if __name__ == "__main__":
    app.run()
