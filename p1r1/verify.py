#!/usr/bin/env python3
"""Independent check of a P1R1 analysis output, written separately from analyze.py.

Recomputes, from the raw episode files only: completeness of the grid, every
arm/task success rate, every primary contrast point estimate and per-task value,
and the primary 95% intervals with an independent bootstrap seed. Reports the
largest discrepancy; rates and points must agree to 1e-9, intervals to 0.15 pp.
"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

PRIMARY = ["vp_k300 - gauss_k300", "vp_k300 - gauss_tuned_k300", "vp_k300 - gmm_k300", "vp_k300 - vp_k1"]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--cohort", required=True)
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--analysis", type=Path, required=True)
    p.add_argument("--draws", type=int, default=20000)
    a = p.parse_args()
    outcome: dict = {}
    for f in sorted((a.root / a.cohort).glob("*/seed-*/shard-*/episodes.jsonl")):
        for line in f.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                key = (r["arm"], r["task"], r["eval_index"], r["seed"])
                if key in outcome:
                    raise SystemExit(f"duplicate episode {key}")
                outcome[key] = 1.0 if r["success"] else 0.0
    arms = sorted({k[0] for k in outcome})
    tasks = sorted({k[1] for k in outcome})
    starts = {t: sorted({k[2] for k in outcome if k[1] == t}) for t in tasks}
    seeds = sorted({k[3] for k in outcome})
    for arm in arms:
        for t in tasks:
            for i in starts[t]:
                for s in seeds:
                    if (arm, t, i, s) not in outcome:
                        raise SystemExit(f"missing {(arm, t, i, s)}")
    start_mean = {(arm, t, i): sum(outcome[(arm, t, i, s)] for s in seeds) / len(seeds)
                  for arm in arms for t in tasks for i in starts[t]}
    res = json.loads(a.analysis.read_text())
    worst = {"rate": 0.0, "point": 0.0, "interval": 0.0}
    for arm in arms:
        for t in tasks:
            mine = 100.0 * sum(start_mean[(arm, t, i)] for i in starts[t]) / len(starts[t])
            worst["rate"] = max(worst["rate"], abs(mine - res["success_percent"][arm][t]))
    rng = random.Random(77)
    report = {}
    for name in PRIMARY:
        if name not in res["contrasts"]:
            continue
        x, y = name.split(" - ")
        diffs = {t: [100.0 * (start_mean[(x, t, i)] - start_mean[(y, t, i)]) for i in starts[t]] for t in tasks}
        point = sum(sum(d) / len(d) for d in diffs.values()) / len(tasks)
        worst["point"] = max(worst["point"], abs(point - res["contrasts"][name]["difference_pp"]))
        draws = []
        for _ in range(a.draws):
            total = 0.0
            for t in tasks:
                d = diffs[t]
                total += sum(d[rng.randrange(len(d))] for _ in range(len(d))) / len(d)
            draws.append(total / len(tasks))
        draws.sort()
        lo, hi = draws[int(0.025 * a.draws)], draws[int(0.975 * a.draws) - 1]
        ref = res["contrasts"][name]["ci95"]
        worst["interval"] = max(worst["interval"], abs(lo - ref[0]), abs(hi - ref[1]))
        report[name] = {"point": point, "ci95_independent": [lo, hi], "ci95_analysis": ref}
    ok = worst["rate"] < 1e-9 and worst["point"] < 1e-9 and worst["interval"] < 0.15
    print(json.dumps({"episodes": len(outcome), "arms": arms, "worst_discrepancy": worst, "primary": report,
                      "verified": ok}, indent=1))
    if not ok:
        raise SystemExit("verification failed")


if __name__ == "__main__":
    main()
