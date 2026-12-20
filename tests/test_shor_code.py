"""Check the ideal nine-wire experiments in Lessons 9 to 11.

Prepare one logical qubit, change the data after encoding, then measure
the eight checks. Only the measured bits may guide the recovery.

Run from the project folder with
    .venv/bin/python -m unittest discover -s tests -p test_shor_code.py -v
"""

import unittest
from itertools import combinations, product
from math import cos, radians, sin, sqrt

from notebooks import shor_code as shor


TOLERANCE = 1e-12  # Allow for rounding in the state amplitudes.
SQRT_HALF = 1 / sqrt(2)
INPUTS = {
    "zero": (1, 0),
    "one": (0, 1),
    "plus": (SQRT_HALF, SQRT_HALF),
    "minus": (SQRT_HALF, -SQRT_HALF),
    "unequal": (sqrt(3) / 2, -0.5),
    "complex": (1 / sqrt(3), (1 + 1j) / sqrt(3)),
}


def encoding_by_hand(alpha, beta):
    """Expand the two logical codewords without running the encoder gates."""
    # Roffe, §4.6, Eq. (43), https://arxiv.org/pdf/1907.11157v1#page=15
    # Each 111 block contributes a minus sign to logical one only.
    state = [0j] * 512
    for blocks in product(("000", "111"), repeat=3):
        word = int("".join(blocks), 2)
        sign = (-1) ** blocks.count("111")
        state[word] = (alpha + sign * beta) / sqrt(8)
    return state


# Roffe, §4.6, Table 4, https://arxiv.org/pdf/1907.11157v1#page=16
# Read the six adjacent-pair checks first, then the two block comparisons.
# The last column follows Lesson 10's choice of the first wire for a Z repair.
#  wire   X reading   Z reading   Z repair wire
TABLE_4 = (
    (1, "10000000", "00000010", 1),
    (2, "11000000", "00000010", 1),
    (3, "01000000", "00000010", 1),
    (4, "00100000", "00000011", 4),
    (5, "00110000", "00000011", 4),
    (6, "00010000", "00000011", 4),
    (7, "00001000", "00000001", 7),
    (8, "00001100", "00000001", 7),
    (9, "00000100", "00000001", 7),
)
CLEAN = "00000000"


class ShorCodeTests(unittest.TestCase):
    def assert_normalized(self, state):
        self.assertEqual(len(state), 512)
        total = sum(abs(a) ** 2 for a in state)
        self.assertAlmostEqual(total, 1, delta=TOLERANCE)

    def assert_message(self, state, alpha, beta):
        """Check the recovered state and both detector settings on fresh copies."""
        self.assert_normalized(state)
        expected = encoding_by_hand(alpha, beta)
        self.assertAlmostEqual(shor.fidelity(expected, state), 1, delta=TOLERANCE)

        # Decoding should leave wires 2 to 9 in zero. Both message amplitudes
        # may acquire the same overall phase, which cancels in this overlap.
        decoded = shor.decode(state)
        self.assert_normalized(decoded)
        a, b = decoded[0b000000000], decoded[0b100000000]
        overlap = alpha.conjugate() * a + beta.conjugate() * b
        self.assertAlmostEqual(abs(overlap) ** 2, 1, delta=TOLERANCE)

        predictions = {
            "Z": (abs(alpha) ** 2, abs(beta) ** 2),
            "X": (abs(alpha + beta) ** 2 / 2, abs(alpha - beta) ** 2 / 2),
        }
        for basis, predicted in predictions.items():
            p0, p1 = shor.decoded_readout(state, basis)
            self.assertAlmostEqual(p0, predicted[0], delta=TOLERANCE)
            self.assertAlmostEqual(p1, predicted[1], delta=TOLERANCE)

    def recover_definite_syndrome(self, state, expected_bits, expected_steps):
        """A single Pauli error or a clean preparation has one possible record."""
        self.assert_normalized(state)
        outcomes = shor.measure_syndromes(state)
        self.assertEqual(set(outcomes), {expected_bits})
        bits, (probability, branch) = outcomes.popitem()
        self.assertAlmostEqual(probability, 1, delta=TOLERANCE)
        self.assert_normalized(branch)
        self.assertAlmostEqual(shor.fidelity(state, branch), 1, delta=TOLERANCE)
        self.assertEqual(shor.recovery_steps(bits), expected_steps)
        return shor.recover(branch, bits)

    def test_clean_encoding_and_readout(self):
        for name, (alpha, beta) in INPUTS.items():
            with self.subTest(message=name):
                encoded = shor.encode(alpha, beta)
                expected = encoding_by_hand(alpha, beta)
                for word, amplitude in enumerate(expected):
                    self.assertAlmostEqual(
                        encoded[word], amplitude, delta=TOLERANCE, msg=f"word {word:09b}"
                    )
                clean = shor.pauli(encoded, "I", 1)
                repaired = self.recover_definite_syndrome(clean, CLEAN, [])
                self.assert_message(repaired, alpha, beta)

    def test_all_single_wire_paulis(self):
        for wire, x_bits, z_bits, z_wire in TABLE_4:
            # Y = iXZ changes both sets of checks. Its overall phase drops out.
            y_bits = x_bits[:6] + z_bits[6:]
            cases = (
                ("X", x_bits, [("X", wire)]),
                ("Z", z_bits, [("Z", z_wire)]),
                ("Y", y_bits, [("X", wire), ("Z", z_wire)]),
            )
            for gate, bits, steps in cases:
                for name, (alpha, beta) in INPUTS.items():
                    with self.subTest(error=gate, wire=wire, message=name):
                        encoded = shor.encode(alpha, beta)
                        damaged = shor.pauli(encoded, gate, wire)
                        repaired = self.recover_definite_syndrome(damaged, bits, steps)
                        self.assert_message(repaired, alpha, beta)

    def test_only_same_block_z_pairs_pass_all_checks_on_two_wires(self):
        # Check Lesson 10's argument on 36 wire pairs with 9 Pauli choices each.
        # The only undetected pairs act trivially on both logical codewords.
        for name in ("zero", "one", "plus"):
            alpha, beta = INPUTS[name]
            encoded = shor.encode(alpha, beta)
            for first, second in combinations(range(1, 10), 2):
                same_block = (first - 1) // 3 == (second - 1) // 3
                for gate1, gate2 in product("XYZ", repeat=2):
                    with self.subTest(message=name, first=(gate1, first), second=(gate2, second)):
                        damaged = shor.pauli(encoded, gate1, first)
                        damaged = shor.pauli(damaged, gate2, second)
                        outcomes = shor.measure_syndromes(damaged)
                        self.assertEqual(len(outcomes), 1)
                        harmless = same_block and gate1 == gate2 == "Z"
                        self.assertEqual(CLEAN in outcomes, harmless)
                        if harmless:
                            self.assert_message(damaged, alpha, beta)

    def test_one_block_flip_can_hide_a_logical_phase_error(self):
        # Beyond the one-wire guarantee, XXX on the first block exchanges
        # 000 and 111. It preserves G+ and negates G− in Eq. (43).
        # Logical zero hides the change. Logical plus becomes logical minus.
        for name, fidelity in (("zero", 1), ("plus", 0)):
            with self.subTest(message=name):
                alpha, beta = INPUTS[name]
                encoded = shor.encode(alpha, beta)
                damaged = encoded
                for wire in (1, 2, 3):
                    damaged = shor.pauli(damaged, "X", wire)
                repaired = self.recover_definite_syndrome(damaged, CLEAN, [])
                self.assert_message(repaired, alpha, -beta)
                observed = shor.fidelity(encoded, repaired)
                self.assertAlmostEqual(observed, fidelity, delta=TOLERANCE)

    def test_wire_five_rotation_and_each_recovered_branch(self):
        # Lesson 11 applies Devitt, Munro and Nemoto, §IX.A, Eqs. (59) to (60)
        # and footnote 7, https://arxiv.org/pdf/0905.2794v4#page=17
        # The identity and Y5 have distinct records, so their probabilities
        # are the squared magnitudes of the two coefficients.
        alpha, beta = INPUTS["minus"]
        encoded = shor.encode(alpha, beta)
        flipped = shor.pauli(encoded, "Y", 5)
        y_bits = "00110011"
        predictions = {
            0: {CLEAN: 1},
            60: {CLEAN: 3 / 4, y_bits: 1 / 4},
            90: {CLEAN: 1 / 2, y_bits: 1 / 2},
            180: {y_bits: 1},
        }
        for degrees, expected in predictions.items():
            with self.subTest(angle=degrees):
                half = radians(degrees) / 2
                rotated = [
                    cos(half) * a - 1j * sin(half) * b
                    for a, b in zip(encoded, flipped)
                ]
                self.assert_normalized(rotated)
                # On wire 5, −iY sends |0⟩ to |1⟩ and |1⟩ to −|0⟩.
                # Both 000 000 111 and 000 111 000 start with amplitude 1/2.
                # The syndrome probabilities alone cannot check these signs.
                if degrees == 60:
                    self.assertAlmostEqual(
                        rotated[0b000_000_111], sqrt(3) / 4, delta=TOLERANCE
                    )
                    self.assertAlmostEqual(rotated[0b000_010_111], 0.25, delta=TOLERANCE)
                    self.assertAlmostEqual(rotated[0b000_101_000], -0.25, delta=TOLERANCE)

                outcomes = shor.measure_syndromes(rotated)
                self.assertEqual(set(outcomes), set(expected))
                total = sum(probability for probability, _ in outcomes.values())
                self.assertAlmostEqual(total, 1, delta=TOLERANCE)
                for bits, (probability, branch) in outcomes.items():
                    self.assertAlmostEqual(probability, expected[bits], delta=TOLERANCE)
                    self.assert_normalized(branch)
                    repaired = shor.recover(branch, bits)
                    self.assert_message(repaired, alpha, beta)
