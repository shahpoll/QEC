"""Vector figures for the five investigations. No plotting dependencies are required."""

from html import escape

from notebooks import bit_flips, coherence, lattice, readout


INK = "#192a38"
BLUE = "#175b91"
RED = "#b64725"
GRAY = "#a7b4bd"


def var(letter):
    return f'<tspan font-style="italic">{letter}</tspan>'


class Figure:
    """Use explicit view-box coordinates so every output is deterministic."""

    def __init__(self, width, height, title, description):
        self.items = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
            f'width="{width}" height="{height}" role="img" aria-labelledby="title desc" '
            f'font-family="Times New Roman, Liberation Serif, serif" fill="{INK}">',
            f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>',
            '<rect width="100%" height="100%" fill="white"/>',
        ]

    def finish(self):
        return "\n".join(self.items + ["</svg>"]) + "\n"

    def text(self, x, y, value, size=20, anchor="middle", rotate=False, ink=INK):
        transform = f' transform="rotate(-90 {x} {y})"' if rotate else ""
        self.items.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}"'
                          f' fill="{ink}"{transform}>{value}</text>')

    def path(self, d, ink=INK, width=1.5, dash="", fill="none"):
        pattern = f' stroke-dasharray="{dash}"' if dash else ""
        self.items.append(f'<path d="{d}" stroke="{ink}" stroke-width="{width}" '
                          f'fill="{fill}" stroke-linejoin="round"{pattern}/>')

    def circle(self, x, y, r, ink, fill="white", width=2):
        self.items.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" '
                          f'stroke="{ink}" fill="{fill}" stroke-width="{width}"/>')

    def marker(self, x, y, second):
        if second:
            self.path(f"M{x:.2f},{y-4:.2f}l4,4 -4,4 -4,-4Z", RED, 1, fill=RED)
        else:
            self.circle(x, y, 5.4, BLUE, width=2.2)

    def legend(self, x, y, text, second=False, marker=True):
        self.path(f"M{x},{y}h53", RED if second else BLUE, 2.7, "9 6" if second else "")
        if marker:
            self.marker(x + 26, y, second)
        self.text(x + 64, y + 7, text, 21, "start")


def tick(value):
    return f"{value:g}".replace("-", "−")


class Axes:
    def __init__(self, fig, box, xlim, ylim):
        self.fig = fig
        self.left, self.top, self.w, self.h = box
        self.x0, self.x1 = xlim
        self.y0, self.y1 = ylim

    def x(self, x):
        return self.left + self.w * (x - self.x0) / (self.x1 - self.x0)

    def y(self, y):
        return self.top + self.h * (self.y1 - y) / (self.y1 - self.y0)

    def frame(self, xticks, yticks, xlabel, ylabel, small=False):
        f, l, t, w, h = self.fig, self.left, self.top, self.w, self.h
        size, length = (16, 5) if small else (20, 8)
        f.path(f"M{l},{t}h{w}v{h}h-{w}Z")
        for value in xticks:
            x = self.x(value)
            f.path(f"M{x:.2f},{t}v{length}M{x:.2f},{t+h}v-{length}")
            f.text(round(x, 2), t + h + size + 6, tick(value), size)
        for value in yticks:
            y = self.y(value)
            f.path(f"M{l},{y:.2f}h{length}M{l+w},{y:.2f}h-{length}")
            f.text(l - 11, round(y + size / 3, 2), tick(value), size, "end")
        if xlabel:
            f.text(l + w / 2, t + h + 59, xlabel, 23)
        if ylabel:
            f.text(l - 56, t + h / 2, ylabel, 23, rotate=True)

    def curve(self, function, second=False, width=2.7, steps=300):
        coords = []
        for i in range(steps + 1):
            x = self.x0 + i * (self.x1 - self.x0) / steps
            coords.append(f"{self.x(x):.2f},{self.y(function(x)):.2f}")
        self.fig.path("M" + " ".join(coords), RED if second else BLUE, width,
                      "9 6" if second else "")


def pairs_figure(rows):
    f = Figure(650, 524, "Logical operation after two distinct bit flips",
               "Above the diagonal, each square is one wire pair. Nine same-block pairs "
               "produce logical Z. The other 27 act as the identity.")
    left, top, cell = 139, 65, 48
    f.text(355, 25, f"Second wire, {var('j')}", 23)
    f.text(81, 281, f"First wire, {var('i')}", 23, rotate=True)
    for n in range(9):
        f.text(left + cell * n + 24, top - 10, n + 1)
        f.text(left - 18, top + cell * n + 31, n + 1)
    for row in rows:
        x = left + (int(row["wire_b"]) - 1) * cell
        y = top + (int(row["wire_a"]) - 1) * cell
        op = row["predicted_logical"]
        phase = op == "Z"
        f.path(f"M{x},{y}h48v48h-48Z", "white", 1.5, fill=RED if phase else "#dfedf6")
        f.text(x+24, y+32, var(op), 24, ink="white" if phase else BLUE)
    for n in (0, 3, 6, 9):
        x, y = left + n * cell, top + n * cell
        f.path(f"M{x},{top}V{y}H{left+9*cell}", INK, 1.6)
    for n in range(9):
        x, y = left + n * cell, top + n * cell
        f.path(f"M{x},{y}l48,48", GRAY, 1.1, "4 4")
    for y, op, label, color in [(top+300, "I", "Identity (27)", BLUE),
                                (top+348, "Z", "Phase flip (9)", RED)]:
        f.circle(177, y, 15, color, width=1.5)
        f.text(177, y+7, var(op), 21, ink=color)
        f.text(205, y+7, label, 21, "start")
    return f.finish()


def rates_figure(rows):
    f = Figure(795, 535, "Probability of a wrong Y result",
               "The bare probability is p. With this Shor recovery, the encoded "
               "probability crosses the bare probability at p near 0.13514.")
    ax = Axes(f, (92, 31, 655, 425), (0, .5), (0, .5))
    ticks = [n / 10 for n in range(6)]
    ax.frame(ticks, ticks, "Flip probability per wire, " + var("p"),
             f"Probability of {var('Y')} = −1")
    ax.curve(bit_flips.rate)
    ax.curve(lambda p: p, second=True)
    for i, row in enumerate(rows):
        if i % 5 == 0 and 0 < i < len(rows)-1:
            f.marker(ax.x(float(row["p"])), ax.y(float(row["logical_Z_by_patterns"])), False)
    f.legend(470, 378, "Shor recovery")
    f.legend(470, 413, "Bare wire", second=True, marker=False)

    # The difference resolves a crossing that is hard to see in the main panel.
    inset = Axes(f, (160, 82, 194, 114), (.12, .15), (-.013, .013))
    inset.frame([.12, .135, .15], [-.01, 0, .01], "", "", small=True)
    f.text(257, 66, f"{var('L')}({var('p')}) − {var('p')}", 20)
    inset.curve(lambda p: 0, second=True, width=1.7)
    inset.curve(lambda p: bit_flips.rate(p) - p, width=2.2)
    cross = bit_flips.crossing()
    f.circle(inset.x(cross), inset.y(0), 4, INK, INK)
    f.text(257, 243, f"{var('p')} ≈ {cross:.5f}", 19)
    f.circle(ax.x(cross), ax.y(cross), 5.3, "white", INK, 1.4)
    return f.finish()


def comparison(rows, *, rotation):
    if rotation:
        f = Figure(980, 442, "Changing the decoded measurement basis",
                   "The two models give identical decoded X probabilities. The rotation "
                   "has a signed Y response while random flips always give one half.")
        labels = ("Fixed rotation", "Independent flips")
        limits, ticks = (-180, 180), [-180, -90, 0, 90, 180]
        xlabel = f"Rotation angle, {var('θ')} (°)"
        ylabels = (f"{var('P')}({var('X')} = −1)", f"{var('P')}({var('Y')} = +1)")
    else:
        f = Figure(980, 442, "Effect of noisy syndrome records after a middle-wire flip",
                   "One and three rounds give different chances of missing 000 and "
                   "of decoding the wrong majority. The data are fixed between rounds.")
        labels = ("One round", "Three rounds")
        limits, ticks = (0, 1), [i/5 for i in range(6)]
        xlabel = "Recording error probability, " + var("q")
        ylabels = ("Probability of missing 000", "Probability of wrong majority")
    f.legend(232, 29, labels[0])
    f.legend(527, 29, labels[1], second=True)
    for panel in range(2):
        ax = Axes(f, (87 + 485 * panel, 93, 369, 271), limits, (0, 1))
        ax.frame(ticks, [i/5 for i in range(6)], xlabel, ylabels[panel])
        f.text(ax.left, 73, "(a)" if panel == 0 else "(b)", 23, "start")
        ref = ax.x(0 if rotation else .5)
        f.path(f"M{ref},{ax.top}v{ax.h}", GRAY, 1.2, "3 5")
        for model in range(2):
            if rotation:
                def curve(x):
                    result = coherence.predict(x)[model]
                    return result.p_y_plus if panel else result.p_x_minus
            else:
                def curve(x):
                    return readout.predict(2, x, 1 + 2 * model)[panel]
            ax.curve(curve, second=bool(model))
        for row in rows:
            if rotation:
                x = float(row["degrees"])
                y = float(row[("P_X_minus", "P_Y_plus")[panel]])
                second = row["model"] == "flips"
            else:
                if row["wire"] != "2":
                    continue
                x = float(row["q"])
                y = float(row[("P_nonzero_residual", "P_wrong_majority")[panel]])
                second = row["rounds"] == "3"
                if x == .01:  # Almost coincident with the symbol at the origin.
                    continue
            f.marker(ax.x(x), ax.y(y), second)
    return f.finish()


def lattice_figure():
    f = Figure(928, 563, "Three phase error paths and a common correction",
               "The paths have identical endpoints. Correcting the same horizontal edge "
               "leaves no operator, a plaquette or a logical loop around the torus.")
    f.text(42, 165, "Applied error", 23, rotate=True)
    f.text(42, 406, "After repair", 23, rotate=True)
    names = ("One edge", "Detour around a square", "Other way around the row")
    titles = ("(a)  One edge", "(b)  Detour", "(c)  Wrapped path")
    for i, name in enumerate(names):
        cx = 210 + 273 * i
        f.text(cx, 32, titles[i], 23)
        errors = lattice.EXAMPLES[name]
        result = lattice.analyze(errors)
        if result["correction"] != ("h00",):
            raise ValueError("The three examples must have the same repair")
        for row, chain in enumerate((errors, result["residual"])):
            cy = 162 + 232 * row

            def point(x, y):
                return cx + (x - 1)*66, cy + (y - 1)*66

            for edge in sorted(lattice.EDGES, key=lambda e: e in chain):
                start, end = lattice.endpoints(edge)
                x, y = point(*start)
                a, b = point(*end)
                if a < x:
                    d = f"M{x},{y}h32M{a},{b}h-32"
                elif b < y:
                    d = f"M{x},{y}v32M{a},{b}v-32"
                else:
                    d = f"M{x},{y}L{a},{b}"
                ink = RED if row and result["logical"] else BLUE
                f.path(d, ink if edge in chain else GRAY, 6 if edge in chain else 1.5)
            for v in lattice.VERTICES:
                x, y = point(*v)
                if not row and v in result["syndrome"]:
                    f.circle(x, y, 9, INK, width=2.4)
                    f.path(f"M{x-5},{y}h10", INK, 2)
                else:
                    f.circle(x, y, 3.6, INK, INK)
        residual = ("Empty", "Plaquette", "Logical loop")[i]
        f.text(cx, 534, f"{residual}   {result['winding']}", 22)
    return f.finish()
