"""Predictions for one noisy Shor block. Run from the project root."""

import csv
import unittest
from math import sqrt
from pathlib import Path

from notebooks import coherence


RESULTS = Path(__file__).resolve().parents[1] / "investigations/03_coherence/results.csv"


class CoherenceTest(unittest.TestCase):
    def close(self, actual, expected):
        self.assertAlmostEqual(actual, expected, delta=1e-12)

    def test_sixty_degrees_by_hand(self):
        for sign in (-1, 1):
            with self.subTest(sign=sign):
                rotation, flips = coherence.compare(sign * 60)
                for result in (rotation, flips):
                    self.close(result.syndromes["00000000"], 7 / 16)
                    for bits in ("10000000", "11000000", "01000000"):
                        self.close(result.syndromes[bits], 3 / 16)
                    self.close(result.p_x_minus, 5 / 32)
                self.close(rotation.p_y_plus, 0.5 + sign * 3 * sqrt(3) / 32)
                self.close(flips.p_y_plus, 0.5)

    def test_zero_and_half_turn(self):
        # At 180 degrees all three wires flip. Every check passes, yet |+> becomes |->.
        for angle in (0, 180, -180):
            with self.subTest(angle=angle):
                for result in coherence.compare(angle):
                    self.close(result.syndromes["00000000"], 1)
                    self.close(result.p_x_minus, 0 if angle == 0 else 1)
                    self.close(result.y, 0)

    def test_probability_conservation_and_formula(self):
        for angle in (-179, -135, -90, -60, -30, -0.1, 0, 0.1, 17, 30, 60, 90, 135, 179):
            for actual, expected in zip(coherence.compare(angle), coherence.predict(angle)):
                with self.subTest(angle=angle, predicted_y=expected.y):
                    self.assertEqual(actual.syndromes.keys(), expected.syndromes.keys())
                    self.close(sum(actual.syndromes.values()), 1)
                    for bits, prob in actual.syndromes.items():
                        self.close(prob, expected.syndromes[bits])
                    self.close(actual.p_x_minus, expected.p_x_minus)
                    self.close(actual.y, expected.y)
                    self.close(actual.p_y_plus, expected.p_y_plus)

    def test_saved_table_against_calculation_by_hand(self):
        with RESULTS.open(encoding="utf-8") as table:
            rows = list(csv.DictReader(table))
        angles = (-180, -90, -60, -30, 0, 30, 60, 90, 180)
        cases = [(angle, model) for angle in angles for model in ("rotation", "flips")]
        self.assertEqual([(int(row["degrees"]), row["model"]) for row in rows], cases)
        for row, (angle, model) in zip(rows, cases):
            expected = coherence.predict(angle)[0 if model == "rotation" else 1]
            with self.subTest(angle=angle, model=model):
                self.close(float(row["p"]), coherence.flip_probability(angle))
                for bits, prob in expected.syndromes.items():
                    self.close(float(row["P_" + bits]), prob)
                self.close(float(row["P_X_minus"]), expected.p_x_minus)
                self.close(float(row["mean_Y"]), expected.y)
                self.close(float(row["P_Y_plus"]), expected.p_y_plus)
