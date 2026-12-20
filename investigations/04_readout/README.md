# Investigation 4. Did we repair the data or just read the right message?

Prepare the logical zero of [Lesson 6](../../lessons/06_quantum_bit_flip_correction.md), $|0_L\rangle=|000\rangle$. With no disturbance, both helpers report agreement. The receiver leaves the data alone. Measuring the three wires in the 0/1 basis, also called the $Z$ basis, gives 000. The majority of the digits is zero, the message we sent.

Now suppose the first helper reports disagreement. Did a data wire flip, or did we record the wrong answer? [Roffe, §6.3, p. 21](https://arxiv.org/pdf/1907.11157v1#page=21) asks this question for the same code. Let's work out how much repeating the checks can help when only the records are noisy.

[Run the experiment](https://shahpoll.github.io/QEC/experiments/lab_04_readout.html) · [Notebook](../../notebooks/lab_04_readout.py) · [Calculation](../../notebooks/readout.py) · [CSV](results.csv)

## Which readings reach the receiver?

Label the data wires 1, 2 and 3 from left to right. After encoding, either leave them alone or apply one bit flip $X$ to a chosen wire. Keep that choice fixed throughout a run. The receiver never sees it.

In each round use two fresh helpers, A and B, initially in zero. Wires 1 and 2 each control a CNOT onto A. Wires 2 and 3 each control a CNOT onto B. Measure both helpers in the $Z$ basis. Each gives 0 for agreement and 1 for disagreement. Write the two bits in the order **AB**. This pair is the syndrome.

| Data error | Word before checks | Ideal AB | Repair for this reading |
| --- | --- | --- | --- |
| None | 000 | 00 | Leave the wires alone |
| $X_1$ | 100 | 10 | $X_1$ |
| $X_2$ | 010 | 11 | $X_2$ |
| $X_3$ | 001 | 01 | $X_3$ |

With perfect records every row ends in 000. The checks follow [Roffe, §3.1, Fig. 3 and Table 2, p. 9](https://arxiv.org/pdf/1907.11157v1#page=9). We use Lesson 6's CNOT circuit for those same two parity measurements.

Now each helper's recorded bit independently flips with probability $q$. The data stay unchanged between rounds. We use either one recorded pair or three, and we apply just **one repair at the end**, selected only from the resulting pair. With three rounds we take a majority for A and a separate majority for B. For example, the records 10, 01 and 11 give the votes 1 and 1, so we apply $X_2$.

**Predict before revealing.** Suppose wire 1 flipped and we use one round. If only A's record is wrong, which repair does the receiver choose? If only B's record is wrong, does the final majority change?

## When can the two tests disagree?

Use an ideal final $Z$ measurement on all three data wires. We can ask two questions of the same outcome.

- **Did the repair restore 000?** Even one remaining flip means it missed the original codeword. We call any remaining flips a nonzero residual.
- **Did the majority decode to the wrong message?** Two or more ones make the majority 1. A single remaining flip still gives the correct message 0.

For $X_1$ the data enter the checks as 100 and the true syndrome is 10. Follow the four possible records by hand.

| Which votes are wrong? | Pair used | Repair | Final word | Decoded majority |
| --- | --- | --- | --- | --- |
| Neither | 10 | $X_1$ | 000 | 0 |
| A only | 00 | None | 100 | 0 |
| B only | 11 | $X_2$ | 110 | 1 |
| Both | 01 | $X_3$ | 101 | 1 |

If only A is wrong, it hides the original flip. If B is wrong, the receiver flips a second wire, whatever A says. That distinction lets us calculate both probabilities.

## What does repeating the checks buy us?

Let $r$ be the chance that one helper's final vote is wrong. For one round $r=q$. For three rounds a bad vote requires two bad records or three. There are three ways to choose which two are bad, so

$$
r = 3q^2(1-q)+q^3.
$$

The two votes are independent because they use separate, independent records. For every starting row, reaching 000 requires **both** votes to be correct. The chance of a nonzero residual is therefore

$$
P(\text{miss 000}) = 1-(1-r)^2 = 2r-r^2.
$$

The chance of a wrong decoded majority depends on the initial data.

- **Clean.** Even a mistaken repair flips at most one wire, so the probability is zero.
- **$X_1$ or $X_3$.** For $X_1$ the table gives probability $r$, the chance that B is wrong. Exchanging left and right gives the same result for $X_3$, with A taking B's role.
- **$X_2$.** The true pair is 11. One wrong vote changes it to 10 or 01, sending the repair to a different wire. Two wrong votes give 00 and leave 010 alone. Exactly one vote must be wrong for the majority to fail, with probability $2r(1-r)$.

## Does the enumeration agree?

At $q=0.10$ each recorded bit has a 10% chance of being wrong. Three rounds give $r=0.028$. These are the probabilities from summing the possible recording patterns.

| Initial error | Miss 000, one round | Miss 000, three rounds | Wrong majority, one round | Wrong majority, three rounds |
| --- | ---: | ---: | ---: | ---: |
| None | 19% | 5.5216% | 0% | 0% |
| $X_1$ or $X_3$ | 19% | 5.5216% | 10% | 2.8% |
| $X_2$ | 19% | 5.5216% | 18% | 5.4432% |

In [readout.py](../../notebooks/readout.py), `predict` evaluates the formulas. Independently, `calculate` follows every pattern of bad records, called a mask. With $n$ rounds there are $2n$ recorded bits and $2^{2n}$ masks, giving 4 or 64 possibilities. A mask with $k$ bad records has probability $q^k(1-q)^{2n-k}$. The program adds this weight to each applicable failure total. These are model probabilities. Counts from a finite experiment would fluctuate.

The methods agreed within $10^{-12}$ across all 56 rows of the [saved table](results.csv). The `wire` column uses 0 for clean data. Each row assumes a particular starting error. We have assigned no probabilities to those starting choices.

![For a middle-wire flip, one and three rounds give different probabilities of missing 000 and decoding the wrong majority.](figure.svg)

*One initial bit flip on wire 2. Panel (a) counts any residual error. Panel (b) counts only a wrong majority. Lines use the vote calculation. Symbols show selected exhaustive sums over the four or 64 possible records. At $q=1$ the codeword is always wrong but the majority is always right.*

**A limit of this model.** With independent records and $0<q<1/2$, three rounds reduce the chance of a bad vote. For $1/2<q<1$ the same vote increases the chance of a wrong answer from that helper. At $q=1/2$ each vote is a fair coin even after three rounds. At $q=1$ both votes are always reversed. For $X_2$ that means the receiver always leaves 010 alone. The final majority is always right and the original codeword is never restored. In fact, skipping recovery entirely would give the right majority for every allowed starting word here. The reason to repair is to restore protection before another error can arrive. This calculation tests a known zero with ideal gates and static data. It cannot establish preservation of an arbitrary superposition or fault tolerance with noisy gates.

## Repeat the calculation

From the project folder, run

~~~sh
.venv/bin/python scripts/check_results.py
.venv/bin/python -m unittest discover -s tests -p test_readout.py -v
~~~

Look for `Match investigations/04_readout/results.csv` in the first command's output and `OK` after the [tests](../../tests/test_readout.py). The tests trace the final words for every recording pattern and check the predictions at several values of $q$.

**For discussion.** Draw the paths from 100 through records 00 and 11. Which path leaves the original message readable? If a new flip could arrive halfway through the three rounds, which assumption in the vote calculation would you question first?

[Investigation index](../../README.md#investigations) · [Next · Can every check pass after a failed repair?](../05_lattice/README.md)
