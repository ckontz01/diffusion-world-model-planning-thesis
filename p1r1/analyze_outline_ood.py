#!/usr/bin/env python3
"""P1R1-OUTLINE-OOD frozen analysis (docs/p1r1/P1R1-OUTLINE-OOD-PROTOCOL.md).

Data, all PushT:
  U_c  the unfamiliar cohort (P1R1-OOD references) with the corrected renderer, six arms
       (results/p1r1-outline-ood/indep);
  U_o  the same references, arms, blocks and streams with the original renderer (results/p1r1-ood/indep);
  F_c  the confirmation starts with the corrected renderer: five arms from P1R1-OUTLINE
       (results/p1r1-outline/p4) and vp_cem from this study (results/p1r1-outline-ood/p4);
  F_o  the confirmation starts with the original renderer (results/p1r1/p4, results/p1r1-refine/p4).
Estimator: P1R1-OOD's (p1r1.analyze_ood): blocks averaged within start, 100,000 bootstrap draws over
starts, fixed seed, two-sided p = 2 min(P(draw <= 0), P(draw >= 0)).
  Primary, P1R1-OOD's family (Holm across four) on U_c: O1 vp_k300 - plain_cem, O2 vp_k300 - vp_k1,
  O3 vp_cem - vp_k300, O4 vp_k300 - gauss_tuned_k300. Readings as in P1R1-OOD.
  Secondary: S gauss_tuned_k300 - gauss_k300 on U_c; the shift of O1 to O4 and S from F_c to U_c
  (cohorts resampled independently); each arm's success change from F_c to U_c.
  Descriptive: the renderer's effect on the unfamiliar cohort (U_c minus U_o, paired by reference)
  for each arm and contrast, the same for vp_cem on the familiar starts, the original values,
  validity, episode agreement, and the reproduction control (original renderer rerun,
  results/p1r1-outline-ood/native-control).
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from p1r1 import spec
from p1r1.analyze import BOOT_SEED, BOOTSTRAP, EQUIVALENCE_MARGIN, load, table, validity
from p1r1.analyze_ood import PRIMARY, shift, two_sided
from p1r1.analyze_outline import agreement
from p1r1.analyze_refine import refinement_diagnostics
from p1r1.analyze_render import holm
from p1r1.analyze_render import two_sided as paired

T = "pusht"
ARMS = ("vp_k1", "vp_k300", "gauss_k300", "gauss_tuned_k300", "plain_cem", "vp_cem")
CONTRASTS = PRIMARY + [("gauss_tuned_k300", "gauss_k300")]
LABELS = dict(zip([f"{x} - {y}" for x, y in CONTRASTS], ("O1", "O2", "O3", "O4", "S")))
PAIR_KEYS = ("seeds", "initial_predicate", "episode_id", "start_step", "reference_index")


def index(rows: list[dict]) -> dict:
    out = {(r["arm"], r["seed"], r["eval_index"]): r for r in rows}
    if len(out) != len(rows):
        raise RuntimeError("duplicate episodes")
    return out


def pair(rows: list[dict], idx: dict, what: str) -> None:
    for r in rows:
        b = idx.get((r["arm"], r["seed"], r["eval_index"]))
        if b is None or any(b.get(k) != r.get(k) for k in PAIR_KEYS):
            raise RuntimeError(f"{what} pairing check failed: {r['arm']} seed {r['seed']} start {r['eval_index']}")


def grid(rows: list[dict], arms, what: str) -> tuple[dict, dict]:
    if sorted({r["arm"] for r in rows}) != sorted(arms) or {r["task"] for r in rows} != {T}:
        raise RuntimeError(f"unexpected arms or tasks in {what}")
    if len(rows) != len(arms) * len(spec.SEEDS) * spec.P4_PER_TASK:
        raise RuntimeError(f"{what} grid incomplete: {len(rows)} episodes")
    tab, starts = table(rows)
    if len({tuple(starts[(arm, T)]) for arm in arms}) != 1:
        raise RuntimeError(f"arms not paired on identical starts in {what}")
    return tab, starts


def rate_change(tab_u: dict, tab_f: dict, arm: str) -> dict:
    """P1R1-OOD's success-rate change between the two goal sources (cohorts resampled independently)."""
    o, i = tab_u[arm][T].mean(axis=1) * 100, tab_f[arm][T].mean(axis=1) * 100
    rng = np.random.default_rng(BOOT_SEED)
    draws = np.array([o[rng.integers(0, len(o), len(o))].mean() - i[rng.integers(0, len(i), len(i))].mean()
                      for _ in range(20_000)])
    return {"unfamiliar": float(o.mean()), "familiar": float(i.mean()), "change_pp": float(o.mean() - i.mean()),
            "ci95": [float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5))]}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=spec.REMOTE / "results/p1r1-outline-ood")
    p.add_argument("--outline-root", type=Path, default=spec.REMOTE / "results/p1r1-outline")
    p.add_argument("--ood-root", type=Path, default=spec.REMOTE / "results/p1r1-ood")
    p.add_argument("--p4-root", type=Path, default=spec.REMOTE / "results/p1r1")
    p.add_argument("--refine-root", type=Path, default=spec.REMOTE / "results/p1r1-refine")
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()

    uc = load(a.root, "indep")
    if any(r.get("outline") != "dataset" or r.get("reference_index") is None for r in uc):
        raise RuntimeError("an unfamiliar episode did not use the corrected renderer on a reference")
    uo = [r for r in load(a.ood_root, "indep") if r["task"] == T and r["arm"] in ARMS]
    fc_new = load(a.root, "p4")
    if {r["arm"] for r in fc_new} != {"vp_cem"} or any(r.get("outline") != "dataset" or "goal_source" in r for r in fc_new):
        raise RuntimeError("the familiar episodes of this study must be vp_cem with the corrected renderer")
    fc_outline = [r for r in load(a.outline_root, "p4") if r["arm"] in ARMS]
    if any(r.get("outline") != "dataset" for r in fc_outline):
        raise RuntimeError("P1R1-OUTLINE episode without the corrected renderer")
    fc = fc_outline + fc_new
    fo = [r for r in load(a.p4_root, "p4") + load(a.refine_root, "p4") if r["task"] == T and r["arm"] in ARMS]

    tab_uc, starts_uc = grid(uc, ARMS, "U_c")
    tab_uo, starts_uo = grid(uo, ARMS, "U_o")
    tab_fc, starts_fc = grid(fc, ARMS, "F_c")
    tab_fo, starts_fo = grid(fo, ARMS, "F_o")
    idx_uo, idx_fo = index(uo), index(fo)
    pair(uc, idx_uo, "unfamiliar")
    pair(fc, idx_fo, "familiar")
    if starts_uc[("vp_k300", T)] != starts_uo[("vp_k300", T)] or starts_fc[("vp_k300", T)] != starts_fo[("vp_k300", T)]:
        raise RuntimeError("corrected and original grids differ")

    tabs = {"unfamiliar_corrected": tab_uc, "unfamiliar_original": tab_uo,
            "familiar_corrected": tab_fc, "familiar_original": tab_fo}
    rates = {arm: {name: float(tab[arm][T].mean() * 100) for name, tab in tabs.items()} for arm in ARMS}
    contrasts = {}
    for x, y in CONTRASTS:
        k = f"{x} - {y}"
        contrasts[k] = dict({name: two_sided(x, y, tab) for name, tab in tabs.items()}, label=LABELS[k])
    primary = {f"{x} - {y}": contrasts[f"{x} - {y}"]["unfamiliar_corrected"] for x, y in PRIMARY}
    holm(primary)  # two-sided Holm across four with P1R1-OOD's readings
    original_primary = {f"{x} - {y}": dict(contrasts[f"{x} - {y}"]["unfamiliar_original"]) for x, y in PRIMARY}
    holm(original_primary)  # reproduces P1R1-OOD's readings, for the comparison
    shifts = {f"{x} - {y}": {"corrected": shift(tab_uc, tab_fc, x, y), "original": shift(tab_uo, tab_fo, x, y),
                             "label": LABELS[f"{x} - {y}"]} for x, y in CONTRASTS}
    rate_changes = {arm: {"corrected": rate_change(tab_uc, tab_fc, arm), "original": rate_change(tab_uo, tab_fo, arm)}
                    for arm in ARMS}
    renderer_effect = {
        "unfamiliar_arms": {arm: paired(tab_uc[arm], tab_uo[arm]) for arm in ARMS},
        "unfamiliar_contrasts": {f"{x} - {y}": paired({T: tab_uc[x][T] - tab_uc[y][T]}, {T: tab_uo[x][T] - tab_uo[y][T]})
                                 for x, y in CONTRASTS},
        "familiar_vp_cem": paired(tab_fc["vp_cem"], tab_fo["vp_cem"]),
    }
    control = load(a.root / "native-control", "indep")
    if any("outline" in r for r in control):
        raise RuntimeError("the reproduction control must use the original renderer")
    pair(control, idx_uo, "control")
    timing = defaultdict(list)
    for r in uc:
        timing[r["arm"]].extend(r["decision_seconds"])
    result = {
        "study": "P1R1-OUTLINE-OOD", "task": T, "arms": list(ARMS),
        "episodes": {"unfamiliar_corrected": len(uc), "familiar_corrected_new": len(fc_new), "control": len(control)},
        "starts": {"unfamiliar": len(starts_uc[("vp_k300", T)]), "familiar": len(starts_fc[("vp_k300", T)])},
        "success_percent": rates, "contrasts": contrasts, "primary_readings": {
            k: {"corrected": primary[k]["reading"], "original": original_primary[k]["reading"],
                "label": LABELS[k]} for k in primary},
        "shift_contrasts": shifts, "success_rate_change": rate_changes, "renderer_effect": renderer_effect,
        "validity": {"unfamiliar_corrected": validity(uc), "familiar_vp_cem_corrected": validity(fc_new)},
        "episode_agreement": {"unfamiliar": agreement(uc, idx_uo), "familiar_vp_cem": agreement(fc_new, idx_fo)},
        "reproduction_control": {"episodes": len(control), "per_arm": agreement(control, idx_uo),
                                 "gpus": sorted({r.get("gpu") for r in control} - {None})},
        "gpus": {"unfamiliar_corrected": sorted({r.get("gpu") for r in uc} - {None}),
                 "unfamiliar_original": sorted({r.get("gpu") for r in uo} - {None}),
                 "familiar_vp_cem_corrected": sorted({r.get("gpu") for r in fc_new} - {None})},
        "median_decision_seconds_unfamiliar_corrected": {arm: float(np.median(v)) for arm, v in timing.items()},
        "refinement_diagnostics": {"unfamiliar_corrected": refinement_diagnostics(uc),
                                   "familiar_corrected": refinement_diagnostics(fc_new)},
        "bootstrap": {"draws": BOOTSTRAP, "seed": BOOT_SEED, "unit": "start (3 blocks averaged)"},
        "equivalence_margin_pp": EQUIVALENCE_MARGIN,
    }
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, indent=1, sort_keys=True))
    print(json.dumps({
        "rates": {arm: {k: round(v, 2) for k, v in r.items()} for arm, r in rates.items()},
        "primary": {k: {"label": LABELS[k], "corrected": round(c["difference_pp"], 2), "ci95": [round(x, 2) for x in c["ci95"]],
                        "reading": c["reading"], "original_reading": original_primary[k]["reading"]} for k, c in primary.items()},
        "shifts": {k: {"label": v["label"], "corrected": round(v["corrected"]["shift_pp"], 2),
                       "ci95": [round(x, 2) for x in v["corrected"]["ci95"]], "original": round(v["original"]["shift_pp"], 2)}
                   for k, v in shifts.items()},
        "control": result["reproduction_control"]}, indent=1))


if __name__ == "__main__":
    main()
