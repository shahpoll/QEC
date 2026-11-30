# Quantum Error Correction

A detector at the end of a wire reads **1**. Did something go wrong on the way? We start with that click and ask what we could measure about an error while preserving the quantum information we sent.

**[Open Lesson 0 and read the guide online](https://shahpoll.github.io/QEC/)**. Each experiment from Lesson 1 onward can also run in the browser.

In our first circuit diagram, a wire tracks one qubit through successive operations, from left to right. We follow that same question from one wire to Shor’s nine-qubit code. Each written lesson follows a small experiment from preparation to measurement. The accompanying Python notebook lets us change a gate, an error, or a readout and see which part of our reasoning changes.

## Reading together

| Lesson | Starting question | Notebook source |
| --- | --- | --- |
| [0 · Before the detector](lessons/00_before_the_detector.md) | What does a single detector click tell us? | [Opening page](notebooks/00_before_the_detector.py) |
| [1 · What reaches the detector?](lessons/01_one_qubit.md) | Why does one Hadamard give two possible readings, while a second one brings us back to zero? | [One qubit](notebooks/01_one_qubit.py) |
| [2 · What can a minus sign change?](lessons/02_relative_phase.md) | Two states give the same 0/1 probabilities. Which measurement tells them apart? | [Relative phase](notebooks/02_relative_phase.py) |
| [3 · Two wires and a controlled gate](lessons/03_two_wires.md) | A pair always agrees in the 0/1 basis. What else can we learn about how it was prepared? | [Two wires](notebooks/03_two_wires.py) |
| [4 · Can three bits protect one message?](lessons/04_classical_repetition.md) | The receiver sees 010. Which messages could the sender have sent? | [Classical repetition](notebooks/04_classical_repetition.py) |
| [5 · Detecting a quantum bit flip](lessons/05_quantum_bit_flip_detection.md) | Can a helper detect a disagreement while preserving the encoded message? | [Bit-flip detection](notebooks/05_quantum_bit_flip_detection.py) |
| [6 · Which wire should we flip back?](lessons/06_quantum_bit_flip_correction.md) | If at most one wire flipped, which two comparisons locate it? | [Bit-flip correction](notebooks/06_quantum_bit_flip_correction.py) |
| [7 · Catching a phase flip](lessons/07_phase_flip_correction.md) | Can the same two helpers see an error they missed before? | [Phase-flip correction](notebooks/07_phase_flip_correction.py) |
| [8 · Two parity checks on a Bell pair](lessons/08_bell_parity.md) | Which agreement changes after a bit flip, a phase flip, or both? | [Bell-pair checks](notebooks/08_bell_parity.py) |
| [9 · Encoding one qubit in nine wires](lessons/09_shor_encoding.md) | Where do the original two amplitudes go? | [Shor encoding](notebooks/09_shor_encoding.py) |
| [10 · Repairing a Shor-code error](lessons/10_shor_recovery.md) | Why can a correction on wire 4 repair a phase flip on wire 5? | [Shor recovery](notebooks/10_shor_recovery.py) |
| [11 · Rotating one wire partway](lessons/11_coherent_rotation.md) | What does one run show at 60°, and what changes across 100 runs? | [Coherent rotation](notebooks/11_coherent_rotation.py) |

The [study plan](STUDY_PLAN.md) groups these experiments into three stages and points to the figures and equations behind them. Our starting readings are [Roffe’s introductory guide](https://arxiv.org/abs/1907.11157v1), [Devitt and colleagues’ review](https://arxiv.org/abs/0905.2794v4), and [Spencer and colleagues’ tutorial](https://arxiv.org/abs/2605.29137v1).

## Opening the interactive lessons locally

On the project Mac, open the QEC folder in VS Code, choose **Terminal → New Terminal**, and run this command from the project folder.

```sh
.venv/bin/python start_lessons.py
```

When the terminal says **All 12 lessons are open**, open [Lesson 0 on this computer](http://127.0.0.1:2717/). The links at the bottom of each page lead to its neighbors. Leave the terminal open while reading. **Control+C** stops the servers this command started.

For a single experiment, one notebook can run on its own. For example, `.venv/bin/marimo run notebooks/01_one_qubit.py --port 2718` starts just the detector lesson.

To keep the page inside VS Code on this Mac, press **Shift+Command+P**, choose **Simple Browser: Show**, paste `http://127.0.0.1:2717/`, and press **Return**. To read a written lesson beside it, open its Markdown file and press **Shift+Command+V**.

### First run on another Mac or Linux computer

The notebooks were checked with Python 3.13 and marimo 0.25.2. From the project folder, these commands create the environment and start the guide.

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python start_lessons.py
```

To explore the code itself, open a numbered Python file in `notebooks/` and choose **Open as marimo notebook** with the marimo VS Code extension. Select the project's `.venv` interpreter and **Run All**. Lessons 9–11 use the same [nine-wire calculation](notebooks/shor_code.py).

## Updating the public guide

Edit the written chapter in `lessons/` and its experiment in `notebooks/`. To preview the published layout locally, run `.venv/bin/python scripts/build_site.py`, then `.venv/bin/python -m http.server 8000 --bind 127.0.0.1 --directory _site` and open [the preview](http://127.0.0.1:8000/). A push to `main` rebuilds and deploys the guide through [GitHub Actions](https://github.com/shahpoll/QEC/actions).
