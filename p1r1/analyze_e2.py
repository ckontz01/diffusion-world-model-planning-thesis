#!/usr/bin/env python3
"""P1R1-E2 frozen analysis (docs/p1r1/P1R1-E2-PROTOCOL.md; Stage 2 hypothesis E2).

Goal sets: familiar PushT (confirmation starts, dataset goals, corrected renderer), familiar Reacher
(confirmation starts) and PushT cell M16 (rendered goals after 16 actions of the random controller,
corrected renderer). Arms: diffusion at guidance 0.5, 1.5, 3 and the Gaussian (mean included) at
temperature 1, 0.25, 0.1, all at K = 300. The arms at the confirmation study's settings (vp_k300,
gauss_tuned_k300) come from P1R1-OUTLINE, P1R1 and P1R1-OUTLINE-GOALPROP; the others from this study.
Four one-sided tests with P1R1's estimator, Holm across four:
  T1 familiar, equal-task: vp_k300 - vp_w050_k300 > 0      T2: gauss_tuned_k300 - gauss_t100_k300 > 0
  T3 M16 (PushT):         vp_w050_k300 - vp_k300 > 0       T4: gauss_t100_k300 - gauss_tuned_k300 > 0
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from p1r1 import spec
from p1r1.analyze import BOOT_SEED, BOOTSTRAP, EQUIVALENCE_MARGIN, boot_contrast, holm, load, table

NEW = ("vp_w050_k300", "vp_w300_k300", "gauss_t100_k300", "gauss_t010_k300")
BASE = ("vp_k300", "gauss_tuned_k300")
ARMS = NEW + BASE
TESTS = {"T1": ("familiar", "vp_k300", "vp_w050_k300"), "T2": ("familiar", "gauss_tuned_k300", "gauss_t100_k300"),
         "T3": ("m16", "vp_w050_k300", "vp_k300"), "T4": ("m16", "gauss_t100_k300", "gauss_tuned_k300")}
PAIR_KEYS = ("seeds", "initial_predicate", "episode_id", "start_step", "goal_step")


def check_pairs(new: list[dict], base: list[dict], what: str) -> None:
    ref = {}
    for r in base:
        ref.setdefault((r["task"], r["seed"], r["eval_index"]), r)
    for r in new:
        b = ref.get((r["task"], r["seed"], r["eval_index"]))
        if b is None or any(b.get(k) != r.get(k) for k in PAIR_KEYS):
            raise RuntimeError(f"{what}: pairing check failed for {r['arm']} {r['task']} {r['seed']} {r['eval_index']}")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=spec.REMOTE / "results/p1r1-e2")
    p.add_argument("--outline-root", type=Path, default=spec.REMOTE / "results/p1r1-outline")
    p.add_argument("--p1r1-root", type=Path, default=spec.REMOTE / "results/p1r1")
    p.add_argument("--outline-goalprop-root", type=Path, default=spec.REMOTE / "results/p1r1-outline-goalprop")
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    new_p4, new_gpk = load(a.root, "p4"), load(a.root, "gpk")
    base_pusht = [r for r in load(a.outline_root, "p4") if r["task"] == "pusht" and r["arm"] in BASE]
    base_reacher = [r for r in load(a.p1r1_root, "p4") if r["task"] == "reacher" and r["arm"] in BASE]
    base_gpk = [r for r in load(a.outline_goalprop_root, "gpk") if r["arm"] in BASE]
    sets = {
        "familiar": [r for r in new_p4 if r["task"] in ("pusht", "reacher")] + base_pusht + base_reacher,
        "m16": new_gpk + base_gpk,
    }
    per_set = len(spec.SEEDS) * spec.P4_PER_TASK
    for name, rows in sets.items():
        tasks = ("pusht", "reacher") if name == "familiar" else ("pusht",)
        for t in tasks:
            for arm in ARMS:
                if sum(1 for r in rows if r["task"] == t and r["arm"] == arm) != per_set:
                    raise RuntimeError(f"{name}/{t}/{arm}: incomplete")
    if any(r["task"] == "pusht" and r.get("outline") != "dataset" for r in sets["familiar"] + sets["m16"]):
        raise RuntimeError("every PushT episode must use the corrected renderer")
    if any(r["task"] == "reacher" and "outline" in r for r in sets["familiar"]):
        raise RuntimeError("Reacher episodes have no outline correction")
    check_pairs([r for r in new_p4 if r["task"] in ("pusht", "reacher")], base_pusht + base_reacher, "familiar")
    check_pairs(new_gpk, base_gpk, "m16")
    tabs = {name: table(rows)[0] for name, rows in sets.items()}
    tasks = {"familiar": ["pusht", "reacher"], "m16": ["pusht"]}
    rates = {name: {arm: {**{t: float(tabs[name][arm][t].mean() * 100) for t in tasks[name]},
                          **({"equal_task": float(sum(tabs[name][arm][t].mean() for t in tasks[name]) / len(tasks[name]) * 100)}
                             if name == "familiar" else {})} for arm in ARMS} for name in tabs}
    tests = {}
    for k, (name, x, y) in TESTS.items():
        tests[k] = dict(boot_contrast(tabs[name][x], tabs[name][y], tasks[name]), goal_set=name, treatment=x, control=y)
    holm(tests)  # one-sided, Holm across four (sets superior_after_holm)
    held = {k: bool(v["superior_after_holm"]) for k, v in tests.items()}
    decision = ("supported" if all(held.values()) else
                "partly_supported" if (held["T1"] and held["T2"]) or (held["T3"] and held["T4"]) else "not_supported")
    descriptive = {}
    for name in tabs:
        for x, y in (("vp_w300_k300", "vp_k300"), ("gauss_t010_k300", "gauss_tuned_k300"),
                     ("vp_k300", "vp_w050_k300"), ("gauss_tuned_k300", "gauss_t100_k300")):
            descriptive[f"{name}: {x} - {y}"] = boot_contrast(tabs[name][x], tabs[name][y], tasks[name])
            if name == "familiar":
                for t in tasks[name]:
                    descriptive[f"{name}/{t}: {x} - {y}"] = boot_contrast(tabs[name][x], tabs[name][y], [t])
    gpus = sorted({r.get("gpu") for r in new_p4 + new_gpk} - {None})
    result = {"study": "P1R1-E2", "success_percent": rates, "tests": tests, "held_after_holm": held,
              "decision": decision, "descriptive": descriptive, "gpus_new": gpus,
              "episodes_new": len(new_p4) + len(new_gpk),
              "bootstrap": {"draws": BOOTSTRAP, "seed": BOOT_SEED, "unit": "start (3 blocks averaged)", "task_weights": "equal"},
              "equivalence_margin_pp": EQUIVALENCE_MARGIN}
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, indent=1, sort_keys=True))
    print(json.dumps({"rates": rates, "tests": {k: {kk: v[kk] for kk in ("difference_pp", "ci95", "bootstrap_p_one_sided",
                                                                         "superior_after_holm")} for k, v in tests.items()},
                      "decision": decision}, indent=1))


if __name__ == "__main__":
    main()
