"""One round of ideal X-star checks for Z errors on a 3 by 3 torus."""

import csv
from functools import cache
from itertools import combinations, groupby
import sys


VERTICES = tuple((x, y) for y in range(3) for x in range(3))
EDGES = tuple(f"{direction}{x}{y}" for direction in "hv" for x, y in VERTICES)
EXAMPLES = {
    "Clean lattice": (),
    "One edge": ("h00",),
    "Detour around a square": ("v00", "h01", "v10"),
    "Other way around the row": ("h20", "h10"),
    "Closed square": ("h00", "v10", "h01", "v00"),
    "Closed row": ("h00", "h10", "h20"),
    "Closed column": ("v00", "v01", "v02"),
    "Two equally short paths": ("v00", "h01"),
}


def endpoints(edge):
    """Name an edge by its direction, starting x and starting y."""
    if edge not in EDGES:
        raise ValueError(f"Unknown edge {edge!r}")
    x, y = int(edge[1]), int(edge[2])
    if edge[0] == "h":
        return (x, y), ((x + 1) % 3, y)
    return (x, y), (x, (y + 1) % 3)


def syndrome(edges):
    """Return just the vertices whose star measurements give minus one."""
    odd = set()
    for edge in edges:
        odd.symmetric_difference_update(endpoints(edge))
    return tuple(vertex for vertex in VERTICES if vertex in odd)


@cache
def _decoder():
    # In a connected graph every even set of vertices is attainable.
    # Keep the first chain per syndrome, trying the shortest chains first.
    table = {}
    for length in range(len(EDGES) + 1):
        for candidate in combinations(EDGES, length):
            table.setdefault(syndrome(candidate), candidate)
            if len(table) == 2 ** (len(VERTICES) - 1):
                return table
    raise RuntimeError("Incomplete syndrome table")


def correction_for(readings):
    """The receiver sees only the locations of the negative stars."""
    defects = set(readings)
    if len(defects) % 2 or not defects.issubset(VERTICES):
        raise ValueError("Expected an even set of lattice vertices")
    return _decoder()[tuple(vertex for vertex in VERTICES if vertex in defects)]


def winding(cycle):
    """Count crossings of the x and y seams modulo two for a closed chain."""
    edges = tuple(cycle)
    if syndrome(edges):
        raise ValueError("Winding requires a closed chain")
    across_x = sum(edge.startswith("h2") for edge in edges)
    across_y = sum(edge[0] == "v" and edge[2] == "2" for edge in edges)
    return across_x % 2, across_y % 2


@cache
def plaquette_span():
    """All GF(2) sums of square boundaries, independent of the seam counts."""
    span = {frozenset()}
    for x, y in VERTICES:
        square = frozenset((
            f"h{x}{y}", f"v{(x + 1) % 3}{y}",
            f"h{x}{(y + 1) % 3}", f"v{x}{y}",
        ))
        span |= {chain ^ square for chain in span}
    return frozenset(span)


def analyze(edges):
    """Compare the error with the receiver's choice after decoding."""
    errors = tuple(edges)
    readings = syndrome(errors)
    correction = correction_for(readings)
    remaining = set(correction)
    for edge in errors:
        remaining.symmetric_difference_update((edge,))  # Z twice cancels.
    residual = tuple(edge for edge in EDGES if edge in remaining)
    parity = winding(residual)
    in_span = frozenset(residual) in plaquette_span()
    if in_span != (parity == (0, 0)):
        raise ArithmeticError("Plaquette and seam tests disagree")
    return {
        "syndrome": readings,
        "correction": correction,
        "residual": residual,
        "winding": parity,
        "logical": parity != (0, 0),
        "in_plaquette_span": in_span,
    }


def cases():
    """Visit the clean pattern, each single edge and each unordered pair."""
    for weight in range(3):
        for errors in combinations(EDGES, weight):
            yield errors, analyze(errors)


def write_csv(stream):
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow((
        "weight", "errors", "negative_stars_xy", "correction", "residual",
        "winding_x", "winding_y", "in_plaquette_span", "logical_error",
    ))
    for errors, result in cases():
        writer.writerow((
            len(errors), " ".join(errors),
            " ".join(f"({x},{y})" for x, y in result["syndrome"]),
            " ".join(result["correction"]), " ".join(result["residual"]),
            *result["winding"], int(result["in_plaquette_span"]), int(result["logical"]),
        ))


if __name__ == "__main__":
    if sys.argv[1:] == ["--csv"]:
        write_csv(sys.stdout)
    elif sys.argv[1:]:
        raise SystemExit("Usage: python notebooks/lattice.py [--csv]")
    else:
        print("Z errors   No residual   Plaquette product   Logical error")
        for weight, group in groupby(cases(), key=lambda case: len(case[0])):
            results = [result for _, result in group]
            empty = sum(not row["residual"] for row in results)
            failed = sum(row["logical"] for row in results)
            print(f"{weight:8} {empty:13} {len(results)-empty-failed:19} {failed:15}")
