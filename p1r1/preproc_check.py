#!/usr/bin/env python3
"""P1R1-CONTROLS C1 (docs/p1r1/P1R1-CONTROLS-PROTOCOL.md): the planner's action scaler fitted on every non-missing action
row, exactly as p1r1/runtime.py does (it must reproduce the coefficients the confirmation episodes recorded), against
the same scaler fitted on the rows of training-partition (P1) episodes only. Reports both and the largest absolute
difference of any mean or scale coefficient divided by that coordinate's full-data scale; the rule's threshold is 1%.
Reads identifiers, partition labels and the action column only.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import h5py
import numpy as np
from sklearn import preprocessing

from p1r1 import spec

THRESHOLD = 0.01


def recorded(task: str) -> dict:
    jobs = sorted((spec.REMOTE / f"results/p1r1/p4/{task}/seed-6101/shard-0").glob("job-*.json"))
    if not jobs:
        raise RuntimeError(f"{task}: no confirmation job record")
    return json.loads(jobs[0].read_text())["native_action_scaler"]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    out, worst = {"study": "P1R1-CONTROLS C1", "threshold_relative": THRESHOLD, "tasks": {}}, 0.0
    for task in spec.TASKS:
        with h5py.File(spec.STABLEWM / spec.e11_task(task)["dataset_file"], "r") as h5:
            group = h5["data"] if "data" in h5 and hasattr(h5["data"], "keys") else h5
            values = np.asarray(group["action"][()])
            offsets = np.asarray(h5["ep_offset"][()], dtype=np.int64)
            lengths = np.asarray(h5["ep_len"][()], dtype=np.int64)
        with (spec.REMOTE / f"manifests/partitions/{task}-v1/episodes-seed-20260728.tsv").open() as f:
            train = [int(r["episode_id"]) for r in csv.DictReader(f, delimiter="\t") if r["partition"] == "P1"]
        mask = np.zeros(len(values), dtype=bool)
        for e in train:
            mask[offsets[e]:offsets[e] + lengths[e]] = True
        finite = ~np.isnan(values).any(axis=1)
        full = preprocessing.StandardScaler().fit(values[finite])
        rec = recorded(task)
        if rec["rows"] != int(finite.sum()) or not (np.array_equal(np.asarray(rec["mean"]), full.mean_)
                                                    and np.array_equal(np.asarray(rec["scale"]), full.scale_)):
            raise RuntimeError(f"{task}: the full-data fit does not reproduce the recorded coefficients")
        tr = preprocessing.StandardScaler().fit(values[finite & mask])
        rel_mean = np.abs(tr.mean_ - full.mean_) / full.scale_
        rel_scale = np.abs(tr.scale_ - full.scale_) / full.scale_
        largest = float(max(rel_mean.max(), rel_scale.max()))
        worst = max(worst, largest)
        out["tasks"][task] = {
            "rows_all": int(finite.sum()), "rows_training_partition": int((finite & mask).sum()),
            "training_episodes": len(train), "full": {"mean": full.mean_.tolist(), "scale": full.scale_.tolist()},
            "training_only": {"mean": tr.mean_.tolist(), "scale": tr.scale_.tolist()},
            "relative_mean_difference": rel_mean.tolist(), "relative_scale_difference": rel_scale.tolist(),
            "largest_relative_difference": largest, "full_fit_reproduces_recorded": True}
    out["largest_relative_difference"] = worst
    out["below_threshold_on_every_task"] = bool(worst < THRESHOLD)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(out, indent=1, sort_keys=True))
    print(json.dumps({t: v["largest_relative_difference"] for t, v in out["tasks"].items()}
                     | {"below_threshold": out["below_threshold_on_every_task"]}))


if __name__ == "__main__":
    main()
