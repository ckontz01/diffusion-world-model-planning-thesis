#!/usr/bin/env python3
"""P1R1-E10 frozen analysis (docs/p1r1/P1R1-E10-PROTOCOL.md), fixed before any E10 episode exists.

Cells, each with the environment's render of the goal state as the goal image, the five P1R1-GOALPROP arms and the three
trained instances:
  F    PushT familiar goals: P1R1-OUTLINE-GOALPROP's cell F (results/p1r1-outline-goalprop/p4), corrected renderer
  ST   AnyGoal's StackT goals (results/p1r1-e10/agst), corrected renderer
  AG   AnyGoal's PushT Antigoal goals (results/p1r1-e10/agag), corrected renderer
  F_r  Cube familiar goals: P1R1-E3A's cell F_r (results/p1r1-e3a/p4), native renderer and reset
  CD   AnyGoal's CubeDiagonal goals (results/p1r1-e10/agcd), native renderer and reset
Contrasts: O1 vp_k300 - plain_cem, O2 vp_k300 - vp_k1, O4 vp_k300 - gauss_tuned_k300, S gauss_tuned_k300 - gauss_k300.
Primary: for each AnyGoal cell, the change of O1 and of O2 from its task's familiar cell. The cells hold different
starts, so the bootstrap resamples each cell's starts independently (blocks averaged within start; 100,000 draws; seed
2026102002). One-sided in the predicted direction (O1 falls, O2 rises), Holm across the six. Supported if all six hold;
partly supported if at least one holds and no change's 95% interval lies entirely on the other side of zero; not
supported otherwise. For each AnyGoal cell: both, one or neither of its two changes holds.
Descriptive: the changes of O4 and S; every arm's success and change; each cell's contrasts; the fraction of starts whose
goal is met at the start; the primary changes on the starts whose goal is not met at the start, and without the starts
whose replay was flagged in the build; the build's state statistics; the Cube start-frame check.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import numpy as np

from p1r1 import spec
from p1r1.analyze import BOOT_SEED, BOOTSTRAP, EQUIVALENCE_MARGIN, load, table
from p1r1.analyze_e3a import holm_one_sided, one_sided, render_checked
from p1r1.analyze_goalprop import CONTRASTS, draws_paired, draws_unpaired, summarize

ARMS = spec.E10_ARMS
PREDICTED = {"O1": "negative", "O2": "positive"}
FAMILIAR = {"pusht": "F", "cube": "F_r"}
NAMES = {"agst": "ST", "agag": "AG", "agcd": "CD"}


def manifest(root: Path, cohort: str) -> list[dict]:
    task = spec.E10_VARIANTS[cohort][0]
    with (root / task / f"{cohort}.tsv").open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    for r in rows:
        for k in ("eval_index", "episode_id", "start_step", "replay_flagged"):
            r[k] = int(r[k])
    return rows


def cell(rows: list[dict], task: str, name: str, n_starts: int, *, outline: bool, anygoal: str | None) -> dict:
    rows = [r for r in rows if r["task"] == task and r["arm"] in ARMS and r["seed"] in spec.SEEDS]
    if sorted({r["arm"] for r in rows}) != sorted(ARMS):
        raise RuntimeError(f"cell {name}: arms differ: {sorted({r['arm'] for r in rows})}")
    if len(rows) != len(ARMS) * len(spec.SEEDS) * n_starts:
        raise RuntimeError(f"cell {name}: {len(rows)} episodes, expected {len(ARMS) * len(spec.SEEDS) * n_starts}")
    if any(r.get("goal_source") != "render" for r in rows):
        raise RuntimeError(f"cell {name}: an episode did not use the rendered goal")
    if task == "cube" and any(not render_checked(r) for r in rows):
        raise RuntimeError(f"cell {name}: an episode failed the start-frame check")
    if any((r.get("outline") == "dataset") != outline for r in rows):
        raise RuntimeError(f"cell {name}: an episode's renderer differs from the cell's")
    if any(r.get("cube_reset") == "cleared" for r in rows):
        raise RuntimeError(f"cell {name}: the familiar cells use the native Cube reset")
    if anygoal is None and any(k in r for r in rows for k in ("anygoal", "controller", "goal_step")):
        raise RuntimeError(f"cell {name} must use the familiar goals")
    if anygoal is not None and any(r.get("anygoal") != anygoal for r in rows):
        raise RuntimeError(f"cell {name} must use the AnyGoal test set {anygoal}")
    tab, starts = table(rows)
    order = starts[(ARMS[0], task)]
    if any(starts[(a, task)] != order for a in ARMS):
        raise RuntimeError(f"cell {name}: arms not on identical starts")
    met: dict[int, bool] = {}
    for r in rows:
        met[r["eval_index"]] = met.get(r["eval_index"], False) or bool(r["initial_predicate"])
    success = {a: tab[a][task].mean(axis=1) * 100.0 for a in ARMS}
    return {"success": success, "order": order, "met": np.array([met[i] for i in order]), "rows": rows,
            "value": {n: success[x] - success[y] for n, (x, y) in CONTRASTS.items()}}


def change(a: np.ndarray, b: np.ndarray, rng) -> tuple[float, np.ndarray]:
    return float(a.mean() - b.mean()), draws_unpaired(a, b, rng)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=spec.E10_ROOT)
    p.add_argument("--pusht-familiar-root", type=Path, default=spec.REMOTE / "results/p1r1-outline-goalprop")
    p.add_argument("--cube-familiar-root", type=Path, default=spec.E3A_ROOT)
    p.add_argument("--manifest-root", type=Path, default=spec.REMOTE / "manifests/p1r1-e10")
    p.add_argument("--build", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    build = json.loads(a.build.read_text())
    manifests = {c: manifest(a.manifest_root, c) for c in NAMES}

    cells = {
        "F": cell(load(a.pusht_familiar_root, "p4"), "pusht", "F", spec.P4_PER_TASK, outline=True, anygoal=None),
        "F_r": cell(load(a.cube_familiar_root, "p4"), "cube", "F_r", spec.P4_PER_TASK, outline=False, anygoal=None),
    }
    for cohort, name in NAMES.items():
        task = spec.E10_VARIANTS[cohort][0]
        c = cell(load(a.root, cohort), task, name, len(manifests[cohort]), outline=task == "pusht", anygoal=cohort)
        if c["order"] != sorted(r["eval_index"] for r in manifests[cohort]):
            raise RuntimeError(f"cell {name}: starts differ from the build's manifest")
        ref = {r["eval_index"]: r for r in manifests[cohort]}
        for r in c["rows"]:
            m = ref[r["eval_index"]]
            if r["episode_id"] != m["episode_id"] or r["start_step"] != m["start_step"]:
                raise RuntimeError(f"cell {name}: an episode's start differs from the manifest")
        cells[name] = c

    rng = np.random.default_rng(BOOT_SEED)
    primary = {}
    for cohort, name in NAMES.items():
        base = FAMILIAR[spec.E10_VARIANTS[cohort][0]]
        for n, direction in PREDICTED.items():
            point, dr = change(cells[name]["value"][n], cells[base]["value"][n], rng)
            primary[f"{name}:{n}"] = {**one_sided(point, dr, direction), "from": base, "to": name}
    holm_one_sided(primary)
    holds = {k: v["holds_after_holm"] for k, v in primary.items()}
    opposite = {k: (v["ci95"][0] > 0) if PREDICTED[k.split(":")[1]] == "negative" else (v["ci95"][1] < 0)
                for k, v in primary.items()}
    decision = ("supported" if all(holds.values()) else
                "partly_supported" if any(holds.values()) and not any(opposite.values()) else "not_supported")
    per_cell = {}
    for name in NAMES.values():
        h = [holds[f"{name}:{n}"] for n in PREDICTED]
        per_cell[name] = "both" if all(h) else "one" if any(h) else "neither"

    descriptive, arm_change, contrasts = {}, {}, {}
    for cohort, name in NAMES.items():
        base = FAMILIAR[spec.E10_VARIANTS[cohort][0]]
        for n in CONTRASTS:
            if n in PREDICTED:
                continue
            point, dr = change(cells[name]["value"][n], cells[base]["value"][n], rng)
            descriptive[f"{name}:{n}"] = {**summarize(point, dr), "from": base, "to": name}
        for arm in ARMS:
            point, dr = change(cells[name]["success"][arm], cells[base]["success"][arm], rng)
            arm_change[f"{name}:{arm}"] = {**summarize(point, dr), "from": base, "to": name}
    for name, c in cells.items():
        contrasts[name] = {n: summarize(float(v.mean()), draws_paired(v, rng)) for n, v in c["value"].items()}

    # The primary changes on the starts whose goal is not met at the start (each cell's own such starts), and without the
    # starts whose replay the build flagged.
    unmet, unflagged = {}, {}
    for cohort, name in NAMES.items():
        base = FAMILIAR[spec.E10_VARIANTS[cohort][0]]
        kv, kb = ~cells[name]["met"], ~cells[base]["met"]
        flagged = {r["eval_index"] for r in manifests[cohort] if r["replay_flagged"]}
        keep = np.array([i not in flagged for i in cells[name]["order"]])
        unflagged[name] = {"flagged_starts": len(flagged)}
        for n, direction in PREDICTED.items():
            point, dr = change(cells[name]["value"][n][kv], cells[base]["value"][n][kb], rng)
            unmet[f"{name}:{n}"] = {**one_sided(point, dr, direction), "starts": [int(kv.sum()), int(kb.sum())]}
            if flagged:
                point, dr = change(cells[name]["value"][n][keep], cells[base]["value"][n], rng)
                unflagged[name][n] = one_sided(point, dr, direction)

    def frame_check(c):
        rows = c["rows"]
        return {"episodes_exact": int(sum(r.get("start_render_equal") is True for r in rows)),
                "episodes_within_tolerance": int(sum(r.get("start_render_equal") is not True for r in rows))}

    out = {
        "study": "P1R1-E10", "bootstrap": {"draws": BOOTSTRAP, "seed": BOOT_SEED, "unit": "start (3 blocks averaged)",
                                           "cells": "resampled independently"},
        "equivalence_margin_pp": EQUIVALENCE_MARGIN,
        "starts": {name: int(len(c["order"])) for name, c in cells.items()},
        "episodes": {name: int(len(c["rows"])) for name, c in cells.items()},
        "gpus": sorted({r.get("gpu") for c in cells.values() for r in c["rows"] if r.get("gpu")}),
        "success_percent": {name: {arm: float(v.mean()) for arm, v in c["success"].items()} for name, c in cells.items()},
        "initially_met_percent": {name: float(100.0 * c["met"].mean()) for name, c in cells.items()},
        "contrasts": contrasts,
        "primary": primary, "holds_after_holm": holds, "opposite_direction": opposite, "per_cell": per_cell,
        "decision": decision,
        "descriptive_changes": descriptive, "arm_changes": arm_change,
        "unmet_starts": unmet, "without_flagged_replays": unflagged,
        "start_frame_check": {name: frame_check(cells[name]) for name in ("F_r", "CD")},
        "build": {"cohorts": {c: {k: v for k, v in b.items() if k in ("selected", "eligible_episodes", "replay",
                                                                     "replay_flagged", "state_statistics", "sha256")}
                              for c, b in build["cohorts"].items()},
                  "familiar_state_statistics": build["familiar"]},
    }
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(out, indent=1, sort_keys=True, allow_nan=False))
    print(json.dumps({"decision": decision, "per_cell": per_cell, "holds": holds}, indent=1))


if __name__ == "__main__":
    main()
