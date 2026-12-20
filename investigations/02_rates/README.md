# Investigation 2. How often does encoding help?

Send the same known qubit along two routes, using a fresh preparation for each trial. One route uses one bare wire. On the other, encode the qubit on nine wires, use [the previous recovery rule](../01_pairs/README.md), then decode. Compare the final outcomes in the same measurement basis. With no errors both routes must return the prepared state.

Now let each physical wire independently suffer one $X$ flip with probability $p$ during a single storage interval. Use the same $p$ for the bare and encoded routes, with $0\leq p\leq1/2$. All gates, helper checks and final readings are still perfect. We want the probability that the output gives the wrong answer.

[Run the experiment](https://shahpoll.github.io/QEC/experiments/lab_02_rates.html) · [Notebook](../../notebooks/lab_02_rates.py) · [Calculation](../../notebooks/bit_flips.py)

## Which message makes the comparison fair?

An $X$ flip leaves a bare plus state unchanged. A logical $Z$ leaves encoded zero unchanged. Either choice would hide one of the errors we want to compare. Prepare instead

$$
|{+i}\rangle=\frac{|0\rangle+i|1\rangle}{\sqrt2},\qquad
|{-i}\rangle=\frac{|0\rangle-i|1\rangle}{\sqrt2},\qquad i^2=-1 .
$$

These are the $+1$ and $-1$ eigenstates of $Y$. Swapping the amplitudes gives $X|{+i}\rangle=i|{-i}\rangle$, while reversing the second sign gives $Z|{+i}\rangle=|{-i}\rangle$. The extra overall factor $i$ has no effect on probabilities. Measure $Y$ by applying $S^\dagger$ (multiply the amplitude of 1 by $-i$), then a Hadamard, then read 0/1. Detector 1 means the wrong $Y$ outcome. On the bare wire its probability is $p$.

**Predict first.** At $p=0.01$, does the benefit of repairing one flip outweigh the exposure of nine wires? What about $p=0.20$? Which way would you expect the answer to change?

## A calculation by hand

Focus on a single block. Zero or one flip leaves no error after repair. Two or three flips leave a triple $X$ on that block. The three possible pairs each have probability $p^2(1-p)$, and all three flipping has probability $p^3$. The chance of a triple $X$ after repair is therefore

$$
b=3p^2(1-p)+p^3.
$$

Every affected block gives a minus sign to the logical one term. **Two signs cancel.** For example, flipping wires 1, 2, 4 and 5 causes the receiver to flip 3 and 6. Two full blocks have then flipped. Both signs cancel for every logical message. Counting every pattern with two or more errors as a failure would overestimate the risk.

The blocks contain disjoint sets of independent errors. Exactly one or three affected blocks give the wrong $Y$ outcome. Their total probability is

$$
L(p)=3b(1-b)^2+b^3 .
$$

These formulas are our calculation for this decoder, using [Roffe's codewords and checks, §4.6, Eqs. (43) to (44) and Table 4](https://arxiv.org/pdf/1907.11157v1#page=15). For small $p$, $b$ starts with $3p^2$ and $L$ starts with $9p^2$. The 9 comes from the nine damaging pairs we counted in Investigation 1.

## Counting another way

Each wire has two possibilities, so there are $2^9=512$ flip patterns. For each pattern the program computes the adjacent disagreements, applies the recovery chosen from the readings and counts the full blocks left behind. Let $N_w$ count the failures with exactly $w$ flipped wires.

| Number flipped $w$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Failures $N_w$ | 0 | 0 | 9 | 57 | 99 | 27 | 27 | 27 | 9 | 1 |

Every particular pattern of weight $w$ has probability $p^w(1-p)^{9-w}$. Multiplying by the counts and summing over $w$ gives a second calculation of $L(p)$. There is no extra binomial factor because the counts already include the placements.

We also ran all 512 patterns through the full nine-wire simulator. The recovered state's squared overlap with the original encoded $|{+i}\rangle$ agreed with the predicted success or failure for each pattern to within $10^{-12}$. We applied the final basis change in the simulation as well. The predicted probability of detector 1 agreed for every pattern to the same tolerance. For these errors the recovered message is either the original or its orthogonal partner.

![A bare wire and Shor recovery give equal error probability near 0.13514.](figure.svg)

*Probability of the wrong $Y$ outcome for the same input. The solid line is the block prediction $L(p)$, circles show selected values from the weighted sum of 512 patterns and the dashed line is the bare probability $p$. The inset resolves their difference near the interior crossing.*

| $p$ | Bare wire | Encoded, by blocks | Encoded, by patterns |
| ---: | ---: | ---: | ---: |
| 0.01 | 0.01 | 0.00089347 | 0.00089347 |
| 0.10 | 0.10 | 0.07938381 | 0.07938381 |
| 0.20 | 0.20 | 0.25160346 | 0.25160346 |
| 0.50 | 0.50 | 0.50000000 | 0.50000000 |

For the [101-point table](results.csv) we use exact fractions for $p$ and both calculations, rounding only when writing the results. The two columns agree at every point. Between 0.10 and 0.20, repeatedly halve the interval containing the sign change of $L(p)-p$. The crossing is at **$p\approx0.13514$**. Encoding reduces this error probability below that crossing for positive $p$, and increases it above the crossing up to the tie at $1/2$.

To check that no other crossing was missed, set $x=1-2p$. Then $1-2L=(1-2b)^3$ and $1-2b=x(3-x^2)/2$. For $0<x<1$ equality of the routes requires $u(3-u)^3=8$ with $u=x^2$. The left side increases from zero to a maximum at $u=3/4$ and decreases to 8 at $u=1$. Only one solution is interior.

This comparison concerns one fixed code, one storage interval and one independent noise model. The crossing gives no fault-tolerance threshold for a computer with imperfect gates. It also makes no allowance for the extra hardware or time spent on recovery.

## Reproduce and discuss

~~~sh
.venv/bin/python -m unittest discover -s tests -p test_bit_flips.py -v
.venv/bin/python scripts/check_results.py
~~~

Look for `test_all_512_patterns` and a match for the saved table. In the notebook, change $p$ across the crossing and compare the two calculations at the same setting.

**For discussion.** Explain why choosing plus for both routes could reverse your impression of the benefit of encoding. Then draw a four-flip pattern that succeeds and a two-flip pattern that fails.

[Investigation index](../../README.md#investigations) · [Next · Can identical error records hide different noise?](../03_coherence/README.md)
