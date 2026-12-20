"""Run the actual marimo cells with representative values from the readings."""

from importlib import import_module
from math import sqrt
from pathlib import Path
import re
import sys
from types import SimpleNamespace
import unittest
from xml.etree import ElementTree as ET

from notebooks import lattice

NOTEBOOKS = Path(__file__).resolve().parents[1] / "notebooks"


def run_notebook(name, **controls):
    # marimo run adds the notebook directory to imports when serving locally.
    sys.path.insert(0, str(NOTEBOOKS))
    try:
        app = import_module(name).app
        overrides = {name: SimpleNamespace(value=value) for name, value in controls.items()}
        outputs, definitions = app.run(defs=overrides)
        return "\n".join(getattr(out, "text", "") for out in outputs), definitions
    finally:
        sys.path.pop(0)


def run(slug, **controls):
    return run_notebook(f"lab_{slug}", **controls)


def lesson(number):
    """Use the same functions that the learner executes in the lesson."""
    source, = NOTEBOOKS.glob(f"{number:02d}_*.py")
    _, definitions = run_notebook(source.stem)
    return SimpleNamespace(**definitions)


class IntroductoryLessons(unittest.TestCase):
    def assert_vector(self, actual, expected):
        self.assertEqual(len(actual), len(expected))
        for a, b in zip(actual, expected):
            self.assertAlmostEqual(a, b, delta=1e-12)

    def test_one_qubit(self):
        lab = lesson(1)
        half = 1 / sqrt(2)
        for gates, expected in [
            ("I", (1, 0)), ("X", (0, 1)), ("H", (half, half)), ("HH", (1, 0)),
        ]:
            self.assert_vector(lab.state_history(tuple(gates))[-1][1:], expected)

    def test_relative_phase_and_repeat_measurement(self):
        lab = lesson(2)
        for bit in (0, 1):
            state = (1 / sqrt(2), (-1)**bit / sqrt(2))
            self.assert_vector(lab.probabilities(state), (0.5, 0.5))
            self.assert_vector(lab.probabilities(lab.hadamard(state)), (1 - bit, bit))
            chance, branch = lab.measure_branch(lab.plus, bit)
            self.assertAlmostEqual(chance, 0.5)
            self.assert_vector(lab.probabilities(branch), (1 - bit, bit))

    def test_entanglement_and_classical_mixture(self):
        lab = lesson(3)
        for before, after in zip(("00", "01", "10", "11"), ("00", "01", "11", "10")):
            self.assertEqual(lab.cnot(lab.basis_state(before)), lab.basis_state(after))
        for name, source in lab.sources.items():
            correlated = (0.5, 0, 0, 0.5)
            self.assert_vector(lab.read_pair(source, False), correlated)
            expected = correlated if name == "Bell pair" else (0.25,) * 4
            self.assert_vector(lab.read_pair(source, True), expected)

    def test_majority_decision(self):
        lab = lesson(4)
        for message in "01":
            for count in range(4):
                received = lab.transmit(message * 3, range(1, count + 1))
                self.assertEqual(received.count(message), 3 - count)
                self.assertEqual(lab.majority(received) == message, count < 2)

    def test_two_wire_parity(self):
        lab = lesson(5)
        a, b = sqrt(3) / 2, -0.5
        for first, second, expected in [
            (False, False, (a, 0, 0, b)), (True, False, (0, b, a, 0)),
            (False, True, (0, a, b, 0)), (True, True, (b, 0, 0, a)),
        ]:
            data = lab.flip_data(lab.encode(a, b), first, second)
            chances, bit, branch = lab.check_parity(data)
            self.assertEqual(bit, int(first != second))
            self.assertAlmostEqual(chances[bit], 1)
            self.assert_vector(branch, expected)

    def test_three_wire_bit_recovery(self):
        lab = lesson(6)
        a, b = sqrt(3) / 2, -0.5
        for error, expected_bits, repair, left, right in [
            ("No error", "00", None, a, b), ("X on 1", "10", 1, a, b),
            ("X on 2", "11", 2, a, b), ("X on 3", "01", 3, a, b),
            ("X on 1 and 2", "01", 3, b, a), ("Z on 1", "00", None, a, -b),
        ]:
            data = lab.apply_error(lab.encode(a, b), error)
            bits, wire, repaired = lab.check_and_recover(data)
            self.assertEqual((bits, wire), (expected_bits, repair))
            self.assert_vector(repaired, (left, 0, 0, 0, 0, 0, 0, right))

    def test_three_wire_phase_recovery(self):
        lab = lesson(7)
        for error, bits, wire in [
            ("No error", "00", None), ("Z on 1", "10", 1),
            ("Z on 2", "11", 2), ("Z on 3", "01", 3), ("X on 1", "00", None),
        ]:
            data = lab.apply_error(lab.encode(*lab.inputs["Plus"]), error)
            reading = lab.measure_syndrome(data)
            chosen, repaired = lab.recover(data, reading)
            self.assertEqual((reading, chosen), (bits, wire))
            expected = (0, 1) if error == "X on 1" else (1, 0)
            self.assert_vector(lab.decoded_readout(repaired), expected)

    def test_bell_checks_in_either_order(self):
        lab = lesson(8)
        for error, zz, xx, state in [
            ("No error (I)", 0, 0, "Φ+"), ("X on 1", 1, 0, "Ψ+"),
            ("Z on 1", 0, 1, "Φ−"), ("Y on 1", 1, 1, "Ψ−"), ("X on 2", 1, 0, "Ψ+"),
        ]:
            for order in ("ZZ then XX", "XX then ZZ"):
                measured, name = lab.bell_experiment(error, order)
                self.assertEqual(list(measured), list(lab.orders[order]))
                self.assertEqual(measured, {"ZZ": zz, "XX": xx})
                self.assertEqual(name, state)

    def test_shor_encoding_display(self):
        for message, p1 in (("Plus", "0.0%"), ("Minus", "100.0%")):
            page, _ = run_notebook("09_shor_encoding", input_state=message, show_words=True,
                                   basis="X", show_decoded=True)
            self.assertIn(f"P(1) = {p1}", page)

    def test_shor_recovery_display(self):
        page, _ = run_notebook("10_shor_recovery", input_state="Minus", error="Y",
                               wire="5", reveal=True)
        self.assertIn("00 11 00 11", page)
        self.assertIn("X on wire 5 then Z on wire 4", page)

    def test_sample_heading_follows_rotation(self):
        for angle in (0, 37, 90, 180):
            with self.subTest(angle=angle):
                page, _ = run_notebook("11_coherent_rotation", angle=angle, reveal=False,
                                       trials="20", seed="7", show_counts=True)
                self.assertIn(f"Sample at {angle}°", page)

    def test_rotation_sample_is_distinct_from_expectation(self):
        page, _ = run_notebook("11_coherent_rotation", angle=60, reveal=True, trials="100",
                               seed="7", show_counts=True)
        text = " ".join(re.sub("<[^>]+>", " ", page).split())
        self.assertIn("00 00 00 00 75.00 78", text)
        self.assertIn("00 11 00 11 25.00 22", text)


class NotebookTests(unittest.TestCase):
    def test_prediction_first(self):
        for source in sorted(NOTEBOOKS.glob("lab_*.py")):
            with self.subTest(source=source.name):
                page, definitions = run(source.stem[4:])
                self.assertFalse(definitions["reveal"].value)
                self.assertIn("Predict first", page)
                self.assertIn("Lesson navigation", page)

    def test_pair_inputs(self):
        _, clean = run("01_pairs")
        choices = clean["pattern"].options
        self.assertEqual(len(choices), 38)
        for pair, probe, detector in [
            ("Wires 1 and 2", "Plus", 1), ("Wires 1 and 4", "Plus", 0),
            ("Wires 1 and 2", "Zero", 0), ("Wire 1 only", "Plus", 0),
        ]:
            page, result = run("01_pairs", pattern=choices[pair], probe=probe, reveal=True)
            self.assertIn("00 00 00 00", page)
            self.assertAlmostEqual(result["detector"], detector, delta=1e-12)

    def test_rate_change(self):
        # Use the actual probabilities, including the two slider values bracketing the crossing.
        cases = [
            (0, 0, "The routes tie."),
            (1, 0.0008934673, "Encoding reduces the risk."),
            (10, 0.079383808, "Encoding reduces the risk."),
            (13.5, 0.134902501318, "Encoding reduces the risk."),
            (14, 0.143489070864, "The bare wire has lower risk."),
            (20, 0.251603456, "The bare wire has lower risk."),
            (50, 0.5, "The routes tie."),
        ]
        for percent, expected, verdict in cases:
            with self.subTest(percent=percent):
                page, result = run("02_rates", percent=percent, reveal=True)
                self.assertAlmostEqual(result["by_patterns"], expected, delta=1e-10)
                self.assertAlmostEqual(result["by_blocks"], expected, delta=1e-10)
                self.assertIn(f"{expected:.5%}", page)
                self.assertIn(verdict, page)
                svg = ET.fromstring(re.search(r"<svg.*?</svg>", page, re.S).group())
                self.assertIn(f"{expected:.5%}", svg.get("aria-label"))
                self.assertIn(f"{percent:.1f}%", svg.get("aria-label"))
                self.assertIn("13.514%", "".join(svg.itertext()))
                # The diamond follows the encoded curve and the circle follows the bare wire.
                curve = svg.find("{*}polyline").get("points").split()
                left, bottom = map(float, curve[0].split(","))
                right, top = map(float, curve[-1].split(","))
                x = left + (right - left) * percent / 50
                y = bottom - (bottom - top) * expected / 0.5
                bare = svg.findall("{*}circle")[-1]
                self.assertAlmostEqual(float(bare.get("cx")), x, delta=.006)
                self.assertAlmostEqual(float(bare.get("cy")), bottom - (bottom - top) * percent / 50,
                                       delta=.006)
                self.assertIn(f"{x:.2f},{y:.2f}", curve)
                self.assertTrue(svg.findall("{*}path")[-1].get("d").startswith(f"M{x:.2f} {y:.2f}m"))

    def test_angle_change(self):
        for angle, expected in [(60, "0.662380"), (-60, "0.337620")]:
            page, _ = run("03_coherence", angle=angle, reveal=True)
            for number in (expected, "0.500000", "0.437500", "0.156250"):
                self.assertIn(number, page)

    def test_vote_change(self):
        for wire, expected in [(0, "0.0000%"), (1, "2.8000%"), (2, "5.4432%"), (3, "2.8000%")]:
            page, _ = run("04_readout", error=wire, percent=10, reveal=True)
            self.assertIn(expected, page)
            self.assertIn("5.5216%", page)

    def test_path_change(self):
        for path, edges in lattice.EXAMPLES.items():
            page, result = run("05_lattice", path=path, reveal=True)
            self.assertEqual(result["errors"], edges)
            self.assertEqual(page.count("<svg"), 3)
            diagrams = [ET.fromstring(s) for s in re.findall(r"<svg.*?</svg>", page, re.S)]
            defects = len(result["result"]["syndrome"])
            self.assertEqual([len(d.findall("{*}polygon")) for d in diagrams],
                             [defects, defects, 0])
            self.assertEqual(result["result"]["logical"], path in {
                "Closed row", "Closed column", "Other way around the row",
            })
