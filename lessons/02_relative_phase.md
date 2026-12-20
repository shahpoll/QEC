# Lesson 2. What can a minus sign change?

We start with the circuit from [Lesson 1](01_one_qubit.md). A Hadamard gate ($H$) acts on $|0\rangle$, and a detector reads 0 or 1 with equal probability. This 0/1 readout is a measurement in the **computational basis**. Suppose we change the sign of just one amplitude. How could we tell at the detector?

## Which readout can distinguish plus from minus?

Let $s=1/\sqrt{2}$. The preparation gate makes the plus state $|+\rangle=s|0\rangle+s|1\rangle$, with amplitudes $(s,s)$ in 0/1 order. The **phase-flip gate** $Z$ takes any pair $(a,b)$ to $(a,-b)$. Acting on the plus state, it gives the minus state $|-\rangle=s|0\rangle-s|1\rangle$. The sign of the second amplitude relative to the first is an example of **relative phase**. [Spencer et al., §2.3, Eqs. (2.28) to (2.29), p. 14](https://arxiv.org/pdf/2605.29137v1#page=14)

Each row starts with a fresh $|+\rangle$. The optional $Z$ comes first, then an optional second $H$, then one ideal 0/1 measurement. With all gates ideal, which settings make a particular outcome certain?

| Apply $Z$? | Apply $H$ before readout? | Final amplitudes | Chance of 0 | Chance of 1 |
| --- | --- | --- | --- | --- |
| No | No | $(s,s)$ | $1/2$ | $1/2$ |
| Yes | No | $(s,-s)$ | $1/2$ | $1/2$ |
| No | Yes | $(1,0)$ | $1$ | $0$ |
| Yes | Yes | $(0,1)$ | $0$ | $1$ |

For the first two rows, $|s|^2=|-s|^2=1/2$. Even if we repeat this readout on many fresh preparations, both states predict the same distribution.

In the last two rows, $H$ combines the amplitudes before the detector sees them. Its output pair is $\big((a+b)/\sqrt{2},(a-b)/\sqrt{2}\big)$. For $(s,s)$ the sum is $2s$ and the difference is zero. For $(s,-s)$ the sum is zero and the difference is $2s$. Since $2s/\sqrt{2}=1$, a different outcome is certain in each case. This addition and cancellation of amplitudes is **interference**. Applying $H$ and then measuring 0/1 gives a measurement in the **plus/minus basis**. A 0 identifies our incoming plus state and a 1 identifies our incoming minus state. [Spencer et al., §2.3, Eq. (2.29), p. 14](https://arxiv.org/pdf/2605.29137v1#page=14)

In the [relative-phase notebook](https://shahpoll.github.io/QEC/experiments/02_relative_phase.html), **Apply Z** and **Apply H before readout** select a row. **Show the calculation** follows its amplitudes through the gates. The percentages give the model's chances on each run. With 50% chances, a finite set of trials can still give unequal counts.

### How does Python update the two amplitudes?

Here is the last row. To work out another row, skip the line for any gate that row omits.

~~~python
from math import sqrt

s = 1 / sqrt(2)
a, b = s, s
a, b = a, -b                                 # Apply Z
a, b = (a + b) / sqrt(2), (a - b) / sqrt(2)  # Apply H
p_zero, p_one = abs(a)**2, abs(b)**2
~~~

Both expressions on the right use the current pair before Python assigns the new pair. The final line squares each amplitude's magnitude.

## What happens on the second reading?

Start again with $|+\rangle$. This time we measure **the same qubit** twice in the 0/1 basis, with no gate, noise, or fresh preparation in between. We use an ideal **projective measurement**, which leaves the qubit in the state just recorded, either $|0\rangle$ or $|1\rangle$. Could the record begin with 0 and end with 1?

The first readout gives 0 or 1 with equal probability. If it gives 0, the second readout measures $|0\rangle$ and gives 0 with certainty. The same reasoning gives a second 1 after a first 1. These are **conditional probabilities**. Once we know the first result, the chance of a different second result is zero. [Spencer et al., §2.2, Example 2.3, Eqs. (2.22) to (2.25), p. 13](https://arxiv.org/pdf/2605.29137v1#page=13)

For the **joint probability** of a whole record, multiply the chance of its first result by the chance of its second result given the first. For example, $P(00)=(1/2)\times 1=1/2$. Written in time order, the four records have probabilities

$$
P(00)=\tfrac12,\quad P(01)=0,\quad P(10)=0,\quad P(11)=\tfrac12.
$$

In the notebook, **Suppose the first readout was** lets us choose which recorded outcome to follow. **Show the second readout** gives the chance of its repeat and the chance of the whole two-reading record.

## Which single reading settles the question?

1. A source promises a plus state or a minus state. Which two rows show how to distinguish them in one ideal reading? Where does each pair of amplitudes cancel?
2. The detector just read 1. What chance does the same qubit have of giving another 1? What changes if we prepare a fresh $|+\rangle$ before the second readout?

[Notebook source](../notebooks/02_relative_phase.py) · [Lesson index](../README.md#reading-together) · [Next · 3. What does a controlled gate do to two qubits?](03_two_wires.md)
