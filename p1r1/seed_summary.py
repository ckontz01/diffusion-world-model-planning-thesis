#!/usr/bin/env python3
"""Per-trained-instance (per-seed) view of the P1R1 and P1R1-REFINE results. Descriptive only.

The frozen analyses average the three fixed blocks within each start, so their intervals
describe variation over starts. This script reports every arm's success and every
primary contrast separately for each block (one trained instance per block), from the
raw episode files, so that agreement across trained instances can be checked directly.
Standard library only, and Python 3.6 compatible so it runs on the cluster login node.
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path

TASKS = ("pusht", "reacher", "cube")
CONTRASTS = [
    ("primary", "vp_k300", "gauss_k300"), ("primary", "vp_k300", "gauss_tuned_k300"),
    ("primary", "vp_k300", "gmm_k300"), ("primary", "vp_k300", "vp_k1"),
    ("refine", "vp_cem", "vp_k300"), ("refine", "gauss_tuned_cem", "gauss_tuned_k300"),
    ("refine", "gmm_cem", "gmm_k300"),
    ("secondary", "vp_k300", "plain_cem"), ("secondary", "gauss_tuned_k300", "acid_cem"),
    ("secondary", "plain_cem", "random_k300"),
]


def read(root):
    rows = []
    for f in sorted((root / "p4").glob("*/seed-*/shard-*/episodes.jsonl")):
        with f.open() as h:
            rows.extend(json.loads(line) for line in h if line.strip())
    return rows


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--p4-root", type=Path, required=True)
    p.add_argument("--refine-root", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    cells = defaultdict(list)
    for r in read(a.p4_root) + read(a.refine_root):
        cells[(r["arm"], r["task"], r["seed"])].append(1.0 if r["success"] else 0.0)
    seeds = sorted({k[2] for k in cells})
    arms = sorted({k[0] for k in cells})
    rate = {arm: {t: {str(s): 100.0 * sum(cells[(arm, t, s)]) / len(cells[(arm, t, s)]) for s in seeds}
                  for t in TASKS} for arm in arms}
    episodes = {arm: {t: {str(s): len(cells[(arm, t, s)]) for s in seeds} for t in TASKS} for arm in arms}
    equal = {arm: {str(s): sum(rate[arm][t][str(s)] for t in TASKS) / len(TASKS) for s in seeds} for arm in arms}
    contrasts = {}
    for family, x, y in CONTRASTS:
        per = {str(s): equal[x][str(s)] - equal[y][str(s)] for s in seeds}
        pooled = sum(per.values()) / len(per)
        contrasts[f"{x} - {y}"] = {
            "family": family, "per_seed_pp": per, "mean_over_seeds_pp": pooled,
            "same_sign_as_mean": sum(1 for v in per.values() if v * pooled > 0),
            "zero": sum(1 for v in per.values() if v == 0),
            "per_seed_per_task_pp": {str(s): {t: rate[x][t][str(s)] - rate[y][t][str(s)] for t in TASKS}
                                     for s in seeds},
        }
    out = {"seeds": seeds, "tasks": list(TASKS), "success_percent": rate, "equal_task_percent": equal,
           "episodes": episodes, "contrasts": contrasts,
           "note": "Descriptive. Each seed is one fixed block: one trained instance with its planner streams."}
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(out, indent=1, sort_keys=True))
    for k, c in contrasts.items():
        print(f"{k:38} " + " ".join(f"{v:+6.2f}" for v in c["per_seed_pp"].values())
              + f"   mean {c['mean_over_seeds_pp']:+.2f}  same-sign {c['same_sign_as_mean']}/3 zero {c['zero']}")


if __name__ == "__main__":
    main()
