#!/usr/bin/env python3
"""P1R1-E3B analysis (docs/p1r1/P1R1-E3B-PROTOCOL.md), fixed before any E3B model or episode exists.

Five trained instances (seeds 6101-6103 from the confirmation study, 6104-6105 new) of the H1-H4 arms on the
confirmation cohort. Per start, each contrast is averaged over the five instances; per-task means; equal task
weights. Primary interval: 100,000 bootstrap draws (seed 2026102002) resampling the five instances with replacement
(one multiset per draw, shared by tasks and arms) and the starts within each task. Holm across H1-H4 on one-sided
bootstrap p; readings as in the confirmation study (superior / practically equivalent within (-2, +2) on the 90%
interval / inconclusive); validity over all five instances. Decision: supported if all four readings equal the
confirmation study's three-instance readings, recomputed here from its episodes by the same code.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from p1r1 import analyze, spec

PRIMARY = analyze.PRIMARY  # H1..H4
NAMES = ("H1", "H2", "H3", "H4")
BOOTSTRAP, BOOT_SEED, MARGIN = analyze.BOOTSTRAP, analyze.BOOT_SEED, analyze.EQUIVALENCE_MARGIN


def load_rows(root: Path, seeds) -> list[dict]:
    rows = [r for r in analyze.load(root, "p4") if r["arm"] in spec.E3B_ARMS and r["seed"] in seeds]
    return rows


def grid(rows) -> tuple[dict, dict]:
    """success[arm][task] -> (starts, seeds) array; keys of every cell."""
    cells, meta = {}, {}
    for r in rows:
        cells.setdefault((r["arm"], r["task"]), {})[(r["eval_index"], r["seed"])] = float(r["success"])
        k = (r["task"], r["eval_index"])
        ident = (r.get("episode_id"), r.get("start_step"))
        if meta.setdefault(k, ident) != ident:
            raise RuntimeError(f"start {k} differs between arms or seeds")
    out = {}
    for (arm, task), d in cells.items():
        starts = sorted({k[0] for k in d})
        seeds = sorted({k[1] for k in d})
        if seeds != sorted(spec.ALL_SEEDS) or len(starts) != spec.P4_PER_TASK or len(d) != len(starts) * len(seeds):
            raise RuntimeError(f"incomplete grid {arm}/{task}: {len(starts)} starts, seeds {seeds}, {len(d)} episodes")
        out.setdefault(arm, {})[task] = np.array([[d[(i, s)] for s in seeds] for i in starts])
    return out, meta


def two_level(a: dict, b: dict, tasks) -> dict:
    """Resample instances (columns) and starts (rows within task); contrast in points."""
    diffs = {t: (a[t] - b[t]) * 100.0 for t in tasks}  # (starts, instances)
    n_inst = next(iter(diffs.values())).shape[1]
    point = float(np.mean([diffs[t].mean() for t in tasks]))
    rng = np.random.default_rng(BOOT_SEED)
    draws = np.zeros(BOOTSTRAP)
    chunk = 2_000
    for start in range(0, BOOTSTRAP, chunk):
        n = min(chunk, BOOTSTRAP - start)
        inst = rng.integers(0, n_inst, size=(n, n_inst))
        acc = np.zeros(n)
        for t in tasks:
            d = diffs[t]
            rows = rng.integers(0, len(d), size=(n, len(d)))
            # mean over sampled starts of the mean over sampled instances
            acc += d[rows[:, :, None], inst[:, None, :]].mean(axis=(1, 2))
        draws[start:start + n] = acc / len(tasks)
    q = lambda p: float(np.percentile(draws, p))
    return {"difference_pp": point, "per_task_pp": {t: float(diffs[t].mean()) for t in tasks},
            "ci95": [q(2.5), q(97.5)], "ci90": [q(5), q(95)], "lower95_one_sided": q(5),
            "bootstrap_p_one_sided": float((np.sum(draws <= 0) + 1) / (BOOTSTRAP + 1)),
            "per_instance_pp": [float(np.mean([diffs[t][:, j].mean() for t in tasks])) for j in range(n_inst)]}


def read(results: dict) -> dict:
    analyze.holm(results)
    out = {}
    for k, c in results.items():
        lo, hi = c["ci90"]
        c["reading"] = ("superior" if c["superior_after_holm"] else
                        "practically_equivalent" if -MARGIN < lo and hi < MARGIN else "inconclusive")
        out[k] = c["reading"]
    return out


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--confirmation-root", type=Path, default=spec.REMOTE / "results/p1r1")
    p.add_argument("--root", type=Path, default=spec.E3B_ROOT)
    p.add_argument("--confirmation-analysis", type=Path, required=True,
                   help="the confirmation study's frozen p4 analysis (its three-instance readings)")
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    old = load_rows(a.confirmation_root, spec.SEEDS)
    new = load_rows(a.root, spec.E3B_SEEDS)
    rows = old + new
    tab, _ = grid(rows)
    tasks = list(spec.TASKS)
    trained = json.loads((spec.E3B_ROOT / "train/TRAINED.json").read_text())["models"]
    for job in sorted(a.root.glob("p4/*/seed-*/shard-*/job-*.json")):
        j = json.loads(job.read_text())
        for fam, cond in (("velocity", "vp_true"), ("gaussian", "gaussian_true")):
            if f"{fam}_checkpoint_sha256" in j and j[f"{fam}_checkpoint_sha256"] != trained[f"{j['task']}/{cond}/{j['seed']}"]["checkpoint_sha256"]:
                raise RuntimeError(f"{job} used a model outside the frozen E3B record")
        if "gmm_m8_checkpoint_sha256" in j and j["gmm_m8_checkpoint_sha256"] != trained[f"{j['task']}/gmm_m8/{j['seed']}"]["checkpoint_sha256"]:
            raise RuntimeError(f"{job} used a mixture outside the frozen E3B record")

    # Three instances: the confirmation study's estimator, by the same code; must reproduce its frozen readings.
    three = {f"{x} - {y}": analyze.boot_contrast({t: tab[x][t][:, :3] for t in tasks},
                                                 {t: tab[y][t][:, :3] for t in tasks}, tasks) for x, y in PRIMARY}
    three_readings = read(three)
    frozen = json.loads(a.confirmation_analysis.read_text())["contrasts"]
    for k, c in three.items():
        if c["reading"] != frozen[k]["reading"] or abs(c["difference_pp"] - frozen[k]["difference_pp"]) > 1e-9 \
                or np.abs(np.subtract(c["ci95"], frozen[k]["ci95"])).max() > 1e-9:
            raise RuntimeError(f"three-instance recomputation of {k} differs from the confirmation study's analysis")

    five = {f"{x} - {y}": two_level(tab[x], tab[y], tasks) for x, y in PRIMARY}
    readings = read(five)
    valid = analyze.validity(rows)
    for k, c in five.items():
        x, y = k.split(" - ")
        c["control_valid_everywhere"] = all(s["passed"] for t in valid[y].values() for s in t.values())
        c["treatment_valid_everywhere"] = all(s["passed"] for t in valid[x].values() for s in t.values())
    start_only = {f"{x} - {y}": analyze.boot_contrast(tab[x], tab[y], tasks) for x, y in PRIMARY}
    read(start_only)
    same = {name: readings[k] == three_readings[k] for name, k in zip(NAMES, five)}
    flagged = [k for k, c in five.items() if not c["control_valid_everywhere"]]
    result = {
        "study": "P1R1-E3B", "episodes": {"confirmation_seeds": len(old), "new_seeds": len(new)},
        "seeds": list(spec.ALL_SEEDS), "arms": list(spec.E3B_ARMS),
        "success_percent": {arm: {t: float(tab[arm][t].mean() * 100) for t in tasks} | {
            "equal_task": float(np.mean([tab[arm][t].mean() * 100 for t in tasks]))} for arm in spec.E3B_ARMS},
        "success_percent_by_seed": {arm: {t: (tab[arm][t].mean(axis=0) * 100).tolist() for t in tasks}
                                    for arm in spec.E3B_ARMS},
        "five_instances": five, "five_instances_start_only": start_only, "three_instances": three,
        "readings": {name: {"three": three_readings[k], "five": readings[k], "same": same[name]}
                     for name, k in zip(NAMES, five)},
        "validity": valid, "control_validity_flags": flagged,
        "decision": "supported" if all(same.values()) and not flagged else "not_supported",
        "bootstrap": {"draws": BOOTSTRAP, "seed": BOOT_SEED,
                      "unit": "instances (one multiset per draw) and starts within task", "task_weights": "equal"},
        "equivalence_margin_pp": MARGIN,
    }
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, indent=1, sort_keys=True))
    print(json.dumps({"decision": result["decision"], "readings": result["readings"],
                      "five": {k: {kk: v[kk] for kk in ("difference_pp", "ci95", "ci90", "reading")} for k, v in five.items()}},
                     indent=1))


if __name__ == "__main__":
    main()
