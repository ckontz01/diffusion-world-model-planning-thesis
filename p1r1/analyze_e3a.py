#!/usr/bin/env python3
"""P1R1-E3A frozen analysis (docs/p1r1/P1R1-E3A-PROTOCOL.md), fixed before any E3A episode exists.

Cells, all Cube, the confirmation starts and streams, the environment's render of the goal state as the goal image and
the five P1R1-GOALPROP arms:
  F_r  familiar goals (the dataset state 24 steps after the start; results/p1r1-e3a/p4)
  P    the scripted cube pusher's state after k actions (results/p1r1-e3a/gpc)
  F    the confirmation episodes with the dataset goal frames (results/p1r1/p4), descriptive render check only
Contrasts: O1 vp_k300 - plain_cem, O2 vp_k300 - vp_k1, O4 vp_k300 - gauss_tuned_k300, S gauss_tuned_k300 - gauss_k300.
Primary: the change of O1 and of O2 from F_r to P, paired by start, one-sided in the predicted direction (O1 falls,
O2 rises), Holm across the two. Supported if both hold. Blocks averaged within start, 100,000 bootstrap draws over
starts, seed 2026102002. Descriptive: the changes of O4 and S, every arm's change, the changes on the starts whose
goal is not met at the start in either cell, and F_r against F (rendered against dataset goal frames).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from p1r1 import spec
from p1r1.analyze import BOOT_SEED, BOOTSTRAP, EQUIVALENCE_MARGIN, load, table
from p1r1.analyze_goalprop import CONTRASTS, draws_paired, summarize

ARMS = spec.E3A_ARMS
TASK = "cube"
PREDICTED = {"O1": "negative", "O2": "positive"}
CHAIN_KEYS = ("seeds", "episode_id", "start_step")


def cell(rows, name):
    rows = [r for r in rows if r["task"] == TASK and r["arm"] in ARMS and r["seed"] in spec.SEEDS]
    if sorted({r["arm"] for r in rows}) != sorted(ARMS):
        raise RuntimeError(f"cell {name}: arms differ: {sorted({r['arm'] for r in rows})}")
    if len(rows) != len(ARMS) * len(spec.SEEDS) * spec.P4_PER_TASK:
        raise RuntimeError(f"cell {name}: {len(rows)} episodes")
    tab, starts = table(rows)
    order = starts[(ARMS[0], TASK)]
    if any(starts[(a, TASK)] != order for a in ARMS):
        raise RuntimeError(f"cell {name}: arms not on identical starts")
    return {a: tab[a][TASK].mean(axis=1) * 100.0 for a in ARMS}, order, rows


def render_checked(r: dict) -> bool:
    """The start-frame check: exact before amendment 3, within spec.E3A_RENDER_TOLERANCE after it."""
    if r.get("start_render_equal") is True:
        return True
    tol = spec.E3A_RENDER_TOLERANCE
    return (r.get("start_render_max_abs") is not None and r["start_render_max_abs"] <= tol["levels"]
            and r["start_render_pixels_differing"] <= tol["pixels"])


def one_sided(point: float, draws: np.ndarray, direction: str) -> dict:
    out = summarize(point, draws)
    tail = np.sum(draws >= 0) if direction == "negative" else np.sum(draws <= 0)
    out["bootstrap_p_one_sided"] = float((tail + 1) / (BOOTSTRAP + 1))
    out["predicted"] = direction
    return out


def holm_one_sided(family: dict) -> None:
    order = sorted(family, key=lambda k: family[k]["bootstrap_p_one_sided"])
    stop = False
    for i, k in enumerate(order):
        c = family[k]
        c["holm_threshold"] = 0.05 / (len(order) - i)
        c["holds_after_holm"] = (not stop) and c["bootstrap_p_one_sided"] <= c["holm_threshold"]
        stop = stop or not c["holds_after_holm"]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=spec.E3A_ROOT)
    p.add_argument("--confirmation-root", type=Path, default=spec.REMOTE / "results/p1r1")
    p.add_argument("--build", type=Path, default=spec.E3A_BUILD / "BUILD.json")
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    build = json.loads(a.build.read_text())
    k = build["goal_step_k"]

    rows = {"F_r": load(a.root, "p4"), "P": load(a.root, "gpc")}
    for c, rr in rows.items():
        if any(r.get("goal_source") != "render" or not render_checked(r) for r in rr):
            raise RuntimeError(f"cell {c}: an episode did not use the checked rendered goal")
    if any(r.get("controller") != "cube_push" or r.get("goal_step") != k for r in rows["P"]):
        raise RuntimeError("cell P must use the cube pusher's references at the build's goal step")
    if any("controller" in r or "goal_step" in r for r in rows["F_r"]):
        raise RuntimeError("cell F_r must use the familiar goals")
    rows["F"] = [r for r in load(a.confirmation_root, "p4") if r["task"] == TASK and r["arm"] in ARMS]
    if any(r.get("goal_source") == "render" for r in rows["F"]):
        raise RuntimeError("cell F must use the dataset goal frames")
    cells = {c: cell(rr, c) for c, rr in rows.items()}
    ref = {(r["arm"], r["seed"], r["eval_index"]): r for r in cells["F_r"][2]}
    for c in ("P", "F"):
        if cells[c][1] != cells["F_r"][1]:
            raise RuntimeError(f"cell {c}: starts differ from F_r")
        for r in cells[c][2]:
            b = ref.get((r["arm"], r["seed"], r["eval_index"]))
            if b is None or any(b.get(key) != r.get(key) for key in CHAIN_KEYS):
                raise RuntimeError(f"pairing check failed in {c}: {r['arm']} {r['seed']} {r['eval_index']}")

    value = {c: {n: cells[c][0][x] - cells[c][0][y] for n, (x, y) in CONTRASTS.items()} for c in cells}
    rng = np.random.default_rng(BOOT_SEED)
    primary = {}
    for n, direction in PREDICTED.items():
        d = value["P"][n] - value["F_r"][n]
        primary[n] = {**one_sided(d.mean(), draws_paired(d, rng), direction), "from": "F_r", "to": "P"}
    holm_one_sided(primary)
    holds = {n: primary[n]["holds_after_holm"] for n in PREDICTED}
    decision = "supported" if all(holds.values()) else "not_supported"

    descriptive = {}
    for n in CONTRASTS:
        if n in PREDICTED:
            continue
        d = value["P"][n] - value["F_r"][n]
        descriptive[n] = {**summarize(d.mean(), draws_paired(d, rng)), "from": "F_r", "to": "P"}
    arm_change = {}
    for arm in ARMS:
        d = cells["P"][0][arm] - cells["F_r"][0][arm]
        arm_change[arm] = summarize(d.mean(), draws_paired(d, rng))
    # Descriptive: the same changes on the starts whose goal is not already met at the start in either cell.
    met = {c: {} for c in ("F_r", "P")}
    for c in met:
        for r in cells[c][2]:
            met[c][r["eval_index"]] = met[c].get(r["eval_index"], False) or bool(r["initial_predicate"])
    keep = np.array([not (met["F_r"][i] or met["P"][i]) for i in cells["F_r"][1]])
    unmet = {"starts": int(keep.sum())}
    for n in CONTRASTS:
        d = (value["P"][n] - value["F_r"][n])[keep]
        unmet[n] = {**summarize(d.mean(), draws_paired(d, rng)), "from": "F_r", "to": "P"}
    render_check = {}
    for n in CONTRASTS:
        d = value["F_r"][n] - value["F"][n]
        render_check[n] = summarize(d.mean(), draws_paired(d, rng))
    for arm in ARMS:
        d = cells["F_r"][0][arm] - cells["F"][0][arm]
        render_check[arm] = summarize(d.mean(), draws_paired(d, rng))

    result = {
        "study": "P1R1-E3A", "goal_step_k": k,
        "success_percent": {c: {arm: float(cells[c][0][arm].mean()) for arm in ARMS} for c in cells},
        "contrasts": {c: {n: float(value[c][n].mean()) for n in CONTRASTS} for c in cells},
        "primary_F_r_to_P": primary, "holds_after_holm": holds, "decision": decision,
        "descriptive_F_r_to_P": descriptive, "arm_changes_F_r_to_P": arm_change,
        "descriptive_render_check_F_to_F_r": render_check,
        "descriptive_F_r_to_P_goals_not_met_at_start": unmet,
        "start_render_check": {c: {
            "episodes_exact": sum(r.get("start_render_equal") is True for r in cells[c][2]),
            "episodes_within_tolerance": sum(r.get("start_render_equal") is False for r in cells[c][2]),
            "largest_pixels_differing": max((r.get("start_render_pixels_differing", 0) for r in cells[c][2]), default=0),
            "largest_max_abs": max((r.get("start_render_max_abs", 0) for r in cells[c][2]), default=0)}
            for c in ("F_r", "P")},
        "initially_successful_percent": {c: float(np.mean([r["initial_predicate"] for r in cells[c][2]]) * 100)
                                         for c in cells},
        "build_cells": build.get("cells"),
        "episodes": {c: len(cells[c][2]) for c in cells},
        "gpus": {c: sorted({r.get("gpu") for r in cells[c][2]} - {None}) for c in cells},
        "bootstrap": {"draws": BOOTSTRAP, "seed": BOOT_SEED, "unit": "start (3 blocks averaged)"},
        "equivalence_margin_pp": EQUIVALENCE_MARGIN,
    }
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, indent=1, sort_keys=True))
    print(json.dumps({"k": k, "contrasts": result["contrasts"], "decision": decision,
                      "primary": {n: {kk: v[kk] for kk in ("difference_pp", "ci90", "bootstrap_p_one_sided",
                                                            "holds_after_holm")} for n, v in primary.items()}},
                     indent=1))


if __name__ == "__main__":
    main()
