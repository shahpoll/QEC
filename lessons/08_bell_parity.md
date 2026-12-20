# Lesson 8. What can two Bell-pair checks tell us?

In Lesson 5 one helper compared two wires in the 0/1 basis. In Lesson 7 the helpers compared wires in the plus/minus basis. Could we ask **both questions of the same pair** and still leave its state intact? We can try this with the Bell pair whose preparation we already know.

## What do the helpers read on a clean Bell pair?

From $|00\rangle$, a Hadamard on wire 1 followed by a CNOT from wire 1 to wire 2 prepares $|\Phi^+\rangle=(|00\rangle+|11\rangle)/\sqrt2$. Wire 1 is the left digit. We use ideal gates and a fresh helper for each check. [Lesson 3, preparing the Bell pair](03_two_wires.md)

1. **Check $ZZ$.** Start a helper in 0. Apply one CNOT from each data wire into that helper and measure the helper in 0/1. The two 0s in 00 leave it alone. The two 1s in 11 toggle it twice. Either term therefore gives helper **0**. Measuring the helper preserves the superposition of 00 and 11.
2. **Check $XX$.** Apply an $H$ to each data wire, repeat the same parity measurement using a fresh helper, then undo those two Hadamards. Equivalently, write the clean pair in the sign basis as $(|++\rangle+|--\rangle)/\sqrt2$. Both sign words agree, so this helper also reads **0**. You can verify that expansion by writing each single-wire sign state in the 0/1 basis and canceling terms.

Together the two helper readings form the **syndrome**. We always write them in the order **($ZZ$, $XX$)**. The clean pair gives **00**. For either check, the operator value $+1$ corresponds to helper 0 and $-1$ to helper 1. An operator that leaves the state unchanged is called a **stabilizer** of that state. Both $ZZ$ and $XX$ stabilize $|\Phi^+\rangle$. [Devitt et al., §VII, Eq. (36), p. 12 and Eqs. (46) to (47), p. 13](https://arxiv.org/pdf/0905.2794v4#page=13)

## Which check sees a change of sign?

Suppose wire 1 suffers a phase flip after preparation and before either check. $Z_1$ changes the sign of the 11 term, giving $|\Phi^-\rangle=(|00\rangle-|11\rangle)/\sqrt2$. The occupied 0/1 strings are still 00 and 11. Which helper could see the difference?

The $ZZ$ helper still reads 0. We can work out the other reading by hand. $XX$ exchanges 00 and 11, taking $|00\rangle-|11\rangle$ to $|11\rangle-|00\rangle$, the negative of the starting expression. The $XX$ value is $-1$, so the two helper bits are **01**. The table uses the four conventional Bell-state names. Two expressions differing only by an overall phase describe the same physical state.

| Operation | Bell state after the operation | $ZZ$ helper | $XX$ helper | Ordered bits |
| --- | --- | --- | --- | --- |
| $I$, leave it alone | $\Phi^+=(\lvert00\rangle+\lvert11\rangle)/\sqrt2$ | 0 | 0 | 00 |
| $X_1$ | $\Psi^+=(\lvert01\rangle+\lvert10\rangle)/\sqrt2$ | 1 | 0 | 10 |
| $Z_1$ | $\Phi^-=(\lvert00\rangle-\lvert11\rangle)/\sqrt2$ | 0 | 1 | 01 |
| $Y_1$ | $\Psi^-=(\lvert01\rangle-\lvert10\rangle)/\sqrt2$ | 1 | 1 | 11 |
| $X_2$ | $\Psi^+$ | 1 | 0 | 10 |

The $Y$ row combines a swap with a sign change. We use $Y|0\rangle=i|1\rangle$ and $Y|1\rangle=-i|0\rangle$, where $i^2=-1$. On wire 1 this gives $i(|10\rangle-|01\rangle)/\sqrt2=-i|\Psi^-\rangle$. The digits disagree in both 0/1 strings. Applying $XX$ swaps the two strings and reverses the overall sign, so the plus/minus parity is also odd. The common factor $-i$ has magnitude one and leaves all outcome probabilities unchanged. [Devitt et al., §II.A, Eq. (3), p. 3](https://arxiv.org/pdf/0905.2794v4#page=3) · [Bell-state eigenvalues, §VII, Eqs. (46) to (47), p. 13](https://arxiv.org/pdf/0905.2794v4#page=13)

### Comparing conventions

[Devitt, Munro and Nemoto, Eq. (47), p. 13](https://arxiv.org/pdf/0905.2794v4#page=13) list $-XX$ and $+ZZ$ as the operators that leave $\Phi^-$ unchanged. So the eigenvalues of $XX$ and $ZZ$ are $-1$ and $+1$. Reading those checks in their order gives **10**. Writing the same answers in our order, $ZZ$ then $XX$, gives **01**.

The columns of the $Y$ matrix in [Spencer et al., version 1, Eq. (2.28), p. 14](https://arxiv.org/pdf/2605.29137v1#page=14) are $(0,i)$ and $(-i,0)$. These give the two actions on $|0\rangle$ and $|1\rangle$ used above. The paragraph below that equation reverses both signs. Using $-Y$ in place of $Y$ changes only the overall phase in this table. Inside the rotation in [Lesson 11](11_coherent_rotation.md), that sign would reverse the rotation angle.

## Does it matter which helper goes first?

On one wire, exchanging the order of $X$ and $Z$ introduces a minus sign. Here the exchange happens on **both** wires. The two minus signs multiply to $+1$, so $(ZZ)(XX)=(XX)(ZZ)$. Operators with this property **commute**. Their joint parity measurements can be taken in either order. Each chosen error here leaves a Bell state with definite values for both checks, so neither measurement changes that Bell state. [Roffe, Appendix D, Eq. (D2), p. 29](https://arxiv.org/pdf/1907.11157v1#page=29)

With **Z on 1**, use **Reveal helper readings and Bell state** to see which helper reports disagreement. If **Physical check order** changes to **XX then ZZ**, the first helper now gives 1 and the second gives 0. Under the usual column labels ($ZZ$, $XX$), the result is still **01**. The other errors allow the same comparison. [Run the experiment](https://shahpoll.github.io/QEC/experiments/08_bell_parity.html) · [Notebook source](../notebooks/08_bell_parity.py)

### Why do both wire flips give 10?

~~~python
from math import sqrt

a, b, c, d = 1 / sqrt(2), 0, 0, 1 / sqrt(2)  # amplitudes of 00, 01, 10, 11
after_x1 = (c, d, a, b)
after_x2 = (b, a, d, c)
~~~

Flipping wire 1 takes 00 to 10 and 11 to 01. Flipping wire 2 takes 00 to 01 and 11 to 10. The two original amplitudes were equal. Either route produces exactly the same final amplitudes and both helpers give the same readings. This coincidence depends on the initial Bell pair.

## What do the two bits identify?

Suppose we receive **10**. If the possibilities were $I$, $X$, $Z$, or $Y$ on wire 1, which gate acted? If either wire could have flipped, which Bell state can we identify and what remains uncertain about its history?

Finally, suppose we want to store the unknown amplitudes $\alpha$ and $\beta$. Requiring agreement for $ZZ$ leaves two possible data words, 00 and 11. Requiring agreement for $XX$ as well forces their amplitudes to be equal, leaving just $\Phi^+$ up to an overall phase. One fixed state has no room for a freely chosen logical qubit. The next code needs checks that allow two independent codewords and every superposition of them.

[Lesson index](../README.md#reading-together) · [Next · 9. How does one qubit fit into nine wires?](09_shor_encoding.md)
