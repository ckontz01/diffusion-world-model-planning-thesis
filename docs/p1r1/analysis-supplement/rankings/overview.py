"""Count PushT hits and check the overview figure. Uses only the standard library."""

import argparse
import csv
from collections import defaultdict
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
ROWS = (
    ("original", "CEM", "Original"),
    ("fresh", "CEM", "Second"),
    ("fresh", "D9k", "Second"),
    ("fresh", "D+CEM", "Second"),
)
GOALS = ("F", "M16")
SYSTEMS = ("dino", "lewm")


def read(path):
    with (ROOT / path).open(newline="", encoding="utf-8-sig") as file:
        yield from csv.DictReader(file)


def measures():
    """Compare checkpoints under standard CEM and two searches sharing Le-WM proposals."""
    included = {(c, p) for c, p, _ in ROWS}
    cells = defaultdict(dict)
    starts = {}
    for trial in read("data/trials.csv"):
        cohort, planner, system, goal = (
            trial[k] for k in ("cohort", "planner", "system", "goal")
        )
        if (
            (cohort, planner) not in included
            or system not in SYSTEMS
            or goal not in GOALS
        ):
            continue
        required = "none" if planner == "CEM" else "lewm"
        if trial["proposer"] != required or trial["device"] != "A5000":
            continue
        index, block = int(trial["index"]), int(trial["block"])
        key = (index, block)
        cell = cells[cohort, planner, goal, system]
        assert key not in cell and trial["success"] in ("0", "1")
        cell[key] = int(trial["success"])
        identity = (int(trial["episode"]), int(trial["start"]))
        assert starts.setdefault(index, identity) == identity
    assert len({episode for episode, _ in starts.values()}) == 800
    # The full verifier re-estimates these intervals using 100,000 paired resamples.
    bounds = {}
    for r in read("results/paired-comparisons.csv"):
        if r["cap"] == "50":
            k = r["cohort"], r["analysis"], r["metric"]
            assert k not in bounds
            bounds[k] = tuple(float(r[f]) for f in ("estimate", "lo95", "hi95"))
    result = []
    for cohort, planner, label in ROWS:
        start = 0 if cohort == "original" else 400
        expected = {
            (i, b) for i in range(start, start + 400) for b in (6101, 6102, 6103)
        }
        counts = []
        for goal in GOALS:
            pair = [cells[cohort, planner, goal, system] for system in SYSTEMS]
            assert all(set(c) == expected for c in pair)
            counts.append(tuple(sum(c.values()) for c in pair))
        base = "main" if planner == "CEM" else "shared"
        prefix = planner if planner == "CEM" else "shared " + planner
        stats = [
            bounds[cohort, base, prefix + " " + metric]
            for metric in ("gap F", "gap M16", "shift")
        ]
        f, m = [a - b for a, b in counts]
        for (estimate, lower, upper), difference in zip(stats, (f, m, m - f)):
            assert (
                abs(estimate - 100 * difference / len(expected)) < 1e-8
                and lower <= estimate <= upper
            )
        result.append((label, planner, counts, stats))
    return result


def display(results):
    print("PushT | 1,200 trials per cell | successes through action 50")
    print("Hit counts are DINO-WM / Le-WM. Shift is the M16 gap minus the F gap in pp.")
    print("Cohort    Planner      F hits      M16 hits     F gap    M16 gap    Shift")
    for label, planner, counts, stats in results:
        f, m = [f"{d:4}/{l:<4}" for d, l in counts]
        print(
            f"{label:<10}{planner:<9}{f:>10}   {m:>10}    {stats[0][0]:+6.2f}    {stats[1][0]:+6.2f}   {stats[2][0]:+6.2f}"
        )


def figure(results):
    """Build a plain SVG with pointwise 95% limits for each model gap."""
    navy, slate, grid = "#142e45", "#4b6376", "#dee6eb"
    colors = ("#00699f", "#ad430b")
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="494" viewBox="0 0 1060 494" role="img" aria-labelledby="title desc">',
        '<title id="title">PushT success gaps for DINO-WM minus Le-WM</title>',
        '<desc id="desc">The gap changes sign under CEM on both cohorts. On the second cohort DINO-WM leads on both goals with shared D9k and shared D+CEM. Whiskers show paired 95% intervals.</desc>',
        '<rect width="1060" height="494" fill="#ffffff"/>',
        '<g font-family="Arial, Helvetica, sans-serif">',
    ]

    def text(x, y, value, size=17, weight=400, color=navy, align="start"):
        parts.append(
            f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" font-weight="{weight}" fill="{color}">{escape(str(value))}</text>'
        )

    def line(x, y, x2, y2, color=grid, w=1):
        parts.append(
            f'<line x1="{x}" y1="{y}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{w}"/>'
        )

    def mark(x, y, g):
        if g == 0:
            parts.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{colors[g]}"/>')
        else:
            parts.append(
                f'<rect x="{x - 5.5}" y="{y - 5.5}" width="11" height="11" fill="{colors[g]}"/>'
            )

    def x(v):
        return round(469 + 14 * v, 2)

    def signed(v):
        return f"{v:+.2f}".replace("-", "−")

    text(28, 38, "PushT  /  DINO-WM minus Le-WM", 25, 700)
    text(28, 66, "Success gap in percentage points at 50 actions", 17, 400, slate)
    mark(626, 35, 0)
    text(642, 41, "Demonstration (F)", 17, 700, colors[0])
    mark(836, 35, 1)
    text(852, 41, "Controller (M16)", 17, 700, colors[1])

    text(28, 112, "Cohort", 16, 700)
    text(135, 112, "Search", 16, 700)
    text(259, 112, "Le-WM leads", 16, 700, slate)
    text(749, 112, "DINO-WM leads", 16, 700, slate, "end")
    for xx, value, c in (
        (829, "F", colors[0]),
        (922, "M16", colors[1]),
        (1031, "Shift", navy),
    ):
        text(xx, 112, value, 16, 700, c, "end")
    line(28, 125, 1032, 125)
    for k in range(-15, 21, 5):
        line(x(k), 126, x(k), 398, slate if k == 0 else grid, 1.8 if k == 0 else 1)
        text(
            x(k),
            419,
            (f"{k:+}" if k else "0").replace("-", "−"),
            15,
            400,
            slate,
            "middle",
        )
    for i, (label, planner, _, stats) in enumerate(results):
        y = 160 + 68 * i
        text(28, y + 6, label, 17, 400, slate)
        text(135, y + 6, planner, 18, 700)
        for g in range(2):
            row_y = y + (-11 if g == 0 else 11)
            pt, lo, hi = stats[g]
            line(x(lo), row_y, x(hi), row_y, colors[g], 2.6)
            for lim in (lo, hi):
                line(x(lim), row_y - 4, x(lim), row_y + 4, colors[g], 1.7)
            mark(x(pt), row_y, g)
            text([829, 922][g], y + 6, signed(pt), 18, 700, colors[g], "end")
        text(1031, y + 6, signed(stats[2][0]), 18, 700, navy, "end")
        line(28, y + 34, 1032, y + 34)
    text(
        28,
        454,
        "Shift = M16 gap minus F gap. Whiskers show paired 95% intervals over 400 starts per cohort.",
        16,
        400,
        slate,
    )
    text(
        28,
        478,
        "All searches score 9,000 candidates per decision. D9k and D+CEM use the same Le-WM proposer.",
        16,
        400,
        slate,
    )
    return "\n".join(parts + ["</g>", "</svg>", ""])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--svg", type=Path, help="write an additional copy of the figure to a new file"
    )
    args = parser.parse_args()
    results = measures()
    display(results)
    svg = figure(results)
    assert svg == (ROOT / "results/pusht.svg").read_text(encoding="utf-8")
    if args.svg:
        with args.svg.open("x", encoding="utf-8", newline="\n") as out:
            out.write(svg)
