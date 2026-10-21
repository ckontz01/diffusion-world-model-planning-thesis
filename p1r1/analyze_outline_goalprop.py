#!/usr/bin/env python3
"""P1R1-OUTLINE-GOALPROP frozen analysis (docs/p1r1/P1R1-OUTLINE-GOALPROP-PROTOCOL.md).

P1R1-GOALPROP's analysis (p1r1.analyze_goalprop), applied unchanged to the chain with the corrected
renderer:
  F    results/p1r1-outline-goalprop/p4 (confirmation starts, rendered dataset goals)
  Mk   results/p1r1-outline-goalprop/gpk (k = 16)
  M24  results/p1r1-outline-goalprop/gp24
  U    results/p1r1-outline-ood/indep (P1R1-OUTLINE-OOD)
Primary family: the change of O1, O2, O4 and S across the motion (Mk - F), distance (M24 - Mk) and
start (U - M24) steps, 12 tests Holm-corrected together; paired steps resample starts once, the
start step resamples the cohorts independently; 100,000 draws, seed 2026102002, two-sided p.
The original chain (P1R1-GOALPROP's data) is recomputed by the same code with the same generator
sequence. Descriptive: the renderer's effect in every cell (corrected minus original, paired by
start), the goal-image source with the corrected renderer (cell F against P1R1-OUTLINE's
dataset-goal episodes), and the reproduction control (results/p1r1-outline-goalprop/native-control).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from p1r1 import spec
from p1r1.analyze import BOOT_SEED, BOOTSTRAP, EQUIVALENCE_MARGIN, load
from p1r1.analyze_goalprop import ARMS, CONTRASTS, cell, draws_paired, draws_unpaired, holm, summarize
from p1r1.analyze_outline import agreement

CHAIN = ["F", "Mk", "M24", "U"]
PAIR_KEYS = ("seeds", "initial_predicate", "episode_id", "start_step", "reference_index", "goal_step")
CHAIN_KEYS = ("seeds", "episode_id", "start_step")


def index(rows: list[dict]) -> dict:
    out = {(r["arm"], r["seed"], r["eval_index"]): r for r in rows}
    if len(out) != len(rows):
        raise RuntimeError("duplicate episodes")
    return out


def pair(rows: list[dict], idx: dict, keys, what: str) -> None:
    for r in rows:
        b = idx.get((r["arm"], r["seed"], r["eval_index"]))
        if b is None or any(b.get(k) != r.get(k) for k in keys):
            raise RuntimeError(f"{what} pairing check failed: {r['arm']} seed {r['seed']} start {r['eval_index']}")


def chain_analysis(cells: dict) -> dict:
    """P1R1-GOALPROP's main() from the contrast values on, with a fresh generator."""
    value = {c: {n: cells[c][0][x] - cells[c][0][y] for n, (x, y) in CONTRASTS.items()} for c in CHAIN}
    rng = np.random.default_rng(BOOT_SEED)
    steps = {("motion" if (i == 0) else "distance" if (src, dst) == ("Mk", "M24") else "start"): (src, dst)
             for i, (src, dst) in enumerate(zip(CHAIN[:-1], CHAIN[1:]))}
    family = {}
    for step, (src, dst) in steps.items():
        for n in CONTRASTS:
            if dst == "U":
                dr = draws_unpaired(value[dst][n], value[src][n], rng)
                point = value[dst][n].mean() - value[src][n].mean()
            else:
                d = value[dst][n] - value[src][n]
                dr, point = draws_paired(d, rng), d.mean()
            family[f"{step}: {n}"] = {**summarize(point, dr), "from": src, "to": dst}
    holm(family)
    arm_change = {}
    for step, (src, dst) in steps.items():
        for arm in ARMS:
            x, y = cells[dst][0][arm], cells[src][0][arm]
            dr = draws_unpaired(x, y, rng) if dst == "U" else draws_paired(x - y, rng)
            arm_change[f"{step}: {arm}"] = summarize(x.mean() - y.mean(), dr)
    decomposition = {n: {"cells": {c: float(value[c][n].mean()) for c in CHAIN},
                         "steps": {s: family[f"{s}: {n}"]["difference_pp"] for s in steps},
                         "total": float(value["U"][n].mean() - value["F"][n].mean())} for n in CONTRASTS}
    return {"chain": CHAIN, "steps": {s: list(v) for s, v in steps.items()},
            "success_percent": {c: {arm: float(cells[c][0][arm].mean()) for arm in ARMS} for c in CHAIN},
            "contrasts": {c: {n: float(value[c][n].mean()) for n in CONTRASTS} for c in CHAIN},
            "step_changes": family, "arm_changes": arm_change, "decomposition": decomposition,
            "episodes": {c: len(cells[c][2]) for c in CHAIN}}


def paired_effects(new: tuple, old: tuple, rng) -> dict:
    """new minus old for every arm and contrast of one cell, paired by start."""
    out = {}
    for arm in ARMS:
        d = new[0][arm] - old[0][arm]
        out[arm] = summarize(d.mean(), draws_paired(d, rng))
    for n, (x, y) in CONTRASTS.items():
        d = (new[0][x] - new[0][y]) - (old[0][x] - old[0][y])
        out[n] = summarize(d.mean(), draws_paired(d, rng))
    return out


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=spec.REMOTE / "results/p1r1-outline-goalprop")
    p.add_argument("--ood-root", type=Path, default=spec.REMOTE / "results/p1r1-outline-ood")
    p.add_argument("--outline-root", type=Path, default=spec.REMOTE / "results/p1r1-outline")
    p.add_argument("--goalprop-root", type=Path, default=spec.REMOTE / "results/p1r1-goalprop")
    p.add_argument("--render-root", type=Path, default=spec.REMOTE / "results/p1r1-render")
    p.add_argument("--original-ood-root", type=Path, default=spec.REMOTE / "results/p1r1-ood")
    p.add_argument("--build", type=Path, default=spec.GOALPROP_ROOT / "BUILD.json")
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    k = json.loads(a.build.read_text())["goal_step_k"]
    if k == 24:
        raise RuntimeError("this analysis expects the four-cell chain of P1R1-GOALPROP (k < 24)")

    f_rows = load(a.root, "p4")
    if any(r.get("goal_source") != "render" for r in f_rows):
        raise RuntimeError("cell F must use the rendered goal")
    rows = {"F": f_rows, "Mk": load(a.root, "gpk"), "M24": load(a.root, "gp24"),
            "U": [r for r in load(a.ood_root, "indep") if r["arm"] in ARMS]}
    for c, rr in rows.items():
        if any(r.get("outline") != "dataset" for r in rr):
            raise RuntimeError(f"cell {c}: an episode did not use the corrected renderer")
        if len(rr) != len(ARMS) * len(spec.SEEDS) * spec.P4_PER_TASK:
            raise RuntimeError(f"cell {c}: {len(rr)} episodes")
    corrected = {c: cell(rr, c) for c, rr in rows.items()}
    original = {"F": cell(load(a.render_root, "p4") + load(a.goalprop_root, "p4"), "F"),
                "Mk": cell(load(a.goalprop_root, "gpk"), "Mk"), "M24": cell(load(a.goalprop_root, "gp24"), "M24"),
                "U": cell(load(a.original_ood_root, "indep"), "U")}
    if any(r.get("goal_source") != "render" or "outline" in r for r in original["F"][2]):
        raise RuntimeError("original cell F must be P1R1-GOALPROP's rendered-goal episodes")
    ref = index(corrected["F"][2])
    for c in ("Mk", "M24"):
        if corrected[c][1] != corrected["F"][1]:
            raise RuntimeError(f"cell {c}: starts differ from F")
        pair(corrected[c][2], ref, CHAIN_KEYS, f"chain {c}")
    for c in CHAIN:
        if corrected[c][1] != original[c][1]:
            raise RuntimeError(f"cell {c}: corrected and original starts differ")
        pair(corrected[c][2], index(original[c][2]), PAIR_KEYS, f"cell {c}")

    res_c, res_o = chain_analysis(corrected), chain_analysis(original)
    readings = {k2: {"corrected": res_c["step_changes"][k2]["reading"], "original": res_o["step_changes"][k2]["reading"]}
                for k2 in res_c["step_changes"]}

    rng = np.random.default_rng(BOOT_SEED)
    renderer = {c: paired_effects(corrected[c], original[c], rng) for c in CHAIN}
    f_dataset = cell([r for r in load(a.outline_root, "p4") if r["arm"] in ARMS], "F with dataset goal frames")
    if any(r.get("outline") != "dataset" or "goal_source" in r for r in f_dataset[2]):
        raise RuntimeError("P1R1-OUTLINE episodes must use the corrected renderer and the dataset goal frame")
    if f_dataset[1] != corrected["F"][1]:
        raise RuntimeError("P1R1-OUTLINE starts differ from cell F")
    pair(corrected["F"][2], index(f_dataset[2]), ("seeds", "initial_predicate", "episode_id", "start_step"), "goal source")
    source = {"rendered_goal_success": {arm: float(corrected["F"][0][arm].mean()) for arm in ARMS},
              "dataset_goal_success": {arm: float(f_dataset[0][arm].mean()) for arm in ARMS},
              "rendered_minus_dataset": paired_effects(corrected["F"], f_dataset, rng)}

    control = load(a.root / "native-control", "gpk")
    if any("outline" in r for r in control):
        raise RuntimeError("the reproduction control must use the original renderer")
    idx_mk = index(original["Mk"][2])
    pair(control, idx_mk, PAIR_KEYS, "control")
    gpus = {c: sorted({r.get("gpu") for r in corrected[c][2]} - {None}) for c in CHAIN}
    result = {
        "study": "P1R1-OUTLINE-GOALPROP", "goal_step_k": k, "corrected": res_c, "original": res_o,
        "readings": readings, "readings_same": sum(v["corrected"] == v["original"] for v in readings.values()),
        "renderer_effect": renderer, "goal_image_source_corrected": source,
        "reproduction_control": {"episodes": len(control), "per_arm": agreement(control, idx_mk),
                                 "gpus": sorted({r.get("gpu") for r in control} - {None})},
        "episode_agreement": {c: agreement(corrected[c][2], index(original[c][2])) for c in ("F", "Mk", "M24")},
        "gpus": {"corrected": gpus, "original_F": sorted({r.get("gpu") for r in original["F"][2]} - {None})},
        "bootstrap": {"draws": BOOTSTRAP, "seed": BOOT_SEED, "unit": "start (3 blocks averaged)"},
        "equivalence_margin_pp": EQUIVALENCE_MARGIN,
    }
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, indent=1, sort_keys=True))
    print(json.dumps({
        "contrasts": {c: {n: round(v, 2) for n, v in d.items()} for c, d in res_c["contrasts"].items()},
        "steps": {k2: {"corrected": round(v["difference_pp"], 2), "ci95": [round(x, 2) for x in v["ci95"]],
                       "reading": v["reading"], "original": round(res_o["step_changes"][k2]["difference_pp"], 2),
                       "original_reading": res_o["step_changes"][k2]["reading"]} for k2, v in res_c["step_changes"].items()},
        "readings_same": result["readings_same"], "control": result["reproduction_control"]}, indent=1))


if __name__ == "__main__":
    main()
