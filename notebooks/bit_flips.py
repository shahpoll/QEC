"""X errors after Shor encoding. Enumerate finite patterns without drawing shots."""

import csv
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
from math import fsum, sqrt

if __package__:
    from . import shor_code as shor
else:
    import shor_code as shor


WIRES = tuple(range(1, 10))
PLUS = (1 / sqrt(2), 1 / sqrt(2))
ZERO = (1, 0)
Y_PLUS = (1 / sqrt(2), 1j / sqrt(2))


@dataclass(frozen=True)
class Trial:
    syndrome: str
    correction: tuple[int, ...]
    after: str
    fidelity: float
    p_x_minus: float
    p_y_minus: float
    p_z_minus: float


def _pattern(wires):
    """The storage model samples each distinct wire once."""
    wires = tuple(wires)
    if any(type(w) is not int or w not in WIRES for w in wires) or len(set(wires)) != len(wires):
        raise ValueError("Choose distinct wire numbers from 1 through 9")
    return wires


def trial(wires, message=PLUS):
    """Measure, repair and recheck. Only the experimenter knows the input."""
    clean = shor.encode(*message)
    damaged = clean
    for wire in _pattern(wires):
        damaged = shor.pauli(damaged, "X", wire)
    ((bits, (p, branch)),) = shor.measure_syndromes(damaged).items()
    fixed = shor.recover(branch, bits)
    ((after, (q, _)),) = shor.measure_syndromes(fixed).items()
    if abs(p - 1) > 1e-12 or abs(q - 1) > 1e-12:
        raise ArithmeticError("An X pattern must give a definite syndrome")
    steps = shor.recovery_steps(bits)
    if any(gate != "X" for gate, wire in steps):
        raise ArithmeticError("Unexpected sign repair for an X pattern")
    # For the Y basis, apply S-dagger then H to the decoded message.
    decoded = shor.decode(fixed)
    half = len(decoded) // 2
    phased = decoded[:half] + [-1j * a for a in decoded[half:]]
    p_y_minus = fsum(abs(a)**2 for a in shor.hadamard(phased, 1)[half:])
    return Trial(bits, tuple(wire for gate, wire in steps), after,
                 shor.fidelity(clean, fixed), shor.decoded_readout(fixed, "X")[1],
                 p_y_minus, fsum(abs(a)**2 for a in decoded[half:]))


def predict_z(wires):
    """In each block two or three flips leave XXX. Count such blocks modulo 2."""
    flipped = set(_pattern(wires))
    return sum(len(flipped.intersection(block)) >= 2 for block in shor.BLOCKS) % 2


def write_pairs(output):
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(("wire_a", "wire_b", "checks", "X_repair_wires", "after",
                     "predicted_logical", "P_minus_given_plus", "F_plus", "F_zero"))
    for pair in combinations(WIRES, 2):
        plus, zero = trial(pair), trial(pair, ZERO)
        writer.writerow((*pair, "s" + plus.syndrome, " ".join(map(str, plus.correction)),
                         "s" + plus.after, "Z" if predict_z(pair) else "I",
                         f"{plus.p_x_minus:.12f}", f"{plus.fidelity:.12f}", f"{zero.fidelity:.12f}"))


def by_weight():
    """Count failures from the measured parity bits, independently of predict_z."""
    counts = [0] * 10
    for weight in range(10):
        for pattern in combinations(WIRES, weight):
            flipped = set(pattern)
            bits = "".join(str(int((i in flipped) != (j in flipped)))
                           for i, j in shor.BIT_PAIRS) + "00"
            for gate, wire in shor.recovery_steps(bits):
                if gate != "X":
                    raise ArithmeticError("Unexpected sign repair")
                flipped.symmetric_difference_update((wire,))
            # A cleared block is either empty or full. Each full block negates G−.
            if any(len(flipped.intersection(block)) in (1, 2) for block in shor.BLOCKS):
                raise ArithmeticError("Recovery left an open disagreement")
            counts[weight] += (len(flipped) // 3) % 2
    return tuple(counts)


def rate(p):
    """Odd number of blocks with a majority of flips."""
    if not 0 <= p <= 1:
        raise ValueError("p is a probability")
    b = 3 * p**2 * (1 - p) + p**3
    return 3 * b * (1 - b)**2 + b**3


def weighted_rate(p, counts):
    # Ordinary addition keeps fractional inputs exact. fsum converts them to floats.
    return sum(n * p**w * (1 - p)**(9 - w) for w, n in enumerate(counts))


def crossing():
    """Bisect the interior crossing bracketed by 0.1 and 0.2."""
    lo, hi = 0.1, 0.2
    if not (rate(lo) < lo and rate(hi) > hi):
        raise ArithmeticError("Check the crossover bracket")
    for _ in range(48):
        mid = (lo + hi) / 2
        if rate(mid) < mid:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def write_rates(output):
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(("p", "uncoded_X", "logical_Z_by_blocks", "logical_Z_by_patterns"))
    counts = by_weight()
    for step in range(101):
        # Some entries land exactly halfway between two printed decimals.
        p = Fraction(step, 200)
        writer.writerow((f"{p:.3f}", f"{p:.3f}", f"{rate(p):.12f}",
                         f"{weighted_rate(p, counts):.12f}"))
