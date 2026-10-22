#!/usr/bin/env python3
"""P1R1-OUTLINE-D3 analysis (docs/p1r1/P1R1-OUTLINE-D3-PROTOCOL.md), descriptive.

Three pipelines on the main cohort's 400 PushT starts, the three blocks and the arms vp_k300 and
gauss_k300: the native evaluator (E11's recorded outcomes), clean initialization with the original
renders (results/p1r1/d3) and clean initialization with the corrected renders
(results/p1r1-outline-d3/d3). P1R1's estimator, PushT only, paired by start.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import numpy as np

from p1r1 import spec
from p1r1.analyze import BOOT_SEED, BOOTSTRAP, boot_contrast, load

T = "pusht"
ARMS = ("vp_k300", "gauss_k300")
HIST = {"vp_k300": "vp_true_select", "gauss_k300": "gaussian_select"}
PAIR_KEYS = ("seeds", "initial_predicate", "episode_id", "start_step")


def grid(rows: list[dict]) -> dict:
    cells = {}
    for r in rows:
        cells[(r["arm"], r["eval_index"], r["seed"])] = float(r["success"])
    return cells


def table(cells: dict, arm: str) -> dict:
    return {T: np.array([[cells[(arm, i, s)] for s in spec.SEEDS] for i in range(spec.P4_PER_TASK)])}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=spec.REMOTE / "results/p1r1-outline-d3")
    p.add_argument("--p1r1-root", type=Path, default=spec.REMOTE / "results/p1r1")
    p.add_argument("--e11", type=Path,
                   default=Path(__file__).resolve().parents[1] / "docs/p1r1/historical-outcomes/e11-paired-outcomes.tsv")
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    corrected = [r for r in load(a.root, "d3") if r["task"] == T]
    original = [r for r in load(a.p1r1_root, "d3") if r["task"] == T and r["arm"] in ARMS]
    if {r["arm"] for r in corrected} != set(ARMS) or any(r.get("outline") != "dataset" for r in corrected):
        raise RuntimeError("corrected episodes must be the two D3 arms with the corrected renderer")
    n = len(ARMS) * len(spec.SEEDS) * spec.P4_PER_TASK
    if len(corrected) != n or len(original) != n:
        raise RuntimeError(f"grids incomplete: corrected {len(corrected)}, original {len(original)}")
    index = {(r["arm"], r["seed"], r["eval_index"]): r for r in original}
    for r in corrected:
        b = index.get((r["arm"], r["seed"], r["eval_index"]))
        if b is None or any(b.get(k) != r.get(k) for k in PAIR_KEYS):
            raise RuntimeError(f"pairing check failed: {r['arm']} seed {r['seed']} start {r['eval_index']}")
    hist = {}
    with a.e11.open() as h:
        for r in csv.DictReader(h, delimiter="\t"):
            if r["task"] == T:
                for arm, col in HIST.items():
                    hist[(arm, int(r["eval_index"]), int(r["seed"]))] = float(r[col])
    pipelines = {"native": hist, "clean_original": grid(original), "clean_corrected": grid(corrected)}
    for name, cells in pipelines.items():
        if len(cells) != n:
            raise RuntimeError(f"{name}: {len(cells)} cells")
    tabs = {name: {arm: table(cells, arm) for arm in ARMS} for name, cells in pipelines.items()}
    rates = {arm: {name: float(tabs[name][arm][T].mean() * 100) for name in tabs} for arm in ARMS}
    diffs = {}
    for arm in ARMS:
        for label, x, y in (("outline_effect", "clean_corrected", "clean_original"),
                            ("remaining_drop", "clean_corrected", "native"),
                            ("reported_drop", "clean_original", "native")):
            diffs[f"{arm}: {label}"] = boot_contrast(tabs[x][arm], tabs[y][arm], [T])
    share = {arm: diffs[f"{arm}: outline_effect"]["difference_pp"] / -diffs[f"{arm}: reported_drop"]["difference_pp"]
             for arm in ARMS}
    contrasts = {name: boot_contrast(tabs[name]["vp_k300"], tabs[name]["gauss_k300"], [T]) for name in tabs}
    result = {"study": "P1R1-OUTLINE-D3", "task": T, "episodes": len(corrected), "success_percent": rates,
              "differences": diffs, "outline_share_of_drop": share, "diffusion_minus_gaussian": contrasts,
              "gpus": sorted({r.get("gpu") for r in corrected} - {None}),
              "bootstrap": {"draws": BOOTSTRAP, "seed": BOOT_SEED, "unit": "start (3 blocks averaged)"}}
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, indent=1, sort_keys=True))
    print(json.dumps({"rates": rates, "share": share,
                      "differences": {k: [round(v["difference_pp"], 2), [round(x, 2) for x in v["ci95"]]] for k, v in diffs.items()},
                      "contrasts": {k: round(v["difference_pp"], 2) for k, v in contrasts.items()}}, indent=1))


if __name__ == "__main__":
    main()
