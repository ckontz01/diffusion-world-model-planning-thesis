#!/usr/bin/env python3
"""Goal coverage by the training demonstrations (descriptive; specified after the P1R1-OOD-REACHER
results, to explain why goals from a different controller changed the conclusions on PushT and not
on Reacher). States only; no planner, proposer or world model is involved.

A goal counts as covered when at least one training-partition frame satisfies the task's own
success test for it: PushT, agent-and-block position error below 20 units and block angle error
below pi/9; Reacher, both joints within 0.05 rad, with the shoulder angle taken modulo 2 pi (the
same arm configuration). Reported for the familiar goals (confirmation cohort, dataset states
24 steps after each start) and the unfamiliar goals (the independent references' states after 24
actions) of both tasks.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import h5py
import numpy as np
from scipy.spatial import cKDTree

from p1r1 import cohort as cohorts
from p1r1 import spec

TWO_PI = 2 * np.pi


def training_rows(task: str, group, h5) -> np.ndarray:
    path = spec.REMOTE / f"manifests/partitions/{task}-v1/episodes-seed-20260728.tsv"
    with path.open() as f:
        train = [int(r["episode_id"]) for r in csv.DictReader(f, delimiter="\t") if r["partition"] == "P1"]
    offsets, lengths = np.asarray(h5["ep_offset"][()]), np.asarray(h5["ep_len"][()])
    return np.concatenate([np.arange(offsets[e], offsets[e] + lengths[e]) for e in train])


def summary(counts) -> dict:
    c = np.asarray(counts)
    return {"n": int(len(c)), "covered_fraction": float(np.mean(c > 0)),
            "median_training_frames": float(np.median(c)), "p10_training_frames": float(np.percentile(c, 10))}


def pusht(group, h5) -> dict:
    states = np.asarray(group["state"][()], dtype=np.float64)
    train = states[training_rows("pusht", group, h5)]
    tree = cKDTree(train[:, :4])

    def covered(goals):
        out = []
        for g in goals:
            idx = tree.query_ball_point(g[:4], r=20.0 - 1e-9)
            d = np.abs(train[idx, 4] - g[4])
            out.append(int(np.sum(np.minimum(d, TWO_PI - d) < np.pi / 9)))
        return out

    rows = cohorts.read("p4", "pusht")
    familiar = states[[r["goal_global_row"] for r in rows]]
    unfamiliar = []
    for r in cohorts.read("indep", "pusht"):
        with np.load(spec.indep_collection("pusht") / r["file"], allow_pickle=False) as f:
            unfamiliar.append(f["states"][spec.INDEP_GOAL_STEP].copy())
    counts = covered(np.asarray(unfamiliar))
    return {"training_frames": int(len(train)), "familiar": summary(covered(familiar)),
            "unfamiliar": summary(counts), "unfamiliar_counts": counts,
            "unfamiliar_by_coverage": by_coverage(np.asarray(counts) > 0)}


def by_coverage(covered_mask: np.ndarray, draws: int = 10_000) -> dict:
    """PushT unfamiliar-goal outcomes split by whether a training frame reaches the goal."""
    from p1r1.analyze import load, table

    tab, starts = table(load(spec.REMOTE / "results/p1r1-ood", "indep"))
    if starts[("vp_k300", "pusht")] != list(range(len(covered_mask))):
        raise RuntimeError("unexpected start order")
    rng = np.random.default_rng(2026102102)
    out = {}
    for label, mask in (("covered", covered_mask), ("uncovered", ~covered_mask)):
        per = {arm: tab[arm]["pusht"][mask].mean(axis=1) * 100.0 for arm in tab}
        res = {"starts": int(mask.sum()), "success_percent": {arm: float(v.mean()) for arm, v in per.items()}}
        for x, y in (("vp_k300", "plain_cem"), ("vp_k300", "vp_k1"), ("vp_k300", "gauss_tuned_k300"),
                     ("gauss_tuned_k300", "gauss_k300")):
            d = per[x] - per[y]
            boot = d[rng.integers(0, len(d), size=(draws, len(d)))].mean(axis=1)
            res[f"{x} - {y}"] = {"difference_pp": float(d.mean()),
                                 "ci95": [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))]}
        out[label] = res
    return out


def reacher(group, h5) -> dict:
    qpos = np.asarray(group["qpos"][()], dtype=np.float64)
    embed = lambda q: np.stack([np.mod(q[:, 0], TWO_PI), np.mod(q[:, 1] + np.pi, TWO_PI)], axis=1)
    train = qpos[training_rows("reacher", group, h5)]
    tree = cKDTree(embed(train), boxsize=[TWO_PI, TWO_PI])

    def covered(goals):
        return [len(i) for i in tree.query_ball_point(embed(np.asarray(goals)), r=0.05 - 1e-12, p=np.inf)]

    rows = cohorts.read("p4", "reacher")
    familiar = qpos[[r["goal_global_row"] for r in rows]]
    unfamiliar = []
    for r in cohorts.read("indep", "reacher"):
        with np.load(spec.indep_collection("reacher") / r["file"], allow_pickle=False) as f:
            unfamiliar.append(f["qpos"][spec.INDEP_GOAL_STEP].copy())
    return {"training_frames": int(len(train)), "familiar": summary(covered(familiar)),
            "unfamiliar": summary(covered(unfamiliar))}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    result = {"analysis": "goal coverage by training demonstrations (descriptive, after the results)"}
    for task, fn in (("pusht", pusht), ("reacher", reacher)):
        path = spec.STABLEWM / spec.e11_task(task)["dataset_file"]
        with h5py.File(path, "r") as h5:
            group = h5["data"] if "data" in h5 and hasattr(h5["data"], "keys") else h5
            result[task] = fn(group, h5)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, indent=1, sort_keys=True))
    print(json.dumps(result, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
