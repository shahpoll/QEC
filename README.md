# Quantum Error Correction

A detector at the end of a wire reads **1**. Did something go wrong on the way? We start with that click and ask what we could measure about an error while preserving the quantum information we sent.

I started this guide to learn quantum error correction by explaining it to others. Each lesson asks for a prediction you can check by hand, then lets you change a gate, an error or the measurement in a Python notebook.

- **New to quantum circuits?** [Start with the detector](https://shahpoll.github.io/QEC/). The lessons build from one qubit to Shor’s nine-qubit code.
- **Already familiar with error correction?** [Try two flips in Shor’s code](https://shahpoll.github.io/QEC/investigations/01_pairs/index.html). Can a repair clear every check and still change the message?

The readings and experiments run in your browser without installing Python. The first experiment can take a moment to load. You can also [run the guide locally](#opening-the-interactive-lessons-locally).

## Reading together

| Lesson | Starting question | Experiment |
| --- | --- | --- |
| [0 · Before the detector](lessons/00_before_the_detector.md) | What does a single detector click tell us? | [Read](https://shahpoll.github.io/QEC/) · [Python](notebooks/00_before_the_detector.py) |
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

The [study plan](STUDY_PLAN.md) groups the introductory lessons into three stages and points to the figures and equations behind them. Our starting readings are [Roffe’s introductory guide](https://arxiv.org/abs/1907.11157v1), [Devitt and colleagues’ review](https://arxiv.org/abs/0905.2794v4), and [Spencer and colleagues’ tutorial](https://arxiv.org/abs/2605.29137v1).

## Investigations

What can a receiver infer from the readings alone? In the first investigation, a second wire flips. In the last, several paths on a lattice share the same endpoints. Each investigation includes a calculation by hand, a simulation you can rerun and a question for discussion.

| Investigation | What changes? | Experiment | Results |
| --- | --- | --- | --- |
| [1 · Two flips in Shor's code](investigations/01_pairs/README.md) | Move the two errors around all 36 pairs of wires. | [Run](https://shahpoll.github.io/QEC/experiments/lab_01_pairs.html) · [Python](notebooks/lab_01_pairs.py) | [Pairs](investigations/01_pairs/results.csv) |
| [2 · When does encoding help?](investigations/02_rates/README.md) | Give each wire the same independent chance of flipping. | [Run](https://shahpoll.github.io/QEC/experiments/lab_02_rates.html) · [Python](notebooks/lab_02_rates.py) | [Rates](investigations/02_rates/results.csv) |
| [3 · Can the same records hide different noise?](investigations/03_coherence/README.md) | Compare rotations and random flips on one block. | [Run](https://shahpoll.github.io/QEC/experiments/lab_03_coherence.html) · [Python](notebooks/lab_03_coherence.py) | [Readings](investigations/03_coherence/results.csv) |
| [4 · Unreliable helper readings](investigations/04_readout/README.md) | Compare one and three rounds of checks on three wires. | [Run](https://shahpoll.github.io/QEC/experiments/lab_04_readout.html) · [Python](notebooks/lab_04_readout.py) | [Votes](investigations/04_readout/results.csv) |
| [5 · Paths on a torus](investigations/05_lattice/README.md) | Replace blocks with edges on a small periodic lattice. | [Run](https://shahpoll.github.io/QEC/experiments/lab_05_lattice.html) · [Python](notebooks/lab_05_lattice.py) | [Paths](investigations/05_lattice/results.csv) |

The [nine-wire simulator](notebooks/shor_code.py) calculates ideal projective measurements directly on the data state. The last two investigations follow classical recording errors and lattice error patterns. These examples explore known codes under stated assumptions. They give no hardware performance estimates.

OpenAI Codex assisted with writing, programming and verification. The [automated checks](#check-the-physics-and-reproduce-the-results) let you compare the simulations with predictions derived in the readings.

## Questions and corrections

Where did the explanation stop making sense? If a step is unclear, a paper seems to disagree or a notebook gives an unexpected result, [open a GitHub issue](https://github.com/shahpoll/QEC/issues). Include the lesson or investigation number, your settings, what you predicted and what you saw. Alternative derivations are welcome.

## Opening the interactive lessons locally

### First run on macOS or Linux

The guide was checked with Python 3.13 and marimo 0.25.2. If you already have the QEC folder, open a terminal in it and skip the first two commands. In VS Code, choose **Terminal → New Terminal**.

```sh
git clone https://github.com/shahpoll/QEC.git
cd QEC
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

### Run the lessons

Once the environment is set up, run this command from the project folder.

```sh
.venv/bin/python start_lessons.py
```

When you see **All 12 lessons are open**, open [Lesson 0 on this computer](http://127.0.0.1:2717/). Leave the terminal open while reading. **Control+C** stops the servers this command started. To run only Lesson 1, use `.venv/bin/marimo run notebooks/01_one_qubit.py --port 2718`.

To keep the page inside VS Code on a Mac, press **Shift+Command+P**, choose **Simple Browser: Show**, paste `http://127.0.0.1:2717/`, and press **Return**. To read a written lesson beside it, open its Markdown file and press **Shift+Command+V**.

To explore the code, open a numbered Python file in `notebooks/` and choose **Open as marimo notebook** with the marimo VS Code extension. Select the project's `.venv` interpreter and **Run All**. Lessons 9–11 use the same [nine-wire calculation](notebooks/shor_code.py).

### Run the investigations

Use the same environment. From the project folder in a VS Code terminal, start the five investigations as a separate group.

```sh
.venv/bin/python start_lessons.py --investigations
```

When you see **All 5 investigations are open**, open [the first experiment](http://127.0.0.1:2729/). The first setting is **Clean** with a **Plus** input. The links below the experiment lead through ports 2729–2733. Use **Control+C** in that terminal to stop this group. The original lessons can run alongside it in a second terminal.

### Check the physics and reproduce the results

```sh
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python scripts/check_results.py
```

Look for **OK**, then seven **Match** lines for the five CSV files and two figures. The [tests](tests/) compare codewords, probabilities, recovery and known failures with calculations by hand. They also run the notebook cells at selected settings. For example, the [lesson checks](tests/test_notebooks.py) ask whether two Hadamards return a qubit to its starting state and whether reversing the order of the Bell checks changes their answers. The second command recomputes each saved result without changing it. After investigating an intentional change, use `--write` to regenerate the tables and figures.

## Updating the public guide

Edit the reading under `lessons/` or `investigations/` and its experiment in `notebooks/`. To preview the layout with links to your local source files, run these commands.

```sh
.venv/bin/python scripts/build_site.py --local-sources
.venv/bin/python scripts/check_site.py
.venv/bin/python -m http.server 8000 --bind 127.0.0.1 --directory _site
```

Open [the preview](http://127.0.0.1:8000/). You should see the detector question followed by the lesson and investigation indexes. The website uses an internet connection to load the equation renderer and the browser's Python runtime. Press **Control+C** to stop the preview.

The site check follows internal links and runs the exported notebook code with its packaged Python modules. A push to `main` triggers [GitHub Actions](https://github.com/shahpoll/QEC/actions). The workflow runs the physics and site checks before deployment.
