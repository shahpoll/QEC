# Lesson 10. How precisely must we locate an error to repair it?

A bit flip on wire 5 of the Shor code disturbs the middle wire in the middle block. A phase flip there leaves all the digits in that block in agreement. How could a receiver detect the phase flip? And if the checks identify only the block, is that enough information to make a repair?

## What do the eight helpers measure?

First let the message pass undisturbed. In [Lesson 9](09_shor_encoding.md) we grouped wires **1 to 3**, **4 to 6**, and **7 to 9** into three blocks. We wrote $G_+=(|000\rangle+|111\rangle)/\sqrt{2}$ and $G_-=(|000\rangle-|111\rangle)/\sqrt{2}$. An encoded message is

$$
\alpha\,G_+G_+G_+ + \beta\,G_-G_-G_- .
$$

Six helpers check the digits within the blocks. Each uses the parity measurement from [Lesson 5](05_quantum_bit_flip_detection.md) to tell us whether two wires agree. In each block the first helper compares the left and middle wires, the second the middle and right. Both 000 and 111 pass both comparisons. The first six bits are therefore zeros for any clean message.

The last two helpers compare **block signs**. Flipping all three wires exchanges 000 and 111. This operation, written $XXX$, leaves $G_+$ unchanged and sends $G_-$ to $-G_-$. The factor a state picks up under an operation that preserves its direction is called its **eigenvalue**. Here it is $+1$ or $-1$.

One helper measures the product of six $X$ operators across blocks 1 and 2. For $G_+G_+$ the two eigenvalues multiply to $(+1)(+1)=+1$. For $G_-G_-$ they multiply to $(-1)(-1)=+1$ too. Both terms in the encoded message give the same answer. Another helper compares blocks 2 and 3 in the same way. Reading the sign of even one block separately would measure the logical qubit in the 0/1 basis. If it started in a superposition, that measurement would leave it in the logical zero or logical one state corresponding to the outcome. [Roffe, §4.6, Eqs. (43) to (44), p. 15](https://arxiv.org/pdf/1907.11157v1#page=15)

We group the eight readings, the **syndrome**, into four pairs. The first three pairs refer to the three blocks in wire order. The last pair contains the two comparisons between blocks. A 0 indicates agreement (eigenvalue $+1$), a 1 disagreement ($-1$). Every clean message gives **00 00 00 00**.

**Reading the paper.** The label on Eq. (44) in [Roffe, version 1, p. 15](https://arxiv.org/pdf/1907.11157v1#page=15) says $[[9,3,3]]$, while Eq. (43) says $[[9,1,3]]$. The numbers give the number of physical qubits, the number of logical qubits and the code distance, in that order. We can check the middle number. The two orthogonal codewords in Eq. (43) span a space of dimension $2=2^1$, so there is one logical qubit. We use $[[9,1,3]]$ and the eight checks listed in Eq. (44).

## What would a flip on wire 5 change?

After encoding, allow one **Pauli error** on one wire. The three choices are a bit flip $X$, a phase flip $Z$, or $Y=iXZ$, which combines both effects. The identity $I$ leaves the wire alone. All gates, helpers and measurements are ideal.

With **Minus** as input, start with **I**. Which readings would change for $X$, $Z$, or $Y$ on wire 5? **Reveal syndrome and recovery** gives the result for the selected **Data wire**. [Run the experiment](https://shahpoll.github.io/QEC/experiments/10_shor_recovery.html) · [Notebook source](../notebooks/10_shor_recovery.py)

| Error | Block 1 | Block 2 | Block 3 | Sign comparisons | Recovery in gate order |
| --- | --- | --- | --- | --- | --- |
| Clean | 00 | 00 | 00 | 00 | Leave the wires alone |
| $X_5$ | 00 | 11 | 00 | 00 | $X_5$ |
| $Z_5$ | 00 | 00 | 00 | 11 | $Z_4$ |
| $Y_5$ | 00 | 11 | 00 | 11 | $X_5$ then $Z_4$ |

Wire 5 lies between wires 4 and 6. A bit flip, $X_5$, breaks agreement with both neighbors, giving 11 in block 2. This is the middle-wire syndrome from [Lesson 6](06_quantum_bit_flip_correction.md).

A phase flip, $Z_5$, changes the sign of the 111 term in block 2. This exchanges $G_+$ and $G_-$. The digits within the block still agree, but its sign now differs from both neighbors. Only the last pair reads 11. A $Y_5$ error triggers both kinds of disagreement. The factor $i$ multiplying the entire state leaves the detector probabilities unchanged. [Roffe, §4.6, Table 4, p. 16](https://arxiv.org/pdf/1907.11157v1#page=16)

## Why can wire 4 repair a phase flip on wire 5?

A $Z_4$ and a $Z_5$ produce the same syndrome. To check whether $Z_4$ repairs either case, follow the two block words. On 000 neither gate changes a sign. On 111 each gate contributes a minus sign, so their product $Z_4Z_5$ leaves 111 unchanged as well. After a $Z_5$ error, applying $Z_4$ therefore restores every superposition of the two block words. After a $Z_4$ error, applying it again also restores the state. Distinct physical errors can have the same action on every encoded state. This property is called **degeneracy**. [Roffe, §4.6, same-block recovery, p. 16](https://arxiv.org/pdf/1907.11157v1#page=16) · [Spencer et al., §3.3, Fig. 5 and explanation, pp. 23 to 24](https://arxiv.org/pdf/2605.29137v1#page=23)

Across all four pairs, **10** points left, **11** to the middle, and **01** to the right. Within a block the pair selects the wire for an $X$ repair. The final pair selects a block for a $Z$ repair, and we use that block's first wire. A 00 pair calls for no repair of that kind. If the $Y$ error moves from wire 5 to wire 9, which pairs would change?

## Did the repair preserve the message?

~~~python
damaged = shor_code.pauli(encoded, "Y", 5)
branches = shor_code.measure_syndromes(damaged)
for syndrome, (probability, branch) in branches.items():
    repaired = shor_code.recover(branch, syndrome)
~~~

A **branch** is the data state conditional on a particular helper record. The [simulator](../notebooks/shor_code.py) calculates the effect of each ideal check directly on the nine data wires. Each single-wire Pauli error here has just one possible record. The recovery function receives the branch and its syndrome. The selected gate and wire stay hidden from the receiver.

For a known minus input, undoing the encoder and applying $H$ to the message should give detector 1 with certainty. A direct 0/1 readout on a fresh preparation would give each outcome with probability $1/2$. The notebook also compares the full recovered and clean states. Their squared overlap is called **fidelity**. A value of 1 means the states agree up to an overall phase.

## Why is the distance three?

How few wires can we disturb with Pauli errors and still change the logical message while all eight checks pass? That minimum is the **code distance**, the last number in $[[9,1,3]]$.

- **One or two wires.** An $X$ or $Y$ flips a digit. With at most two wires affected, we cannot flip a whole block, so at least one adjacent pair disagrees. That leaves only $Z$ errors to consider. A single $Z$, or two in different blocks, changes some block signs and leaves others alone. A sign check catches the difference. Two $Z$ errors in the same block pass every check, but we just saw that they leave the message unchanged.
- **Three wires.** Try $X_1X_2X_3$. Exchanging 000 and 111 throughout the first block preserves $G_+$ and negates $G_-$. The digits within each block still agree and the block signs still match. Yet the two logical amplitudes change from $(\alpha,\beta)$ to $(\alpha,-\beta)$. An encoded plus becomes an encoded minus.

This also explains the one-wire guarantee. If two single-wire Pauli errors give the same syndrome, applying one after the other cancels every disagreement. They touch at most two wires, so the combined operation must leave the message unchanged up to an overall phase. A repair for one therefore works for the other. [Check the cases in Python](../tests/test_shor_code.py)

**For discussion.** If one of us chooses a $Y$ error and shares only the eight readings, can the other choose both recovery gates? Which pair identifies the flipped wire, and which pair identifies the block whose sign changed?

[Lesson index](../README.md#reading-together) · [Next · 11. What do the helpers see when a wire rotates only partway?](11_coherent_rotation.md)
