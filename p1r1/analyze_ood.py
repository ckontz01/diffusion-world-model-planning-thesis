#!/usr/bin/env python3
"""P1R1-OOD frozen analysis (fixed before any OOD episode exists).

Data: PushT episodes on the independent-reference cohort (results/p1r1-ood/indep), and, for
the shift contrasts, the PushT episodes of the same arms on the confirmation cohort
(results/p1r1/p4 and results/p1r1-refine/p4).
Estimator: P1R1's unchanged (p1r1.analyze.boot_contrast) with one task: blocks averaged
within start, 100,000 bootstrap draws over starts, fixed seed.

Primary family (two-sided, Holm across four, alpha 0.05), one contrast per claim:
  O1 vp_k300 - plain_cem        learned proposals versus iterative CEM
  O2 vp_k300 - vp_k1            the world model's ranking
  O3 vp_cem - vp_k300           CEM refinement of learned proposals
  O4 vp_k300 - gauss_tuned_k300 diffusion versus the sharpened Gaussian
Two-sided p = 2 min(P(draw <= 0), P(draw >= 0)). Reading: "positive"/"negative" when
significant after Holm; otherwise "practically_equivalent" if the 90% interval lies inside
(-2, +2) points; otherwise "inconclusive".
Shift contrasts (secondary): each primary effect on these goals minus the same effect on
the confirmation cohort's PushT starts; the two cohorts are resampled independently.
Validity: P1R1's rule on the OOD proposal arms. Everything else is secondary or descriptive.
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from p1r1 import spec
from p1r1.analyze import BOOT_SEED, BOOTSTRAP, EQUIVALENCE_MARGIN, boot_contrast, load, table, validity
from p1r1.analyze_refine import refinement_diagnostics

TASK = ["pusht"]
PRIMARY = [("vp_k300", "plain_cem"), ("vp_k300", "vp_k1"), ("vp_cem", "vp_k300"), ("vp_k300", "gauss_tuned_k300")]
SECONDARY = [
    ("gauss_tuned_k300", "plain_cem"), ("gmm_k300", "plain_cem"), ("vp_k1", "plain_cem"),
    ("vp_k16", "vp_k1"), ("vp_k300", "vp_k16"), ("gauss_tuned_k300", "gauss_mean_k1"), ("vp_k1", "gauss_mean_k1"),
    ("vp_k300", "gauss_k300"), ("vp_k300", "gmm_k300"), ("gauss_tuned_k300", "gauss_k300"),
    ("gauss_tuned_cem", "gauss_tuned_k300"), ("gmm_cem", "gmm_k300"), ("vp_cem", "plain_cem"),
    ("plain_cem", "random_k300"), ("vp_k300", "random_k300"),
]
SHIFT_ARMS = ("vp_k1", "vp_k300", "gauss_tuned_k300", "plain_cem", "vp_cem")


def two_sided(x, y, tab) -> dict:
    c = boot_contrast(tab[x], tab[y], TASK)
    rev = boot_contrast(tab[y], tab[x], TASK)  # same seed and shapes: the exact negated draws
    c["bootstrap_p_two_sided"] = float(min(1.0, 2 * min(c["bootstrap_p_one_sided"], rev["bootstrap_p_one_sided"])))
    return c


def per_start(tab, x, y):
    return (tab[x][TASK[0]].mean(axis=1) - tab[y][TASK[0]].mean(axis=1)) * 100.0


def shift(tab_ood, tab_id, x, y, rng_seed=BOOT_SEED) -> dict:
    d_o, d_i = per_start(tab_ood, x, y), per_start(tab_id, x, y)
    rng = np.random.default_rng(rng_seed)
    draws = np.empty(BOOTSTRAP)
    for start in range(0, BOOTSTRAP, 10_000):
        n = min(10_000, BOOTSTRAP - start)
        draws[start:start + n] = (d_o[rng.integers(0, len(d_o), size=(n, len(d_o)))].mean(axis=1)
                                  - d_i[rng.integers(0, len(d_i), size=(n, len(d_i)))].mean(axis=1))
    q = lambda p: float(np.percentile(draws, p))
    return {"ood_pp": float(d_o.mean()), "in_distribution_pp": float(d_i.mean()),
            "shift_pp": float(d_o.mean() - d_i.mean()), "ci95": [q(2.5), q(97.5)], "ci90": [q(5), q(95)]}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--ood-root", type=Path, default=spec.REMOTE / "results/p1r1-ood")
    p.add_argument("--p4-root", type=Path, default=spec.REMOTE / "results/p1r1")
    p.add_argument("--refine-root", type=Path, default=spec.REMOTE / "results/p1r1-refine")
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--task", choices=("pusht", "reacher"), default="pusht",
                   help="P1R1-OOD-REACHER: the same analysis on the Reacher references")
    a = p.parse_args()
    TASK[:] = [a.task]
    t = a.task
    rows = load(a.ood_root, "indep")
    if {r["arm"] for r in rows} != set(spec.OOD_ARMS) or {r["task"] for r in rows} != {t}:
        raise RuntimeError("unexpected arms or tasks in the OOD output")
    tab, starts = table(rows)
    base = [r for r in load(a.p4_root, "p4") + load(a.refine_root, "p4")
            if r["task"] == t and r["arm"] in spec.OOD_ARMS]
    tab_id, _ = table(base)
    rates = {arm: float(tab[arm][t].mean() * 100) for arm in tab}
    rates_id = {arm: float(tab_id[arm][t].mean() * 100) for arm in tab_id}
    valid = validity(rows)
    contrasts = {}
    for family, pairs in (("primary", PRIMARY), ("secondary", SECONDARY)):
        for x, y in pairs:
            if starts[(x, t)] != starts[(y, t)]:
                raise RuntimeError("arms not paired on identical starts")
            c = two_sided(x, y, tab)
            c["family"] = family
            for role, arm in (("treatment", x), ("control", y)):
                c[f"{role}_valid_everywhere"] = (all(s["passed"] for t in valid[arm].values() for s in t.values())
                                                if arm in valid else None)
            contrasts[f"{x} - {y}"] = c
    primary = {k: v for k, v in contrasts.items() if v["family"] == "primary"}
    order = sorted(primary, key=lambda k: primary[k]["bootstrap_p_two_sided"])
    stop = False
    for i, k in enumerate(order):
        c = primary[k]
        c["holm_threshold"] = 0.05 / (len(order) - i)
        c["significant_after_holm"] = (not stop) and c["bootstrap_p_two_sided"] <= c["holm_threshold"]
        stop = stop or not c["significant_after_holm"]
        lo, hi = c["ci90"]
        c["reading"] = (("positive" if c["difference_pp"] > 0 else "negative") if c["significant_after_holm"] else
                        "practically_equivalent" if -EQUIVALENCE_MARGIN < lo and hi < EQUIVALENCE_MARGIN else
                        "inconclusive")
    shifts = {f"{x} - {y}": shift(tab, tab_id, x, y) for x, y in PRIMARY + [("gauss_tuned_cem", "gauss_tuned_k300"),
                                                                            ("gmm_cem", "gmm_k300")]}
    rate_shift = {}
    for arm in SHIFT_ARMS:
        o, i = tab[arm][t].mean(axis=1) * 100, tab_id[arm][t].mean(axis=1) * 100
        rng = np.random.default_rng(BOOT_SEED)
        draws = np.array([o[rng.integers(0, len(o), len(o))].mean() - i[rng.integers(0, len(i), len(i))].mean()
                          for _ in range(20_000)])
        rate_shift[arm] = {"ood": float(o.mean()), "in_distribution": float(i.mean()), "change_pp": float(o.mean() - i.mean()),
                           "ci95": [float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5))]}
    timing = defaultdict(list)
    initial = [0, 0]
    for r in rows:
        timing[r["arm"]].extend(r["decision_seconds"])
        if r["arm"] == "vp_k300":
            initial[0] += r["initial_predicate"]
            initial[1] += 1
    result = {
        "study": "P1R1-OOD" if t == "pusht" else "P1R1-OOD-REACHER", "cohort": "indep", "task": t, "episodes": len(rows),
        "starts": len(starts[("vp_k300", t)]), "success_percent": rates,
        f"success_percent_in_distribution_{t}": rates_id, "contrasts": contrasts, "shift_contrasts": shifts,
        "success_rate_change": rate_shift, "validity": valid,
        "median_decision_seconds": {arm: float(np.median(v)) for arm, v in timing.items()},
        "initial_predicate_percent": 100.0 * initial[0] / max(initial[1], 1),
        "refinement_diagnostics": refinement_diagnostics(rows),
        "bootstrap": {"draws": BOOTSTRAP, "seed": BOOT_SEED, "unit": "start (3 blocks averaged)"},
        "equivalence_margin_pp": EQUIVALENCE_MARGIN,
    }
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, indent=1, sort_keys=True))
    print(json.dumps({"episodes": len(rows), "rates": rates,
                      "primary": {k: {kk: v[kk] for kk in ("difference_pp", "ci95", "reading")} for k, v in primary.items()},
                      "shifts": {k: [round(v["shift_pp"], 2), [round(x, 2) for x in v["ci95"]]] for k, v in shifts.items()}},
                     indent=1))


if __name__ == "__main__":
    main()
