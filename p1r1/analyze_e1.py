#!/usr/bin/env python3
"""P1R1-E1 frozen analysis (docs/p1r1/P1R1-E1-PROTOCOL.md).

Cells (PushT, DINO-WM, corrected renderer): F, the confirmation starts with the rendered dataset goal
24 steps later (results/p1r1-e1/p4); M16, the same starts with P1R1-GOALPROP's references after 16
actions (results/p1r1-e1/gpk). Every episode is checked against its LeWorldModel counterpart in
P1R1-OUTLINE-GOALPROP (same seeds, start and goal). Contrasts per cell, as P1R1-GOALPROP: O1 vp_k300
- plain_cem, O2 vp_k300 - vp_k1, O4 vp_k300 - gauss_tuned_k300, S gauss_tuned_k300 - gauss_k300.
Primary family: each contrast's change from F to M16, paired by start, two-sided bootstrap p, Holm
across four (100,000 draws, seed 2026102002, blocks averaged within start).
Decision: supported if O1 and S fall and O2 and O4 rise, all significant after Holm; partly
supported if at least one changes significantly in its predicted direction and none significantly
in the opposite one; otherwise not supported.
Descriptive: every arm's success in both cells beside LeWorldModel's, and the same four changes
with LeWorldModel (recomputed by the same code).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from p1r1 import spec
from p1r1.analyze import BOOT_SEED, BOOTSTRAP, EQUIVALENCE_MARGIN, load
from p1r1.analyze_goalprop import ARMS, CONTRASTS, cell, draws_paired, holm, summarize
from p1r1.analyze_outline_goalprop import index, pair

PREDICTED = {"O1": -1, "O2": +1, "O4": +1, "S": -1}
PAIR_KEYS = ("seeds", "episode_id", "start_step", "goal_step", "reference_file")


def changes(cells: dict, rng) -> dict:
    value = {c: {n: cells[c][0][x] - cells[c][0][y] for n, (x, y) in CONTRASTS.items()} for c in ("F", "M16")}
    family = {}
    for n in CONTRASTS:
        d = value["M16"][n] - value["F"][n]
        family[n] = summarize(d.mean(), draws_paired(d, rng))
    holm(family)
    return {"contrasts": {c: {n: float(value[c][n].mean()) for n in CONTRASTS} for c in value},
            "success_percent": {c: {arm: float(cells[c][0][arm].mean()) for arm in ARMS} for c in value},
            "motion_step": family}


def decide(family: dict) -> str:
    right = [n for n, sign in PREDICTED.items()
             if family[n]["significant_after_holm"] and np.sign(family[n]["difference_pp"]) == sign]
    wrong = [n for n, sign in PREDICTED.items()
             if family[n]["significant_after_holm"] and np.sign(family[n]["difference_pp"]) == -sign]
    if len(right) == len(PREDICTED):
        return "supported"
    return "partly_supported" if right and not wrong else "not_supported"


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=spec.E1_ROOT)
    p.add_argument("--lewm-root", type=Path, default=spec.REMOTE / "results/p1r1-outline-goalprop")
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    rows = {"F": load(a.root, "p4"), "M16": load(a.root, "gpk")}
    lewm_rows = {"F": [r for r in load(a.lewm_root, "p4") if r["arm"] in ARMS],
                 "M16": [r for r in load(a.lewm_root, "gpk") if r["arm"] in ARMS]}
    for c, rr in rows.items():
        if len(rr) != len(ARMS) * len(spec.SEEDS) * spec.P4_PER_TASK:
            raise RuntimeError(f"cell {c}: {len(rr)} episodes")
        if any(r.get("world_model") != "dino" or r.get("outline") != "dataset" for r in rr):
            raise RuntimeError(f"cell {c}: an episode did not use DINO-WM with the corrected renderer")
        if c == "F" and any(r.get("goal_source") != "render" for r in rr):
            raise RuntimeError("cell F must use the rendered goal")
        pair(rr, index(lewm_rows[c]), PAIR_KEYS, f"LeWorldModel counterpart, cell {c}")
    dino = {c: cell(rows[c], c) for c in rows}
    lewm = {c: cell(lewm_rows[c], c) for c in lewm_rows}
    if dino["M16"][1] != dino["F"][1] or lewm["F"][1] != dino["F"][1] or lewm["M16"][1] != dino["F"][1]:
        raise RuntimeError("cells are not on identical starts")
    pair(dino["M16"][2], index(dino["F"][2]), ("seeds", "episode_id", "start_step"), "F-M16 chain")

    rng = np.random.default_rng(BOOT_SEED)
    primary = changes(dino, rng)
    reference = changes(lewm, rng)
    decision = decide(primary["motion_step"])
    result = {
        "study": "P1R1-E1", "decision": decision, "predicted_signs": PREDICTED,
        "dino": primary, "lewm": reference,
        "readings": {n: {"dino": primary["motion_step"][n]["reading"], "lewm": reference["motion_step"][n]["reading"]}
                     for n in CONTRASTS},
        "episodes": {c: len(rows[c]) for c in rows},
        "gpus": sorted({r.get("gpu") for rr in rows.values() for r in rr} - {None}),
        "bootstrap": {"draws": BOOTSTRAP, "seed": BOOT_SEED, "unit": "start (3 blocks averaged)"},
        "equivalence_margin_pp": EQUIVALENCE_MARGIN,
    }
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, indent=1, sort_keys=True))
    print(json.dumps({"decision": decision,
                      "dino": {n: {k: v[k] for k in ("difference_pp", "ci95", "reading")}
                               for n, v in primary["motion_step"].items()},
                      "lewm": {n: round(v["difference_pp"], 2) for n, v in reference["motion_step"].items()},
                      "success": primary["success_percent"]}, indent=1))


if __name__ == "__main__":
    main()
