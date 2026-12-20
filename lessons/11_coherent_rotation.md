# Lesson 11. What do the helpers see when a wire rotates only partway?

A clean Shor-encoded qubit gives the helper readings **00 00 00 00**. A full $Y$ error on wire 5 gives **00 11 00 11**, as we saw in [Lesson 10](10_shor_recovery.md). What might we see if wire 5 rotates just one-third of the way through that turn?

Our input is the known minus state $|-\rangle=(|0\rangle-|1\rangle)/\sqrt{2}$. We encode it on nine wires, rotate wire 5, and read the eight helpers. The first three pairs compare adjacent data wires within the three blocks. The last pair compares adjacent block signs. Each trial starts with a fresh encoding. Only the rotation angle changes. All other gates, checks, and measurements are ideal.

## Two amplitudes before the measurement

Let $|-_L\rangle$ be the encoded minus state. Rotating wire 5 about the $Y$ axis through angle $\theta$ gives

$$
R_{Y_5}(\theta)|-_L\rangle
=\cos(\theta/2)|-_L\rangle-i\sin(\theta/2)Y_5|-_L\rangle .
$$

Here $i^2=-1$. The two coefficients are amplitudes in a single quantum state. The rotation is **coherent**, meaning the terms have a definite phase relative to each other. The first term would give the clean record. The second would give the wire-5 $Y$ record, since wire 5 is in the middle of block 2 and $Y$ changes both digit agreement and block sign.

At 0° the coefficients are 1 and 0, so the clean record is certain. At 180° they are 0 and $-i$. Multiplying the whole state by $-i$ changes none of its measurement probabilities, so the full $Y_5$ record is certain. What probabilities would we predict at 60°?

The half-angle is 30°. The two amplitudes are $\sqrt{3}/2$ and $-i/2$. Because they lead to distinct helper records, squaring each magnitude gives the chance of that record.

| Angle | Clean · 00 00 00 00 | Wire-5 $Y$ · 00 11 00 11 |
| --- | ---: | ---: |
| 0° | 1 | 0 |
| 60° | $3/4$ | $1/4$ |
| 180° | 0 | 1 |

One measurement produces eight whole bits. The angle changes how often each record occurs across preparations. Measuring the helpers separates these two components because their syndromes differ. Components that share a syndrome can remain in superposition after that measurement. This wire-5 calculation uses the expansion into Pauli operators from Roffe and the syndrome-measurement argument from Devitt, Munro and Nemoto. [Roffe, §2.2, Eqs. (6) to (8), p. 4](https://arxiv.org/pdf/1907.11157v1#page=4) · [Devitt et al., §IX.A, Eqs. (59) to (60) and footnote 7, p. 17](https://arxiv.org/pdf/0905.2794v4#page=17)

## What does each reading leave on the data?

At 60° there are two **branches**, the two possible data states conditional on the helper record. The receiver chooses its gates from that record alone.

- **00 00 00 00.** The helpers selected the clean component. Given this outcome, the data state is $|-_L\rangle$. It needs no gate.
- **00 11 00 11.** The helpers selected the $Y_5$ component. The digit checks for block 2 read **11**, so the receiver applies $X_5$. The sign checks also read **11**, calling for $Z_4$ in that block. Both repairs come from the same measured branch. On either possible block word, 000 or 111, $Z_4Z_5$ gives an overall factor of $+1$. Using wire 4 for this repair preserves both logical amplitudes. [Roffe, §4.6, Table 4 and same-block phase recovery, p. 16](https://arxiv.org/pdf/1907.11157v1#page=16)

Did the relative minus sign survive? Undoing the encoding and applying a Hadamard to the decoded qubit should give $H|-\rangle=|1\rangle$. The final detector reads 1 on either recovered branch. A direct 0/1 measurement on a fresh decoded qubit would give 0 and 1 equally often for either plus or minus.

What if the axis changes? A rotation about any axis on one wire can be written as a sum of $I$, $X$, $Y$ and $Z$ with complex coefficients. On a given wire of Shor’s code, these four terms give distinct records. The helpers select one term, and the [single-wire repair](10_shor_recovery.md) works on each possible branch.

## Why did 100 trials give 22 readings of the $Y_5$ record when we expected 25?

The notebook starts at 0°. Set **Rotation angle (degrees)** to **60**. **Reveal probabilities and recovery** compares our hand calculation with the full nine-wire simulation. Only outcomes with nonzero probability have a row in the recovery table. Check the angle above the sample counts as you change the slider. [Run the experiment](https://shahpoll.github.io/QEC/experiments/11_coherent_rotation.html) · [Notebook source](../notebooks/11_coherent_rotation.py)

Every trial uses the same 60° rotation. What varies is the measured syndrome. A probability of $1/4$ predicts an **average** of 25 wire-5 $Y$ readings in 100 trials. A **seed** is the starting number Python uses to generate a reproducible sequence of simulated readings. With **Number of trials** = 100 and **Sample seed** = 7, **Show sampled counts** gives 22 wire-5 $Y$ readings and 78 clean ones. A different seed draws another sample from the same probabilities. At either endpoint the same record occurs on every trial.

These lines reproduce the hand calculation at 60°.

~~~python
from math import cos, radians, sin

half_angle = radians(60) / 2
amplitude_clean = cos(half_angle)
amplitude_y = -1j * sin(half_angle)
p_clean = abs(amplitude_clean)**2
p_y = abs(amplitude_y)**2
~~~

Python writes the imaginary unit as `1j`. Its trigonometric functions use radians, so the first calculation converts the angle. The last two lines square each amplitude's magnitude. Their sum is 1.

**For discussion.** At 90°, which records would be possible and how often would we expect each? Could we use one isolated record to tell whether the angle was 60° or 90°? How would several fresh batches help?

## What if a second wire flips?

We have kept the checks ideal and disturbed only one wire. Suppose a second wire flips before the helpers arrive. If all eight checks pass after repair, what would convince us that the message survived? Keep your prediction for [the first investigation](../investigations/01_pairs/README.md).

[Lesson index](../README.md#reading-together) · [Investigations](../README.md#investigations)
