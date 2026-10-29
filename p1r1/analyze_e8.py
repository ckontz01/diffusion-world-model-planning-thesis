#!/usr/bin/env python3
"""P1R1-E8 frozen analysis (docs/p1r1/P1R1-E8-PROTOCOL.md), fixed before any E8 episode exists.

P1R1-E3A's Cube cells rerun with MuJoCo's simulation data cleared before the recorded state is applied
(p1r1/cube_cleared.py), with the five P1R1-GOALPROP arms, the three trained instances and the confirmation streams:
  F_r  familiar goals, the environment's render of the goal state (results/p1r1-e8/p4)
  P    the scripted cube pusher's state after k actions (results/p1r1-e8/gpc)
Primary: P1R1-E3A's rule on the rerun cells. The change of O1 (vp_k300 - plain_cem) and of O2 (vp_k300 - vp_k1) from F_r
to P, paired by start, one-sided in the predicted direction (O1 falls, O2 rises), Holm across the two; supported if
both hold. Blocks averaged within start, 100,000 bootstrap draws over starts, seed 2026102002.
Descriptive: the changes of O4 and S; P1R1-E3A's native-reset changes beside them; every arm's success and every contrast
with the cleared reset minus the native reset of the same cell, arm, block and start, and the number of identical episode
outcomes.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from p1r1 import spec
from p1r1.analyze import BOOT_SEED, BOOTSTRAP, EQUIVALENCE_MARGIN, load
from p1r1.analyze_e3a import ARMS, CHAIN_KEYS, PREDICTED, TASK, cell, holm_one_sided, one_sided, render_checked
from p1r1.analyze_goalprop import CONTRASTS, draws_paired, summarize


def cells_of(root: Path, cleared: bool, k: int) -> dict:
    rows = {"F_r": load(root, "p4"), "P": load(root, "gpc")}
    for c, rr in rows.items():
        rr[:] = [r for r in rr if r["task"] == TASK]
        if any(r.get("goal_source") != "render" or not render_checked(r) for r in rr):
            raise RuntimeError(f"{root} cell {c}: an episode did not use the checked rendered goal")
        if any((r.get("cube_reset") == "cleared") != cleared for r in rr):
            raise RuntimeError(f"{root} cell {c}: an episode's reset differs from the study's")
    if any(r.get("controller") != "cube_push" or r.get("goal_step") != k for r in rows["P"]):
        raise RuntimeError("cell P must use the cube pusher's references at the build's goal step")
    if any("controller" in r or "goal_step" in r for r in rows["F_r"]):
        raise RuntimeError("cell F_r must use the familiar goals")
    out = {c: cell(rr, c) for c, rr in rows.items()}
    if out["P"][1] != out["F_r"][1]:
        raise RuntimeError("cell P: starts differ from F_r")
    ref = {(r["arm"], r["seed"], r["eval_index"]): r for r in out["F_r"][2]}
    for r in out["P"][2]:
        b = ref.get((r["arm"], r["seed"], r["eval_index"]))
        if b is None or any(b.get(key) != r.get(key) for key in CHAIN_KEYS):
            raise RuntimeError(f"pairing check failed in P: {r['arm']} {r['seed']} {r['eval_index']}")
    return out


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=spec.E8_ROOT)
    p.add_argument("--native-root", type=Path, default=spec.E3A_ROOT)
    p.add_argument("--build", type=Path, default=spec.E3A_BUILD / "BUILD.json")
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    k = json.loads(a.build.read_text())["goal_step_k"]
    runs = {"cleared": cells_of(a.root, True, k), "native": cells_of(a.native_root, False, k)}
    for c in ("F_r", "P"):
        if runs["cleared"][c][1] != runs["native"][c][1]:
            raise RuntimeError(f"cell {c}: starts differ between the cleared and native runs")
    value = {m: {c: {n: cells[c][0][x] - cells[c][0][y] for n, (x, y) in CONTRASTS.items()} for c in cells}
             for m, cells in runs.items()}
    rng = np.random.default_rng(BOOT_SEED)

    primary = {}
    for n, direction in PREDICTED.items():
        d = value["cleared"]["P"][n] - value["cleared"]["F_r"][n]
        primary[n] = {**one_sided(d.mean(), draws_paired(d, rng), direction), "from": "F_r", "to": "P"}
    holm_one_sided(primary)
    holds = {n: primary[n]["holds_after_holm"] for n in PREDICTED}
    decision = "supported" if all(holds.values()) else "not_supported"

    descriptive = {}
    for n in CONTRASTS:
        if n not in PREDICTED:
            d = value["cleared"]["P"][n] - value["cleared"]["F_r"][n]
            descriptive[n] = {**summarize(d.mean(), draws_paired(d, rng)), "from": "F_r", "to": "P"}
    native_changes = {}
    for n in CONTRASTS:
        d = value["native"]["P"][n] - value["native"]["F_r"][n]
        native_changes[n] = {**summarize(d.mean(), draws_paired(d, rng)), "from": "F_r", "to": "P"}
    reset_effect = {}
    for c in ("F_r", "P"):
        native = {(r["arm"], r["seed"], r["eval_index"]): bool(r["success"]) for r in runs["native"][c][2]}
        for arm in ARMS:
            d = runs["cleared"][c][0][arm] - runs["native"][c][0][arm]
            same = [bool(r["success"]) == native[(r["arm"], r["seed"], r["eval_index"])]
                    for r in runs["cleared"][c][2] if r["arm"] == arm]
            reset_effect.setdefault(c, {})[arm] = {**summarize(d.mean(), draws_paired(d, rng)),
                                                   "identical_outcomes": int(sum(same)), "episodes": len(same)}
        for n in CONTRASTS:
            d = value["cleared"][c][n] - value["native"][c][n]
            reset_effect[c][n] = summarize(d.mean(), draws_paired(d, rng))

    cleared = runs["cleared"]
    result = {
        "study": "P1R1-E8", "goal_step_k": k,
        "success_percent": {m: {c: {arm: float(cells[c][0][arm].mean()) for arm in ARMS} for c in cells}
                            for m, cells in runs.items()},
        "contrasts": {m: {c: {n: float(value[m][c][n].mean()) for n in CONTRASTS} for c in value[m]} for m in value},
        "primary_F_r_to_P": primary, "holds_after_holm": holds, "decision": decision,
        "descriptive_F_r_to_P": descriptive, "native_reset_F_r_to_P": native_changes,
        "cleared_minus_native": reset_effect,
        "start_render_check": {c: {
            "episodes_exact": sum(r.get("start_render_equal") is True for r in cleared[c][2]),
            "episodes_within_tolerance": sum(r.get("start_render_equal") is False for r in cleared[c][2]),
            "largest_pixels_differing": max((r.get("start_render_pixels_differing", 0) for r in cleared[c][2]),
                                            default=0),
            "largest_max_abs": max((r.get("start_render_max_abs", 0) for r in cleared[c][2]), default=0)}
            for c in ("F_r", "P")},
        "initially_successful_percent": {m: {c: float(np.mean([r["initial_predicate"] for r in cells[c][2]]) * 100)
                                             for c in cells} for m, cells in runs.items()},
        "episodes": {m: {c: len(cells[c][2]) for c in cells} for m, cells in runs.items()},
        "gpus": {m: {c: sorted({r.get("gpu") for r in cells[c][2]} - {None}) for c in cells}
                 for m, cells in runs.items()},
        "bootstrap": {"draws": BOOTSTRAP, "seed": BOOT_SEED, "unit": "start (3 blocks averaged)"},
        "equivalence_margin_pp": EQUIVALENCE_MARGIN,
    }
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, indent=1, sort_keys=True))
    print(json.dumps({"k": k, "decision": decision, "contrasts": result["contrasts"],
                      "primary": {n: {kk: v[kk] for kk in ("difference_pp", "ci90", "bootstrap_p_one_sided",
                                                            "holds_after_holm")} for n, v in primary.items()},
                      "identical_outcomes": {c: {arm: reset_effect[c][arm]["identical_outcomes"] for arm in ARMS}
                                             for c in reset_effect}}, indent=1))


if __name__ == "__main__":
    main()
