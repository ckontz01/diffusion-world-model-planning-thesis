#!/usr/bin/env python3
"""P1R1-REFINE frozen analysis (fixed before any refinement episode on P4 exists).

Data: the refinement arms (results/p1r1-refine/p4) paired with the frozen P4 episodes of
the comparator arms (results/p1r1/p4) on identical (task, start, block) cells.
Estimator: P1R1's unchanged (p1r1.analyze.boot_contrast): blocks averaged within start,
tasks weighted equally, 100,000 task-stratified bootstrap draws, fixed seed.

Primary family (Holm, one-sided alpha 0.05, superiority of refinement):
  R1 vp_cem - vp_k300, R2 gauss_tuned_cem - gauss_tuned_k300, R3 gmm_cem - gmm_k300.
Reading: "superior" after Holm; otherwise "practically_equivalent" if the 90% interval lies
inside (-2, +2) points; otherwise "inconclusive". Independently, "worse" is flagged when the
two-sided 95% interval lies entirely below zero.
Validity: every proposal arm's first-round banks must keep the max per-call boundary
fraction below 0.25 in every task and seed (P1R1's rule).
Everything else is secondary or descriptive. Interaction contrasts are differences of
paired differences, estimated with the same bootstrap on the per-start combination.
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from p1r1 import spec
from p1r1.analyze import BOOT_SEED, BOOTSTRAP, EQUIVALENCE_MARGIN, boot_contrast, holm, load, table, validity

PRIMARY = [("vp_cem", "vp_k300"), ("gauss_tuned_cem", "gauss_tuned_k300"), ("gmm_cem", "gmm_k300")]
SECONDARY = [
    # learned versus random first round under the identical 30-round CEM
    ("vp_cem", "plain_cem"), ("gauss_tuned_cem", "plain_cem"), ("gmm_cem", "plain_cem"),
    # CEM search from the released random start, and learned proposals without search
    ("plain_cem", "random_k300"), ("vp_k300", "random_k300"), ("gauss_tuned_k300", "random_k300"),
    ("gmm_k300", "random_k300"),
    # refined families against each other and against the strongest ranked-once proposer
    ("vp_cem", "gauss_tuned_cem"), ("gmm_cem", "gauss_tuned_cem"), ("gmm_cem", "gauss_tuned_k300"),
    ("vp_cem", "acid_cem"),
]
# (x1, y1, x2, y2): (x1 - y1) - (x2 - y2)
INTERACTIONS = [
    ("vp_cem", "vp_k300", "plain_cem", "random_k300"),
    ("gauss_tuned_cem", "gauss_tuned_k300", "plain_cem", "random_k300"),
    ("gmm_cem", "gmm_k300", "plain_cem", "random_k300"),
    ("gmm_cem", "gmm_k300", "gauss_tuned_cem", "gauss_tuned_k300"),
    ("gmm_cem", "gmm_k300", "vp_cem", "vp_k300"),
]
COMPARATORS = ("vp_k300", "gauss_tuned_k300", "gmm_k300", "plain_cem", "acid_cem")


def refinement_diagnostics(rows) -> dict:
    """Predicted (world-model) cost before and after refinement, per arm and task."""
    acc = defaultdict(lambda: defaultdict(list))
    for r in rows:
        for d in r.get("decision_costs", []):
            acc[r["arm"]][r["task"]].append((d["first_round_min"], d["final_round_min"], d["final_elite_mean"]))
    out = {}
    for arm, by_task in acc.items():
        for task, v in by_task.items():
            a = np.asarray(v, dtype=float)
            out.setdefault(arm, {})[task] = {
                "decisions": int(len(a)),
                "first_round_min_mean": float(a[:, 0].mean()),
                "final_round_min_mean": float(a[:, 1].mean()),
                "final_elite_mean_mean": float(a[:, 2].mean()),
                "median_relative_reduction_of_min": float(np.median((a[:, 0] - a[:, 1]) / np.maximum(np.abs(a[:, 0]), 1e-12))),
                "fraction_final_min_below_first": float(np.mean(a[:, 1] < a[:, 0])),
            }
    return out


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--p4-root", type=Path, default=spec.REMOTE / "results/p1r1")
    p.add_argument("--refine-root", type=Path, default=spec.REMOTE / "results/p1r1-refine")
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    base = [r for r in load(a.p4_root, "p4") if r["arm"] in COMPARATORS]
    new = load(a.refine_root, "p4")
    if {r["arm"] for r in new} - set(spec.REFINE_ARMS):
        raise RuntimeError("unexpected arms in the refinement output")
    rows = base + new
    tab, starts = table(rows)
    tasks = [t for t in spec.TASKS if all(t in tab[arm] for arm in tab)]
    if tasks != list(spec.TASKS):
        raise RuntimeError(f"incomplete task coverage: {tasks}")
    rates = {arm: {t: float(tab[arm][t].mean() * 100) for t in tasks} for arm in tab}
    for arm in rates:
        rates[arm]["equal_task"] = float(np.mean([rates[arm][t] for t in tasks]))
    valid = validity(new)

    def paired(*arms):
        for t in tasks:
            if len({tuple(starts[(x, t)]) for x in arms}) != 1:
                raise RuntimeError(f"arms {arms} not paired on identical starts for {t}")

    contrasts = {}
    for family, pairs in (("primary", PRIMARY), ("secondary", SECONDARY)):
        for x, y in pairs:
            paired(x, y)
            c = boot_contrast(tab[x], tab[y], tasks)
            c["family"] = family
            for role, arm in (("treatment", x), ("control", y)):
                c[f"{role}_valid_everywhere"] = (all(s["passed"] for t in valid[arm].values() for s in t.values())
                                                if arm in valid else None)
            contrasts[f"{x} - {y}"] = c
    for x1, y1, x2, y2 in INTERACTIONS:
        paired(x1, y1, x2, y2)
        combo = {t: tab[x1][t] - tab[y1][t] + tab[y2][t] for t in tasks}
        c = boot_contrast(combo, tab[x2], tasks)
        c.pop("sign_test", None)
        c["family"] = "interaction"
        contrasts[f"({x1} - {y1}) - ({x2} - {y2})"] = c
    primary = {k: v for k, v in contrasts.items() if v["family"] == "primary"}
    holm(primary)
    for c in primary.values():
        lo, hi = c["ci90"]
        c["reading"] = ("superior" if c["superior_after_holm"] else
                        "practically_equivalent" if -EQUIVALENCE_MARGIN < lo and hi < EQUIVALENCE_MARGIN else
                        "inconclusive")
        c["worse"] = bool(c["ci95"][1] < 0)
    timing = defaultdict(dict)
    for r in new:
        timing[r["arm"]].setdefault(r["task"], []).extend(r["decision_seconds"])
    result = {
        "study": "P1R1-REFINE", "cohort": "p4", "episodes_new": len(new), "episodes_comparators": len(base),
        "tasks": tasks, "success_percent": rates, "contrasts": contrasts, "validity": valid,
        "median_decision_seconds": {arm: {t: float(np.median(v)) for t, v in d.items()} for arm, d in timing.items()},
        "refinement_diagnostics": refinement_diagnostics(new),
        "bootstrap": {"draws": BOOTSTRAP, "seed": BOOT_SEED, "unit": "start (3 blocks averaged)", "task_weights": "equal"},
        "equivalence_margin_pp": EQUIVALENCE_MARGIN,
    }
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, indent=1, sort_keys=True))
    print(json.dumps({"episodes_new": len(new), "rates": {k: v["equal_task"] for k, v in rates.items()},
                      "primary": {k: {kk: v[kk] for kk in ("difference_pp", "ci95", "reading", "worse")}
                                  for k, v in primary.items()}}, indent=1))


if __name__ == "__main__":
    main()
