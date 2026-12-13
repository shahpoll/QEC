"""Compare syndrome recovery to the block argument for X-only errors."""

import unittest
from fractions import Fraction
from itertools import combinations
from math import comb, fsum

from notebooks import bit_flips as flips


class BitFlipTests(unittest.TestCase):
    def test_all_pairs_two_probes(self):
        """Logical zero alone misses every phase error. Plus sees each one."""
        failures = 0
        for pair in combinations(flips.WIRES, 2):
            with self.subTest(pair=pair):
                same_block = (pair[0] - 1) // 3 == (pair[1] - 1) // 3
                plus = flips.trial(pair)
                zero = flips.trial(pair, flips.ZERO)
                self.assertEqual(plus.syndrome, zero.syndrome)
                self.assertEqual(plus.correction, zero.correction)
                self.assertEqual(plus.after, "00000000")
                self.assertEqual(zero.after, "00000000")
                self.assertAlmostEqual(zero.fidelity, 1, delta=1e-12)
                self.assertAlmostEqual(zero.p_z_minus, 0, delta=1e-12)
                self.assertAlmostEqual(plus.fidelity, 1 - same_block, delta=1e-12)
                self.assertAlmostEqual(plus.p_x_minus, same_block, delta=1e-12)
                failures += round(plus.p_x_minus)
        self.assertEqual(failures, 9)

    def test_patterns_require_distinct_wires(self):
        for bad in ((1, 1, 2), (0, 3), (1, 10), (2.0,)):
            for method in (flips.trial, flips.predict_z):
                with self.assertRaises(ValueError):
                    method(bad)

    def test_all_512_patterns(self):
        # |+i> is orthogonal to its image under either X or Z.
        counts = []
        for weight in range(10):
            failed = 0
            for pattern in combinations(flips.WIRES, weight):
                result = flips.trial(pattern, flips.Y_PLUS)
                self.assertEqual(result.after, "00000000", pattern)
                self.assertAlmostEqual(result.p_y_minus, flips.predict_z(pattern),
                                       delta=1e-12, msg=str(pattern))
                self.assertAlmostEqual(result.p_x_minus, 0.5, delta=1e-12)
                self.assertAlmostEqual(result.fidelity, 1 - flips.predict_z(pattern),
                                       delta=1e-12, msg=str(pattern))
                failed += round(1 - result.fidelity)
            counts.append(failed)
        self.assertEqual(tuple(counts), flips.by_weight())
        # Complementing every bit toggles XXX on three blocks and preserves checks.
        for w in range(5):
            self.assertEqual(counts[w] + counts[9 - w], comb(9, w))

    def test_exact_rate_table(self):
        counts = flips.by_weight()
        for step in range(101):
            p = Fraction(step, 200)
            by_patterns = flips.weighted_rate(p, counts)
            self.assertIsInstance(by_patterns, Fraction)
            self.assertEqual(by_patterns, flips.rate(p), msg=str(p))

    def test_rates_and_crossover(self):
        counts = flips.by_weight()
        for i in range(101):
            p = i / 100
            probability = fsum(comb(9, w) * p**w * (1-p)**(9-w) for w in range(10))
            self.assertAlmostEqual(probability, 1, delta=1e-12)
            self.assertAlmostEqual(flips.rate(p), flips.weighted_rate(p, counts), delta=1e-12)
        cross = flips.crossing()
        self.assertTrue(0.13513 < cross < 0.13514)
        self.assertAlmostEqual(flips.weighted_rate(cross, counts), cross, delta=1e-12)
        self.assertLess(flips.rate(cross - 1e-6), cross - 1e-6)
        self.assertGreater(flips.rate(cross + 1e-6), cross + 1e-6)
        self.assertEqual(flips.rate(0.5), 0.5)
