#!/usr/bin/env python3
"""D3 under clean initialization versus the historical E11 outcomes on identical starts.

Pairs the fresh-initialization D3 re-run (vp_k300, gauss_k300) with E11's recorded
outcomes for the same (task, eval_index, seed) cells (vp_true_select, gaussian_select).
Reports per-arm success under both initializations, the fresh-minus-historical change per
arm, and the diffusion-minus-Gaussian contrast under each. Same estimator as analyze.py.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import numpy as np

from p1r1 import spec
from p1r1.analyze import boot_contrast

HIST = {"vp_k300": "vp_true_select", "gauss_k300": "gaussian_select"}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=spec.REMOTE / "results/p1r1")
    p.add_argument("--e11", type=Path, required=True, help="E11 paired-outcomes.tsv")
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    fresh = {}
    for f in sorted((a.root / "d3").glob("*/seed-*/shard-*/episodes.jsonl")):
        for line in f.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                fresh[(r["arm"], r["task"], r["eval_index"], r["seed"])] = float(r["success"])
    hist = {}
    with a.e11.open() as h:
        for r in csv.DictReader(h, delimiter="\t"):
            for arm, col in HIST.items():
                hist[(arm, r["task"], int(r["eval_index"]), int(r["seed"]))] = float(r[col])
    if set(fresh) != set(hist):
        raise SystemExit(f"cells differ: fresh {len(fresh)} vs historical {len(hist)}")
    tasks = list(spec.TASKS)

    def table(src, arm):
        return {t: np.array([[src[(arm, t, i, s)] for s in spec.SEEDS] for i in range(400)]) for t in tasks}

    out = {"cells": len(fresh), "rates": {}, "contrasts": {}}
    for label, src in (("fresh_init", fresh), ("historical_e11", hist)):
        for arm in HIST:
            tab = table(src, arm)
            rates = {t: float(tab[t].mean() * 100) for t in tasks}
            rates["equal_task"] = float(np.mean([rates[t] for t in tasks]))
            out["rates"][f"{arm} [{label}]"] = rates
        out["contrasts"][f"vp_k300 - gauss_k300 [{label}]"] = boot_contrast(table(src, "vp_k300"), table(src, "gauss_k300"), tasks)
    for arm in HIST:
        out["contrasts"][f"{arm}: fresh - historical"] = boot_contrast(table(fresh, arm), table(hist, arm), tasks)
    # Change in the diffusion-Gaussian contrast between initializations (start level).
    d_fresh = {t: table(fresh, "vp_k300")[t] - table(fresh, "gauss_k300")[t] for t in tasks}
    d_hist = {t: table(hist, "vp_k300")[t] - table(hist, "gauss_k300")[t] for t in tasks}
    out["contrasts"]["(vp-gauss) fresh - (vp-gauss) historical"] = boot_contrast(
        {t: d_fresh[t] + 1.0 for t in tasks}, {t: d_hist[t] + 1.0 for t in tasks}, tasks)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(out, indent=1, sort_keys=True))
    print(json.dumps({k: {kk: v[kk] for kk in ("difference_pp", "ci95")} for k, v in out["contrasts"].items()}, indent=1))
    print(json.dumps(out["rates"], indent=1))


if __name__ == "__main__":
    main()
