# Quantum Error Correction

Can every check pass after a repair and the message still change? In Shor’s nine-qubit code, we applied two bit flips in all 36 possible pairs of positions. After the decoder acted, all eight checks read zero every time. Nine pairs still turned the encoded plus state into minus.

I started this guide to learn quantum error correction by explaining it to others. The lessons start with a single detector click. In the investigations, you can work out a prediction by hand and compare it with a Python calculation in your browser.

**[Start learning](https://shahpoll.github.io/QEC/lessons/00_before_the_detector.html)** · **[Explore investigations](https://shahpoll.github.io/QEC/#investigations)** · [Try two flips in Shor’s code](https://shahpoll.github.io/QEC/experiments/lab_01_pairs.html)

## Investigations

### Can two kinds of noise give the same measurement record?

Start with a plus state encoded in nine qubits. Rotate each qubit in the first block by the same angle about $X$, or flip each independently with probability $p=\sin^2(\theta/2)$. Both models give the same distribution of error records. Which measurement on the decoded qubit can distinguish them?

[![Decoded X and Y probabilities for a fixed rotation and independent flips. The X curves coincide. The Y curves separate.](investigations/03_coherence/figure.svg)](investigations/03_coherence/README.md)

**Decoded measurements after one round of ideal recovery.** Lines are analytical predictions. Symbols are results from the nine-qubit calculation. The $X$ probabilities coincide in (a). In (b), reversing the rotation from $+60^\circ$ to $-60^\circ$ changes $P(Y=+1)$ from 0.66238 to 0.33762. Random flips give 0.5 at both settings.

[Work through the amplitudes](investigations/03_coherence/README.md) · [Change the angle](https://shahpoll.github.io/QEC/experiments/lab_03_coherence.html) · [Inspect the calculation](notebooks/coherence.py)

### Five computational investigations

| Reading | What the calculation tests | Experiment | Data |
| --- | --- | --- | --- |
| [1 · Two flips in Shor’s code](investigations/01_pairs/README.md) | Why the nine pairs within one block reverse the logical phase under this decoder. | [Run](https://shahpoll.github.io/QEC/experiments/lab_01_pairs.html) · [Python](notebooks/lab_01_pairs.py) | [CSV](investigations/01_pairs/results.csv) |
| [2 · When encoding helps](investigations/02_rates/README.md) | All 512 flip patterns agree with the block calculation. The error curves cross near $p=0.13514$. | [Run](https://shahpoll.github.io/QEC/experiments/lab_02_rates.html) · [Python](notebooks/lab_02_rates.py) | [CSV](investigations/02_rates/results.csv) |
| [3 · Coherent and random errors](investigations/03_coherence/README.md) | How a change of measurement basis reveals a relative phase. | [Run](https://shahpoll.github.io/QEC/experiments/lab_03_coherence.html) · [Python](notebooks/lab_03_coherence.py) | [CSV](investigations/03_coherence/results.csv) |
| [4 · Unreliable records](investigations/04_readout/README.md) | When a correct final majority can hide a failed repair of the codeword. | [Run](https://shahpoll.github.io/QEC/experiments/lab_04_readout.html) · [Python](notebooks/lab_04_readout.py) | [CSV](investigations/04_readout/results.csv) |
| [5 · Paths on a torus](investigations/05_lattice/README.md) | On a periodic $3\times3$ lattice, 18 of 153 two-edge phase errors leave a logical loop. | [Run](https://shahpoll.github.io/QEC/experiments/lab_05_lattice.html) · [Python](notebooks/lab_05_lattice.py) | [CSV](investigations/05_lattice/results.csv) |

## Reading together

A detector reads **1**. Did something go wrong? [Lesson 0](lessons/00_before_the_detector.md) starts with that question. The next eleven lessons pair a reading with a notebook. The [study plan](STUDY_PLAN.md) groups them into three stages with questions for discussion.

Open **Run** to change a gate, an error or a measurement without installing Python. The first notebook takes a moment to load. You can also [run the guide locally](#opening-the-interactive-lessons-locally).

| Lesson | Starting question | Experiment |
| --- | --- | --- |
| [0 · Before the detector](lessons/00_before_the_detector.md) | What does a single detector click tell us? | [Read](https://shahpoll.github.io/QEC/lessons/00_before_the_detector.html) · [Python](notebooks/00_before_the_detector.py) |
| [1 · What reaches the detector?](lessons/01_one_qubit.md) | Why does one Hadamard give two possible readings, while a second one brings us back to zero? | [Run](https://shahpoll.github.io/QEC/experiments/01_one_qubit.html) · [Python](notebooks/01_one_qubit.py) |
| [2 · What can a minus sign change?](lessons/02_relative_phase.md) | Two states give the same 0/1 probabilities. Which measurement tells them apart? | [Run](https://shahpoll.github.io/QEC/experiments/02_relative_phase.html) · [Python](notebooks/02_relative_phase.py) |
| [3 · Two wires and a controlled gate](lessons/03_two_wires.md) | A pair always agrees in the 0/1 basis. What else can we learn about how it was prepared? | [Run](https://shahpoll.github.io/QEC/experiments/03_two_wires.html) · [Python](notebooks/03_two_wires.py) |
| [4 · Can three bits protect one message?](lessons/04_classical_repetition.md) | The receiver sees 010. Which messages could the sender have sent? | [Run](https://shahpoll.github.io/QEC/experiments/04_classical_repetition.html) · [Python](notebooks/04_classical_repetition.py) |
| [5 · Detecting a quantum bit flip](lessons/05_quantum_bit_flip_detection.md) | Can a helper detect a disagreement while preserving the encoded message? | [Run](https://shahpoll.github.io/QEC/experiments/05_quantum_bit_flip_detection.html) · [Python](notebooks/05_quantum_bit_flip_detection.py) |
| [6 · Which wire should we flip back?](lessons/06_quantum_bit_flip_correction.md) | If at most one wire flipped, which two comparisons locate it? | [Run](https://shahpoll.github.io/QEC/experiments/06_quantum_bit_flip_correction.html) · [Python](notebooks/06_quantum_bit_flip_correction.py) |
| [7 · Catching a phase flip](lessons/07_phase_flip_correction.md) | Can the same two helpers see an error they missed before? | [Run](https://shahpoll.github.io/QEC/experiments/07_phase_flip_correction.html) · [Python](notebooks/07_phase_flip_correction.py) |
| [8 · Two parity checks on a Bell pair](lessons/08_bell_parity.md) | Which agreement changes after a bit flip, a phase flip, or both? | [Run](https://shahpoll.github.io/QEC/experiments/08_bell_parity.html) · [Python](notebooks/08_bell_parity.py) |
| [9 · Encoding one qubit in nine wires](lessons/09_shor_encoding.md) | Where do the original two amplitudes go? | [Run](https://shahpoll.github.io/QEC/experiments/09_shor_encoding.html) · [Python](notebooks/09_shor_encoding.py) |
| [10 · Repairing a Shor-code error](lessons/10_shor_recovery.md) | Why can a correction on wire 4 repair a phase flip on wire 5? | [Run](https://shahpoll.github.io/QEC/experiments/10_shor_recovery.html) · [Python](notebooks/10_shor_recovery.py) |
| [11 · Rotating one wire partway](lessons/11_coherent_rotation.md) | What does one run show at 60°, and what changes across 100 runs? | [Run](https://shahpoll.github.io/QEC/experiments/11_coherent_rotation.html) · [Python](notebooks/11_coherent_rotation.py) |

## Physical assumptions and limits

The [Shor simulator](notebooks/shor_code.py) evolves 512 complex amplitudes. It projects the state onto the possible measurement outcomes. The decoder chooses its repair from the measured bits alone. We use the known input and applied errors to score the repair.

The crossing in Investigation 2 applies to independent bit flips during one storage interval with ideal encoding, checks and recovery. It gives no fault-tolerance threshold for a device. Investigation 4 follows classical recording errors with static data. Investigation 5 enumerates phase errors on one small torus and checks their winding parities. The counts depend on the code, noise model and recovery rule.

## Reproducing the calculations

Each investigation includes a derivation, a notebook and a saved table. The [tests](tests/) check the predictions against the implementations. For example, the [lattice checks](tests/test_lattice.py) compare winding parity with products of plaquette boundaries for all 1,024 closed chains. The [verification commands](#check-the-physics-and-reproduce-the-results) also recreate every table and figure in memory.

## Opening the interactive lessons locally

### First run on macOS or Linux

The guide was checked with Python 3.13 and marimo 0.25.2. If you already have the QEC folder, open a terminal in it and skip the first two commands. In VS Code, choose **Terminal → New Terminal**.

```sh
git clone https://github.com/shahpoll/QEC.git
cd QEC
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

The launcher needs ports 2717 to 2728 for the lessons and 2729 to 2733 for the investigations. If a group is already running, use its open pages or press **Control+C** in its original terminal before restarting it.

### Run the lessons

Once the environment is set up, run this command from the project folder.

```sh
.venv/bin/python start_lessons.py
```

When you see **All 12 lessons are open**, open [Lesson 0 on this computer](http://127.0.0.1:2717/). Leave the terminal open while reading. **Control+C** stops the servers this command started. To run only Lesson 1, use `.venv/bin/marimo run notebooks/01_one_qubit.py --port 2718`.

To keep the page inside VS Code on a Mac, press **Shift+Command+P**, choose **Simple Browser: Show**, paste `http://127.0.0.1:2717/`, and press **Return**. To read a written lesson beside it, open its Markdown file and press **Shift+Command+V**.

To explore the code, open a numbered Python file in `notebooks/` and choose **Open as marimo notebook** with the marimo VS Code extension. Select the project's `.venv` interpreter and **Run All**. Lessons 9 to 11 use the same [nine-wire calculation](notebooks/shor_code.py).

### Run the investigations

Use the same environment. From the project folder in a VS Code terminal, start the five investigations as a separate group.

```sh
.venv/bin/python start_lessons.py --investigations
```

When you see **All 5 investigations are open**, open [the first experiment](http://127.0.0.1:2729/). The first setting is **Clean** with a **Plus** input. The links below the experiment lead through ports 2729 to 2733. Use **Control+C** in that terminal to stop this group. The original lessons can run alongside it in a second terminal.

### Check the physics and reproduce the results

```sh
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python scripts/check_results.py
```

Look for **OK**, then ten **Match** lines for the five CSV files and five figures. The [tests](tests/) compare codewords, probabilities, recovery and known failures with calculations by hand. They also run the notebook cells at selected settings. For example, the [lesson checks](tests/test_notebooks.py) ask whether two Hadamards return a qubit to its starting state and whether reversing the order of the Bell checks changes their answers. The second command recomputes each saved result without changing it. After investigating an intentional change, use `--write` to regenerate the tables and figures.

## Updating the public guide

Use a dedicated output folder. A fresh build replaces the previous generated site. If an older export occupies `_site`, choose a new empty folder with `--output` and pass that folder to `--site` and `--directory` below. Edit the reading under `lessons/` or `investigations/` and its experiment in `notebooks/`. To preview the layout with links to your local source files, run these commands.

```sh
.venv/bin/python scripts/build_site.py --local-sources
.venv/bin/python scripts/check_site.py
.venv/bin/python -m http.server 8000 --bind 127.0.0.1 --directory _site
```

Open [the preview](http://127.0.0.1:8000/). Choose **Start learning** to open the detector question or **Explore investigations** to jump to the five worked examples. The website uses an internet connection to load the equation renderer and the browser's Python runtime. Press **Control+C** to stop the preview.

The site check validates the reading and experiment lists, follows internal links and runs the exported notebook code with its packaged Python modules. A push to `main` triggers [GitHub Actions](https://github.com/shahpoll/QEC/actions). The workflow runs the physics and site checks before deployment.

## References and feedback

The readings cite the equations, figures and conventions used in each calculation.

- [Roffe’s introductory guide](https://arxiv.org/abs/1907.11157v1), [Devitt, Munro and Nemoto](https://arxiv.org/abs/0905.2794v4) and [Spencer and colleagues](https://arxiv.org/abs/2605.29137v1) introduce the circuits and codes.
- [Greenbaum and Dutton](https://arxiv.org/abs/1612.03908v2) and [Huang, Doherty and Flammia](https://arxiv.org/abs/1805.08227v2) discuss coherence under error correction.
- [Kitaev](https://arxiv.org/abs/quant-ph/9707021v1) and [Dennis, Kitaev, Landahl and Preskill](https://arxiv.org/abs/quant-ph/0110143v1) develop the connection between error correction and topology.

Where did the explanation stop making sense? If a step is unclear, a paper seems to disagree or a notebook gives an unexpected result, [open a GitHub issue](https://github.com/shahpoll/QEC/issues). Include the lesson or investigation number, your settings, what you predicted and what you saw. Alternative derivations are welcome.
