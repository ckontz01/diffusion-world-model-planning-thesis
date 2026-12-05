#!/usr/bin/env python3
"""P1R1-E7 frozen analysis (docs/p1r1/P1R1-E7-PROTOCOL.md), fixed before any E7 episode exists.

Data: results/p1r1-e7/p4 (the confirmation starts, all three tasks) and results/p1r1-e7/indep (the unfamiliar PushT
references), with the arms of spec.E7_ARMS run in the same jobs: the refinement study's three refined arms executing the
best final-round candidate (suffix _bf) or the lowest-cost candidate of any round (_ba) instead of the final elite mean,
the elite-mean refined arms of diffusion and the tuned Gaussian (vp_cem, gauss_tuned_cem) and the ranked-once
comparators (vp_k300, gauss_tuned_k300, gmm_k300). PushT episodes use the corrected renderer (P1R1-OUTLINE), as
STAGE2-HYPOTHESES.md fixes for every extension; Reacher and Cube have no outline to correct.
Estimator: P1R1's unchanged (p1r1.analyze.boot_contrast): blocks averaged within start, tasks weighted equally,
100,000 task-stratified bootstrap draws, fixed seed.

Primary family (confirmation starts; Holm, one-sided alpha 0.05, superiority of refinement):
  vp_cem_bf - vp_k300, vp_cem_ba - vp_k300, gauss_tuned_cem_bf - gauss_tuned_k300, gauss_tuned_cem_ba - gauss_tuned_k300.
Reading as in the refinement study: "superior" after Holm; otherwise "practically_equivalent" if the 90% interval lies
inside (-2, +2) points; otherwise "inconclusive"; "worse" is flagged when the 95% interval lies entirely below zero.
Decision: supported (refinement does not beat ranking once under either rule) if no primary contrast is superior.
Descriptive: the mixture's two contrasts; the four execution rules of diffusion and of the tuned Gaussian against each
other (ranked once, elite mean, best final, best of any round); every contrast per task; on the unfamiliar PushT
references every refined arm minus its ranked-once arm and the rules against each other (the tuned Gaussian's elite-mean
gain there was +5.9 points with the original renderer, P1R1-OOD); the world model's predicted cost of the executed plan per
rule; decision times; the agreement of the rerun ranked-once and elite-mean arms with their earlier episodes on the same
starts, blocks and renderer (earlier runs used RTX A5000 GPUs).
Validity: P1R1's clipping rule for every proposal arm; at every start's first decision the refined arms of diffusion and of
the tuned Gaussian must report identical first-round, final-round and any-round minima within each proposer (the rounds do
not depend on the rule).
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from p1r1 import spec
from p1r1.analyze import BOOT_SEED, BOOTSTRAP, EQUIVALENCE_MARGIN, boot_contrast, holm, load, table, validity

PRIMARY = [("vp_cem_bf", "vp_k300"), ("vp_cem_ba", "vp_k300"),
           ("gauss_tuned_cem_bf", "gauss_tuned_k300"), ("gauss_tuned_cem_ba", "gauss_tuned_k300")]
RULES = [("vp_cem", "vp_k300"), ("gauss_tuned_cem", "gauss_tuned_k300"),
         ("vp_cem_bf", "vp_cem"), ("vp_cem_ba", "vp_cem"), ("vp_cem_ba", "vp_cem_bf"),
         ("gauss_tuned_cem_bf", "gauss_tuned_cem"), ("gauss_tuned_cem_ba", "gauss_tuned_cem"),
         ("gauss_tuned_cem_ba", "gauss_tuned_cem_bf")]
SECONDARY = [("gmm_cem_bf", "gmm_k300"), ("gmm_cem_ba", "gmm_k300")] + RULES
UNFAMILIAR = PRIMARY + SECONDARY
REFINED = {"diffusion": ("vp_cem", "vp_cem_bf", "vp_cem_ba"),
           "tuned_gaussian": ("gauss_tuned_cem", "gauss_tuned_cem_bf", "gauss_tuned_cem_ba")}
# Earlier episodes on the same starts, blocks and renderer: (root option, cohort, tasks, arms)
EARLIER = {
    "confirmation_pusht": ("outline_root", "p4", ("pusht",), ("vp_k300", "gauss_tuned_k300", "gmm_k300")),
    "confirmation_pusht_elite_mean": ("outline_ood_root", "p4", ("pusht",), ("vp_cem",)),
    "confirmation_reacher_cube": ("confirmation_root", "p4", ("reacher", "cube"), ("vp_k300", "gauss_tuned_k300", "gmm_k300")),
    "confirmation_reacher_cube_elite_mean": ("refine_root", "p4", ("reacher", "cube"), ("vp_cem", "gauss_tuned_cem")),
    "unfamiliar_pusht": ("outline_ood_root", "indep", ("pusht",), ("vp_k300", "gauss_tuned_k300", "vp_cem")),
}


def complete(rows, tasks, name):
    arms = set(spec.E7_ARMS)
    got = {r["arm"] for r in rows}
    if got != arms:
        raise RuntimeError(f"{name}: arms differ: {sorted(got ^ arms)}")
    if {r["task"] for r in rows} != set(tasks) or any(r["seed"] not in spec.SEEDS for r in rows):
        raise RuntimeError(f"{name}: tasks or blocks differ")
    want = len(arms) * len(spec.SEEDS) * spec.P4_PER_TASK * len(tasks)
    if len(rows) != want:
        raise RuntimeError(f"{name}: {len(rows)} episodes, expected {want}")


def contrasts_of(tab, starts, pairs, tasks, family):
    out = {}
    for x, y in pairs:
        for t in tasks:
            if starts[(x, t)] != starts[(y, t)]:
                raise RuntimeError(f"{x} and {y} not paired on identical starts for {t}")
        c = boot_contrast(tab[x], tab[y], tasks)
        c["family"] = family
        out[f"{x} - {y}"] = c
    return out


def first_decision_identity(rows) -> dict:
    """The rounds do not depend on the rule: at each start's first decision a proposer's refined arms agree."""
    keys = ("first_round_min", "final_round_min", "any_round_min")
    out = {}
    for proposer, arms in REFINED.items():
        first = defaultdict(dict)
        for r in rows:
            if r["arm"] in arms and r.get("decision_costs"):
                first[(r["task"], r["seed"], r["eval_index"])][r["arm"]] = r["decision_costs"][0]
        checked = mismatched = 0
        worst = 0.0
        for d in first.values():
            if len(d) != len(arms):
                continue
            checked += 1
            gap = max(abs(d[x][k] - d[arms[0]][k]) for x in arms for k in keys)
            worst = max(worst, gap)
            mismatched += gap > 0
        out[proposer] = {"starts_checked": checked, "starts_not_identical": int(mismatched),
                         "largest_abs_difference": worst, "passed": checked > 0 and mismatched == 0}
    return out


def executed_costs(rows) -> dict:
    acc = defaultdict(lambda: defaultdict(list))
    for r in rows:
        for d in r.get("decision_costs", []):
            acc[r["arm"]][r["task"]].append(d)
    out = {}
    for arm, by_task in acc.items():
        for task, v in by_task.items():
            first = np.array([d["first_round_min"] for d in v])
            done = [d["executed_cost"] for d in v if d.get("executed_cost") is not None]
            out.setdefault(arm, {})[task] = {
                "decisions": len(v),
                "rule": sorted({d.get("rule", "mean") for d in v}),
                "first_round_min_mean": float(first.mean()),
                "final_round_min_mean": float(np.mean([d["final_round_min"] for d in v])),
                "any_round_min_mean": float(np.mean([d["any_round_min"] for d in v])),
                "executed_cost_mean": float(np.mean(done)) if done else None,
                "median_relative_reduction_first_to_executed": float(np.median(
                    (first - np.array(done)) / np.maximum(np.abs(first), 1e-12))) if done and len(done) == len(v) else None,
            }
    return out


def agreement(new, old) -> dict:
    """Identical success outcomes of the rerun arms against their earlier episodes (same start and block)."""
    before = {(r["arm"], r["task"], r["seed"], r["eval_index"]): bool(r["success"]) for r in old}
    out = defaultdict(lambda: {"identical": 0, "episodes": 0})
    for r in new:
        k = (r["arm"], r["task"], r["seed"], r["eval_index"])
        if k in before:
            o = out[f'{r["arm"]}/{r["task"]}']
            o["episodes"] += 1
            o["identical"] += int(before[k] == bool(r["success"]))
    return dict(out)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=spec.E7_ROOT)
    p.add_argument("--confirmation-root", type=Path, default=spec.REMOTE / "results/p1r1")
    p.add_argument("--refine-root", type=Path, default=spec.REMOTE / "results/p1r1-refine")
    p.add_argument("--outline-root", type=Path, default=spec.REMOTE / "results/p1r1-outline")
    p.add_argument("--outline-ood-root", type=Path, default=spec.REMOTE / "results/p1r1-outline-ood")
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    fam = load(a.root, "p4")
    unf = load(a.root, "indep")
    complete(fam, spec.TASKS, "confirmation starts")
    complete(unf, ("pusht",), "unfamiliar PushT references")
    for r in fam + unf:
        if (r.get("outline") == "dataset") != (r["task"] == "pusht") or r.get("goal_source") == "render" or \
                r.get("cube_reset"):
            raise RuntimeError("E7 runs the corrected renderer on PushT, the native one elsewhere, and the cohorts' goals")

    tab, starts = table(fam)
    tasks = list(spec.TASKS)
    rates = {arm: {t: float(tab[arm][t].mean() * 100) for t in tasks} for arm in tab}
    for arm in rates:
        rates[arm]["equal_task"] = float(np.mean([rates[arm][t] for t in tasks]))
    contrasts = contrasts_of(tab, starts, PRIMARY, tasks, "primary")
    contrasts.update(contrasts_of(tab, starts, SECONDARY, tasks, "secondary"))
    primary = {k: v for k, v in contrasts.items() if v["family"] == "primary"}
    holm(primary)
    for c in primary.values():
        lo, hi = c["ci90"]
        c["reading"] = ("superior" if c["superior_after_holm"] else
                        "practically_equivalent" if -EQUIVALENCE_MARGIN < lo and hi < EQUIVALENCE_MARGIN else
                        "inconclusive")
        c["worse"] = bool(c["ci95"][1] < 0)
    decision = "supported" if not any(c["superior_after_holm"] for c in primary.values()) else "not_supported"

    utab, ustarts = table(unf)
    urates = {arm: float(utab[arm]["pusht"].mean() * 100) for arm in utab}
    ucontrasts = contrasts_of(utab, ustarts, UNFAMILIAR, ["pusht"], "unfamiliar_descriptive")

    valid = validity(fam + unf)
    identity = {"confirmation": first_decision_identity(fam), "unfamiliar": first_decision_identity(unf)}
    timing = defaultdict(dict)
    for r in fam + unf:
        timing[r["arm"]].setdefault(f'{r["cohort"]}/{r["task"]}', []).extend(r["decision_seconds"])
    earlier = {}
    for name, (opt, cohort, tasks_, arms) in EARLIER.items():
        new = [r for r in (fam if cohort == "p4" else unf) if r["task"] in tasks_ and r["arm"] in arms]
        old = [r for r in load(getattr(a, opt), cohort) if r["task"] in tasks_ and r["arm"] in arms]
        if any((r.get("outline") == "dataset") != (r["task"] == "pusht") for r in old):
            raise RuntimeError(f"{name}: the earlier episodes used another renderer")
        earlier[name] = agreement(new, old)
    result = {
        "study": "P1R1-E7", "decision": decision,
        "episodes": {"confirmation": len(fam), "unfamiliar": len(unf)},
        "success_percent": rates, "success_percent_unfamiliar_pusht": urates,
        "contrasts": contrasts, "unfamiliar_contrasts": ucontrasts,
        "validity": valid, "first_decision_identity": identity,
        "executed_costs": {"confirmation": executed_costs(fam), "unfamiliar": executed_costs(unf)},
        "median_decision_seconds": {arm: {k: float(np.median(v)) for k, v in d.items()} for arm, d in timing.items()},
        "agreement_with_earlier_episodes": earlier,
        "gpus": sorted({r.get("gpu") for r in fam + unf} - {None}),
        "bootstrap": {"draws": BOOTSTRAP, "seed": BOOT_SEED, "unit": "start (3 blocks averaged)", "task_weights": "equal"},
        "equivalence_margin_pp": EQUIVALENCE_MARGIN,
    }
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, indent=1, sort_keys=True))
    print(json.dumps({"decision": decision, "rates": {k: v["equal_task"] for k, v in rates.items()},
                      "primary": {k: {kk: v[kk] for kk in ("difference_pp", "ci95", "reading", "worse")}
                                  for k, v in primary.items()},
                      "unfamiliar": {k: [v["difference_pp"], v["ci95"]] for k, v in ucontrasts.items()},
                      "identity": identity}, indent=1))


if __name__ == "__main__":
    main()
