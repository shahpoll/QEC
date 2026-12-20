# Lesson 3. What does a controlled gate do to two qubits?

Two qubits prepared in $|00\rangle$ give two certain zeros when we read them in the 0/1 basis. Can we arrange for the two detectors to **agree every time** even though either detector alone is equally likely to read 0 or 1? We will use the Hadamard from [Lesson 2](02_relative_phase.md) and a gate that lets one wire control a flip on the other. Preparation, gates, and measurements are ideal throughout.

## Which wire does the gate flip?

In $|10\rangle$, the **left digit is qubit 1**, drawn on the top wire. The right digit is qubit 2, drawn below. A direct readout of this state gives 1 from the top detector and 0 from the bottom one. The four possible joint readouts are 00, 01, 10, and 11. We use that order for every list of four amplitudes or probabilities. [Roffe, Appendix A, p. 26](https://arxiv.org/pdf/1907.11157v1#page=26)

The **controlled-NOT** (CNOT) uses qubit 1 as its control and qubit 2 as its target. A 0 on the control leaves the target alone. A 1 on the control flips the target. What difference does the order of the digits make for inputs 01 and 10?

| Input | Control | What happens to the target? | Output |
| --- | --- | --- | --- |
| 00 | 0 | Stays 0 | 00 |
| 01 | 0 | Stays 1 | 01 |
| 10 | 1 | Flips from 0 to 1 | 11 |
| 11 | 1 | Flips from 1 to 0 | 10 |

The [two-wire notebook](https://shahpoll.github.io/QEC/experiments/03_two_wires.html) lets us choose a **CNOT input** and check it with **Show CNOT output**. Each row gives the gate's action on one basis state. A superposition follows those same rows, one term at a time. [Roffe, Appendix C.3, p. 28](https://arxiv.org/pdf/1907.11157v1#page=28)

## How can two uncertain readings always agree?

Starting in 00, we apply $H$ to wire 1 and then CNOT from wire 1 to wire 2. The diagram reads from left to right. The filled dot and circled plus belong to **one** gate. Both measurements come at the end.

~~~text
wire 1 (control)  |0⟩ ── H ── ● ── measure 0/1
                              │
wire 2 (target)   |0⟩ ─────── ⊕ ── measure 0/1
~~~

1. **After $H$ on wire 1**, the top qubit is in $|+\rangle$ and the bottom qubit is still in $|0\rangle$. We write this joint state as $|+0\rangle=(|00\rangle+|10\rangle)/\sqrt{2}$. The second digit is zero in both terms.
2. **After CNOT**, the $|00\rangle$ term stays put and the $|10\rangle$ term becomes $|11\rangle$. A gate acts on each term and carries its amplitude along. The resulting state is $|\Phi^+\rangle=(|00\rangle+|11\rangle)/\sqrt{2}$, pronounced “phi plus.” This is a **Bell pair**.
3. **At readout**, squaring the magnitudes gives $(1/2,0,0,1/2)$. In every trial the readings agree. Either detector alone has equal chances of giving 0 or 1. A finite set of trials can still contain different counts of 00 and 11. [Spencer et al., §2.3, Fig. 2 and Eq. (2.32), p. 15](https://arxiv.org/pdf/2605.29137v1#page=15)

**Did CNOT copy the plus state?** Two independent copies would be $|++\rangle$. Expanding that product gives $(|00\rangle+|01\rangle+|10\rangle+|11\rangle)/2$. The chance of 01 would be $1/4$. Our circuit gives 01 probability zero. Its output is **entangled**. Describing the pair requires a joint state, and assigning a separate pure state to each wire cannot reproduce that state. CNOT copies either 0/1 basis value onto a blank target. For a plus input it creates the Bell pair. This illustrates the **no-cloning theorem**, which rules out a device that perfectly copies every possible input state. [Spencer et al., §2.1, Examples 2.1 to 2.2, pp. 9 to 10](https://arxiv.org/pdf/2605.29137v1#page=9) · [§3.2, no-cloning theorem, p. 19](https://arxiv.org/pdf/2605.29137v1#page=19)

### Which amplitudes does CNOT exchange?

The gate table gives us a short Python calculation. Only 10 and 11 exchange places, so their amplitudes move with them.

~~~python
from math import sqrt

s = 1 / sqrt(2)
a00, a01, a10, a11 = s, 0, s, 0       # After H on wire 1
a10, a11 = a11, a10                   # CNOT exchanges 10 and 11
probabilities = [abs(a)**2 for a in (a00, a01, a10, a11)]
~~~

Python reads both old values on the right before assigning their new positions. The last line squares each amplitude's magnitude in our chosen order.

## Could an ordinary coin give the same readings?

Toss a fair coin before each trial. For heads prepare $|00\rangle$ and for tails prepare $|11\rangle$. This is a **mixture** of two preparations. A direct 0/1 readout produces exactly the same probabilities as the Bell pair. What if we apply $H$ to **both** wires before readout, as we did to one wire in Lesson 2?

For $|00\rangle$, the two Hadamards give $|++\rangle$ with amplitudes $(1,1,1,1)/2$. For $|11\rangle$, they give $|--\rangle$ with amplitudes $(1,-1,-1,1)/2$. We use these two lines differently depending on what we prepared.

- **Bell pair.** Its two terms belong to the same superposition. Add the two amplitude lists with their original weights $1/\sqrt{2}$, then square. The contributions to 01 and 10 cancel. Those to 00 and 11 add, restoring $|\Phi^+\rangle$.
- **Coin mixture.** Either individual preparation gives probability $1/4$ for each readout after the Hadamards. We average those probabilities over the coin toss. For example, $P(01)=\tfrac12\times\tfrac14+\tfrac12\times\tfrac14=\tfrac14$. The coin selected just one preparation for that trial, so its alternatives carry no relative phase that could produce cancellation. [Spencer et al., §3.4, Definition 3.1 and Eq. (3.26), p. 24](https://arxiv.org/pdf/2605.29137v1#page=24)

| Preparation | Apply $H$ to both before readout? | $P(00)$ | $P(01)$ | $P(10)$ | $P(11)$ |
| --- | --- | --- | --- | --- | --- |
| Bell pair | No | 1/2 | 0 | 0 | 1/2 |
| Random 00 or 11 | No | 1/2 | 0 | 0 | 1/2 |
| Bell pair | Yes | 1/2 | 0 | 0 | 1/2 |
| Random 00 or 11 | Yes | 1/4 | 1/4 | 1/4 | 1/4 |

The notebook's **Preparation** selector offers **Bell pair** and **Random 00 or 11**. With **Apply H to both before readout** selected, **Show probabilities** gives the chance of 01 for either source.

## What could one pair of readings establish?

1. In the Bell circuit, 10 appears after the first gate. Where does that term go at CNOT, and why is a final 10 impossible in a direct readout?
2. An unknown source is one of the two preparations in the last table. Which readout setting would make a single 01 decisive? Under that same setting, what could we infer from a single 00?

[Notebook source](../notebooks/03_two_wires.py) · [Lesson index](../README.md#reading-together) · [Next · 4. Can three bits protect one message?](04_classical_repetition.md)
