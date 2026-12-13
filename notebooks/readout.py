"""One or three rounds of the Lesson 6 checks on a known logical zero.

Only the classical helper records are noisy. The data stay in a single
computational basis state, so we can follow their three digits directly.
"""

import csv
from itertools import product
from math import fsum


# Roffe, §3.1, Table 2, https://arxiv.org/pdf/1907.11157v1#page=9
# The first bit compares wires 1 and 2. The second compares wires 2 and 3.
RECOVERY = {"00": None, "10": 1, "11": 2, "01": 3}


def _validate(wire, q, rounds):
    if type(wire) is not int or wire not in (0, 1, 2, 3):
        raise ValueError("Use 0 for clean data or a wire from 1 through 3.")
    if not 0 <= q <= 1:
        raise ValueError("The recording error probability must be between 0 and 1.")
    if type(rounds) is not int or rounds not in (1, 3):
        raise ValueError("Choose one or three rounds.")


def predict(wire, q, rounds):
    """Return the chances of missing 000 and of a wrong final majority, by hand."""
    _validate(wire, q, rounds)
    # Each helper's vote is wrong if two or three of its three records flip.
    r = q if rounds == 1 else 3 * q**2 * (1 - q) + q**3
    miss = r * (2 - r)
    if wire == 0:
        wrong = 0.0
    elif wire == 2:
        wrong = 2 * r * (1 - r)
    else:
        wrong = r
    return float(miss), float(wrong)


def _final_word(wire, mask):
    """Trace one pattern of recording errors in order A1, B1, A2, B2, …"""
    data = [0, 0, 0]
    if wire:
        data[wire - 1] = 1
    a = data[0] ^ data[1]  # XOR gives 1 for disagreement.
    b = data[1] ^ data[2]

    # Vote for A and B separately, delaying the repair until all checks finish.
    rounds = len(mask) // 2
    votes_a = sum(a ^ flip for flip in mask[::2])
    votes_b = sum(b ^ flip for flip in mask[1::2])
    bits = str(int(votes_a > rounds / 2)) + str(int(votes_b > rounds / 2))
    repair = RECOVERY[bits]
    if repair is not None:
        data[repair - 1] ^= 1
    return tuple(data)


def calculate(wire, q, rounds):
    """Sum every recording pattern for the chosen initial error and round count."""
    _validate(wire, q, rounds)
    misses = []
    wrong_majorities = []
    for mask in product((0, 1), repeat=2 * rounds):
        flips = sum(mask)
        weight = q**flips * (1 - q)**(len(mask) - flips)
        ones = sum(_final_word(wire, mask))
        if ones >= 1:
            misses.append(weight)
        if ones >= 2:
            wrong_majorities.append(weight)
    return fsum(misses), fsum(wrong_majorities)


def write_csv(output):
    """Write the prediction beside the sum over all recording patterns."""
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(("wire", "q", "rounds", "masks", "predicted_nonzero_residual",
                     "predicted_wrong_majority", "P_nonzero_residual", "P_wrong_majority"))
    for q in (0, 0.01, 0.05, 0.10, 0.25, 0.50, 1):
        for wire in range(4):
            for rounds in (1, 3):
                by_hand = predict(wire, q, rounds)
                summed = calculate(wire, q, rounds)
                values = (f"{p:.12f}" for p in (*by_hand, *summed))
                writer.writerow((wire, f"{q:.2f}", rounds, 2**(2 * rounds), *values))
