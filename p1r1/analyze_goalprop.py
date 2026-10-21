#!/usr/bin/env python3
"""P1R1-GOALPROP frozen analysis (docs/p1r1/P1R1-GOALPROP-PROTOCOL.md).

Cells (PushT, rendered goal images): F, the confirmation starts with the dataset goal 24 steps
later (results/p1r1-render/p4, plus gauss_k300 in results/p1r1-goalprop/p4); Mk and M24, the same
starts with goals from the P1R1-OOD controller after k and 24 actions (results/p1r1-goalprop/gpk,
gp24); U, the P1R1-OOD episodes (results/p1r1-ood/indep).
Contrasts per cell: O1 vp_k300 - plain_cem, O2 vp_k300 - vp_k1, O4 vp_k300 - gauss_tuned_k300,
S gauss_tuned_k300 - gauss_k300. Primary family: each contrast's change across the motion
(Mk - F), distance (M24 - Mk) and start (U - M24) steps, Holm-corrected together; F, Mk and M24
share starts and streams, so those steps are paired; the start step resamples the cohorts
independently. Blocks averaged within start, 100,000 draws, seed 2026102002, two-sided
p = 2 min(P(draw <= 0), P(draw >= 0)).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from p1r1 import spec
from p1r1.analyze import BOOT_SEED, BOOTSTRAP, EQUIVALENCE_MARGIN, load, table

CONTRASTS = {"O1": ("vp_k300", "plain_cem"), "O2": ("vp_k300", "vp_k1"),
             "O4": ("vp_k300", "gauss_tuned_k300"), "S": ("gauss_tuned_k300", "gauss_k300")}
ARMS = spec.GOALPROP_ARMS


def cell(rows, name):
    rows = [r for r in rows if r["task"] == "pusht" and r["arm"] in ARMS]
    if sorted({r["arm"] for r in rows}) != sorted(ARMS):
        raise RuntimeError(f"cell {name}: arms differ: {sorted({r['arm'] for r in rows})}")
    tab, starts = table(rows)
    order = starts[(ARMS[0], "pusht")]
    if any(starts[(a, "pusht")] != order for a in ARMS):
        raise RuntimeError(f"cell {name}: arms not on identical starts")
    return {a: tab[a]["pusht"].mean(axis=1) * 100.0 for a in ARMS}, order, rows


def draws_paired(d: np.ndarray, rng) -> np.ndarray:
    out = np.empty(BOOTSTRAP)
    for s in range(0, BOOTSTRAP, 10_000):
        n = min(10_000, BOOTSTRAP - s)
        out[s:s + n] = d[rng.integers(0, len(d), size=(n, len(d)))].mean(axis=1)
    return out


def draws_unpaired(a: np.ndarray, b: np.ndarray, rng) -> np.ndarray:
    out = np.empty(BOOTSTRAP)
    for s in range(0, BOOTSTRAP, 10_000):
        n = min(10_000, BOOTSTRAP - s)
        out[s:s + n] = (a[rng.integers(0, len(a), size=(n, len(a)))].mean(axis=1)
                        - b[rng.integers(0, len(b), size=(n, len(b)))].mean(axis=1))
    return out


def summarize(point: float, draws: np.ndarray) -> dict:
    q = lambda p: float(np.percentile(draws, p))
    lo = (np.sum(draws <= 0) + 1) / (BOOTSTRAP + 1)
    hi = (np.sum(draws >= 0) + 1) / (BOOTSTRAP + 1)
    return {"difference_pp": float(point), "ci95": [q(2.5), q(97.5)], "ci90": [q(5), q(95)],
            "bootstrap_p_two_sided": float(min(1.0, 2 * min(lo, hi)))}


def holm(family: dict) -> None:
    order = sorted(family, key=lambda k: family[k]["bootstrap_p_two_sided"])
    stop = False
    for i, k in enumerate(order):
        c = family[k]
        c["holm_threshold"] = 0.05 / (len(order) - i)
        c["significant_after_holm"] = (not stop) and c["bootstrap_p_two_sided"] <= c["holm_threshold"]
        stop = stop or not c["significant_after_holm"]
        lo, hi = c["ci90"]
        c["reading"] = (("positive" if c["difference_pp"] > 0 else "negative") if c["significant_after_holm"] else
                        "practically_equivalent" if -EQUIVALENCE_MARGIN < lo and hi < EQUIVALENCE_MARGIN else
                        "inconclusive")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--goalprop-root", type=Path, default=spec.REMOTE / "results/p1r1-goalprop")
    p.add_argument("--render-root", type=Path, default=spec.REMOTE / "results/p1r1-render")
    p.add_argument("--ood-root", type=Path, default=spec.REMOTE / "results/p1r1-ood")
    p.add_argument("--build", type=Path, default=spec.GOALPROP_ROOT / "BUILD.json")
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    k = json.loads(a.build.read_text())["goal_step_k"]
    f_rows = load(a.render_root, "p4") + load(a.goalprop_root, "p4")
    if any(r.get("goal_source") != "render" for r in f_rows if r["arm"] in ARMS):
        raise RuntimeError("cell F must use the rendered goal")
    cells = {"F": cell(f_rows, "F"), "M24": cell(load(a.goalprop_root, "gp24"), "M24"),
             "U": cell(load(a.ood_root, "indep"), "U")}
    if k != 24:
        cells["Mk"] = cell(load(a.goalprop_root, "gpk"), "Mk")
    chain = ["F", "Mk", "M24", "U"] if k != 24 else ["F", "M24", "U"]
    # F, Mk and M24 share starts and streams: check every pair of episodes.
    paired = [c for c in chain if c != "U"]
    ref = {(r["arm"], r["seed"], r["eval_index"]): r for r in cells["F"][2]}
    for c in paired[1:]:
        if cells[c][1] != cells["F"][1]:
            raise RuntimeError(f"cell {c}: starts differ from F")
        for r in cells[c][2]:
            b = ref.get((r["arm"], r["seed"], r["eval_index"]))
            if b is None or b["seeds"] != r["seeds"] or b["episode_id"] != r["episode_id"] or b["start_step"] != r["start_step"]:
                raise RuntimeError(f"pairing check failed in {c}: {r['arm']} {r['seed']} {r['eval_index']}")
    value = {c: {n: cells[c][0][x] - cells[c][0][y] for n, (x, y) in CONTRASTS.items()} for c in chain}
    rng = np.random.default_rng(BOOT_SEED)
    steps = {("motion" if (i == 0) else "distance" if (src, dst) == ("Mk", "M24") else "start"): (src, dst)
             for i, (src, dst) in enumerate(zip(chain[:-1], chain[1:]))}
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
    decomposition = {n: {"cells": {c: float(value[c][n].mean()) for c in chain},
                         "steps": {s: family[f"{s}: {n}"]["difference_pp"] for s in steps},
                         "total": float(value["U"][n].mean() - value["F"][n].mean())} for n in CONTRASTS}
    result = {"study": "P1R1-GOALPROP", "goal_step_k": k, "chain": chain, "steps": {s: list(v) for s, v in steps.items()},
              "success_percent": {c: {arm: float(cells[c][0][arm].mean()) for arm in ARMS} for c in chain},
              "contrasts": {c: {n: float(value[c][n].mean()) for n in CONTRASTS} for c in chain},
              "step_changes": family, "arm_changes": arm_change, "decomposition": decomposition,
              "episodes": {c: len(cells[c][2]) for c in chain},
              "bootstrap": {"draws": BOOTSTRAP, "seed": BOOT_SEED, "unit": "start (3 blocks averaged)"},
              "equivalence_margin_pp": EQUIVALENCE_MARGIN}
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, indent=1, sort_keys=True))
    print(json.dumps({"k": k, "contrasts": result["contrasts"],
                      "steps": {n: {kk: v[kk] for kk in ("difference_pp", "ci95", "reading")} for n, v in family.items()}},
                     indent=1))


if __name__ == "__main__":
    main()
