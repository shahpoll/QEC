# Lesson 6. Which wire should we flip back?

In [Lesson 5](05_quantum_bit_flip_detection.md), either single bit flip made the same helper report a disagreement. With three data wires, we can check two neighboring pairs. If only one wire flips, could those two readings tell the receiver where to act?

## How is one qubit stored on three wires?

The message on wire 1 has amplitudes $\alpha$ and $\beta$, with $|\alpha|^2+|\beta|^2=1$. Wires 2 and 3 start in $|0\rangle$. The three digits in a ket refer to wires **1, 2, 3** from left to right. Wire 1 controls a CNOT onto wire 2, then another onto wire 3. Following the two terms by hand gives

$$
\alpha|000\rangle+\beta|100\rangle
\longrightarrow \alpha|000\rangle+\beta|110\rangle
\longrightarrow \alpha|000\rangle+\beta|111\rangle .
$$

The last expression stores one **logical qubit**, the original two amplitudes shared across three physical wires. Its basis states are $|0_L\rangle=|000\rangle$ and $|1_L\rangle=|111\rangle$. In either term all three digits agree. A clean transmission therefore gives agreement for both neighboring pairs. [Roffe, §3.1, pp. 8 to 9](https://arxiv.org/pdf/1907.11157v1#page=8)

## What does a middle-wire flip look like to the helpers?

Each pair gets its own helper initially in 0. Apply two CNOTs in succession, one controlled by each wire in the pair. Both target the same helper, just as in Lesson 5. We measure both helpers in the 0/1 basis and record the results in the order **(1, 2), then (2, 3)**. Each helper gives 0 for agreement and 1 for disagreement. The two-bit record is the **syndrome**. The selected error happens after encoding and before the checks. All gates and measurements are ideal.

Suppose at most one $X$ (bit flip) occurred. A flip on wire 2 changes 000 to 010 and 111 to 101. Which of the two pairs disagrees in 010? What about 101?

| Error applied | Data entering the checks | Syndrome | Recovery chosen from syndrome |
| --- | --- | --- | --- |
| None | $\alpha\lvert000\rangle+\beta\lvert111\rangle$ | 00 | Do nothing |
| $X_1$ | $\alpha\lvert100\rangle+\beta\lvert011\rangle$ | 10 | Flip wire 1 |
| $X_2$ | $\alpha\lvert010\rangle+\beta\lvert101\rangle$ | 11 | Flip wire 2 |
| $X_3$ | $\alpha\lvert001\rangle+\beta\lvert110\rangle$ | 01 | Flip wire 3 |

Both pairs disagree in 010, and both disagree in 101. The full state after the checks is $(\alpha|010\rangle+\beta|101\rangle)|11\rangle_{\mathrm{helpers}}$. Reading the helpers tells us where to act and preserves both data amplitudes. A second $X_2$ returns 010 to 000 and 101 to 111. This restores the encoded state for any $\alpha,\beta$, including the encoded plus state $|+_L\rangle=(|000\rangle+|111\rangle)/\sqrt2$. [Roffe, §3.1, Fig. 3 and Table 2, p. 9](https://arxiv.org/pdf/1907.11157v1#page=9)

The [correction notebook](https://shahpoll.github.io/QEC/experiments/06_quantum_bit_flip_correction.html) starts with **Plus** as the **Input state** and **No error** under **Error after encoding**. **X on 1**, **X on 2**, and **X on 3** let us compare the three locations. **Reveal syndrome and recovery** shows what the receiver does given only the two helper readings.

### How does Python choose the recovery wire?

~~~python
recovery_wire = {"00": None, "10": 1, "11": 2, "01": 3}
first_check = "0"
second_check = "1"
syndrome = first_check + second_check
wire_to_flip = recovery_wire[syndrome]
~~~

The quotes make each reading a piece of text. Joining “0” to “1” keeps the leading zero and gives the dictionary key “01”. Looking it up selects wire 3. Python's value *None* means to leave the wires alone.

## When two flips look like one

With **Zero** as input, the clean word is 000. **X on 1 and 2** gives 110. A single flip on wire 3 gives 001. How would the receiver distinguish these histories? For both words the first pair agrees and the second disagrees, giving 01. The rule applies $X_3$ to either word. It returns 001 to 000 and turns 110 into 111. In the second case the receiver now holds a valid encoding of **1**, although the sender encoded **0**. Both checks would pass if repeated.

For a general input, the two errors together with the mistaken recovery flip all three wires. The result is $\alpha|111\rangle+\beta|000\rangle$. This exchange of the logical basis states is called **logical $X$**. A plus input hides the failure because its two amplitudes are equal. The notebook's **Unequal with a minus sign** input makes the exchange visible in the final amplitude column. [Roffe, §3.2, Eq. (26), p. 9](https://arxiv.org/pdf/1907.11157v1#page=9)

## A phase flip that passes both checks

With **Plus** as input, **Z on 1** changes the sign of the 111 amplitude. The encoded plus state becomes $(|000\rangle-|111\rangle)/\sqrt2=|-_L\rangle$, the encoded minus state. The relative phase has changed, yet the digits still agree in each term. The helpers read 00 and the rule leaves the wires alone. [Roffe, §3.2, Eq. (28), p. 10](https://arxiv.org/pdf/1907.11157v1#page=10) · [Spencer et al., §3.2, Eqs. (3.21) to (3.22), pp. 21 to 22](https://arxiv.org/pdf/2605.29137v1#page=21)

How could we detect that sign? Undo the encoder by applying CNOT from wire 1 to wire 3 and then from wire 1 to wire 2. The two encoded terms return to 000 and 100, leaving $|-\rangle$ on wire 1 and 00 on the others. A final $H$ on wire 1 followed by a 0/1 measurement gives 1 with certainty. The clean plus input would give 0 in the same test. This final measurement uses the decoded data wire itself to check a **known preparation**. [Lesson 2, reading the relative sign](02_relative_phase.md)

## Why do two papers give different bits for wire 1?

Devitt, Munro and Nemoto check **(1, 2), then (1, 3)**. Flipping wire 1 of 000 gives 100. Both of their pairs disagree, giving 11. With Roffe's neighboring pairs only the first disagrees, giving 10. Both tables identify wire 1. [Devitt et al., §IV, Fig. 3 and Table I, p. 8](https://arxiv.org/pdf/0905.2794v4#page=8) · [Roffe, §3.1, Table 2, p. 9](https://arxiv.org/pdf/1907.11157v1#page=9)

There is also a repeated ket in Eq. (25) of Roffe's version 1. Flipping wire 1 of 000 gives **100**. Flipping wire 1 of 111 gives **011**. Those are the two words in the wire-1 row of our table. [Roffe, §3.1, Eq. (25), p. 8](https://arxiv.org/pdf/1907.11157v1#page=8)

## How much do the two readings establish?

1. The middle wire of an encoded plus state flips. Where does each data term go when the receiver applies the recovery selected by the two helpers?
2. Suppose all we know is that the helpers read 01. Which two histories fit? Which input would make a mistaken recovery visible?
3. Both helpers read 00. Which final readout on a known plus input could still reveal an error?

[Notebook source](../notebooks/06_quantum_bit_flip_correction.py) · [Lesson index](../README.md#reading-together) · [Next · 7. How can two helpers see a phase flip?](07_phase_flip_correction.md)
