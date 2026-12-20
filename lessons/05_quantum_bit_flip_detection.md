# Lesson 5. Can a helper spot a bit flip without reading the message?

In [Lesson 4](04_classical_repetition.md), the receiver read three ordinary bits and counted the ones. Now the message is a qubit that may be in a superposition. A direct 0/1 measurement could select one of its terms. Could a separate qubit tell us whether two data wires agree while preserving the amplitudes that carry the message?

## Which two-wire states carry the message?

Wire 1 starts in $\alpha|0\rangle+\beta|1\rangle$. The letters $\alpha$ and $\beta$ are its amplitudes, with $|\alpha|^2+|\beta|^2=1$. Wire 2 starts in $|0\rangle$. We write wire 1 on the **left** of a two-digit ket. With wire 1 controlling a CNOT onto wire 2, $|00\rangle$ stays put and $|10\rangle$ becomes $|11\rangle$. Following both terms through the gate gives the encoded state

$$
\alpha|00\rangle+\beta|11\rangle.
$$

One qubit's worth of information now lives in the pair. For a plus input we recover the Bell pair from [Lesson 3](03_two_wires.md). The two allowed strings, 00 and 11, contain an even number of ones. We call that **even parity**. The other two strings, 01 and 10, each contain one 1 and have **odd parity**. For a pair of wires, asking about parity amounts to asking whether their digits agree. [Roffe, §3, Eqs. (12) to (16), p. 6](https://arxiv.org/pdf/1907.11157v1#page=6)

## What does the helper record?

The third qubit is the **helper**, also called an *ancilla*. It starts in $|0\rangle$. Data wire 1 controls a CNOT onto the helper, then data wire 2 controls a second CNOT onto the same helper. Each data digit of 1 toggles it. After both gates we read **only the helper**, in the 0/1 basis. The order of a three-digit ket is **wire 1, wire 2, helper**.

Read the check from left to right. Each filled dot controls the circled plus below it. The vertical line from wire 1 passes across wire 2 on its way to the helper.

~~~text
wire 1          ──●────────
                  │
wire 2          ──┼───●────
                  │   │
helper in |0⟩   ──⊕───⊕──── measure 0/1
~~~

For $|11\rangle$, the helper goes from 0 to 1 at the first gate and back to 0 at the second. For $|00\rangle$, it stays at 0 throughout. Both terms leave the helper in the same state. On a clean transmission the joint output is $(\alpha|00\rangle+\beta|11\rangle)|0\rangle$, so even a receiver who knows neither amplitude can predict a helper reading of 0.

Spencer and colleagues draw these two data-controlled CNOTs. Roffe uses a different circuit for the same check. A Hadamard prepares the helper, which then controls a phase flip on each data wire ($Z_1Z_2$). A final Hadamard on the helper turns its relative sign into a 0/1 reading. In both circuits an even pair gives 0 and an odd pair gives 1. [Spencer et al., §3.2, Fig. 3, p. 20](https://arxiv.org/pdf/2605.29137v1#page=20) · [Roffe, §3, Fig. 2, p. 6](https://arxiv.org/pdf/1907.11157v1#page=6)

## Does an odd reading identify the wire?

Insert a bit flip between the encoder and the helper gates. $X_1$ swaps 0 and 1 on the left data wire, and $X_2$ does the same on the right. All other operations remain ideal. The one-bit record from the helper is called the **syndrome**. Would exchanging the location of a single flip change that reading?

| Flip applied | Data entering the helper check | Helper reading |
| --- | --- | --- |
| None | $\alpha\lvert00\rangle+\beta\lvert11\rangle$ | 0 (even) |
| Wire 1 | $\alpha\lvert10\rangle+\beta\lvert01\rangle$ | 1 (odd) |
| Wire 2 | $\alpha\lvert01\rangle+\beta\lvert10\rangle$ | 1 (odd) |
| Both wires | $\alpha\lvert11\rangle+\beta\lvert00\rangle$ | 0 (even) |

The [detection notebook](https://shahpoll.github.io/QEC/experiments/05_quantum_bit_flip_detection.html) includes **Unequal with a minus sign** under **Input state**. Here $\alpha=\sqrt{3}/2$ and $\beta=-1/2$, so we can recognize each amplitude as it moves. With **Wire 1** selected under **Bit flip after encoding**, a calculation by hand gives the following state just before we measure the helper.

$$
\tfrac{\sqrt{3}}{2}|101\rangle-\tfrac12|011\rangle
=\left(\tfrac{\sqrt{3}}{2}|10\rangle-\tfrac12|01\rangle\right)|1\rangle.
$$

Both terms end in the same helper state, so we can pull $|1\rangle$ outside the parentheses. **Reveal the helper reading** gives 1 with certainty. The data keep the two amplitudes and the relative minus sign they had **after the flip**. Reading data wire 1 in the 0/1 basis would select $|10\rangle$ with probability $3/4$ or $|01\rangle$ with probability $1/4$, destroying that superposition. The helper preserves it here because both occupied terms give the same parity. [Roffe, §3, Eq. (19) and Table 1, p. 7](https://arxiv.org/pdf/1907.11157v1#page=7)

With **Zero**, **One**, or **Plus** as input, a single flip still gives 1. The same reading fits either location. The data still carry the flip when the check ends. For **Zero** with **Both wires** flipped, the data change from $|00\rangle$ to $|11\rangle$ and the helper reads 0. All that 0 certifies is agreement.

## How does the helper count two toggles?

~~~python
wire_1, wire_2 = 1, 0
helper = 0
for control in (wire_1, wire_2):
    if control == 1:
        helper = 1 - helper
~~~

The loop uses the two controls in circuit order. On the term 10 the helper flips once, ending at 1. Try 01, the other term in the worked example. The same final helper value on both terms is what allowed us to factor it out in the equation above.

## What remains unknown after one reading?

1. For an undisturbed plus input, what would we learn by measuring the helper? If we measured wire 1 directly instead, what would happen to the superposition?
2. For the unequal input, which data word carries the larger amplitude after a flip on wire 1? Where does it go after a flip on wire 2? With only the syndrome, could the receiver decide which wire to repair?

[Notebook source](../notebooks/05_quantum_bit_flip_detection.py) · [Lesson index](../README.md#reading-together) · [Next · 6. Which wire should we flip back?](06_quantum_bit_flip_correction.md)
