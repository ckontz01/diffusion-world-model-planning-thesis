#!/usr/bin/env python3
"""P1R1-E6D frozen analysis (docs/p1r1/P1R1-E6D-PROTOCOL.md), fixed before any E6D bank exists.

Data: results/p1r1-e6d/{p4,gpp}/pusht/seed-*/shard-*/banks.jsonl. For each start, block and K = 300 proposal arm
(vp_k300, gauss_tuned_k300, gauss_k300) in cell F (the familiar goals, rendered; cohort p4) and cell P (the scripted
pusher's goals; cohort gpp): the first-decision bank of 300 candidates, the world model's cost of each, the executed
candidate, and each candidate's open-loop outcome over its 25 actions from the start.
Quantities per cell, arm and budget K in (1, 4, 16, 64, 300), using the first K candidates of the bank (the K-candidate
arms of a shared stream draw exactly these):
  availability  at least one of the K candidates is useful
  selection     the K candidate with the lowest world-model cost is useful (at K = 300, the executed candidate)
  conditional   selection among the banks whose K candidates hold a useful one (selection / availability)
Each is averaged over the three blocks within a start; cell means carry 95% bootstrap intervals over starts (100,000
draws, seed 2026102002), and the change from F to P is paired by start. Descriptive: the Spearman correlation between the
world model's cost and the open-loop success-metric distance within each bank; closed-loop success of the same arms and
its agreement with the goal-property cells' earlier episodes.
Checks: every start, block and arm in both cells, on identical starts; for every bank the executed candidate's open-loop
outcome equals its episode's success within the first 25 actions.
No decision rule: amendment 1 (iii) of E6 fixes how the quantities are read.
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from p1r1 import spec
from p1r1.analyze import BOOT_SEED, BOOTSTRAP
from p1r1.analyze_goalprop import draws_paired, summarize

BUDGETS = (1, 4, 16, 64, 300)
CELLS = {"F": "p4", "P": "gpp"}


def load(root: Path, cohort: str) -> list[dict]:
    rows = []
    for f in sorted((root / cohort / "pusht").glob("seed-*/shard-*/banks.jsonl")):
        rows.extend(json.loads(line) for line in f.read_text().splitlines() if line.strip())
    return rows


def bank_values(r: dict, k: int) -> tuple[float, float]:
    hit = np.asarray(r["hit_step"][:k]) > 0
    i = r["chosen"] if k == len(r["costs"]) else int(np.argmin(np.asarray(r["costs"][:k])))
    return float(hit.any()), float(hit[i])


def spearman(a, b) -> float:
    from scipy.stats import spearmanr

    v = spearmanr(a, b).correlation
    return float(v) if np.isfinite(v) else float("nan")


def ratio_draws(num: np.ndarray, den: np.ndarray, rng) -> np.ndarray:
    out = np.empty(BOOTSTRAP)
    for s in range(0, BOOTSTRAP, 10_000):
        n = min(10_000, BOOTSTRAP - s)
        idx = rng.integers(0, len(num), size=(n, len(num)))
        out[s:s + n] = num[idx].sum(axis=1) / np.maximum(den[idx].sum(axis=1), 1e-12)
    return out


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=spec.E6D_ROOT)
    p.add_argument("--f-root", type=Path, default=spec.REMOTE / "results/p1r1-outline-goalprop")
    p.add_argument("--p-root", type=Path, default=spec.REMOTE / "results/p1r1-goalprop-push")
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    rows = {c: load(a.root, co) for c, co in CELLS.items()}
    starts = None
    per = {}  # (cell, arm) -> {eval_index: [bank, ...]}
    for c, rr in rows.items():
        by = defaultdict(lambda: defaultdict(list))
        for r in rr:
            by[r["arm"]][r["eval_index"]].append(r)
        if sorted(by) != sorted(spec.E6D_ARMS):
            raise RuntimeError(f"cell {c}: arms {sorted(by)}")
        for arm, d in by.items():
            if any(len(v) != len(spec.SEEDS) or sorted(x["seed"] for x in v) != list(spec.SEEDS) for v in d.values()):
                raise RuntimeError(f"cell {c}, {arm}: blocks incomplete")
            idx = sorted(d)
            if len(idx) != spec.P4_PER_TASK or (starts is not None and idx != starts):
                raise RuntimeError(f"cell {c}, {arm}: starts differ")
            starts = idx
            per[(c, arm)] = d
    bad = [(r["cohort"], r["arm"], r["seed"], r["eval_index"]) for rr in rows.values() for r in rr
           if not r["executed_matches_episode"]]

    rng = np.random.default_rng(BOOT_SEED)
    result = {"study": "P1R1-E6D", "starts": len(starts), "blocks": list(spec.SEEDS), "budgets": list(BUDGETS),
              "check_executed_matches_episode": {"banks": sum(len(rr) for rr in rows.values()), "mismatches": len(bad),
                                                 "first_mismatches": bad[:20]},
              "cells": {}, "changes_F_to_P": {}, "spearman_cost_distance": {}, "closed_loop_success_percent": {}}
    values = {}
    for (c, arm), d in per.items():
        for k in BUDGETS:
            av = np.array([np.mean([bank_values(b, k)[0] for b in d[i]]) for i in starts]) * 100
            se = np.array([np.mean([bank_values(b, k)[1] for b in d[i]]) for i in starts]) * 100
            values[(c, arm, k)] = (av, se)
            cond = ratio_draws(se, av, rng) * 100
            result["cells"].setdefault(c, {}).setdefault(arm, {})[str(k)] = {
                "availability": summarize(av.mean(), draws_paired(av, rng)),
                "selection": summarize(se.mean(), draws_paired(se, rng)),
                "conditional_selection": {"percent": float(se.sum() / max(av.sum(), 1e-12) * 100),
                                          "ci95": [float(np.percentile(cond, 2.5)), float(np.percentile(cond, 97.5))]},
            }
        rho = [spearman(b["costs"], b["metric"]) for i in starts for b in d[i]]
        result["spearman_cost_distance"].setdefault(c, {})[arm] = {
            "median": float(np.nanmedian(rho)), "mean": float(np.nanmean(rho)),
            "fraction_positive": float(np.nanmean(np.array(rho) > 0))}
        result["closed_loop_success_percent"].setdefault(c, {})[arm] = float(
            np.mean([b["episode_success"] for i in starts for b in d[i]]) * 100)
    for arm in spec.E6D_ARMS:
        for k in BUDGETS:
            for q, j in (("availability", 0), ("selection", 1)):
                d = values[("P", arm, k)][j] - values[("F", arm, k)][j]
                result["changes_F_to_P"].setdefault(arm, {}).setdefault(str(k), {})[q] = summarize(
                    d.mean(), draws_paired(d, rng))
    # Agreement of the closed-loop episodes with the goal-property cells' earlier episodes (same starts and blocks).
    agreement = {}
    for c, root in (("F", a.f_root), ("P", a.p_root)):
        earlier = {}
        for f in sorted((root / CELLS[c] / "pusht").glob("seed-*/shard-*/episodes.jsonl")):
            for line in f.read_text().splitlines():
                if line.strip():
                    r = json.loads(line)
                    if r["arm"] in spec.E6D_ARMS and (c == "P" or r.get("goal_source") == "render"):
                        earlier[(r["arm"], r["seed"], r["eval_index"])] = bool(r["success"])
        same = [earlier[(r["arm"], r["seed"], r["eval_index"])] == r["episode_success"] for r in rows[c]
                if (r["arm"], r["seed"], r["eval_index"]) in earlier]
        agreement[c] = {"episodes_compared": len(same), "identical": int(sum(same))}
    result["agreement_with_earlier_episodes"] = agreement
    result["gpus"] = sorted({r.get("gpu") for rr in rows.values() for r in rr} - {None})
    result["bootstrap"] = {"draws": BOOTSTRAP, "seed": BOOT_SEED, "unit": "start (3 blocks averaged)"}
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, indent=1, sort_keys=True))
    print(json.dumps({"mismatches": len(bad), "agreement": agreement,
                      "K300": {c: {arm: {q: round(v["300"][q]["difference_pp"] if q != "conditional_selection"
                                                 else v["300"][q]["percent"], 2)
                                         for q in ("availability", "selection", "conditional_selection")}
                                   for arm, v in result["cells"][c].items()} for c in result["cells"]}}, indent=1))


if __name__ == "__main__":
    main()
