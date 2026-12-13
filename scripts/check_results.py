"""Recreate all published tables and figures. Only --write updates the files."""

import argparse
import csv
import io
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from notebooks import bit_flips, coherence, lattice, readout


def svg(title, description, width, height):
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" font-family="system-ui,sans-serif" fill="#18364c" role="img">',
        f'<title>{title}</title><desc>{description}</desc>',
        '<rect width="100%" height="100%" rx="12" fill="#f5f8f9"/>',
        f'<text x="30" y="41" font-size="22" font-weight="600">{title}</text>',
    ]


def pairs_figure(rows):
    parts = svg("Two flips and one encoded message",
                "The nine pairs in a common block cause a logical Z. The other 27 recover.",
                660, 498)
    parts.append('<text x="30" y="70" font-size="15">Each square is one pair of distinct wires. Read each pair once.</text>')
    for i in range(1, 10):
        x, y = 60 + 39 * i, 115 + 39 * (i - 1)
        parts.append(f'<text text-anchor="middle" x="{x}" y="106">{i}</text>')
        parts.append(f'<text text-anchor="middle" x="62" y="{y+22}">{i}</text>')
    for row in rows:
        i, j = int(row["wire_a"]), int(row["wire_b"])
        x, y = 60 + 39 * j, 115 + 39 * (i - 1)
        label, color = ("Z", "#aa4127") if float(row["P_minus_given_plus"]) > .5 else ("I", "#00746b")
        parts.append(f'<rect x="{x-17}" y="{y}" width="34" height="34" rx="5" fill="{color}"/>')
        parts.append(f'<text x="{x}" y="{y+23}" fill="white" text-anchor="middle" font-weight="600">{label}</text>')
    for i in (3, 6):
        x, y = 79.5 + 39 * i, 112.5 + 39 * i
        parts.append(f'<path fill="none" stroke="#8ea4ae" stroke-dasharray="3 3" d="M{x},88V{y}H42"/>')
    parts.extend([
        '<text x="460" y="150" font-weight="600" fill="#aa4127">Z · sign reversed</text>',
        '<text x="460" y="174">9 pairs</text>',
        '<text x="460" y="222" font-weight="600" fill="#00746b">I · restored</text>',
        '<text x="460" y="246">27 pairs</text>',
        '<text x="460" y="309" font-size="14">After recovery,</text>',
        '<text x="460" y="331" font-size="14">all 36 pairs give</text>',
        '<text x="460" y="353" font-size="14">eight zero checks.</text>',
        '<text x="100" y="461" font-size="15">Dashed lines separate the three blocks.</text>',
    ])
    return "\n".join(parts + ["</svg>"]) + "\n"


def rates_figure(rows):
    parts = svg("When does encoding help?",
                "For independent X errors, the encoded curve crosses the bare one near p = 0.13514.",
                720, 470)
    parts.append('<text x="30" y="70" font-size="15">Probability of the wrong Y reading on a known +Y input</text>')
    def point(p, value):
        return f"{70 + 1200*p:.2f},{396 - 580*value:.2f}"
    for i in range(6):
        x, y = 70 + 120 * i, 396 - 58 * i
        parts.append(f'<path stroke="#d5dfe3" d="M{x},106V396 M70,{y}H670"/>')
        parts.append(f'<text x="{x}" y="420" text-anchor="middle">{i/10:.1f}</text>')
        parts.append(f'<text x="54" y="{y+5}" text-anchor="end">{i/10:.1f}</text>')
    parts.append('<path stroke="#18364c" d="M70,106V396H670" fill="none"/>')
    parts.append('<path stroke="#aa4127" stroke-width="3" stroke-dasharray="8 5" d="M70,396L670,106"/>')
    points = " ".join(point(float(r["p"]), float(r["logical_Z_by_patterns"])) for r in rows)
    parts.append(f'<polyline stroke="#00746b" stroke-width="4" fill="none" points="{points}"/>')
    p = bit_flips.crossing()
    x, y = point(p, p).split(",")
    parts.extend([
        f'<circle cx="{x}" cy="{y}" r="6" fill="#18364c" stroke="white" stroke-width="2"/>',
        f'<path stroke="#18364c" d="M{x},{y}L180,250"/>',
        f'<text x="105" y="236" font-weight="600">p ≈ {p:.5f}</text>',
        '<path stroke="#00746b" stroke-width="4" d="M91,134h26"/><text x="126" y="139" fill="#00746b" font-weight="600">Shor recovery</text>',
        '<path stroke="#aa4127" stroke-dasharray="8 5" stroke-width="3" d="M445,257h28"/><text x="480" y="262" fill="#aa4127" font-weight="600">One bare wire</text>',
        '<text x="370" y="453" text-anchor="middle">Flip probability p per wire</text>',
    ])
    return "\n".join(parts + ["</svg>"]) + "\n"


def artifacts():
    cases = [
        ("01_pairs", bit_flips.write_pairs, pairs_figure),
        ("02_rates", bit_flips.write_rates, rates_figure),
        ("03_coherence", coherence.write_csv, None),
        ("04_readout", readout.write_csv, None),
        ("05_lattice", lattice.write_csv, None),
    ]
    for name, compute, plot in cases:
        folder = ROOT / "investigations" / name
        stream = io.StringIO()
        compute(stream)
        yield folder / "results.csv", stream.getvalue()
        if plot:
            stream.seek(0)
            yield folder / "figure.svg", plot(csv.DictReader(stream))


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
