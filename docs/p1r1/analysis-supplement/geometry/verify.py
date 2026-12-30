"""Reconstruct Figure 5 and the exploratory PushT checks from archived outcomes."""
import argparse
import csv
import io
import json
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "rankings" / "data"
ORIGINAL = HERE.parent / "original"
BLOCKS = (6101, 6102, 6103)
N_DRAW = 100_000
COHORT_SIZE = 400


def records(name):
    with (DATA / (name + ".csv")).open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def read_trials():
    geo = {}
    for row in records("displacements"):
        key = int(row["index"]), row["goal"]
        assert key not in geo
        geo[key] = row
    assert len(geo) == 1600

    def field(name, goal):
        return np.array([float(geo[i, goal][name]) for i in range(800)])

    for goal in ("F", "M16"):
        np.testing.assert_allclose(
            np.hypot(field("block_px", goal), field("pusher_px", goal)),
            field("joint_px", goal), atol=1e-5,
        )
        angle = field("angle_deg", goal)
        assert np.all((angle >= 0) & (angle <= 180))

    # The paired table encodes a miss at 50 commands as 51.
    paired = {}
    for row in records("paired"):
        i, goal, block = int(row["index"]), row["goal"], int(row["block"])
        key = i, goal, block
        assert key not in paired
        assert all(row[k] == geo[i, goal][k] for k in ("episode", "start"))
        paired[key] = row
    assert len(paired) == 4800

    success = {}
    for row in records("trials"):
        if row["cohort"] not in ("original", "fresh") or row["device"] != "A5000":
            continue
        i, goal, block = int(row["index"]), row["goal"], int(row["block"])
        model, plan = row["system"], row["planner"]
        if goal not in ("F", "M16") or model not in ("dino", "lewm"):
            continue
        standard = (plan, row["proposer"]) == ("CEM", "none")
        shared = i >= 400 and plan in ("D9k", "D+CEM") and row["proposer"] == "lewm"
        if not (standard or shared):
            continue
        assert (i >= 400) == (row["cohort"] == "fresh") and block in BLOCKS
        pair = paired[i, goal, block]
        assert all(row[k] == pair[k] for k in ("episode", "start", "initial"))
        start = geo[i, goal]
        reset = float(start["joint_px"]) < 20 and float(start["angle_deg"]) < 20
        assert int(row["initial"]) == reset
        hit = int(row["success"])
        assert hit in (0, 1) and 1 <= int(row["actions"]) <= 50
        if standard:
            assert int(pair["cem_" + model]) == (int(row["actions"]) if hit else 51)
        key = i, goal, block, model, plan
        assert key not in success
        success[key] = hit
    assert len(success) == 19200
    for goal in ("F", "M16"):
        for plan, first in (("CEM", 0), ("D9k", 400), ("D+CEM", 400)):
            for i in range(first, 800):
                for b in BLOCKS:
                    for m in ("dino", "lewm"):
                        assert (i, goal, b, m, plan) in success
    return success, {k: field(k, "F") for k in ("block_px", "angle_deg", "joint_px", "pusher_px")}


def paired_bootstrap(x, near, seed):
    """Resample whole starts within each cohort. Group sizes vary by draw."""
    n = len(x)
    assert n in (400, 800) and near.shape == x.shape
    rng = np.random.default_rng(seed)
    cohorts = n // COHORT_SIZE
    offsets = COHORT_SIZE * np.arange(cohorts)[None, :, None]

    def summarize(indices):
        v = x[indices]
        mask = near[indices]
        n1 = mask.sum(1)
        assert np.all((n1 > 0) & (n1 < n))
        sum1 = (v * mask).sum(1)
        a, b = sum1 / n1, (v.sum(1) - sum1) / (n - n1)
        return np.column_stack((a, b, a - b)) * 100 / len(BLOCKS)

    point = summarize(np.arange(n)[None, :])[0]
    draws = []
    for _ in range(N_DRAW // 500):
        sample = rng.integers(0, COHORT_SIZE, size=(500, cohorts, COHORT_SIZE))
        draws.append(summarize((sample + offsets).reshape(500, n)))
    limits = np.percentile(np.concatenate(draws), [2.5, 97.5], axis=0)
    return np.column_stack((point, limits.T))


def geometry():
    success, f_start = read_trials()
    near = f_start["block_px"] < 20
    angle_ok = f_start["angle_deg"] < 20
    initial = (f_start["joint_px"] < 20) & angle_ok
    static_only = near & angle_ok & ~initial
    pusher_far = static_only & (f_start["pusher_px"] >= 20)
    lines = [
        "Cross-checked 9,600 CEM model trials against 4,800 paired records.",
        "Also checked 4,800 shared D9k and 4,800 shared D+CEM trials in the second cohort.",
        f"F block position <20 px: {near.sum()}",
        f"Of those, angle <20 degrees: {(near & angle_ok).sum()}",
        f"Already within the full reset tolerance: {initial.sum()}",
        f"Newly within tolerance if only the pusher position is set to its target: {static_only.sum()} of 800",
        f"Of those, pusher position alone is at least 20 px off: {pusher_far.sum()}",
        f"Near starts outside angle tolerance: {(near & ~angle_ok).sum()}",
        "",
        "Visual DINO-WM minus Le-WM, in percentage points by action 50",
        "Group defined once by F block distance, even when evaluating M16",
    ]

    def margin(plan, goal, first=0):
        # Difference in successful trials per start, summed across paired blocks.
        return np.array([
            sum(success[i, goal, b, "dino", plan] - success[i, goal, b, "lewm", plan]
                for b in BLOCKS) for i in range(first, 800)
        ])

    f, m = margin("CEM", "F"), margin("CEM", "M16")
    ids = np.arange(800)
    for name, cohort in (("Original", ids < 400), ("Second", ids >= 400), ("Pooled", ids >= 0)):
        for label, group in (("near", near), ("far", ~near)):
            use = group & cohort
            scale = 100 / (len(BLOCKS) * use.sum())
            a, b = f[use].sum(), m[use].sum()
            lines.append(f"{name:10} {label} n={use.sum():3}   F {a*scale:+7.3f}   M16 {b*scale:+7.3f}"
                         f"   shift {(b-a)*scale:+7.3f}   net successes ({a:+}, {b:+})")

    lines.extend(["", "Exploratory paired bootstrap, 100,000 draws, pointwise 95% intervals"])

    def report(title, x, mask, seed):
        lines.append(title)
        estimates = paired_bootstrap(x, mask, seed)
        for label, (v, lo, hi) in zip(("near", "far", "near minus far"), estimates):
            lines.append(f"{label:16} {v:+8.3f} [{lo:+8.3f}, {hi:+8.3f}]")
        return estimates

    shift = report("Pooled CEM shift from F to M16, seed 2026121617", m - f, near, 2026121617)
    for plan in ("D9k", "D+CEM"):
        report(f"Change in F margin from CEM to shared {plan}, cohort 2, seed 2026121503",
               margin(plan, "F", 400) - f[400:], near[400:], 2026121503)
    demo = report("CEM margin on F, same F groups", f, near, 2026121617)
    controller = report("CEM margin on M16, same F groups", m, near, 2026121617)
    np.testing.assert_allclose(controller[:, 0] - demo[:, 0], shift[:, 0])
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["group", "n", "outcome", "point", "low", "high"])
    for i, (name, mask) in enumerate((("near", near), ("far", ~near))):
        for label, values in (("F", demo), ("M16", controller), ("M16-F", shift)):
            writer.writerow([name, int(mask.sum()), label, *values[i]])
    return {"results.txt": "\n".join(lines) + "\n", "figure5.csv": output.getvalue()}


def relative_error():
    """Independently check the original control estimates from per-start counts."""
    keys = ("pusht_F", "pusht_M16", "dino_pusht_F", "dino_pusht_M16")
    with np.load(ORIGINAL / "counts.npz", allow_pickle=False) as counts:
        # Four conditions, each with one draw and D300. Preserve the three blocks.
        x = np.stack([counts[k][:, b].astype(int) for k in keys for b in (0, 1)])
    assert x.shape == (8, 400) and np.all((0 <= x) & (x <= 3))

    def compute(totals):
        one, ranked = totals[::2], totals[1::2]
        assert np.all(one < 1200)
        reduction = (ranked - one) / (1200 - one)
        return 100 * np.concatenate((reduction, reduction[1::2] - reduction[::2]))

    point = compute(x.sum(1))
    rng = np.random.default_rng(734291)  # CHECK stream in original/controls.py
    draws = []
    for _ in range(N_DRAW // 1000):
        indices = rng.integers(0, 400, size=(1000, 400))
        draws.append(compute(np.array([row[indices].sum(1) for row in x])))
    ci = np.percentile(np.concatenate(draws, axis=1), [2.5, 97.5], axis=1)
    reference = json.loads((ORIGINAL / "controls.json").read_bytes())
    estimates = np.column_stack((point, ci.T))
    np.testing.assert_allclose(estimates, reference["exploratory"]["gain_over_available_improvement"],
                               rtol=0, atol=1e-9)
    np.testing.assert_array_equal(np.round(estimates[-2:], 2),
                                  [[8.55, -9.73, 29.38], [-21.06, -30.24, -11.70]])
    for model, (v, lo, hi) in zip(("Le-WM", "visual DINO-WM"), estimates[-2:]):
        print(f"{model} change in relative error reduction (pp): {v:+.2f} [{lo:+.2f}, {hi:+.2f}]")


def main():
    if not __debug__:
        raise SystemExit("Run verification with assertions enabled.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="write the verified table and text to a new directory")
    args = parser.parse_args()
    outputs = geometry()
    for name, text in outputs.items():
        if text != (HERE / name).read_text(encoding="utf-8"):
            raise ValueError(f"Recomputed {name} differs from the archived result")
    print(outputs["results.txt"], end="")
    relative_error()
    if args.output:
        args.output.mkdir(parents=True, exist_ok=False)
        for name, text in outputs.items():
            (args.output / name).write_bytes(text.encode("utf-8"))
    print("Figure 5, planner contrasts, reset counts and relative error checks passed.")


if __name__ == "__main__":
    main()
