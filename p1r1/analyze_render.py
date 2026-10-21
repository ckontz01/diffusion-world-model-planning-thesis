#!/usr/bin/env python3
"""P1R1-RENDER step 2 frozen analysis (docs/p1r1/P1R1-RENDER-PROTOCOL.md).

Data: PushT confirmation-cohort episodes run with the environment's render of the goal state as
the goal image (results/p1r1-render/p4), and the same arms, blocks and starts with the dataset goal
frame (results/p1r1/p4).
Estimator: P1R1's (p1r1.analyze.boot_contrast) with one task: blocks averaged within start,
100,000 bootstrap draws over starts, fixed seed; two-sided p = 2 min(P(draw <= 0), P(draw >= 0)).
  Render effect, Holm over the four arms: rendered-goal minus dataset-goal success, paired by start.
  Contrast change, Holm over three: O1 vp_k300 - plain_cem, O2 vp_k300 - vp_k1,
  O4 vp_k300 - gauss_tuned_k300 under rendered goals minus the same contrast under dataset goals.
Reading: "positive"/"negative" when significant after Holm; otherwise "practically_equivalent" if
the 90% interval lies inside (-2, +2) points; otherwise "inconclusive".
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from p1r1 import spec
from p1r1.analyze import BOOT_SEED, BOOTSTRAP, EQUIVALENCE_MARGIN, boot_contrast, load, table

TASK = ["pusht"]
CONTRASTS = [("vp_k300", "plain_cem"), ("vp_k300", "vp_k1"), ("vp_k300", "gauss_tuned_k300")]


def two_sided(a: dict, b: dict) -> dict:
    c = boot_contrast(a, b, TASK)
    rev = boot_contrast(b, a, TASK)  # same seed and shapes: the exact negated draws
    c["bootstrap_p_two_sided"] = float(min(1.0, 2 * min(c["bootstrap_p_one_sided"], rev["bootstrap_p_one_sided"])))
    return c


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
    p.add_argument("--render-root", type=Path, default=spec.REMOTE / "results/p1r1-render")
    p.add_argument("--p4-root", type=Path, default=spec.REMOTE / "results/p1r1")
    p.add_argument("--ood-analysis", type=Path, default=spec.REMOTE / "results/p1r1-ood/analysis/ood-analysis.json")
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--task", choices=("pusht", "reacher"), default="pusht",
                   help="the Reacher goal-image control of P1R1-OOD-REACHER")
    a = p.parse_args()
    TASK[:] = [a.task]
    t = a.task
    arms = sorted(spec.RENDER_ARMS)
    render = load(a.render_root, "p4")
    if sorted({r["arm"] for r in render}) != arms or {r["task"] for r in render} != {t}:
        raise RuntimeError("unexpected arms or tasks in the render output")
    if any(r.get("goal_source") != "render" for r in render):
        raise RuntimeError("an episode did not use the rendered goal")
    base = [r for r in load(a.p4_root, "p4") if r["task"] == t and r["arm"] in arms]
    index = {(r["arm"], r["seed"], r["eval_index"]): r for r in base}
    if len(index) != len(base) or len(render) != len(base):
        raise RuntimeError("render and confirmation grids differ")
    for r in render:
        b = index.get((r["arm"], r["seed"], r["eval_index"]))
        if (b is None or b["seeds"] != r["seeds"] or b["initial_predicate"] != r["initial_predicate"]
                or b["episode_id"] != r["episode_id"] or b["start_step"] != r["start_step"]):
            raise RuntimeError(f"pairing check failed: {r['arm']} seed {r['seed']} start {r['eval_index']}")
    tab_r, starts_r = table(render)
    tab_d, starts_d = table(base)
    if any(starts_r[(arm, t)] != starts_d[(arm, t)] for arm in arms):
        raise RuntimeError("arms not paired on identical starts")
    rates = {arm: {"rendered_goal": float(tab_r[arm][t].mean() * 100),
                   "dataset_goal": float(tab_d[arm][t].mean() * 100)} for arm in arms}
    effects = {arm: two_sided(tab_r[arm], tab_d[arm]) for arm in arms}
    holm(effects)
    contrasts, changes = {}, {}
    for x, y in CONTRASTS:
        k = f"{x} - {y}"
        contrasts[k] = {"rendered_goal": two_sided(tab_r[x], tab_r[y]), "dataset_goal": two_sided(tab_d[x], tab_d[y])}
        changes[k] = two_sided({t: tab_r[x][t] - tab_r[y][t]},
                               {t: tab_d[x][t] - tab_d[y][t]})
    holm(changes)
    ood = None
    if a.ood_analysis.exists():  # descriptive comparison only
        o = json.loads(a.ood_analysis.read_text())
        ood = {"success_rate_change": {arm: o["success_rate_change"][arm] for arm in arms},
               "render_effect_over_unfamiliar_change": {
                   arm: effects[arm]["difference_pp"] / o["success_rate_change"][arm]["change_pp"] for arm in arms},
               "contrasts_on_unfamiliar_goals": {k: {kk: o["contrasts"][k][kk] for kk in ("difference_pp", "ci95", "reading")}
                                                 for k in contrasts}}
    result = {
        "study": "P1R1-RENDER" if t == "pusht" else "P1R1-RENDER-REACHER", "cohort": "p4", "task": t, "episodes": len(render),
        "starts": len(starts_r[(arms[0], t)]), "success_percent": rates, "render_effect": effects,
        "contrasts": contrasts, "contrast_change": changes, "unfamiliar_goal_comparison": ood,
        "bootstrap": {"draws": BOOTSTRAP, "seed": BOOT_SEED, "unit": "start (3 blocks averaged)"},
        "equivalence_margin_pp": EQUIVALENCE_MARGIN,
    }
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, indent=1, sort_keys=True))
    print(json.dumps({"episodes": len(render), "rates": rates,
                      "render_effect": {k: {kk: v[kk] for kk in ("difference_pp", "ci95", "reading")} for k, v in effects.items()},
                      "contrast_change": {k: {kk: v[kk] for kk in ("difference_pp", "ci95", "reading")} for k, v in changes.items()}},
                     indent=1))


if __name__ == "__main__":
    main()
