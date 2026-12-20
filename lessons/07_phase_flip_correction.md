# Lesson 7. How can two helpers see a phase flip?

In [Lesson 6](06_quantum_bit_flip_correction.md), a phase flip changed the relative sign of two amplitudes while the 0/1 digits still agreed. Both helpers read 0. What if we encode the message in the plus/minus basis and ask the helpers to compare neighboring signs?

## What do the three signs represent?

Begin with one qubit $\alpha|0\rangle+\beta|1\rangle$ and two fresh zero wires. Apply CNOT from wire 1 to wire 2, then from wire 1 to wire 3. We now have $\alpha|000\rangle+\beta|111\rangle$. Add a Hadamard ($H$) to **each** wire. Since $H|0\rangle=|+\rangle$ and $H|1\rangle=|-\rangle$, the encoded message becomes

$$
|\psi_L\rangle=\alpha|+++\rangle+\beta|---\rangle .
$$

Each sign **inside** a ket names one wire's basis state, from wire 1 on the left to wire 3 on the right. The amplitudes $\alpha$ and $\beta$ **outside** the kets belong to the two whole strings. With a clean transmission the neighbors agree in both strings. A helper that reports agreement as 0 will therefore read 0 for either neighboring pair, whatever the message. [Spencer et al., §3.2, Eq. (3.23), p. 22](https://arxiv.org/pdf/2605.29137v1#page=22)

## Why does a phase flip on the middle wire give two disagreements?

The phase-flip gate $Z$ exchanges the two basis states, $Z|+\rangle=|-\rangle$ and $Z|-\rangle=|+\rangle$. On wire 2 it takes $|+++\rangle$ to $|+-+\rangle$ and $|---\rangle$ to $|-+-\rangle$. In either string, which neighbor still agrees with the middle wire? [Lesson 2, the action of a phase flip](02_relative_phase.md)

We can use the familiar 0/1 parity circuit to read the two comparisons. A Hadamard on each data wire temporarily converts the sign strings to 010 and 101. Both helpers start in zero.

1. Wires 1 and 2 each control one CNOT onto helper A. It ends in 1 when the two digits disagree.
2. Wires 2 and 3 each control one CNOT onto helper B. It ends in 1 when these digits disagree.
3. Read A and B in the 0/1 basis, writing A first. Undo the three basis-changing Hadamards on the data. For the middle-wire error the helpers read **11** with certainty. Both data terms produced this reading, so their relative amplitudes survive.

In the original sign basis these are the checks $X_1X_2$ and $X_2X_3$. To see why, use $X|+\rangle=|+\rangle$ and $X|-\rangle=-|-\rangle$. Applying $X$ on both members of a pair multiplies their two signs. The product is $+1$ for agreement and $-1$ for disagreement. The helper reports these as 0 and 1. Together the two readings, in the order (A, B), form the *syndrome*. [Roffe, §4.6, Eqs. (39) to (40), p. 15](https://arxiv.org/pdf/1907.11157v1#page=15)

| Selected error | Sign words carrying α and β, respectively | Syndrome (A, B) | Recovery from the readings |
| --- | --- | --- | --- |
| None | +++ and --- | 00 | Do nothing |
| $Z_1$ | -++ and +-- | 10 | Apply $Z_1$ |
| $Z_2$ | +-+ and -+- | 11 | Apply $Z_2$ |
| $Z_3$ | ++- and --+ | 01 | Apply $Z_3$ |

If at most one phase flip occurred, 11 identifies wire 2. Applying $Z_2$ returns $|+-+\rangle$ to $|+++\rangle$ and $|-+-\rangle$ to $|---\rangle$. Each term carries its original amplitude, so the whole message returns. We assume the chosen error occurred after encoding and the preparation, gates, helpers and measurements are ideal.

## What can two agreements miss?

With **Plus** as the input, **Reveal syndrome and recovery** shows how each single $Z$ compares with **No error**. Leave the input at **Plus** and change the error to **X on 1**. This time $X$ leaves the first wire's plus state alone and multiplies its minus state by $-1$. Here is what changes in the encoded message. [Run the experiment](https://shahpoll.github.io/QEC/experiments/07_phase_flip_correction.html) · [Notebook source](../notebooks/07_phase_flip_correction.py)

$$
\frac{|+++\rangle+|---\rangle}{\sqrt2}
\longrightarrow
\frac{|+++\rangle-|---\rangle}{\sqrt2}.
$$

Both sign words still have three matching signs. The helpers read **00**, and the receiver leaves the data alone. To test this known message, undo the encoder (three $H$ gates, then the two CNOTs in reverse order). The decoded qubit is now $|-\rangle$. A final Hadamard followed by 0/1 measurement gives **1 with certainty**. The same test on the clean plus input gives **0 with certainty**. A physical $X$ on this code has acted as a logical $Z$.

### How Python gets 11 from the middle-wire error

~~~python
word = "+-+"
first = int(word[0] != word[1])
second = int(word[1] != word[2])
syndrome = f"{first}{second}"
~~~

Python numbers string positions starting at zero. Each comparison asks whether the two signs differ. A true comparison becomes 1 and a false one becomes 0. The strings “+-+” and “-+-” therefore both give “11”. The helpers reveal the two disagreements while leaving the relative amplitudes intact.

## Two readings of the same message

For a single $Z$ on a wire of your choice, which helpers respond, and where does the repair send each of the two sign strings? Now compare a clean plus input with that same input after $X_1$. Both give syndrome 00. What happens if we undo the encoder and measure the recovered qubit in the plus/minus basis?

[Lesson index](../README.md#reading-together) · [Next · 8. What can two Bell-pair checks tell us?](08_bell_parity.md)
