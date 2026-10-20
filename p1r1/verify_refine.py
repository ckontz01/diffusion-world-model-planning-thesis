#!/usr/bin/env python3
"""Independent check of the P1R1-REFINE analysis, written separately from analyze_refine.py.

Reads the raw episode files of both roots, checks that every refinement arm and every
paired comparator has exactly one outcome per (task, start, block), recomputes every arm's
success rate, the three primary point estimates and their 95% intervals with an
independent bootstrap (pure Python, different seed). Rates and points must agree to
1e-9, intervals to 0.15 points.
"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

PRIMARY = ["vp_cem - vp_k300", "gauss_tuned_cem - gauss_tuned_k300", "gmm_cem - gmm_k300"]
NEW = ("vp_cem", "gauss_tuned_cem", "gmm_cem", "random_k300")
COMPARATORS = ("vp_k300", "gauss_tuned_k300", "gmm_k300", "plain_cem", "acid_cem")


def read(root: Path, keep) -> dict:
    out = {}
    for f in sorted((root / "p4").glob("*/seed-*/shard-*/episodes.jsonl")):
        for line in f.read_text().splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            if r["arm"] not in keep:
                continue
            key = (r["arm"], r["task"], r["eval_index"], r["seed"])
            if key in out:
                raise SystemExit(f"duplicate episode {key}")
            out[key] = 1.0 if r["success"] else 0.0
    return out


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--p4-root", type=Path, required=True)
    p.add_argument("--refine-root", type=Path, required=True)
    p.add_argument("--analysis", type=Path, required=True)
    p.add_argument("--draws", type=int, default=20000)
    a = p.parse_args()
    outcome = read(a.p4_root, COMPARATORS)
    new = read(a.refine_root, NEW)
    if set(outcome) & set(new):
        raise SystemExit("refinement and comparator outcomes overlap")
    outcome.update(new)
    arms = sorted({k[0] for k in outcome})
    if set(arms) != set(NEW) | set(COMPARATORS):
        raise SystemExit(f"arm set differs: {arms}")
    tasks = sorted({k[1] for k in outcome})
    starts = {t: sorted({k[2] for k in outcome if k[1] == t}) for t in tasks}
    seeds = sorted({k[3] for k in outcome})
    for arm in arms:
        for t in tasks:
            for i in starts[t]:
                for s in seeds:
                    if (arm, t, i, s) not in outcome:
                        raise SystemExit(f"missing {(arm, t, i, s)}")
    mean = {(arm, t, i): sum(outcome[(arm, t, i, s)] for s in seeds) / len(seeds)
            for arm in arms for t in tasks for i in starts[t]}
    res = json.loads(a.analysis.read_text())
    worst = {"rate": 0.0, "point": 0.0, "interval": 0.0}
    for arm in arms:
        for t in tasks:
            mine = 100.0 * sum(mean[(arm, t, i)] for i in starts[t]) / len(starts[t])
            worst["rate"] = max(worst["rate"], abs(mine - res["success_percent"][arm][t]))
    rng = random.Random(91)
    report = {}
    for name in PRIMARY:
        x, y = name.split(" - ")
        diffs = {t: [100.0 * (mean[(x, t, i)] - mean[(y, t, i)]) for i in starts[t]] for t in tasks}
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
