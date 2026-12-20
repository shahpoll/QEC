# Investigation 3. Can identical error records hide different noise?

Prepare the known message $|+\rangle=(|0\rangle+|1\rangle)/\sqrt{2}$ and encode it in Shor's nine wires. With the channel quiet, all eight checks give zero. After decoding, measuring the message in the $X$ basis always gives $+1$. We can do this by applying a Hadamard $H$ and reading the detector in the 0/1 basis. Detector 0 means $+1$, and 1 means $-1$.

In [Lesson 11](../../lessons/11_coherent_rotation.md), the two terms of a rotation produced different records. What if **two terms share the same record**? Can their relative phase survive a measurement of all eight checks?

[Run the experiment](https://shahpoll.github.io/QEC/experiments/lab_03_coherence.html) · [Notebook](../../notebooks/lab_03_coherence.py) · [Calculation](../../notebooks/coherence.py) · [Results](results.csv)

## Which two experiments are we comparing?

Disturb only wires 1, 2 and 3, the **first block**, once between encoding and the checks. Keep every other operation ideal, including the measurements. Let $X$ flip a digit, $I$ leave it unchanged and $i^2=-1$. Write $c=\cos(\theta/2)$ and $s=\sin(\theta/2)$.

- **Coherent rotation.** Apply the same $R_X(\theta)=cI-isX$ to each of the three wires. Keep the angle and its sign fixed from trial to trial.
- **Random flips.** On each of the same three wires independently, apply $X$ with probability $p=s^2$ and leave it alone with probability $1-p$.

Why match them this way? On a separate single wire starting at $|0\rangle$, both models give detector 1 with probability $p$ in the 0/1 basis. The rotation gives that outcome an amplitude $-is$. The random model chooses a definite operation on each trial. [Greenbaum and Dutton, §I.B, Eqs. (2) to (3), p. 2](https://arxiv.org/pdf/1612.03908v2#page=2) describe both operations. We apply them in separate experiments.

Use [Lesson 10's recovery](../../lessons/10_shor_recovery.md). Measure digit agreements for neighboring pairs within each block, starting with (1, 2) and (2, 3), then the two joint sign comparisons across neighboring blocks. Only the first two bits can change here. The other digit checks act on untouched wires, and our errors commute with both sign checks, which are products of $X$ gates. Recovery sees only the eight measured bits.

**Predict before revealing.** At $60^\circ$, $p=1/4$. Which record would a flip on wire 1 share with flips on wires 2 and 3? If we measure the decoded message in the $X$ basis, will we see a difference between the two experiments?

## What remains after the repair?

Label a pattern by the wires flipped. For example, `23` means $X_2X_3$. The first two checks report 0 for agreement and 1 for disagreement. Starting with 000, the patterns `1` and `23` give 100 and 011, respectively. Both disagree on (1, 2) and agree on (2, 3). Complementing all three digits leaves both answers unchanged.

| First pair of readings | Pattern A | Pattern B | Recovery |
| --- | --- | --- | --- |
| 00 | none | 123 | none |
| 10 | 1 | 23 | $X_1$ |
| 11 | 2 | 13 | $X_2$ |
| 01 | 3 | 12 | $X_3$ |

In each row recovery cancels A. For B it leaves $X_1X_2X_3$. This exchanges 000 and 111 in the first block. Their sum stays fixed and their difference changes sign. Thus the encoded zero stays fixed and the encoded one picks up a minus sign. This is a **logical $Z$**, a phase flip of the stored message. Our plus input becomes $|-\rangle=(|0\rangle-|1\rangle)/\sqrt{2}$ after decoding in case B. [Roffe, §4.6, Eq. (43) and Table 4, pp. 15 to 16](https://arxiv.org/pdf/1907.11157v1#page=15) give the codewords and single-error readings.

For the rotations, multiply one factor $-is$ for each flipped wire and one $c$ for each untouched wire. Within a row the two terms stay together. Before normalizing, their decoded state is $A|+\rangle+B|-\rangle$, where $A$ and $B$ now denote the corresponding amplitudes.

| Record | $A$ | $B$ | Record probability |
| --- | --- | --- | --- |
| 00 followed by six zeros | $c^3$ | $is^3$ | $c^6+s^6$ |
| Each of the other three rows | $-isc^2$ | $-s^2c$ | $s^2c^2$ |

The two states are orthogonal, so the chance of a record is $|A|^2+|B|^2$. For random flips the two patterns already have separate probabilities $|A|^2$ and $|B|^2$. Both models therefore predict the same records. Even a decoded $X$ measurement agrees, since only B contributes to $-1$ in that basis. Summing over all four records gives

$$
P(X=-1)=s^6+3s^4c^2=p^3+3p^2(1-p).
$$

This calculation by hand adapts [Huang, Doherty and Flammia, §III, Eqs. (15) to (21), pp. 6 to 7](https://arxiv.org/pdf/1805.08227v2#page=6). Their repetition code uses physical $Z$ errors and $XX$ checks. Exchanging $X$ and $Z$ gives the digit checks in our block. Their angle in Eq. (15) is our half-angle. We identified the logical action separately using Shor's codewords.

## Which detector can see the relative phase?

On a fresh preparation, decode and measure **$Y$** on the message wire. Its $+1$ state is $(|0\rangle+i|1\rangle)/\sqrt{2}$. To count that outcome, first apply $S^\dagger$, which multiplies the amplitude of 1 by $-i$, then $H$, then measure in the 0/1 basis. This sends the $+1$ state to detector 0. The $-1$ state has $-i$ in place of $i$ and goes to detector 1.

For amplitudes $a,b$ in the 0/1 basis, subtract the probability of detector 1 from that of detector 0. The result is $2\,\mathrm{Im}(a^*b)$, where the star means complex conjugation and $\mathrm{Im}$ takes the imaginary part. For a row above, $a=(A+B)/\sqrt{2}$ and $b=(A-B)/\sqrt{2}$. Keeping the row unnormalized includes its probability automatically. Its contribution to the mean is $-2\,\mathrm{Im}(A^*B)$.

The 00 row contributes $-2c^3s^3$. Each other row contributes $+2c^3s^3$. For random flips each trial ends in either plus or minus, both with equal chances of the two $Y$ outcomes. Across all records we obtain

$$
\langle Y\rangle_{\mathrm{rotation}}=4c^3s^3=\tfrac12\sin^3\theta,
\qquad \langle Y\rangle_{\mathrm{flips}}=0,
\qquad P(Y=+1)=\frac{1+\langle Y\rangle}{2}.
$$

## What did the simulator give?

At $60^\circ$ the calculation by hand and the nine-wire simulation agreed to within $10^{-12}$ in each probability.

| Observable | Rotations | Random flips |
| --- | ---: | ---: |
| Eight zeros | 7/16 | 7/16 |
| Each other possible record | 3/16 | 3/16 |
| Decoded $P(X=-1)$ | 5/32 | 5/32 |
| Decoded $P(Y=+1)$ | 0.662380 | 0.500000 |

![The X probabilities coincide. The Y probability for a rotation moves above or below one half when the angle changes sign.](figure.svg)

*Decoded measurements of a logical plus input after one round. Lines give the analytical predictions and symbols show the state-vector calculation with all outcomes included. In (a) both models coincide. In (b) only the coherent rotation gives a signal that changes sign relative to one half.*

Reverse the angle to $-60^\circ$. The first three rows stay fixed. The last probability for rotations drops to **0.337620**. This sign reversal is a way to check the phase convention. At $0^\circ$ and $180^\circ$ the two models agree in both bases. At $180^\circ$ all three wires flip, so all checks pass even as the message changes.

These are model probabilities for one round, with one selected input and a fixed recovery rule. We summed all outcomes, including all eight possible patterns in the random model. A finite batch of trials would fluctuate. A zero mean $Y$ alone cannot identify random noise. For example, choosing the sign of the common rotation at random with equal probabilities would cancel this signal too.

## Repeat the calculation

From the project folder, print the results and run the checks.

~~~sh
.venv/bin/python notebooks/coherence.py
.venv/bin/python -m unittest discover -s tests -p test_coherence.py -v
~~~

The first command prints two rows per angle, matching the columns of the [saved table](results.csv). In Python, `compare` applies operations to the nine-wire state and `predict` evaluates the formulas above. The tests check both against the fractions at $60^\circ$, the angle reversal, probability conservation and the limiting cases.

**For discussion.** Draw the two paths to 10 and show where the two amplitudes survive together. If a colleague could report only the helper frequencies and the decoded $X$ outcomes, what additional measurement would you ask for, and when could it still miss the rotation?

[Investigation index](../../README.md#investigations) · [Next · Did we repair the data or just read the right message?](../04_readout/README.md)
