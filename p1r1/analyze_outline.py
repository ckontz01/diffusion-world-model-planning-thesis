#!/usr/bin/env python3
"""P1R1-OUTLINE step 2 frozen analysis (docs/p1r1/P1R1-OUTLINE-PROTOCOL.md).

Data: the PushT confirmation-cohort episodes rerun with the target outline drawn where the dataset
frames show it (results/p1r1-outline/p4), the confirmation episodes (results/p1r1/p4), and the
reproduction control, the original renderer rerun on the confirmation cohort's GPU model
(results/p1r1-outline/native-control/p4).
Estimator: P1R1's (p1r1.analyze.boot_contrast) with one task: blocks averaged within start,
100,000 bootstrap draws over starts, fixed seed; two-sided p = 2 min(P(draw <= 0), P(draw >= 0)).
  Primary, Holm over six: corrected minus original value of H1 to H4, L1 and L2, paired by start.
  Reading: "positive"/"negative" when significant after Holm; otherwise "practically_equivalent" if
  the 90% interval lies inside (-2, +2) points; otherwise "inconclusive".
  Descriptive: each arm's success with both renderers and its paired change; the PushT contrasts
  with the corrected renderer; the confirmation cohort's equal-task analysis with the corrected
  PushT episodes in place of the original ones (P1R1's rule); the reproduction control.
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

from p1r1 import analyze, spec
from p1r1.analyze import BOOT_SEED, BOOTSTRAP, EQUIVALENCE_MARGIN, boot_contrast, load, table
from p1r1.analyze_render import holm, two_sided

T = "pusht"
PRIMARY = [("vp_k300", "gauss_k300"), ("vp_k300", "gauss_tuned_k300"), ("vp_k300", "gmm_k300"),
           ("vp_k300", "vp_k1"), ("vp_k300", "plain_cem"), ("vp_k300", "acid_cem")]
LABELS = dict(zip(PRIMARY, ("H1", "H2", "H3", "H4", "L1", "L2")))
FINGERPRINT = ("success", "reason", "actions", "decisions", "boundary_fraction_max", "diversity_min")


def pair(rows: list[dict], index: dict, what: str) -> None:
    for r in rows:
        b = index.get((r["arm"], r["seed"], r["eval_index"]))
        if (b is None or b["seeds"] != r["seeds"] or b["initial_predicate"] != r["initial_predicate"]
                or b["episode_id"] != r["episode_id"] or b["start_step"] != r["start_step"]):
            raise RuntimeError(f"{what} pairing check failed: {r['arm']} seed {r['seed']} start {r['eval_index']}")


def agreement(rows: list[dict], index: dict) -> dict:
    out = defaultdict(lambda: defaultdict(int))
    for r in rows:
        b = index[(r["arm"], r["seed"], r["eval_index"])]
        o = out[r["arm"]]
        o["episodes"] += 1
        o["same_success"] += int(r["success"] == b["success"])
        o["same_fingerprint"] += int(all(r.get(k) == b.get(k) for k in FINGERPRINT))
        o["success_rerun"] += int(r["success"])
        o["success_confirmation"] += int(b["success"])
    return {arm: dict(v) for arm, v in sorted(out.items())}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--outline-root", type=Path, default=spec.REMOTE / "results/p1r1-outline")
    p.add_argument("--p4-root", type=Path, default=spec.REMOTE / "results/p1r1")
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    arms = sorted(spec.P4_ARMS)
    corrected = load(a.outline_root, "p4")
    if sorted({r["arm"] for r in corrected}) != arms or {r["task"] for r in corrected} != {T}:
        raise RuntimeError("unexpected arms or tasks in the outline output")
    if any(r.get("outline") != "dataset" or "goal_source" in r for r in corrected):
        raise RuntimeError("an episode did not use the corrected renderer with the dataset goal frame")
    p4 = load(a.p4_root, "p4")
    base = [r for r in p4 if r["task"] == T]
    index = {(r["arm"], r["seed"], r["eval_index"]): r for r in base}
    if len(index) != len(base) or len(corrected) != len(base) or len(base) != len(arms) * len(spec.SEEDS) * spec.P4_PER_TASK:
        raise RuntimeError("outline and confirmation grids differ")
    pair(corrected, index, "outline")
    tab_c, starts_c = table(corrected)
    tab_o, starts_o = table(base)
    if any(starts_c[(arm, T)] != starts_o[(arm, T)] for arm in arms):
        raise RuntimeError("arms not paired on identical starts")

    rates = {arm: {"corrected": float(tab_c[arm][T].mean() * 100), "original": float(tab_o[arm][T].mean() * 100)}
             for arm in arms}
    effects = {arm: two_sided(tab_c[arm], tab_o[arm]) for arm in arms}  # descriptive, no correction
    contrasts, changes = {}, {}
    for x, y in PRIMARY:
        k = f"{x} - {y}"
        contrasts[k] = {"label": LABELS[(x, y)], "corrected": two_sided(tab_c[x], tab_c[y]),
                        "original": two_sided(tab_o[x], tab_o[y])}
        changes[k] = dict(two_sided({T: tab_c[x][T] - tab_c[y][T]}, {T: tab_o[x][T] - tab_o[y][T]}), label=LABELS[(x, y)])
    holm(changes)
    secondary = {f"{x} - {y}": {"corrected": two_sided(tab_c[x], tab_c[y]), "original": two_sided(tab_o[x], tab_o[y])}
                 for x, y in analyze.SECONDARY if (x, y) not in LABELS}

    # The confirmation cohort's equal-task analysis with the corrected PushT episodes.
    tasks = list(spec.TASKS)
    equal = {}
    for name, rows in (("corrected", [r for r in p4 if r["task"] != T] + corrected), ("original", p4)):
        tab, starts = table(rows)
        primary = {f"{x} - {y}": boot_contrast(tab[x], tab[y], tasks) for x, y in analyze.PRIMARY}
        analyze.holm(primary)
        for c in primary.values():
            lo, hi = c["ci90"]
            c["reading"] = ("superior" if c["superior_after_holm"] else
                            "practically_equivalent" if -EQUIVALENCE_MARGIN < lo and hi < EQUIVALENCE_MARGIN else
                            "inconclusive")
        equal[name] = {
            "success_percent": {arm: float(sum(tab[arm][t].mean() for t in tasks) / len(tasks) * 100) for arm in arms},
            "primary": primary,
            "secondary": {f"{x} - {y}": boot_contrast(tab[x], tab[y], tasks) for x, y in analyze.SECONDARY},
        }

    valid = analyze.validity(corrected)
    control_rows = load(a.outline_root / "native-control", "p4")
    if any("outline" in r or "goal_source" in r for r in control_rows):
        raise RuntimeError("the reproduction control must use the original renderer and the dataset goal")
    pair(control_rows, index, "control")
    result = {
        "study": "P1R1-OUTLINE", "cohort": "p4", "task": T, "episodes": len(corrected),
        "starts": len(starts_c[(arms[0], T)]), "success_percent": rates, "success_change": effects,
        "contrasts": contrasts, "contrast_change": changes, "secondary_contrasts": secondary,
        "equal_task": equal, "validity": valid,
        "proposal_validity_passed_everywhere": all(s["passed"] for d in valid.values() for t in d.values() for s in t.values()),
        "episode_agreement_with_confirmation": agreement(corrected, index),
        "reproduction_control": {"episodes": len(control_rows), "per_arm": agreement(control_rows, index),
                                 "gpus": sorted({r.get("gpu") for r in control_rows} - {None})},
        "gpus": {"corrected": sorted({r.get("gpu") for r in corrected} - {None}),
                 "confirmation": sorted({r.get("gpu") for r in base} - {None})},
        "bootstrap": {"draws": BOOTSTRAP, "seed": BOOT_SEED, "unit": "start (3 blocks averaged)"},
        "equivalence_margin_pp": EQUIVALENCE_MARGIN,
    }
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, indent=1, sort_keys=True))
    print(json.dumps({"episodes": len(corrected), "rates": rates,
                      "contrast_change": {k: {kk: v[kk] for kk in ("label", "difference_pp", "ci95", "reading")}
                                          for k, v in changes.items()},
                      "equal_task_readings": {n: {k: v["reading"] for k, v in e["primary"].items()} for n, e in equal.items()},
                      "reproduction_control": result["reproduction_control"]},
                     indent=1))


if __name__ == "__main__":
    main()
