#!/usr/bin/env python3
"""P1R1-E4 analysis (docs/p1r1/P1R1-E4-PROTOCOL.md), fixed before any E4 episode exists.

The confirmation study's estimator on the PushT and Cube confirmation starts (blocks averaged within start, per-task
means, equal weights over the two tasks, 100,000 task-stratified bootstrap draws, seed 2026102002).
Primary: prism_h25_k128 - gauss_tuned_k300. Decision: refuted if PRISM is superior by the confirmation study's
one-sided rule (bootstrap p <= 0.05); otherwise supported if the upper end of the one-sided 95% interval is below
+2 points; otherwise inconclusive.
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from p1r1 import analyze, spec

PRIMARY = ("prism_h25_k128", "gauss_tuned_k300")
SECONDARY = [("prism_endframe_k128", "gauss_tuned_k300"), ("prism_h25_k128", "mppi_k128"),
             ("mppi_k128", "gauss_tuned_k300"), ("prism_endframe_k128", "prism_h25_k128")]
MARGIN = 2.0


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=spec.E4_ROOT)
    p.add_argument("--confirmation-root", type=Path, default=spec.REMOTE / "results/p1r1")
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    rows = analyze.load(a.root, "p4")
    tasks = list(spec.E4_TASKS)
    tab, starts = analyze.table(rows)
    for arm in spec.E4_ARMS:
        for t in tasks:
            if tab[arm][t].shape != (spec.P4_PER_TASK, len(spec.SEEDS)):
                raise RuntimeError(f"incomplete grid {arm}/{t}: {tab[arm][t].shape}")
            if starts[(arm, t)] != starts[(PRIMARY[1], t)]:
                raise RuntimeError("arms not paired on identical starts")
    primary = analyze.boot_contrast(tab[PRIMARY[0]], tab[PRIMARY[1]], tasks)
    upper = primary["ci90"][1]
    decision = ("refuted" if primary["bootstrap_p_one_sided"] <= 0.05 else
                "supported" if upper < MARGIN else "inconclusive")
    secondary = {f"{x} - {y}": analyze.boot_contrast(tab[x], tab[y], tasks) for x, y in SECONDARY}

    # The rerun tuned Gaussian against the confirmation study's episodes of the same starts and seeds.
    old = {(r["task"], r["seed"], r["eval_index"]): r["success"] for r in analyze.load(a.confirmation_root, "p4")
           if r["arm"] == "gauss_tuned_k300" and r["task"] in tasks}
    new = {(r["task"], r["seed"], r["eval_index"]): r["success"] for r in rows if r["arm"] == "gauss_tuned_k300"}
    if set(old) != set(new):
        raise RuntimeError("rerun tuned Gaussian does not cover the confirmation episodes")
    same = sum(old[k] == new[k] for k in new)
    timing, calls, sigma = defaultdict(dict), defaultdict(dict), defaultdict(dict)
    for r in rows:
        timing[r["arm"]].setdefault(r["task"], []).extend(r["decision_seconds"])
        calls[r["arm"]].setdefault(r["task"], []).append(r["wm_cost_calls"] / max(r["decisions"], 1))
        if r.get("prior_sigma_mean") is not None:
            sigma[r["arm"]].setdefault(r["task"], []).append(r["prior_sigma_mean"])
    median_time = {arm: {t: float(np.median(v)) for t, v in d.items()} for arm, d in timing.items()}
    result = {
        "study": "P1R1-E4", "episodes": len(rows), "tasks": tasks, "arms": list(spec.E4_ARMS),
        "success_percent": {arm: {t: float(tab[arm][t].mean() * 100) for t in tasks} | {
            "equal_task": float(np.mean([tab[arm][t].mean() * 100 for t in tasks]))} for arm in spec.E4_ARMS},
        "success_percent_by_seed": {arm: {t: (tab[arm][t].mean(axis=0) * 100).tolist() for t in tasks}
                                    for arm in spec.E4_ARMS},
        "primary": {"contrast": f"{PRIMARY[0]} - {PRIMARY[1]}", **primary, "upper95_one_sided": upper},
        "decision": decision, "secondary": secondary,
        "time_prediction_holds": all(median_time[PRIMARY[0]][t] > median_time[PRIMARY[1]][t] for t in tasks),
        "median_decision_seconds": median_time,
        "mean_wm_cost_calls_per_decision": {arm: {t: float(np.mean(v)) for t, v in d.items()} for arm, d in calls.items()},
        "prior_sigma_mean": {arm: {t: float(np.mean(v)) for t, v in d.items()} for arm, d in sigma.items()},
        "rerun_tuned_gaussian": {"episodes": len(new), "same_outcome": int(same),
                                 "gpus": sorted({r["gpu"] for r in rows if r["arm"] == "gauss_tuned_k300"})},
        "bootstrap": {"draws": analyze.BOOTSTRAP, "seed": analyze.BOOT_SEED,
                      "unit": "start (3 blocks averaged)", "task_weights": "equal over PushT and Cube"},
        "margin_pp": MARGIN,
    }
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, indent=1, sort_keys=True))
    print(json.dumps({k: result[k] for k in ("decision", "success_percent", "time_prediction_holds")} | {
        "primary": {k: primary[k] for k in ("difference_pp", "ci95", "ci90", "bootstrap_p_one_sided")}}, indent=1))


if __name__ == "__main__":
    main()
