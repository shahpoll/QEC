# Investigation 1. Can a repair clear every check and still lose the message?

Prepare a known plus state $|+\rangle=(|0\rangle+|1\rangle)/\sqrt2$ and encode it on nine wires. In a clean run all eight checks give zero. Undo the encoding, apply a Hadamard to the message and measure in the 0/1 basis. Detector 0 confirms plus. Detector 1 would mean minus.

In [Lesson 10](../../lessons/10_shor_recovery.md) we allowed one faulty wire. This time apply **two bit flips** ($X$) on distinct wires after encoding. Keep every gate and measurement ideal. Measure the eight checks, choose the repair from those bits alone, then repeat the checks before decoding. We know the input for scoring. The receiver never sees our list of flips.

[Run the experiment](https://shahpoll.github.io/QEC/experiments/lab_01_pairs.html) · [Notebook](../../notebooks/lab_01_pairs.py) · [Calculation](../../notebooks/bit_flips.py)

## Make a prediction first

Draw boxes around wires 1 to 3, 4 to 6 and 7 to 9. Each box is a block. In each block compare the left and middle digits, then the middle and right. Zero means agreement. Write these six results first, then the two sign comparisons from Lesson 10. An $X$ error commutes with the products of $X$ used for those last two checks, so their readings stay zero.

Our rule repairs each block separately. For `10` flip the left wire, for `11` the middle, for `01` the right and for `00` leave it alone. This specifies the rule even when two different blocks report trouble. A decoder that refuses multiple warnings would be a different experiment.

**Try wires 1 and 2, then 1 and 4.** Write down which wires the receiver will flip. Will a second round of checks distinguish the outcomes? What will the final detector say? Try the notebook before reading on.

## Two placements by hand

A clean block contains only 000 and 111. For the first placement, 000 becomes 110. The first two digits agree and the last two disagree. The 111 term becomes 001 and gives the same pair of readings. The repair flips wire 3 in both terms. This exchanges the two block words.

For the second placement, wire 1 is the left wire of block one and wire 4 is the left wire of block two. Both blocks report `10`. Each repair undoes a single flip.

| Applied flips | Syndrome in pairs | Receiver applies | Repeated checks |
| --- | --- | --- | --- |
| None | 00 00 00 00 | Nothing | 00 00 00 00 |
| 1 | 10 00 00 00 | $X_1$ | 00 00 00 00 |
| 1 and 2 | 01 00 00 00 | $X_3$ | 00 00 00 00 |
| 1 and 4 | 10 10 00 00 | $X_1$ then $X_4$ | 00 00 00 00 |

Why does the exchange in the first placement matter? In our convention the logical basis states are three copies of the **block state** $G_+$ for logical zero and three $G_-$ for logical one, with $G_\pm=(|000\rangle\pm|111\rangle)/\sqrt2$. The net operation in the first block is $X_1X_2X_3$. Exchanging 000 and 111 preserves their sum and negates their difference. Therefore

$$
\alpha|0_L\rangle+\beta|1_L\rangle
\longrightarrow \alpha|0_L\rangle-\beta|1_L\rangle .
$$

This is **logical $Z$**. In [Lesson 6](../../lessons/06_quantum_bit_flip_correction.md), the same three flips acted as logical $X$ on a different encoding. The codewords determine the name of the logical operation. [Roffe, §3.2, Eq. (26), p. 9](https://arxiv.org/pdf/1907.11157v1#page=9) and [§4.6, Eqs. (43) to (44) and Table 4, pp. 15 to 16](https://arxiv.org/pdf/1907.11157v1#page=15) give the two encodings and checks. The two-flip calculation here extends the single-error table.

## Can one input hide the failure?

For the plus input the phase change turns plus into minus, and the final detector gives 1 with certainty. Repeat with logical zero and the phase change has no visible effect. In the simulator we can also compare the original and repaired states using their squared overlap, or **fidelity**. For opposite plus and minus states it is zero. For identical states up to an overall phase it is one.

How many placements should give each result? There are $9\times8/2=36$ unordered pairs. Each block contains three pairs. That gives nine pairs in a common block and 27 spanning different blocks.

![Nine of the 36 distinct pairs cause a logical Z. The other 27 act as the identity.](figure.svg)

*Logical operation after recovery for bit flips on wires $i$ and $j$. Each pair appears once, with $i<j$. Solid lines separate the three blocks. The symbol $I$ denotes the logical identity and $Z$ a logical phase flip.*

The [full nine-wire calculation](results.csv) gave the predicted counts. For all 36 pairs, the repeated syndrome was zero and the zero input had fidelity one within $10^{-12}$. For the plus input, nine pairs had fidelity zero and 27 had fidelity one to the same tolerance. The prefix `s` in the CSV protects leading zeros in the syndrome strings. The comparison uses exact model probabilities up to numerical rounding.

These counts give a one-quarter failure probability **conditional on exactly two uniformly chosen distinct X errors**. A different distribution of placements changes that number.

The receiver still uses the rule for one flip per block. If told that exactly two wires flipped, the receiver could use a different rule. All 36 pairs have distinct initial syndromes among themselves. The ambiguity arises because, for example, flips on wires 1 and 2 give the same record as a single flip on wire 3.

## Reproduce and discuss

From the project folder, run the checks and compare the saved results with a fresh calculation.

~~~sh
.venv/bin/python -m unittest discover -s tests -p test_bit_flips.py -v
.venv/bin/python scripts/check_results.py
~~~

In Python, `combinations(WIRES, 2)` lists each unordered pair once. The function `trial` uses the 512 amplitudes to compute the actual measurements. The separate `predict_z` function counts blocks with at least two errors.

**For discussion.** Draw a case with zero final check bits but the wrong relative sign. Why can a single unknown phase error in a Shor block share a repair safely, while these two bit flips fool the rule?

[Investigation index](../../README.md#investigations) · [Next · How often does encoding help?](../02_rates/README.md)
