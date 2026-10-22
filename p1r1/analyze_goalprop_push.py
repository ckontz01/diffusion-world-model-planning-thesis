#!/usr/bin/env python3
"""P1R1-GOALPROP-PUSH frozen analysis (docs/p1r1/P1R1-GOALPROP-PUSH-PROTOCOL.md).

Cells, all PushT with the corrected renderer, rendered goal images, the confirmation starts and
streams and the five P1R1-GOALPROP arms:
  F   familiar goals (P1R1-OUTLINE-GOALPROP, results/p1r1-outline-goalprop/p4)
  Mk  the P1R1-OOD random controller after k actions (P1R1-OUTLINE-GOALPROP, results/p1r1-outline-goalprop/gpk)
  P   the scripted pusher after its own k actions (results/p1r1-goalprop-push/gpp)
Contrasts: O1 vp_k300 - plain_cem, O2 vp_k300 - vp_k1, O4 vp_k300 - gauss_tuned_k300,
S gauss_tuned_k300 - gauss_k300. Primary family: each contrast's change from F to P, paired by start,
Holm across four; secondary family: the change from Mk to P, Holm across four. P1R1-GOALPROP's
estimator: blocks averaged within start, 100,000 draws, seed 2026102002, two-sided p.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from p1r1 import spec
from p1r1.analyze import BOOT_SEED, BOOTSTRAP, EQUIVALENCE_MARGIN, load
from p1r1.analyze_goalprop import ARMS, CONTRASTS, cell, draws_paired, holm, summarize

RANDOM_MOTION_READINGS = {"O1": "negative", "O2": "positive", "O4": "positive", "S": "negative"}
CHAIN_KEYS = ("seeds", "episode_id", "start_step")


def decision(readings: dict) -> str:
    same = [n for n in CONTRASTS if readings[n] == RANDOM_MOTION_READINGS[n]]
    opposite = [n for n in CONTRASTS if readings[n] in ("positive", "negative") and readings[n] != RANDOM_MOTION_READINGS[n]]
    if len(same) == len(CONTRASTS):
        return "reproduced"
    if same and not opposite:
        return "reproduced_in_part"
    return "not_reproduced"


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=spec.REMOTE / "results/p1r1-goalprop-push")
    p.add_argument("--outline-goalprop-root", type=Path, default=spec.REMOTE / "results/p1r1-outline-goalprop")
    p.add_argument("--build", type=Path, default=spec.GOALPROP_PUSH_ROOT / "BUILD.json")
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    build = json.loads(a.build.read_text())

    rows = {"F": load(a.outline_goalprop_root, "p4"), "Mk": load(a.outline_goalprop_root, "gpk"), "P": load(a.root, "gpp")}
    if any(r.get("goal_source") != "render" for r in rows["F"]):
        raise RuntimeError("cell F must use the rendered goal")
    if any(r.get("controller") != "push" or r.get("goal_step") != build["goal_step_k"] for r in rows["P"]):
        raise RuntimeError("cell P must use the scripted pusher's references at the build's goal step")
    for c, rr in rows.items():
        if any(r.get("outline") != "dataset" for r in rr):
            raise RuntimeError(f"cell {c}: an episode did not use the corrected renderer")
        if len(rr) != len(ARMS) * len(spec.SEEDS) * spec.P4_PER_TASK:
            raise RuntimeError(f"cell {c}: {len(rr)} episodes")
    cells = {c: cell(rr, c) for c, rr in rows.items()}
    ref = {(r["arm"], r["seed"], r["eval_index"]): r for r in cells["F"][2]}
    for c in ("Mk", "P"):
        if cells[c][1] != cells["F"][1]:
            raise RuntimeError(f"cell {c}: starts differ from F")
        for r in cells[c][2]:
            b = ref.get((r["arm"], r["seed"], r["eval_index"]))
            if b is None or any(b.get(k) != r.get(k) for k in CHAIN_KEYS):
                raise RuntimeError(f"pairing check failed in {c}: {r['arm']} {r['seed']} {r['eval_index']}")

    value = {c: {n: cells[c][0][x] - cells[c][0][y] for n, (x, y) in CONTRASTS.items()} for c in cells}
    rng = np.random.default_rng(BOOT_SEED)
    families = {}
    for name, (src, dst) in (("pusher_motion", ("F", "P")), ("pusher_vs_random", ("Mk", "P")),
                             ("random_motion", ("F", "Mk"))):
        fam = {}
        for n in CONTRASTS:
            d = value[dst][n] - value[src][n]
            fam[n] = {**summarize(d.mean(), draws_paired(d, rng)), "from": src, "to": dst}
        if name != "random_motion":  # the F-to-Mk change is descriptive here (P1R1-OUTLINE-GOALPROP tested it)
            holm(fam)
        families[name] = fam
    arm_change = {}
    for arm in ARMS:
        d = cells["P"][0][arm] - cells["F"][0][arm]
        arm_change[arm] = summarize(d.mean(), draws_paired(d, rng))
    readings = {n: families["pusher_motion"][n]["reading"] for n in CONTRASTS}
    result = {
        "study": "P1R1-GOALPROP-PUSH", "goal_step_k": build["goal_step_k"],
        "success_percent": {c: {arm: float(cells[c][0][arm].mean()) for arm in ARMS} for c in cells},
        "contrasts": {c: {n: float(value[c][n].mean()) for n in CONTRASTS} for c in cells},
        "primary_pusher_motion": families["pusher_motion"], "secondary_pusher_vs_random": families["pusher_vs_random"],
        "descriptive_random_motion": families["random_motion"], "arm_changes_F_to_P": arm_change,
        "primary_readings": readings, "random_controller_motion_readings": RANDOM_MOTION_READINGS,
        "decision": decision(readings), "build_cells": build["cells"],
        "episodes": {c: len(cells[c][2]) for c in cells},
        "gpus": {c: sorted({r.get("gpu") for r in cells[c][2]} - {None}) for c in cells},
        "bootstrap": {"draws": BOOTSTRAP, "seed": BOOT_SEED, "unit": "start (3 blocks averaged)"},
        "equivalence_margin_pp": EQUIVALENCE_MARGIN,
    }
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, indent=1, sort_keys=True))
    print(json.dumps({"k": build["goal_step_k"], "contrasts": result["contrasts"],
                      "pusher_motion": {n: {kk: v[kk] for kk in ("difference_pp", "ci95", "reading")}
                                        for n, v in families["pusher_motion"].items()},
                      "pusher_vs_random": {n: {kk: v[kk] for kk in ("difference_pp", "ci95", "reading")}
                                           for n, v in families["pusher_vs_random"].items()},
                      "decision": result["decision"]}, indent=1))


if __name__ == "__main__":
    main()
