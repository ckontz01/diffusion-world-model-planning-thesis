#!/usr/bin/env python3
"""Apply the calibration rules fixed in P1R1-PROTOCOL.md section 5 to development
outputs only (P1 validation losses and the P2 development cohort), and write
FROZEN-CALIBRATION.json. No P4 data exists or is read."""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from p1r1 import spec

TEMPERATURES = {"gauss_t025_k300": 0.25, "gauss_t050_k300": 0.5, "gauss_t075_k300": 0.75, "gauss_t100_k300": 1.0}
TIMING_K = (300, 600, 1200, 2400, 4800)


def episodes(root: Path) -> list[dict]:
    rows = []
    for f in sorted(root.glob("dev/*/seed-6101/shard-*/episodes.jsonl")):
        rows.extend(json.loads(x) for x in f.read_text().splitlines() if x.strip())
    return rows


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--dev-root", type=Path, default=spec.REMOTE / "results/p1r1")
    p.add_argument("--timing-root", type=Path, default=spec.REMOTE / "results/p1r1-timing")
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    evidence: dict = {}

    # Rule 1: GMM modes per task by mean best P1-validation NLL across seeds.
    modes = {}
    for task in spec.TASKS:
        nll = {}
        for m in (4, 8):
            vals = []
            for seed in spec.SEEDS:
                s = json.loads((spec.REMOTE / f"results/p1r1/gmm-train/{task}/m{m}/seed-{seed}/summary.json").read_text())
                vals.append(s["best_validation"]["mixture_nll_per_dim"])
            nll[m] = float(np.mean(vals))
        modes[task] = 4 if nll[4] <= nll[8] else 8
        evidence.setdefault("gmm_mean_validation_nll_per_dim", {})[task] = nll

    # Rule 2: temperature from the development cohort.
    rows = episodes(a.dev_root)
    succ = defaultdict(lambda: defaultdict(list))
    bound = defaultdict(lambda: defaultdict(float))
    for r in rows:
        succ[r["arm"]][r["task"]].append(float(r["success"]))
        if r.get("boundary_fraction_max") is not None:
            bound[r["arm"]][r["task"]] = max(bound[r["arm"]][r["task"]], r["boundary_fraction_max"])
    table = {}
    for arm, tau in TEMPERATURES.items():
        rates = {t: 100 * float(np.mean(succ[arm][t])) for t in spec.TASKS}
        n = {t: len(succ[arm][t]) for t in spec.TASKS}
        if any(v != spec.DEV_PER_TASK for v in n.values()):
            raise RuntimeError(f"incomplete development grid for {arm}: {n}")
        table[tau] = {"success": rates, "equal_task": float(np.mean(list(rates.values()))),
                      "boundary_max": {t: bound[arm][t] for t in spec.TASKS},
                      "valid": all(bound[arm][t] < 0.25 for t in spec.TASKS)}
    valid = [tau for tau in table if table[tau]["valid"]]
    if valid:
        best = max(table[tau]["equal_task"] for tau in valid)
        temperature = max(tau for tau in valid if table[tau]["equal_task"] >= best - 1.0)
    else:
        temperature = min(table, key=lambda tau: max(table[tau]["boundary_max"].values()))
    evidence["temperature_grid"] = {str(k): v for k, v in table.items()}
    evidence["descriptive_development_rates"] = {
        arm: {t: 100 * float(np.mean(succ[arm][t])) for t in spec.TASKS if succ[arm][t]}
        for arm in succ if arm not in TEMPERATURES}

    # Rule 3: equal-time K from same-job timing (pooled medians of decision seconds).
    trows = []
    for f in sorted(a.timing_root.glob("dev/*/seed-6101/shard-*/episodes.jsonl")):
        trows.extend(json.loads(x) for x in f.read_text().splitlines() if x.strip())
    times = defaultdict(list)
    for r in trows:
        times[r["arm"]].extend(r["decision_seconds"])
    medians = {arm: float(np.median(v)) for arm, v in times.items()}
    target = medians["vp_k300"]
    k_eq = next((k for k in TIMING_K if medians[f"gauss_t050_k{k}"] >= target), TIMING_K[-1])
    evidence["timing_median_decision_seconds"] = medians

    out = {"study": spec.STUDY, "temperature": temperature, "k_equal_time": k_eq, "gmm_modes": modes,
           "rules": "P1R1-PROTOCOL.md section 5", "evidence": evidence,
           "development_partitions_read": ["P1 (validation losses)", "P2 development cohort"], "p4_read": False}
    a.output.write_text(json.dumps(out, indent=1, sort_keys=True))
    print(json.dumps({k: out[k] for k in ("temperature", "k_equal_time", "gmm_modes")}, indent=1))


if __name__ == "__main__":
    main()
