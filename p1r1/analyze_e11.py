#!/usr/bin/env python3
"""P1R1-E11 frozen analysis (docs/p1r1/P1R1-E11-PROTOCOL.md).

New arms (results/p1r1-e11, and results/p1r1-e11-fd for the familiar PushT cell with dataset goal frames): gmm_k300 (the
confirmation study's mixture, M = 8, unit temperature), gmm_cal_k300 (the mixture as P1R1-CONTROLS C2 calibrated it) and
vp_w100_k300 (diffusion at guidance 1.0), on the cells of earlier studies (spec.E11_CELLS). The comparison arms come from
those studies' roots, each arm from the first listed root that holds it; every new episode must carry the same seeds,
start and goal as the comparison episodes of its cell.

Estimator: P1R1's (the three blocks averaged within each start; 100,000 bootstrap draws over starts, seed 2026102002).
A pooled contrast weights the six unfamiliar PushT sets equally and resamples starts within each set.

Primary family, two-sided, Holm across five, contrasts pooled over the six unfamiliar PushT sets (M16, M24, U, P20,
StackT, Antigoal) unless stated: A1 vp_k300 - gmm_k300; A2 vp_k300 - gmm_cal_k300; B1 gmm_cal_k300 - gmm_k300;
B2 vp_k300 - vp_w100_k300; B3 vp_k300 - vp_w100_k300 on familiar Reacher goals.
Secondary family, two-sided, Holm across twelve: A1 and A2 on each of the six sets.
Readings: positive or negative if significant after Holm; practically equivalent if the 90% interval lies inside
+-2 points; inconclusive otherwise. Decisions as in the protocol; everything else is descriptive.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from p1r1 import spec
from p1r1.analyze import BOOT_SEED, BOOTSTRAP, EQUIVALENCE_MARGIN, load, table
from p1r1.analyze_goalprop import draws_paired, holm, summarize

UNFAMILIAR = ("pusht_M16", "pusht_M24", "pusht_U", "pusht_P20", "pusht_StackT", "pusht_Antigoal")
RANKED = ("vp_k300", "vp_w100_k300", "gauss_k300", "gauss_tuned_k300", "gmm_k300", "gmm_cal_k300")
PAIR_KEYS = ("seeds", "initial_predicate", "episode_id", "start_step", "goal_step", "reference_index")
CEILING = 97.0  # a contrast whose better arm succeeds this often can show a drop but hardly a gain


def cell_rows(name: str, results: Path, e11_roots: dict) -> tuple[list[dict], list[dict]]:
    key, cohort, task, goal_source, outline, new_arms, base_roots = spec.E11_CELLS[name]
    new = [r for r in load(e11_roots[key], cohort) if r["task"] == task]
    if {r["arm"] for r in new} != set(new_arms):
        raise RuntimeError(f"{name}: new arms {sorted({r['arm'] for r in new})}, expected {sorted(new_arms)}")
    base, taken = [], set(new_arms)
    for root in base_roots:
        rows = [r for r in load(results / root, cohort) if r["task"] == task and r["arm"] not in taken]
        base += rows
        taken |= {r["arm"] for r in rows}
    for r in new + base:
        if task == "pusht" and r.get("outline") != "dataset":
            raise RuntimeError(f"{name}: every PushT episode must use the corrected renderer ({r['arm']})")
        if task != "pusht" and r.get("outline", "native") != "native":
            raise RuntimeError(f"{name}: {task} episodes have no outline correction")
        if r.get("goal_source", "dataset") != goal_source:
            raise RuntimeError(f"{name}: goal source {r.get('goal_source')} for {r['arm']}, expected {goal_source}")
        if r.get("world_model", "lewm") != "lewm" or r.get("cube_reset", "native") != "native":
            raise RuntimeError(f"{name}: world model or reset differ ({r['arm']})")
    ref = {}
    for r in base:
        ref.setdefault((r["seed"], r["eval_index"]), r)
    for r in new:
        b = ref.get((r["seed"], r["eval_index"]))
        if b is None or any(k in b and b[k] != r.get(k) for k in PAIR_KEYS):  # older records lack some keys
            raise RuntimeError(f"{name}: pairing check failed for {r['arm']} seed {r['seed']} start {r['eval_index']}")
    return new, base


def cell_table(name: str, rows: list[dict]) -> tuple[dict, int]:
    task = spec.E11_CELLS[name][2]
    tab, starts = table(rows)
    arms = sorted(tab)
    order = starts[(arms[0], task)]
    for arm in arms:
        if starts[(arm, task)] != order or tab[arm][task].shape[1] != len(spec.SEEDS):
            raise RuntimeError(f"{name}: {arm} not on the cell's starts and three blocks")
    return {arm: tab[arm][task].mean(axis=1) * 100.0 for arm in arms}, len(order)


def draws_pooled(ds: list[np.ndarray], rng) -> np.ndarray:
    out = np.empty(BOOTSTRAP)
    for s in range(0, BOOTSTRAP, 10_000):
        n = min(10_000, BOOTSTRAP - s)
        acc = np.zeros(n)
        for d in ds:
            acc += d[rng.integers(0, len(d), size=(n, len(d)))].mean(axis=1)
        out[s:s + n] = acc / len(ds)
    return out


def contrast(v: dict, x: str, y: str, rng) -> dict:
    d = v[x] - v[y]
    out = summarize(d.mean(), draws_paired(d, rng))
    best = max(v[x].mean(), v[y].mean())
    return {**out, "treatment": x, "control": y, "ceiling": bool(best >= CEILING)}


def pooled(values: dict, cells, x: str, y: str, rng) -> dict:
    ds = [values[c][x] - values[c][y] for c in cells]
    point = float(np.mean([d.mean() for d in ds]))
    return {**summarize(point, draws_pooled(ds, rng)), "treatment": x, "control": y, "cells": list(cells)}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--results", type=Path, default=spec.REMOTE / "results", help="parent of the earlier studies' roots")
    p.add_argument("--root", type=Path, default=spec.E11_ROOT)
    p.add_argument("--fd-root", type=Path, default=spec.E11_FD_ROOT)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    roots = {"main": a.root, "fd": a.fd_root}
    values, starts, episodes, validity, gpus = {}, {}, {}, {}, set()
    for name in spec.E11_CELLS:
        new, base = cell_rows(name, a.results, roots)
        values[name], starts[name] = cell_table(name, new + base)
        episodes[name] = len(new)
        gpus |= {r.get("gpu") for r in new} - {None}
        validity[name] = {arm: {"boundary_fraction_max": max(r["boundary_fraction_max"] for r in new if r["arm"] == arm),
                                "diversity_min": min(r["diversity_min"] for r in new if r["arm"] == arm),
                                "valid": (max(r["boundary_fraction_max"] for r in new if r["arm"] == arm) < 0.25
                                          and min(r["diversity_min"] for r in new if r["arm"] == arm) > 0)}
                          for arm in spec.E11_CELLS[name][5]}
    rng = np.random.default_rng(BOOT_SEED)
    primary = {"A1 diffusion - untuned mixture, unfamiliar PushT (pooled)": pooled(values, UNFAMILIAR, "vp_k300", "gmm_k300", rng),
               "A2 diffusion - calibrated mixture, unfamiliar PushT (pooled)": pooled(values, UNFAMILIAR, "vp_k300", "gmm_cal_k300", rng),
               "B1 mixture calibration, unfamiliar PushT (pooled)": pooled(values, UNFAMILIAR, "gmm_cal_k300", "gmm_k300", rng),
               "B2 guidance 1.0 to 1.5, unfamiliar PushT (pooled)": pooled(values, UNFAMILIAR, "vp_k300", "vp_w100_k300", rng),
               "B3 guidance 1.0 to 1.5, familiar Reacher": contrast(values["reacher_F"], "vp_k300", "vp_w100_k300", rng)}
    holm(primary)
    a1, a2, b1, b2, b3 = (v["reading"] for v in primary.values())
    secondary = {}
    for c in UNFAMILIAR:
        for m in ("gmm_k300", "gmm_cal_k300"):
            secondary[f"{c}: vp_k300 - {m}"] = contrast(values[c], "vp_k300", m, rng)
    holm(secondary)
    count = {m: sum(secondary[f"{c}: vp_k300 - {m}"]["reading"] == "positive" for c in UNFAMILIAR)
             for m in ("gmm_k300", "gmm_cal_k300")}
    decisions = {
        "model_class": ("diffusion_leads_both_mixtures" if (a1, a2) == ("positive", "positive") else
                        "a_mixture_matches_or_leads_diffusion" if {a1, a2} & {"practically_equivalent", "negative"} else
                        "mixed"),
        "diffusion_leads_both_mixtures_on_every_set": min(count.values()) == len(UNFAMILIAR),
        "sets_where_diffusion_leads": count,
        "mixture_calibration": {"negative": "backfires", "positive": "helps"}.get(b1, "no_clear_change"),
        "guidance": ("temperature_like" if (b2, b3) == ("negative", "positive") else
                     "not_temperature_like" if "positive" == b2 or "negative" == b3 else
                     "partly_temperature_like" if b2 == "negative" or b3 == "positive" else "inconclusive"),
    }
    # Descriptive: each step and contrast in every cell where both arms exist; the pooled model-class contrasts.
    pairs = [("vp_k300", "gmm_k300"), ("vp_k300", "gmm_cal_k300"), ("gmm_cal_k300", "gmm_k300"),
             ("vp_k300", "vp_w100_k300"), ("gauss_tuned_k300", "gauss_k300"), ("vp_k300", "gauss_k300"),
             ("vp_k300", "gauss_tuned_k300"), ("vp_w100_k300", "gauss_k300"), ("gmm_k300", "gauss_k300"),
             ("vp_w050_k300", "vp_k300"), ("vp_w300_k300", "vp_k300"), ("gauss_t100_k300", "gauss_tuned_k300"),
             ("gauss_t010_k300", "gauss_tuned_k300")]
    descriptive = {c: {f"{x} - {y}": contrast(values[c], x, y, rng) for x, y in pairs if x in values[c] and y in values[c]}
                   for c in spec.E11_CELLS}
    pooled_desc = {f"{x} - {y}": pooled(values, UNFAMILIAR, x, y, rng)
                   for x, y in (("vp_k300", "gmm_k300"), ("vp_k300", "gmm_cal_k300"), ("gauss_tuned_k300", "gauss_k300"),
                                ("vp_k300", "gauss_k300"))}
    best = {c: max((arm for arm in RANKED if arm in values[c]), key=lambda arm: values[c][arm].mean()) for c in values}
    result = {"study": "P1R1-E11", "cells": {c: list(spec.E11_CELLS[c][1:5]) for c in spec.E11_CELLS},
              "success_percent": {c: {arm: float(v.mean()) for arm, v in values[c].items()} for c in values},
              "starts": starts, "episodes_new": episodes, "episodes_new_total": int(sum(episodes.values())),
              "primary": primary, "secondary_per_set": secondary, "decisions": decisions,
              "descriptive": descriptive, "descriptive_pooled_unfamiliar_pusht": pooled_desc,
              "best_ranked_proposer": best, "validity_new_arms": validity, "gpus_new": sorted(gpus),
              "bootstrap": {"draws": BOOTSTRAP, "seed": BOOT_SEED, "unit": "start (3 blocks averaged)",
                            "pooled": "six unfamiliar PushT sets weighted equally, starts resampled within set"},
              "equivalence_margin_pp": EQUIVALENCE_MARGIN, "ceiling_percent": CEILING}
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, indent=1, sort_keys=True))
    print(json.dumps({"decisions": decisions,
                      "primary": {k: (round(v["difference_pp"], 2), [round(x, 2) for x in v["ci95"]], v["reading"])
                                  for k, v in primary.items()},
                      "secondary": {k: (round(v["difference_pp"], 2), v["reading"]) for k, v in secondary.items()},
                      "best": best}, indent=1))


if __name__ == "__main__":
    main()
