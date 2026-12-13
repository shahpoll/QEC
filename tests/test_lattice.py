"""Exact checks on the 3 by 3 torus, without sampling or a noise model."""

from collections import Counter, deque
from io import StringIO
from itertools import combinations
from pathlib import Path
import unittest

from notebooks import lattice


class LatticeTests(unittest.TestCase):
    def test_same_endpoints_three_residuals(self):
        paths = [("h00",), ("v00", "h01", "v10"), ("h20", "h10")]
        results = [lattice.analyze(path) for path in paths]
        for row in results:
            self.assertEqual(row["syndrome"], ((0, 0), (1, 0)))
            self.assertEqual(row["correction"], ("h00",))
        self.assertEqual([row["residual"] for row in results], [
            (), ("h00", "h01", "v00", "v10"), ("h00", "h10", "h20")
        ])
        self.assertEqual([row["logical"] for row in results], [False, False, True])

    def test_tie_and_parity(self):
        for path in [("h00", "v10"), ("v00", "h01")]:
            row = lattice.analyze(path)
            self.assertEqual(row["correction"], ("h00", "v10"))
            self.assertFalse(row["logical"])
        self.assertEqual(lattice.analyze(("v22", "v22")), lattice.analyze(()))
        with self.assertRaises(ValueError):
            lattice.correction_for([(0, 0)])
        with self.assertRaises(ValueError):
            lattice.winding(["h00"])
        with self.assertRaises(ValueError):
            lattice.analyze(["h30"])

    def test_minimum_length_for_every_syndrome(self):
        # At size three every pair in a common row or column is adjacent.
        # Find graph distances by toggling pairs, independent of edge IDs
        # and the decoder's increasing-size enumeration of edge subsets.
        moves = [frozenset((a, b)) for a, b in combinations(lattice.VERTICES, 2)
                 if a[0] == b[0] or a[1] == b[1]]
        distance = {frozenset(): 0}
        queue = deque(distance)
        while queue:
            start = queue.popleft()
            for move in moves:
                end = start ^ move
                if end not in distance:
                    distance[end] = distance[start] + 1
                    queue.append(end)
        self.assertEqual(len(distance), 256)
        for defects, length in distance.items():
            correction = lattice.correction_for(defects)
            self.assertEqual(len(correction), length)
            self.assertEqual(set(lattice.syndrome(correction)), defects)

    def test_every_closed_chain(self):
        # 18 edges minus 8 independent vertex checks gives 10 free bits.
        span = lattice.plaquette_span()
        self.assertEqual(len(span), 256)
        row = frozenset(("h00", "h10", "h20"))
        column = frozenset(("v00", "v01", "v02"))
        cycles = set()
        for parity, loop in [((0, 0), frozenset()), ((1, 0), row),
                             ((0, 1), column), ((1, 1), row ^ column)]:
            for boundary in span:
                cycle = boundary ^ loop
                cycles.add(cycle)
                self.assertEqual(lattice.syndrome(cycle), ())
                self.assertEqual(lattice.winding(cycle), parity)
                self.assertEqual(cycle in span, parity == (0, 0))
        self.assertEqual(len(cycles), 1024)

    def test_each_single_and_pair(self):
        seen = set()
        counts = Counter()
        for errors, result in lattice.cases():
            seen.add(frozenset(errors))
            self.assertFalse(lattice.syndrome(result["residual"]))
            expected = (0, 0)
            if len(errors) == 2:
                a, b = errors
                if a[0] == b[0] == "h" and a[2] == b[2]:
                    expected = (1, 0)
                if a[0] == b[0] == "v" and a[1] == b[1]:
                    expected = (0, 1)
            self.assertEqual(result["winding"], expected, errors)
            self.assertEqual(result["logical"], any(expected), errors)
            self.assertEqual(result["in_plaquette_span"], not any(expected), errors)
            counts[len(errors), len(result["residual"])] += 1
        self.assertEqual(len(seen), 172)
        self.assertEqual(counts, {(0, 0): 1, (1, 0): 18, (2, 0): 108,
                                  (2, 4): 27, (2, 3): 18})

    def test_saved_results(self):
        stream = StringIO()
        lattice.write_csv(stream)
        root = Path(__file__).resolve().parents[1]
        expected = root / "investigations" / "05_lattice" / "results.csv"
        self.assertEqual(stream.getvalue(), expected.read_text(encoding="utf-8"))
