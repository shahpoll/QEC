"""Compare the two readouts in Investigation 4 with calculations by hand."""

import csv
import io
import unittest
from itertools import product

from notebooks import readout


class ReadoutTests(unittest.TestCase):
    def assert_probabilities(self, result, expected):
        miss, wrong = result
        self.assertLessEqual(0, wrong)
        self.assertLessEqual(wrong, miss)
        self.assertLessEqual(miss, 1 + 1e-12)
        self.assertAlmostEqual(miss, expected[0], delta=1e-12)
        self.assertAlmostEqual(wrong, expected[1], delta=1e-12)

    def test_one_round_final_words(self):
        # Columns name the recording errors on A and B. With X1, a bad A
        # hides the flip, while a bad B sends recovery to wire 2.
        #           00     01     10     11
        words = (
            ("000", "001", "100", "010"),  # Clean
            ("000", "110", "100", "101"),  # X1
            ("000", "110", "011", "010"),  # X2
            ("000", "001", "011", "101"),  # X3
        )
        for wire, row in enumerate(words):
            for mask, expected in zip(product((0, 1), repeat=2), row):
                with self.subTest(wire=wire, mask=mask):
                    self.assertEqual(readout._final_word(wire, mask), tuple(map(int, expected)))

    def test_every_three_round_pattern_votes_by_column(self):
        for wire in range(4):
            for mask in product((0, 1), repeat=6):
                with self.subTest(wire=wire, mask=mask):
                    a1, b1, a2, b2, a3, b3 = mask
                    majority_a = sorted((a1, a2, a3))[1]
                    majority_b = sorted((b1, b2, b3))[1]
                    expected = readout._final_word(wire, (majority_a, majority_b))
                    self.assertEqual(readout._final_word(wire, mask), expected)

    def test_ten_percent_recording_errors(self):
        for wire in range(4):
            with self.subTest(wire=wire):
                wrong_one = (0, 0.10, 0.18, 0.10)[wire]
                wrong_three = (0, 0.028, 0.054432, 0.028)[wire]
                self.assert_probabilities(readout.calculate(wire, 0.1, 1), (0.19, wrong_one))
                self.assert_probabilities(
                    readout.calculate(wire, 0.1, 3), (0.055216, wrong_three)
                )

    def test_ideal_random_and_always_inverted_records(self):
        for wire in range(4):
            for rounds in (1, 3):
                with self.subTest(wire=wire, rounds=rounds):
                    self.assertEqual(readout.calculate(wire, 0, rounds), (0, 0))
                    random = (0.75, 0.5 if wire else 0)
                    self.assertEqual(readout.calculate(wire, 0.5, rounds), random)
                    inverted = (1, 1 if wire in (1, 3) else 0)
                    self.assertEqual(readout.calculate(wire, 1, rounds), inverted)

    def test_enumeration_matches_prediction(self):
        for wire in range(4):
            for rounds in (1, 3):
                for q in (0, 0.001, 0.07, 0.25, 0.49, 0.5, 0.63, 0.99, 1):
                    with self.subTest(wire=wire, q=q, rounds=rounds):
                        self.assert_probabilities(
                            readout.calculate(wire, q, rounds), readout.predict(wire, q, rounds)
                        )

    def test_csv_records_both_methods(self):
        output = io.StringIO()
        readout.write_csv(output)
        self.assertNotIn("\r", output.getvalue())
        output.seek(0)
        rows = list(csv.DictReader(output))
        self.assertEqual(len(rows), 7 * 4 * 2)
        for row in rows:
            wire, q, rounds = int(row["wire"]), float(row["q"]), int(row["rounds"])
            with self.subTest(wire=wire, q=q, rounds=rounds):
                self.assertEqual(int(row["masks"]), 4 if rounds == 1 else 64)
                for prefix in ("predicted", "P"):
                    probabilities = (float(row[prefix + "_nonzero_residual"]),
                                     float(row[prefix + "_wrong_majority"]))
                    self.assert_probabilities(probabilities, readout.predict(wire, q, rounds))

    def test_out_of_range_settings(self):
        for function in (readout.predict, readout.calculate):
            for args in ((4, 0, 1), (-1, 0, 1), (0, -0.1, 3), (0, 1.1, 1), (0, 0, 2)):
                with self.subTest(function=function.__name__, settings=args):
                    with self.assertRaises(ValueError):
                        function(*args)
