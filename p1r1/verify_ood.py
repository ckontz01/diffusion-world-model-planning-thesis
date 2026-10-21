#!/usr/bin/env python3
"""Independent check of the P1R1-OOD analysis, written separately from analyze_ood.py.

Reads the raw OOD episode files, checks one outcome per (arm, start, block), recomputes every
arm's success rate, the four primary point estimates and their 95% intervals with an
independent pure-Python bootstrap. Rates and points must agree to 1e-9, intervals to 0.25
points (one task, so the interval grid is coarser than in the three-task analyses).
"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

PRIMARY = ["vp_k300 - plain_cem", "vp_k300 - vp_k1", "vp_cem - vp_k300", "vp_k300 - gauss_tuned_k300"]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--ood-root", type=Path, required=True)
    p.add_argument("--analysis", type=Path, required=True)
    p.add_argument("--draws", type=int, default=20000)
    p.add_argument("--task", choices=("pusht", "reacher"), default="pusht")
    a = p.parse_args()
    outcome = {}
    for f in sorted((a.ood_root / "indep").glob(f"{a.task}/seed-*/shard-*/episodes.jsonl")):
        for line in f.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                key = (r["arm"], r["eval_index"], r["seed"])
                if key in outcome:
                    raise SystemExit(f"duplicate episode {key}")
                outcome[key] = 1.0 if r["success"] else 0.0
    arms = sorted({k[0] for k in outcome})
    starts = sorted({k[1] for k in outcome})
    seeds = sorted({k[2] for k in outcome})
    for arm in arms:
        for i in starts:
            for s in seeds:
                if (arm, i, s) not in outcome:
                    raise SystemExit(f"missing {(arm, i, s)}")
    mean = {(arm, i): sum(outcome[(arm, i, s)] for s in seeds) / len(seeds) for arm in arms for i in starts}
    res = json.loads(a.analysis.read_text())
    worst = {"rate": 0.0, "point": 0.0, "interval": 0.0}
    for arm in arms:
        mine = 100.0 * sum(mean[(arm, i)] for i in starts) / len(starts)
        worst["rate"] = max(worst["rate"], abs(mine - res["success_percent"][arm]))
    rng = random.Random(123)
    report = {}
    for name in PRIMARY:
        x, y = name.split(" - ")
        d = [100.0 * (mean[(x, i)] - mean[(y, i)]) for i in starts]
        point = sum(d) / len(d)
        worst["point"] = max(worst["point"], abs(point - res["contrasts"][name]["difference_pp"]))
        draws = sorted(sum(d[rng.randrange(len(d))] for _ in range(len(d))) / len(d) for _ in range(a.draws))
        lo, hi = draws[int(0.025 * a.draws)], draws[int(0.975 * a.draws) - 1]
        ref = res["contrasts"][name]["ci95"]
        worst["interval"] = max(worst["interval"], abs(lo - ref[0]), abs(hi - ref[1]))
        report[name] = {"point": point, "ci95_independent": [lo, hi], "ci95_analysis": ref}
    ok = worst["rate"] < 1e-9 and worst["point"] < 1e-9 and worst["interval"] < 0.25
    print(json.dumps({"episodes": len(outcome), "arms": arms, "starts": len(starts), "worst_discrepancy": worst,
                      "primary": report, "verified": ok}, indent=1))
    if not ok:
        raise SystemExit("verification failed")


if __name__ == "__main__":
    main()
