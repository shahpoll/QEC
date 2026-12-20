# A first path into quantum error correction

Our first goal is to read a small quantum circuit together and predict what a measurement can show. After that, we can ask how to learn that a qubit suffered an error while preserving the information it holds.

One possible pace is one or two sittings a week, about 30 to 45 minutes each. A question can stretch across two meetings. The written lessons can be read on their own. **Run online** opens the experiment in your browser. To use **Run locally**, first [start the lessons](README.md#opening-the-interactive-lessons-locally) or [start the investigations](README.md#run-the-investigations) on your computer.

## Part I · Learn the fundamentals

The first three stages build up to an ideal nine-wire recovery. Then try the [five computational investigations](README.md#investigations).

## Stage 1 · Read a circuit with ideal gates

### 0. Before the detector · Ready

A detector reads 1. What would we need to know about the preparation before calling that an error? This short opening sets up the question we will return to when the qubit carries an unknown message. [Written opening](lessons/00_before_the_detector.md) · [Open the guide online](https://shahpoll.github.io/QEC/)

### 1. One wire, one qubit, one measurement · Ready

Start with the [first lesson](lessons/01_one_qubit.md). Draw a wire beginning in $|0\rangle$ and read the gates from left to right. Work through the identity gate ($I$, leave it alone), the bit flip ($X$), the Hadamard ($H$), and two Hadamards in succession. Square the magnitude of each final amplitude to get the probabilities of reading 0 and 1. Then compare your predictions with the [marimo notebook](notebooks/01_one_qubit.py). [Run online](https://shahpoll.github.io/QEC/experiments/01_one_qubit.html) · [Run locally](http://127.0.0.1:2718/)

**Move on when** you can explain why one $H$ gives equal chances of 0 and 1, while two successive $H$ gates give 0 with certainty when there is no measurement between them. Spencer et al., Example 2.3, p. 13, and §2.3, Fig. 1 and Exercise 2.2, p. 14. [Tutorial](https://arxiv.org/pdf/2605.29137v1#page=13)

### 2. What can a minus sign change? · Ready

Work through the [written lesson](lessons/02_relative_phase.md), then try the [marimo notebook](notebooks/02_relative_phase.py). [Run online](https://shahpoll.github.io/QEC/experiments/02_relative_phase.html) · [Run locally](http://127.0.0.1:2719/).

Prepare $|+\rangle$ with $H$. Apply a phase flip ($Z$) to obtain $|-\rangle$. First predict what happens if we measure each state directly in the 0/1 basis. Then insert an $H$ just before that measurement. On a separate drawing, measure $|+\rangle$ twice in the same basis with no gate in between.

**Move on when** you can explain how the extra $H$ makes the relative sign observable, and why the second immediate measurement agrees with the first. Spencer et al., Example 2.3, p. 13, and Eqs. (2.27) to (2.29), p. 14. [Tutorial](https://arxiv.org/pdf/2605.29137v1#page=13)

### 3. Two wires and a controlled gate · Ready

Work through the [written lesson](lessons/03_two_wires.md), then compare your predictions in the [marimo notebook](notebooks/03_two_wires.py). [Run online](https://shahpoll.github.io/QEC/experiments/03_two_wires.html) · [Run locally](http://127.0.0.1:2720/).

Trace a controlled-NOT (CNOT) on each of the four possible input bit strings. Label the control and target. Now begin in $|00\rangle$, apply $H$ to the first wire, then use that wire to control the CNOT. The result is a Bell pair. Draw its two possible 0/1 readouts and assign each a probability.

**Move on when** you can explain why this circuit gives only `00` and `11`, and why it has not made two independent copies of $|+\rangle$. For an extra check, compare the Bell pair with a box that randomly prepares `00` or `11`. What changes if we apply $H$ to both wires before reading them? Spencer et al., Examples 2.1 to 2.2, pp. 9 to 10, and Fig. 2, p. 15. Roffe, Appendices C.3 and C.4, p. 28. [Bell circuit](https://arxiv.org/pdf/2605.29137v1#page=15) · [Circuit symbols](https://arxiv.org/pdf/1907.11157v1#page=28)

## Stage 2 · Protect one piece of information

| Sitting | Work it out together | Move on when you can… |
| --- | --- | --- |
| 4. Send a classical bit · Ready | First send 0 or 1 unchanged through a perfect channel. Then encode it as `000` or `111`. Flip one position and recover the message by majority vote. Try two flips. [Written lesson](lessons/04_classical_repetition.md) · [Marimo notebook](notebooks/04_classical_repetition.py) · [Run online](https://shahpoll.github.io/QEC/experiments/04_classical_repetition.html) · [Run locally](http://127.0.0.1:2721/) | Explain how receiving `010` could mean one flip from `000` or two from `111`, and which case majority vote assumes is more likely. [Roffe, §2, pp. 2 to 3](https://arxiv.org/pdf/1907.11157v1#page=2) |
| 5. Detect a quantum bit flip · Ready | Encode a qubit across two wires. Use a helper qubit to ask whether the two data bits agree. Trace the check after a flip on wire 1, then on wire 2. [Written lesson](lessons/05_quantum_bit_flip_detection.md) · [Marimo notebook](notebooks/05_quantum_bit_flip_detection.py) · [Run online](https://shahpoll.github.io/QEC/experiments/05_quantum_bit_flip_detection.html) · [Run locally](http://127.0.0.1:2722/) | Explain why either single flip produces the same disagreement signal and why the helper leaves the encoded superposition intact in these cases. [Roffe, §3, Fig. 2 and Table 1, pp. 6 to 7](https://arxiv.org/pdf/1907.11157v1#page=6) |
| 6. Correct one quantum bit flip · Ready | Use three data wires. Record the checks in the order **(1, 2), then (2, 3)**, with 0 for agreement and 1 for disagreement. Fill in the two check results for no flip and for a flip on each wire. These two results are the *syndrome*. [Written lesson](lessons/06_quantum_bit_flip_correction.md) · [Marimo notebook](notebooks/06_quantum_bit_flip_correction.py) · [Run online](https://shahpoll.github.io/QEC/experiments/06_quantum_bit_flip_correction.html) · [Run locally](http://127.0.0.1:2723/) | Recover an encoded $\lvert+\rangle$ after any one $X$ flip. Show how two flips can fool the same rule and how a single $Z$ can change the encoded state while both checks still report agreement. [Roffe, §3.1, Fig. 3 and Table 2, pp. 8 to 9](https://arxiv.org/pdf/1907.11157v1#page=8) |

For a second view of that last experiment, compare Devitt, Munro and Nemoto, §IV, Fig. 3 and Tables I to III, pp. 8 to 9. Label the pairs each circuit checks before comparing the syndrome digits. Spencer et al., §3.2, pp. 19 to 22, explain why a phase flip can escape these checks. [Worked circuit](https://arxiv.org/pdf/0905.2794v4#page=8) · [Phase-flip limitation](https://arxiv.org/pdf/2605.29137v1#page=21)

For a discussion, one drawing can be enough. If we move the same bit flip to a different wire, which helper changes its answer? If we change the error to a phase flip, what can pass both checks?

## Stage 3 · From a missed phase flip to Shor’s nine-qubit code

Lesson 6 ended with a puzzle. A phase flip changed the message, yet both helpers reported agreement. Lessons 7 to 11 follow that puzzle through to a code that can recover from an error on any one data wire. Work through them in order. For each local experiment, start with a clean encoding, introduce the selected error after encoding, and assume ideal gates, helpers, and readout throughout recovery. The person choosing the error may know its location. The recovery rule gets only the helper readings.

### 7. How can two helpers see a phase flip? · Ready

[Written lesson](lessons/07_phase_flip_correction.md) · [Marimo notebook](notebooks/07_phase_flip_correction.py) · [Run online](https://shahpoll.github.io/QEC/experiments/07_phase_flip_correction.html) · [Run locally](http://127.0.0.1:2724/)

Add a Hadamard to each data wire after the Lesson 6 encoder. The two codewords become $|+++\rangle$ and $|---\rangle$. Ask what a $Z$ on the middle wire does to each string of signs. To read agreement in this basis, apply a Hadamard to each wire, run the familiar two helper checks, then undo the basis change on the data. This measures $X_1X_2$ and $X_2X_3$. Keep the old reading order and use 0 for agreement.

**By hand and in the notebook.** Fill in the readings for a clean run and for a $Z$ on wire 1, 2, or 3. The middle-wire case should give `11` for either codeword, so applying $Z_2$ restores their superposition. Choose the error location and reveal the two readings after making your prediction. Then switch the error to $X$ on wire 1 and ask which change can now pass both checks.

**Move on when** you can draw the two helpers, select the recovery for any single $Z$, and use a superposition of the two codewords to show what the new checks can miss. [Roffe, §4.6, Eqs. (39) to (40), p. 15](https://arxiv.org/pdf/1907.11157v1#page=15) · [Spencer et al., §3.2, Eq. (3.23), p. 22](https://arxiv.org/pdf/2605.29137v1#page=22)

### 8. Can a pair of qubits answer two different parity questions? · Ready

[Written lesson](lessons/08_bell_parity.md) · [Marimo notebook](notebooks/08_bell_parity.py) · [Run online](https://shahpoll.github.io/QEC/experiments/08_bell_parity.html) · [Run locally](http://127.0.0.1:2725/)

Return to the known Bell pair $(|00\rangle+|11\rangle)/\sqrt{2}$ from Lesson 3. A $ZZ$ check asks whether the wires agree in the 0/1 basis. An $XX$ check asks whether they agree in the $+/-$ basis. Use a helper for each parity. A check value of $+1$ gives helper bit 0, and $-1$ gives bit 1. The checks can be performed in either order because their operators commute. A check operator that leaves the clean state unchanged is called a *stabilizer* of that state.

**By hand and in the notebook.** Keep the error on wire 1. Choose $I$ (leave it alone), $X$, $Z$, or $Y$ (a bit and phase flip together, up to an overall phase). Predict which agreements change. With the readings written in the order $ZZ$, then $XX$, the four choices should give `00`, `10`, `01`, and `11`. In the notebook, reveal the readings and the resulting Bell state together. Compare applying $X$ on wire 2 with applying it on wire 1.

**Move on when** you can explain why $Y$ changes both readings and why applying $X$ to either wire of this Bell pair gives the same result. Both clean agreements select one particular Bell state. In the next lesson the checks must leave room for two independent codewords so we can store an unknown qubit. [Devitt et al., §VII, Eqs. (46) to (47), p. 13](https://arxiv.org/pdf/0905.2794v4#page=13) · [Roffe, Appendix D, Eq. (D2), p. 29](https://arxiv.org/pdf/1907.11157v1#page=29)

### 9. How does Shor’s code store one qubit in nine wires? · Ready

[Written lesson](lessons/09_shor_encoding.md) · [Marimo notebook](notebooks/09_shor_encoding.py) · [Run online](https://shahpoll.github.io/QEC/experiments/09_shor_encoding.html) · [Run locally](http://127.0.0.1:2726/)

Draw three boxes for wires 1 to 3, 4 to 6, and 7 to 9. Start with the phase-flip encoding from Lesson 7. Inside each box, encode one of its wires with the bit-flip encoder from Lesson 6. Work out what that inner encoder does to $|+\rangle$ and $|-\rangle$. Call the resulting three-wire states $G_+=(|000\rangle+|111\rangle)/\sqrt{2}$ and $G_-=(|000\rangle-|111\rangle)/\sqrt{2}$.

**By hand and in the notebook.** Encode $|0\rangle$ first. All three blocks then carry $G_+$. Encoding $|1\rangle$ gives three $G_-$ blocks. Use those two drawings to predict the encoding of $\alpha|0\rangle+\beta|1\rangle$. For the clean notebook run, choose $|+\rangle$ or $|-\rangle$, inspect the block and amplitude tables, then reverse the encoder. A final Hadamard and 0/1 readout on the decoded message should give 0 for the plus input and 1 for the minus input.

**Move on when** you can point to the two terms carrying $\alpha$ and $\beta$ in your nine-wire drawing, and explain how decoding tests that their relative sign survived. [Roffe, §4.6, Eqs. (41) to (43), p. 15](https://arxiv.org/pdf/1907.11157v1#page=15) · [Spencer et al., §3.3, Fig. 4 and Eqs. (3.24) to (3.25), pp. 22 to 23](https://arxiv.org/pdf/2605.29137v1#page=22)

### 10. How precisely must we locate a Shor-code error to repair it? · Ready

[Written lesson](lessons/10_shor_recovery.md) · [Marimo notebook](notebooks/10_shor_recovery.py) · [Run online](https://shahpoll.github.io/QEC/experiments/10_shor_recovery.html) · [Run locally](http://127.0.0.1:2727/)

Reuse the drawing from Lesson 9. In each block, check its two adjacent pairs in the 0/1 basis, giving six readings. The last two helpers compare the signs of blocks 1 and 2, then blocks 2 and 3. Work out why flipping all three wires with $XXX$ leaves $G_+$ unchanged and gives $G_-$ an overall minus sign. This makes a sign comparison possible by measuring one joint product of six $X$ operators per block pair. Reading even one clean block’s sign directly would measure the logical qubit in its 0/1 basis and collapse a superposition.

**By hand and in the notebook.** Write the eight readings in four pairs, one for each block and one for the sign comparisons. The clean state should give `00 00 00 00`. Compare $X_5$ (`00 11 00 00`) with $Z_5$ (`00 00 00 11`), then predict $Y_5$ before revealing it. Let the notebook select a recovery using only those readings and decode a known input to check the result. Repeat with $Z_4$ in place of $Z_5$. The same recovery $Z_4$ works in both cases because $Z_4Z_5$ leaves both block states unchanged.

**Check the distance by hand.** Compare $Z_4Z_5$ with $X_1X_2X_3$. Both pass every check. Which one changes an encoded plus into an encoded minus? Explain why no Pauli error acting on just one or two wires can do this undetected.

**Move on when** you can use the paper table to repair a single $X$, $Z$, or $Y$ chosen by someone else, and show why locating a phase flip’s block is enough. [Roffe, §4.6, Table 4 and same-block recovery, p. 16](https://arxiv.org/pdf/1907.11157v1#page=16) · [Spencer et al., §3.3, Fig. 5 and its explanation, pp. 23 to 24](https://arxiv.org/pdf/2605.29137v1#page=23)

### 11. What do the helpers see when a wire rotates only partway? · Ready

[Written lesson](lessons/11_coherent_rotation.md) · [Marimo notebook](notebooks/11_coherent_rotation.py) · [Run online](https://shahpoll.github.io/QEC/experiments/11_coherent_rotation.html) · [Run locally](http://127.0.0.1:2728/)

Keep wire 5 and the checks from Lesson 10. Replace the full $Y$ error with a rotation through an adjustable angle $\theta$. Its action is a coherent sum of two terms, $\cos(\theta/2)I-i\sin(\theta/2)Y_5$, where $i^2=-1$. Start at zero angle, then try a half turn ($180^\circ$). Before choosing an intermediate angle, ask whether a helper can ever report half a disagreement.

**By hand and in the notebook.** At $60^\circ$, square the magnitudes of the two amplitudes. Predict a clean syndrome with probability $3/4$ and the full $Y_5$ syndrome (`00 11 00 11`) with probability $1/4$. Those two terms have distinct helper readings, so measurement selects one of them. Trace the recovery on each branch. Keep the angle at 60°, select 100 trials and seed 7, and compare the observed counts with the expected counts. Change just the seed and repeat. Decode a known minus input on each possible branch and check its relative sign with a final Hadamard.

**Move on when** you can explain where the angle appears in the observed results, why individual runs give whole syndrome bits, and how either outcome lets you restore the original logical state under the one-wire error assumption. This example adapts the papers’ Pauli expansion and syndrome measurement to a single adjustable rotation. [Roffe, §2.2, Eqs. (6) to (8), p. 4](https://arxiv.org/pdf/1907.11157v1#page=4) · [Devitt et al., §IX.A, Eqs. (59) to (60), p. 17](https://arxiv.org/pdf/0905.2794v4#page=17)

## Part II · Computational investigations

Each investigation pairs a worked calculation with an experiment. Use the discussion questions to decide when to move on.

Start with [Lesson 6](lessons/06_quantum_bit_flip_correction.md) and [Lesson 10](lessons/10_shor_recovery.md) if the syndrome table feels unfamiliar. For a given error, let one person keep the location hidden and share only the readings. Can the other person choose the repair? Run `.venv/bin/python start_lessons.py --investigations` in the [project environment](README.md#opening-the-interactive-lessons-locally). Use the clean setting first and make one prediction before selecting the reveal box.

### 1. Two flips in Shor’s code · Ready

[Reading](investigations/01_pairs/README.md) · [Run online](https://shahpoll.github.io/QEC/experiments/lab_01_pairs.html) · [Run locally](http://127.0.0.1:2729/) · [Python](notebooks/lab_01_pairs.py)

Compare two chosen wires in the same block with two in different blocks. Use plus, then zero. Draw the checks before and after recovery. Explain why an all-zero final record alone cannot certify the message. Count all unordered pairs before comparing with the figure. [Roffe, §4.6, Eqs. (43) to (44) and Table 4, pp. 15 to 16](https://arxiv.org/pdf/1907.11157v1#page=15)

### 2. How often does encoding help? · Ready

[Reading](investigations/02_rates/README.md) · [Run online](https://shahpoll.github.io/QEC/experiments/lab_02_rates.html) · [Run locally](http://127.0.0.1:2730/) · [Python](notebooks/lab_02_rates.py)

Give each wire the same chance of a bit flip. Try 1%, 10% and 20%. Explain the choice of a common input and measurement for the bare and encoded routes. Derive the probability by counting blocks, then find the same quantity by weighting patterns. Say which assumptions limit the comparison. [Roffe, §4.6, codewords, p. 15](https://arxiv.org/pdf/1907.11157v1#page=15)

### 3. Can identical error records hide different noise? · Ready

[Reading](investigations/03_coherence/README.md) · [Run online](https://shahpoll.github.io/QEC/experiments/lab_03_coherence.html) · [Run locally](http://127.0.0.1:2731/) · [Python](notebooks/lab_03_coherence.py)

Focus on a single Shor block. Compare independent flips with rotations through a fixed angle. Reverse the angle from +60° to −60°. Identify two patterns with the same syndrome and explain which final measurement can reveal their relative phase. [Huang, Doherty and Flammia, §III, Eqs. (15) to (21)](https://arxiv.org/pdf/1805.08227v2#page=6)

### 4. Can we trust the recorded bits? · Ready

[Reading](investigations/04_readout/README.md) · [Run online](https://shahpoll.github.io/QEC/experiments/lab_04_readout.html) · [Run locally](http://127.0.0.1:2732/) · [Python](notebooks/lab_04_readout.py)

Return to three wires so every possible record fits in a short calculation. Compare a flip on the first wire with one on the middle wire at a 10% chance of misrecording each helper bit. Explain how missing the original codeword can still leave the correct majority. Ask what might change if a data flip occurred between rounds. [Roffe, §6.3, noisy measurements, p. 21](https://arxiv.org/pdf/1907.11157v1#page=21)

### 5. Which paths leave a logical error? · Ready

[Reading](investigations/05_lattice/README.md) · [Run online](https://shahpoll.github.io/QEC/experiments/lab_05_lattice.html) · [Run locally](http://127.0.0.1:2733/) · [Python](notebooks/lab_05_lattice.py)

On a small periodic square lattice, compare one edge, a detour around a square and the other way around the row. Explain how three paths can share endpoints. Draw the closed paths left after the same repair, count boundary crossings and discuss why size and boundary conditions matter. [Kitaev, §1, Eqs. (1) to (2)](https://arxiv.org/pdf/quant-ph/9707021v1#page=2)

For each investigation, bring a drawing, one calculation by hand and one question about the model to the next discussion. To check the saved tables and figures, follow [the rerun instructions](README.md#check-the-physics-and-reproduce-the-results).
