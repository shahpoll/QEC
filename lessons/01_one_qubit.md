# Lesson 1. What reaches the detector?

We prepare one qubit in the state called *ket zero*, send it down a wire, and place a detector at the far end. If nothing disturbs the qubit along the way, **could the detector ever read 1?**

We can change one thing about that journey by inserting a *gate*, an operation on the qubit, before the detector. The four circuits below use the same preparation and the same ideal detector. Only the gates change. We can follow the amplitudes by hand or see them at each step in the [one-qubit notebook](https://shahpoll.github.io/QEC/experiments/01_one_qubit.html).

## How to read a qubit state

We write ket zero as $|0\rangle$. It is the state that gives 0 with certainty in the measurement we use here. The state $|1\rangle$ gives 1 with certainty. This choice of readout is called *measurement in the computational basis*, or the 0/1 basis.

We can write a state as $a|0\rangle+b|1\rangle$, or simply as the pair $(a,b)$ in that order. The two numbers are called *amplitudes*. The bars around $a$ in $|a|$ mean its magnitude. Squaring that magnitude gives $|a|^2$, the probability of measuring 0. The probability of measuring 1 is $|b|^2$. The two probabilities sum to 1. A single measurement gives one outcome, and the qubit then occupies the corresponding basis state. The probabilities describe what to expect across fresh preparations. [Roffe, Appendix A, p. 26](https://arxiv.org/pdf/1907.11157v1#page=26) · [Appendix C.4, p. 28](https://arxiv.org/pdf/1907.11157v1#page=28)

## One wire, four circuits

1. **Do nothing (I).** The input pair is $(1,0)$. What should the measurement report? The identity gate $I$ leaves the pair alone. The state is $|0\rangle$, so $P(0)=1$ and $P(1)=0$. This gives us a baseline for every later example.

2. **Flip once (X).** The $X$ gate exchanges the two amplitudes. Where does the initial pair go? Swapping $(1,0)$ gives $(0,1)$, the state $|1\rangle$. Now $P(0)=0$ and $P(1)=1$. That change is why $X$ is called a bit flip.

3. **Apply H once.** $H$ stands for *Hadamard*. Applying it means forming two new amplitudes from the old ones. For outcome 0 we take their sum, for outcome 1 their difference, and in both cases we divide by $\sqrt{2}$. Starting from $(1,0)$, both new amplitudes are $1/\sqrt{2}$. The state is now $(|0\rangle+|1\rangle)/\sqrt{2}$. Squaring each magnitude gives $P(0)=P(1)=1/2$. A single readout still gives one bit.

4. **Apply H twice.** This time both gates act before we measure. What happens when the next $H$ takes the sum and difference of two equal amplitudes? Writing $s=1/\sqrt{2}$, the second gate gives $\big((s+s)/\sqrt{2},\,(s-s)/\sqrt{2}\big)=(1,0)$. The contributions add for outcome 0 and cancel for outcome 1. The final state is $|0\rangle$, so $P(0)=1$ and $P(1)=0$.

The timing of the measurement matters. In the fourth example the second gate acts on the entire state left by the first. If we measured in the 0/1 basis between the gates, that measurement would leave either $|0\rangle$ or $|1\rangle$. Applying $H$ to either of those states gives equal chances at the final detector. [Roffe, Appendix C.1, Eq. (C3), p. 28](https://arxiv.org/pdf/1907.11157v1#page=28)

## Reading the Python

Here is the single Hadamard acting on the two amplitudes of $|0\rangle$.

~~~python
from math import sqrt

a, b = 1, 0
a, b = (a + b) / sqrt(2), (a - b) / sqrt(2)
p_zero, p_one = abs(a)**2, abs(b)**2
~~~

Python evaluates both expressions on the right using the old values of $a$ and $b$, then assigns the two results. The last line takes each amplitude's magnitude and squares it. These are the probabilities predicted by the model. Python represents $\sqrt{2}$ approximately, so a computed probability can differ from the exact fraction by a tiny rounding error.

There is a small discrepancy in version 1 of Roffe’s guide. Its Hadamard matrix in Eq. (C2) omits $1/\sqrt{2}$. Using that printed matrix on $(1,0)$ gives $(1,1)$, whose squared magnitudes sum to 2. The factor in the next equation, (C3), makes the probabilities sum to 1 and gives the gate used here. [Roffe, Appendix C.1, pp. 27 to 28](https://arxiv.org/pdf/1907.11157v1#page=27)

## What would change if we measured halfway?

Suppose two detectors give us different reports. One sits just after the first Hadamard. The other sits at the end of a separate two-Hadamard circuit with nothing between the gates. What readings could each detector record? Now imagine inserting a detector between the gates of that second circuit. Which step of our cancellation argument would change?

[Previous · 0. Before the detector](00_before_the_detector.md) · [Notebook source](../notebooks/01_one_qubit.py) · [Lesson index](../README.md#reading-together) · [Next · 2. What can a minus sign change?](02_relative_phase.md)
