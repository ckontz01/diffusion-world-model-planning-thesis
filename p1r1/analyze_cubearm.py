#!/usr/bin/env python3
"""P1R1-CONTROLS C3 analysis (docs/p1r1/P1R1-CONTROLS-PROTOCOL.md), fixed before any episode of cell A exists.

Cells, all Cube, the confirmation starts and streams, rendered goal states, the five P1R1-E3A arms:
  F_r  familiar goals (results/p1r1-e3a/p4)
  P    the scripted pusher's goals (results/p1r1-e3a/gpc)
  A    the familiar goal's arm with the pusher's cube (results/p1r1-cubearm/gca)
Primary: the change of O1 and of O2 from P to A, paired by start, one-sided in the direction the arm reading predicts
(O1 rises, O2 falls), Holm across the two. "the goal image's arm carries the change" if both hold, "in part" if one
holds, "not supported" otherwise. Descriptive: the share of each contrast's F_r-to-P change that A recovers, with a
bootstrap interval; the changes of O4 and S; every arm's success; the starts whose goal is unmet in all three cells.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from p1r1 import spec
from p1r1.analyze import BOOT_SEED, BOOTSTRAP, load
from p1r1.analyze_e3a import ARMS, CHAIN_KEYS, cell, holm_one_sided, one_sided, render_checked
from p1r1.analyze_goalprop import CONTRASTS, draws_paired, summarize

PREDICTED = {"O1": "positive", "O2": "negative"}  # the arm reading: A moves back toward F_r


def share(num: np.ndarray, den: np.ndarray, rng) -> dict:
    """(mean A - P) / (mean F_r - P), starts resampled jointly."""
    point = float(num.mean() / den.mean()) if den.mean() != 0 else float("nan")
    draws = np.empty(BOOTSTRAP)
    for s in range(0, BOOTSTRAP, 10_000):
        n = min(10_000, BOOTSTRAP - s)
        idx = rng.integers(0, len(num), size=(n, len(num)))
        d = den[idx].mean(axis=1)
        draws[s:s + n] = np.where(d != 0, num[idx].mean(axis=1) / np.where(d != 0, d, 1.0), np.nan)
    draws = draws[np.isfinite(draws)]
    return {"share": point, "ci95": [float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5))]}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--e3a-root", type=Path, default=spec.E3A_ROOT)
    p.add_argument("--root", type=Path, default=spec.CUBEARM_ROOT)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    rows = {"F_r": load(a.e3a_root, "p4"), "P": load(a.e3a_root, "gpc"), "A": load(a.root, "gca")}
    for c, rr in rows.items():
        if any(r.get("goal_source") != "render" or not render_checked(r) for r in rr):
            raise RuntimeError(f"cell {c}: an episode did not use the checked rendered goal")
    if any(r.get("controller") != "cube_armfam" or r.get("goal_step") != 0 for r in rows["A"]):
        raise RuntimeError("cell A must use the composite references")
    cells = {c: cell(rr, c) for c, rr in rows.items()}
    ref = {(r["arm"], r["seed"], r["eval_index"]): r for r in cells["P"][2]}
    for c in ("F_r", "A"):
        if cells[c][1] != cells["P"][1]:
            raise RuntimeError(f"cell {c}: starts differ from P")
        for r in cells[c][2]:
            b = ref.get((r["arm"], r["seed"], r["eval_index"]))
            if b is None or any(b.get(key) != r.get(key) for key in CHAIN_KEYS):
                raise RuntimeError(f"pairing check failed in {c}: {r['arm']} {r['seed']} {r['eval_index']}")

    value = {c: {n: cells[c][0][x] - cells[c][0][y] for n, (x, y) in CONTRASTS.items()} for c in cells}
    rng = np.random.default_rng(BOOT_SEED)
    primary = {}
    for n, direction in PREDICTED.items():
        d = value["A"][n] - value["P"][n]
        primary[n] = {**one_sided(d.mean(), draws_paired(d, rng), direction), "from": "P", "to": "A"}
    holm_one_sided(primary)
    held = sum(primary[n]["holds_after_holm"] for n in PREDICTED)
    decision = {2: "arm_carries_change", 1: "arm_in_part", 0: "not_supported"}[held]

    descriptive, shares = {}, {}
    for n in CONTRASTS:
        if n not in PREDICTED:
            d = value["A"][n] - value["P"][n]
            descriptive[n] = {**summarize(d.mean(), draws_paired(d, rng)), "from": "P", "to": "A"}
        shares[n] = share(value["A"][n] - value["P"][n], value["F_r"][n] - value["P"][n], rng)
    success = {c: {arm: float(cells[c][0][arm].mean()) for arm in ARMS} for c in cells}
    contrasts = {c: {n: float(value[c][n].mean()) for n in CONTRASTS} for c in cells}
    met = {c: {} for c in cells}
    for c in cells:
        for r in cells[c][2]:
            met[c][r["eval_index"]] = met[c].get(r["eval_index"], False) or bool(r["initial_predicate"])
    keep = np.array([not any(met[c][i] for c in cells) for i in cells["P"][1]])
    unmet = {"starts": int(keep.sum())}
    for n in CONTRASTS:
        d = (value["A"][n] - value["P"][n])[keep]
        unmet[n] = {**summarize(d.mean(), draws_paired(d, rng)), "from": "P", "to": "A"}
    out = {"study": "P1R1-CONTROLS C3", "decision": decision, "primary_P_to_A": primary,
           "descriptive_P_to_A": descriptive, "recovered_share_of_F_r_to_P_change": shares,
           "contrasts": contrasts, "success_percent": success, "unmet_in_all_cells": unmet,
           "episodes": {c: len(cells[c][2]) for c in cells},
           "initially_successful_percent": {c: 100.0 * float(np.mean(list(met[c].values()))) for c in cells}}
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(out, indent=1, sort_keys=True))
    print(json.dumps({"decision": decision, "shares": shares, "contrasts": contrasts}, indent=1))


if __name__ == "__main__":
    main()
