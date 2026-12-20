"""Recreate all published tables and figures. Only --write updates the files."""

import argparse
import csv
import io
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from notebooks import bit_flips, coherence, lattice, readout
from figures import comparison, lattice_figure, pairs_figure, rates_figure


def artifacts():
    cases = [
        ("01_pairs", bit_flips.write_pairs, pairs_figure),
        ("02_rates", bit_flips.write_rates, rates_figure),
        ("03_coherence", coherence.write_csv, lambda data: comparison(data, rotation=True)),
        ("04_readout", readout.write_csv, lambda data: comparison(data, rotation=False)),
        ("05_lattice", lattice.write_csv, lambda _: lattice_figure()),
    ]
    for name, compute, plot in cases:
        folder = ROOT / "investigations" / name
        stream = io.StringIO()
        compute(stream)
        yield folder / "results.csv", stream.getvalue()
        stream.seek(0)
        yield folder / "figure.svg", plot(list(csv.DictReader(stream)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Replace generated tables and figures")
    args = parser.parse_args()
    failed = False
    for path, content in artifacts():
        if args.write:
            path.write_text(content, encoding="utf-8")
            status = "Wrote"
        elif path.is_file() and path.read_text(encoding="utf-8") == content:
            status = "Match"
        else:
            failed = True
            status = "Missing or different"
        print(status, path.relative_to(ROOT))
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
