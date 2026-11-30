"""Nine-wire state-vector calculations shared by Lessons 9, 10 and 11.

Wire 1 is the leftmost bit in a nine-digit word. A vector entry is the
amplitude of that word. All gates, measurements, and recovery gates are ideal.
"""

from math import sqrt


WIRES = 9
SIZE = 2**WIRES
BLOCKS = ((1, 2, 3), (4, 5, 6), (7, 8, 9))
BIT_PAIRS = ((1, 2), (2, 3), (4, 5), (5, 6), (7, 8), (8, 9))
SIGN_PAIRS = (BLOCKS[0] + BLOCKS[1], BLOCKS[1] + BLOCKS[2])
# CNOT from the first wire to each of the other block leaders, then H
# on each leader, then two CNOTs inside each block. Every gate is self-inverse.
ENCODER = (
    ("CNOT", 1, 4), ("CNOT", 1, 7),
    ("H", 1), ("H", 4), ("H", 7),
    ("CNOT", 1, 2), ("CNOT", 1, 3),
    ("CNOT", 4, 5), ("CNOT", 4, 6),
    ("CNOT", 7, 8), ("CNOT", 7, 9),
)


def wire_mask(wire):
    return 1 << (WIRES - wire)


def hadamard(state, wire):
    mask = wire_mask(wire)
    result = [0j] * SIZE
    for zero_word in range(SIZE):
        if zero_word & mask:
            continue
        one_word = zero_word | mask
        a, b = state[zero_word], state[one_word]
        result[zero_word] = (a + b) / sqrt(2)
        result[one_word] = (a - b) / sqrt(2)
    return result


def run_gates(state, gates):
    for gate, *wires in gates:
        if gate == "H":
            state = hadamard(state, wires[0])
        else:
            control, target = map(wire_mask, wires)
            state = [
                state[word ^ target] if word & control else state[word]
                for word in range(SIZE)
            ]
    return state


def encode(alpha, beta):
    initial = [0j] * SIZE
    initial[0], initial[wire_mask(1)] = alpha, beta
    return run_gates(initial, ENCODER)


def decode(state):
    return run_gates(state, reversed(ENCODER))


def pauli(state, gate, wire):
    """Apply one Pauli gate. Y = iXZ, so Y|0> = i|1>."""
    mask = wire_mask(wire)
    if gate == "I":
        return list(state)
    if gate == "Z":
        return [-a if word & mask else a for word, a in enumerate(state)]
    if gate == "X":
        return [state[word ^ mask] for word in range(SIZE)]
    if gate == "Y":
        return [
            (1j if word & mask else -1j) * state[word ^ mask]
            for word in range(SIZE)
        ]
    raise ValueError(f"Unknown Pauli gate {gate!r}")


def measure_syndromes(state):
    """Project onto successive ±1 eigenspaces, as in ideal helper readout."""
    branches = {"": state}
    checks = [("Z", wires) for wires in BIT_PAIRS] + [("X", wires) for wires in SIGN_PAIRS]
    for gate, wires in checks:
        mask = sum(wire_mask(wire) for wire in wires)
        next_branches = {}
        for prefix, branch in branches.items():
            if gate == "Z":
                acted = [
                    -a if (word & mask).bit_count() % 2 else a
                    for word, a in enumerate(branch)
                ]
            else:
                acted = [branch[word ^ mask] for word in range(SIZE)]
            # The squared norm of (I ± S)|psi>/2 is the joint branch probability.
            for bit, sign in (("0", 1), ("1", -1)):
                projected = [(a + sign * b) / 2 for a, b in zip(branch, acted)]
                if any(projected):
                    next_branches[prefix + bit] = projected
        branches = next_branches

    outcomes = {}
    for bits, branch in branches.items():
        probability = sum(abs(a) ** 2 for a in branch)
        # Ignore roundoff at exact endpoints, e.g. cos(pi/2) in Lesson 11.
        if probability > 1e-24:
            outcomes[bits] = probability, [a / sqrt(probability) for a in branch]
    return outcomes


def recovery_steps(syndrome):
    """Use the eight readings and the assumption of at most one faulty wire."""
    position = {"10": 0, "11": 1, "01": 2}
    steps = []
    for index, block in enumerate(BLOCKS):
        pair = syndrome[2 * index : 2 * index + 2]
        if pair != "00":
            steps.append(("X", block[position[pair]]))
    sign_pair = syndrome[6:8]
    if sign_pair != "00":
        block = BLOCKS[position[sign_pair]]
        steps.append(("Z", block[0]))
    return steps


def recover(state, syndrome):
    for gate, wire in recovery_steps(syndrome):
        state = pauli(state, gate, wire)
    return state


def decoded_readout(state, basis):
    """Get the probabilities of the decoded wire in the Z or X basis."""
    decoded = decode(state)
    if basis == "X":
        decoded = hadamard(decoded, 1)
    elif basis != "Z":
        raise ValueError("Choose the X or Z readout basis")
    half = SIZE // 2
    return sum(abs(a) ** 2 for a in decoded[:half]), sum(abs(a) ** 2 for a in decoded[half:])


def fidelity(a, b):
    """Squared overlap of two normalized pure states, ignoring global phase."""
    return abs(sum(x.conjugate() * y for x, y in zip(a, b))) ** 2
