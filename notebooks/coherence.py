"""Compare coherent X rotations and independent flips on one Shor block.

The input message is |+>. Angles are in degrees. Run this file to print
the exact-enumeration results as CSV, without sampling any measurements.
"""

import csv
import sys
from dataclasses import dataclass
from itertools import product
from math import cos, radians, sin, sqrt

if __package__:
    from . import shor_code
else:
    import shor_code


SYNDROMES = ("00000000", "10000000", "11000000", "01000000")


@dataclass
class Result:
    syndromes: dict[str, float]
    y: float
    p_x_minus: float

    @property
    def p_y_plus(self):
        return (1 + self.y) / 2


def flip_probability(degrees):
    """Probability of reading 1 after rotating |0> about X and measuring Z."""
    if not -180 <= degrees <= 180:
        raise ValueError("Choose an angle between -180 and 180 degrees.")
    return sin(radians(degrees) / 2) ** 2


def predict(degrees):
    """Hand formulas for (coherent rotation, stochastic flips)."""
    p = flip_probability(degrees)
    q = 1 - p
    syndromes = dict.fromkeys(SYNDROMES, p * q)
    syndromes["00000000"] = q**3 + p**3
    p_x_minus = 3 * q * p**2 + p**3
    y = 0.0 if abs(degrees) == 180 else sin(radians(degrees)) ** 3 / 2
    return Result(syndromes, y, p_x_minus), Result(syndromes.copy(), 0.0, p_x_minus)


def _stochastic_inputs(encoded, p):
    """Enumerate the eight flip patterns and their classical probabilities."""
    for flips in product((False, True), repeat=3):
        state = encoded
        weight = 1.0
        for wire, flip in enumerate(flips, start=1):
            if flip:
                state = shor_code.pauli(state, "X", wire)
                weight *= p
            else:
                weight *= 1 - p
        if weight:
            yield weight, state


def _measure(ensemble):
    """Average over both classical preparations and projective outcomes."""
    syndromes = dict.fromkeys(SYNDROMES, 0.0)
    y = p_x_minus = 0.0
    for prior, state in ensemble:
        for bits, (chance, branch) in shor_code.measure_syndromes(state).items():
            weight = prior * chance
            syndromes[bits] += weight
            repaired = shor_code.recover(branch, bits)
            decoded = shor_code.decode(repaired)
            # Pair amplitudes that differ only on the decoded message wire.
            # The other eight wires are left unread in both measurements.
            half = len(decoded) // 2
            for a, b in zip(decoded[:half], decoded[half:]):
                y += weight * 2 * (a.conjugate() * b).imag
                p_x_minus += weight * abs(a - b) ** 2 / 2
    return Result(syndromes, y, p_x_minus)


def compare(degrees):
    """Return (coherent rotation, stochastic flips) from nine-wire states."""
    p = flip_probability(degrees)
    encoded = shor_code.encode(1 / sqrt(2), 1 / sqrt(2))
    half = radians(degrees) / 2
    c = 0.0 if abs(degrees) == 180 else cos(half)
    s = sin(half)
    rotated = encoded
    for wire in (1, 2, 3):
        flipped = shor_code.pauli(rotated, "X", wire)
        rotated = [c * a - 1j * s * b for a, b in zip(rotated, flipped)]
    return _measure([(1.0, rotated)]), _measure(_stochastic_inputs(encoded, p))


def write_csv(output):
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["degrees", "model", "p", *[f"P_{key}" for key in SYNDROMES],
                     "P_X_minus", "mean_Y", "P_Y_plus"])
    for degrees in (-180, -90, -60, -30, 0, 30, 60, 90, 180):
        for model, result in zip(("rotation", "flips"), compare(degrees)):
            values = [flip_probability(degrees), *result.syndromes.values(),
                      result.p_x_minus, result.y, result.p_y_plus]
            writer.writerow([degrees, model, *(f"{value:.12f}" for value in values)])


if __name__ == "__main__":
    write_csv(sys.stdout)
