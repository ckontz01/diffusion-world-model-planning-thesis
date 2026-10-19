#!/usr/bin/env python3
"""P1R1 frozen analysis (fixed before any P4 outcome exists).

Estimator (E11's): for a contrast A-B, average the three fixed model/planner blocks
within each start, take per-task means of the start-level differences, weight tasks
equally, and resample starts within task (100,000 task-stratified bootstrap draws,
fixed seed). Two-sided 95% percentile interval; one-sided 95% lower bound = 5th
percentile; 90% interval for the equivalence (TOST) reading.

Primary family (Holm, one-sided alpha 0.05 on bootstrap p-values):
  vp_k300 - gauss_k300, vp_k300 - gauss_tuned_k300, vp_k300 - gmm_k300, vp_k300 - vp_k1.
A non-superior primary contrast is called "practically equivalent" only if its 90%
interval lies inside (-2, +2) percentage points; otherwise "inconclusive".
Validity: every proposal arm must have max per-call boundary fraction < 0.25 in every
task/seed, finite proposals and (K > 1) positive diversity. A contrast whose control
fails validity anywhere is reported but flagged and cannot count as clean support.
Everything else is secondary or descriptive.
"""
from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

from p1r1 import spec

PRIMARY = [("vp_k300", "gauss_k300"), ("vp_k300", "gauss_tuned_k300"), ("vp_k300", "gmm_k300"), ("vp_k300", "vp_k1")]
SECONDARY = [
    ("vp_k300", "acid_cem"), ("gauss_tuned_k300", "acid_cem"), ("gauss_k300", "acid_cem"),
    ("acid_cem", "plain_cem"), ("vp_k300", "plain_cem"), ("vp_k300", "gauss_tuned_keq"),
    ("vp_k1", "gauss_mean_k1"), ("gauss_tuned_k300", "gauss_mean_k1"), ("vp_k300", "vp_k16"),
    ("vp_k16", "vp_k1"), ("vp_k64", "vp_k16"), ("vp_k4", "vp_k1"), ("gmm_k300", "gauss_tuned_k300"),
    ("gmm_k300", "gauss_k300"), ("gauss_tuned_k300", "gauss_k300"), ("gauss_tuned_keq", "gauss_tuned_k300"),
]
EQUIVALENCE_MARGIN = 2.0
BOOTSTRAP = 100_000
BOOT_SEED = 2026102002


def load(root: Path, cohort: str) -> list[dict]:
    rows = []
    for f in sorted((root / cohort).glob("*/seed-*/shard-*/episodes.jsonl")):
        with f.open() as h:
            rows.extend(json.loads(line) for line in h if line.strip())
    return rows


def table(rows):
    """success[arm][task] -> array (n_starts, n_seeds) ordered by eval_index, seed."""
    by = defaultdict(dict)
    for r in rows:
        by[(r["arm"], r["task"])][(r["eval_index"], r["seed"])] = r
    out, starts = {}, {}
    for (arm, task), d in by.items():
        idx = sorted({k[0] for k in d})
        seeds = sorted({k[1] for k in d})
        if len(d) != len(idx) * len(seeds):
            raise RuntimeError(f"incomplete grid for {arm}/{task}: {len(d)} != {len(idx)}x{len(seeds)}")
        out.setdefault(arm, {})[task] = np.array([[float(d[(i, s)]["success"]) for s in seeds] for i in idx])
        starts[(arm, task)] = idx
    return out, starts


def boot_contrast(a: dict, b: dict, tasks, rng_seed=BOOT_SEED) -> dict:
    diffs = {t: (a[t].mean(axis=1) - b[t].mean(axis=1)) * 100.0 for t in tasks}
    point = float(np.mean([diffs[t].mean() for t in tasks]))
    rng = np.random.default_rng(rng_seed)
    draws = np.zeros(BOOTSTRAP)
    chunk = 10_000
    for start in range(0, BOOTSTRAP, chunk):
        n = min(chunk, BOOTSTRAP - start)
        acc = np.zeros(n)
        for t in tasks:
            d = diffs[t]
            acc += d[rng.integers(0, len(d), size=(n, len(d)))].mean(axis=1)
        draws[start:start + n] = acc / len(tasks)
    q = lambda p: float(np.percentile(draws, p))
    nonzero = np.concatenate([diffs[t][diffs[t] != 0] for t in tasks])
    pos, neg = int((nonzero > 0).sum()), int((nonzero < 0).sum())
    from math import comb
    n = pos + neg
    sign_p_one_sided = sum(comb(n, k) for k in range(pos, n + 1)) / 2**n if n else 1.0
    return {
        "difference_pp": point,
        "per_task_pp": {t: float(diffs[t].mean()) for t in tasks},
        "ci95": [q(2.5), q(97.5)], "lower95_one_sided": q(5), "ci90": [q(5), q(95)],
        "bootstrap_p_one_sided": float((np.sum(draws <= 0) + 1) / (BOOTSTRAP + 1)),
        "sign_test": {"positive": pos, "negative": neg, "ties": int(sum(len(diffs[t]) for t in tasks) - n),
                      "p_one_sided": sign_p_one_sided},
    }


def validity(rows) -> dict:
    v = defaultdict(lambda: {"boundary_fraction_max": 0.0, "diversity_min": math.inf, "episodes": 0})
    for r in rows:
        if r.get("proposal_calls", 0) == 0:
            continue
        k = (r["arm"], r["task"], r["seed"])
        v[k]["episodes"] += 1
        if r["boundary_fraction_max"] is not None:
            v[k]["boundary_fraction_max"] = max(v[k]["boundary_fraction_max"], r["boundary_fraction_max"])
        if r["diversity_min"] is not None:
            v[k]["diversity_min"] = min(v[k]["diversity_min"], r["diversity_min"])
    out = {}
    for (arm, task, seed), x in v.items():
        k1 = spec.arm_spec(arm).get("K") == 1
        ok = x["boundary_fraction_max"] < 0.25 and (k1 or x["diversity_min"] > 0)
        out.setdefault(arm, {}).setdefault(task, {})[str(seed)] = dict(
            x, diversity_min=None if not math.isfinite(x["diversity_min"]) else x["diversity_min"], passed=bool(ok))
    return out


def holm(results: dict) -> None:
    order = sorted(results, key=lambda k: results[k]["bootstrap_p_one_sided"])
    m, stop = len(order), False
    for i, k in enumerate(order):
        threshold = 0.05 / (m - i)
        passed = (not stop) and results[k]["bootstrap_p_one_sided"] <= threshold
        stop = stop or not passed
        results[k]["holm_threshold"] = threshold
        results[k]["superior_after_holm"] = passed


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--cohort", choices=("p4", "d3", "dev"), required=True)
    p.add_argument("--root", type=Path, default=spec.REMOTE / "results/p1r1")
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    rows = load(a.root, a.cohort)
    tab, starts = table(rows)
    tasks = [t for t in spec.TASKS if all(t in tab[arm] for arm in tab)]
    rates = {arm: {t: float(tab[arm][t].mean() * 100) for t in tasks} for arm in tab}
    for arm in rates:
        rates[arm]["equal_task"] = float(np.mean([rates[arm][t] for t in tasks]))
    per_seed = {arm: {t: tab[arm][t].mean(axis=0).tolist() for t in tasks} for arm in tab}
    valid = validity(rows)
    contrasts = {}
    for family, pairs in (("primary", PRIMARY), ("secondary", SECONDARY)):
        for x, y in pairs:
            if x in tab and y in tab:
                if any(starts[(x, t)] != starts[(y, t)] for t in tasks):
                    raise RuntimeError("arms not paired on identical starts")
                c = boot_contrast(tab[x], tab[y], tasks)
                c["family"] = family
                c["control_valid_everywhere"] = all(
                    s["passed"] for t in valid.get(y, {}).values() for s in t.values()) if y in valid else None
                c["treatment_valid_everywhere"] = all(
                    s["passed"] for t in valid.get(x, {}).values() for s in t.values()) if x in valid else None
                contrasts[f"{x} - {y}"] = c
    primary = {k: v for k, v in contrasts.items() if v["family"] == "primary"}
    if primary:
        holm(primary)
        for k, c in primary.items():
            lo, hi = c["ci90"]
            c["reading"] = ("superior" if c["superior_after_holm"] else
                            "practically_equivalent" if -EQUIVALENCE_MARGIN < lo and hi < EQUIVALENCE_MARGIN else
                            "inconclusive")
    timing = defaultdict(dict)
    initial = defaultdict(lambda: [0, 0])
    for r in rows:
        timing[r["arm"]].setdefault(r["task"], []).extend(r["decision_seconds"])
        if r["arm"] == "vp_k300":
            initial[r["task"]][0] += r["initial_predicate"]
            initial[r["task"]][1] += 1
    result = {
        "study": spec.STUDY, "cohort": a.cohort, "episodes": len(rows), "tasks": tasks,
        "success_percent": rates, "success_percent_by_seed": per_seed,
        "contrasts": contrasts, "validity": valid,
        "median_decision_seconds": {arm: {t: float(np.median(v)) for t, v in d.items()} for arm, d in timing.items()},
        "initial_predicate_percent": {t: 100.0 * n / max(d, 1) for t, (n, d) in initial.items()},
        "bootstrap": {"draws": BOOTSTRAP, "seed": BOOT_SEED, "unit": "start (3 blocks averaged)", "task_weights": "equal"},
        "equivalence_margin_pp": EQUIVALENCE_MARGIN,
    }
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, indent=1, sort_keys=True))
    print(json.dumps({"episodes": len(rows), "rates": rates,
                      "primary": {k: {kk: v[kk] for kk in ("difference_pp", "ci95", "reading")} for k, v in primary.items()}},
                     indent=1))


if __name__ == "__main__":
    main()
