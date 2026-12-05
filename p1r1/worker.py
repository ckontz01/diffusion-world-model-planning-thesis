#!/usr/bin/env python3
"""One P1R1 job: all requested arms for one (cohort, task, model seed, shard).

Resumable at episode granularity: each episode reseeds every stream from its own
(cohort, task, seed, start) key, so a restarted job reproduces any unfinished episode
and never repeats a finished one. Outcomes are appended, never rewritten.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import sys
import time
from pathlib import Path

import torch

from p1r1 import cohort as cohorts
from p1r1 import spec


def done_keys(path: Path) -> set:
    if not path.exists():
        return set()
    keys = set()
    with path.open() as f:
        for line in f:
            line = line.strip()
            if line:
                r = json.loads(line)
                keys.add((r["arm"], r["eval_index"]))
    return keys


def arms_of(a) -> list[str]:
    return [x for x in a.arms.split(",") if x]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--cohort", choices=("p4", "d3", "dev", "indep", "indep_smoke", "gpk", "gp24", "gpp", "gpc", "gca")
                   + tuple(spec.E10_VARIANTS), required=True)
    p.add_argument("--task", choices=spec.TASKS, required=True)
    p.add_argument("--seed", type=int, choices=spec.ALL_SEEDS, required=True)
    p.add_argument("--shard", type=int, required=True)
    p.add_argument("--arms", required=True, help="comma-separated arm names")
    p.add_argument("--limit", type=int, default=None, help="development smoke: first N starts only")
    p.add_argument("--output-root", type=Path, default=spec.REMOTE / "results/p1r1")
    p.add_argument("--goal-source", choices=("dataset", "render"), default="dataset",
                   help="P1R1-RENDER: 'render' replaces the dataset goal frame by the environment's render of the goal state")
    p.add_argument("--outline", choices=("native", "dataset"), default="native",
                   help="P1R1-OUTLINE: 'dataset' draws the PushT target outline where the dataset frames show it")
    p.add_argument("--world-model", choices=("lewm", "dino"), default="lewm",
                   help="P1R1-E1: 'dino' plans with DINO-WM and proposers trained on its latents")
    p.add_argument("--cube-reset", choices=("native", "cleared"), default="native",
                   help="P1R1-E8: 'cleared' clears MuJoCo's simulation data before the recorded Cube state is applied")
    a = p.parse_args()
    arms = arms_of(a)
    # P1R1-E11: the three new arms on the earlier studies' cells, each with its cell's cohort, goal image and renderer;
    # the earlier studies' own guards below apply outside the E11 roots, unchanged.
    e11_roots = (spec.E11_ROOT, spec.E11_SMOKE_ROOT, spec.E11_FD_ROOT, spec.E11_FD_SMOKE_ROOT)
    e11 = a.output_root in e11_roots
    if e11 or "vp_w100_k300" in arms:
        key = "fd" if a.output_root in (spec.E11_FD_ROOT, spec.E11_FD_SMOKE_ROOT) else "main"
        allowed = {c[1:5]: set(c[5]) for c in spec.E11_CELLS.values() if c[0] == key}
        cfg = (a.cohort, a.task, a.goal_source, a.outline)
        if (not e11 or cfg not in allowed or set(arms) - allowed[cfg] or a.seed not in spec.SEEDS
                or a.world_model != "lewm" or a.cube_reset != "native"):
            raise SystemExit("P1R1-E11: the new arms of each cell, with its cohort, goal image and renderer, the three "
                             "blocks, its own roots")
    if not e11:
        if a.world_model == "dino" and (a.task != "pusht" or a.cohort not in ("p4", "gpk") or a.outline != "dataset"
                                        or (a.cohort == "p4" and a.goal_source != "render")):
            raise SystemExit("P1R1-E1 covers PushT cells F (p4, rendered goals) and M16 (gpk) with the corrected renderer")
        e3a_roots = (spec.E3A_ROOT, spec.E3A_SMOKE_ROOT)
        e8_roots = (spec.E8_ROOT, spec.E8_SMOKE_ROOT)  # P1R1-E8: P1R1-E3A's cells with the cleared Cube reset
        cubearm_roots = (spec.CUBEARM_ROOT, spec.CUBEARM_SMOKE_ROOT)
        gmmcal_roots = (spec.GMMCAL_ROOT, spec.GMMCAL_SMOKE_ROOT)
        e10_roots = (spec.E10_ROOT, spec.E10_SMOKE_ROOT)  # P1R1-E10: goals from AnyGoal's goal-shifted test sets
        if a.goal_source == "render" and not ((a.task in ("pusht", "reacher") and a.cohort == "p4")
                                              or (a.task == "cube" and a.output_root in e3a_roots + cubearm_roots + e8_roots)
                                              or a.cohort in spec.E10_VARIANTS):
            raise SystemExit("P1R1-RENDER covers the PushT and Reacher confirmation cohorts; P1R1-E3A the Cube ones")
        if (a.cohort in spec.E10_VARIANTS or a.output_root in e10_roots) and (
                a.output_root not in e10_roots or a.cohort not in spec.E10_VARIANTS
                or a.task != spec.E10_VARIANTS[a.cohort][0] or a.seed not in spec.SEEDS
                or set(arms_of(a)) - set(spec.E10_ARMS) or a.goal_source != "render"
                or a.outline != ("dataset" if a.task == "pusht" else "native")
                or a.world_model != "lewm" or a.cube_reset != "native"):
            raise SystemExit("P1R1-E10: the AnyGoal cohorts of their own task, rendered goals, the five arms, the familiar cells' "
                             "renderer and reset, its own roots")
        if (a.cube_reset == "cleared") != (a.output_root in e8_roots):
            raise SystemExit("P1R1-E8: the cleared Cube reset runs into its own roots, and only there")
        if a.outline == "dataset" and (a.task != "pusht" or a.cohort not in ("p4", "indep", "gpk", "gp24", "gpp", "d3",
                                                                              "agst", "agag")):
            # P1R1-OUTLINE (confirmation starts, dataset goal frames), P1R1-OUTLINE-OOD (unfamiliar
            # references) and P1R1-OUTLINE-GOALPROP (the goal-property cohorts, and the confirmation
            # starts with rendered goals); rendered goal images come from the same corrected environment
            raise SystemExit("the outline correction covers the PushT confirmation, unfamiliar and goal-property cohorts only")
        arms = [x for x in a.arms.split(",") if x]
        if (a.cohort == "gpc" or a.output_root in e3a_roots + e8_roots) and (
                a.output_root not in e3a_roots + e8_roots or a.cohort not in ("p4", "gpc") or a.task != "cube"
                or a.seed not in spec.SEEDS or set(arms) - set(spec.E3A_ARMS) or a.goal_source != "render"
                or a.outline != "native" or a.world_model != "lewm"):
            raise SystemExit("P1R1-E3A and P1R1-E8: Cube cells F_r (p4) and P (gpc), rendered goals, the five arms, "
                             "their own roots")
        e7_roots = (spec.E7_ROOT, spec.E7_SMOKE_ROOT)
        if (any(x.endswith(("_cem_bf", "_cem_ba")) for x in arms) or a.output_root in e7_roots) and (
                a.output_root not in e7_roots or set(arms) - set(spec.E7_ARMS) or a.seed not in spec.SEEDS
                or not (a.cohort == "p4" or (a.cohort == "indep" and a.task == "pusht"))
                or a.goal_source != "dataset" or a.outline != ("dataset" if a.task == "pusht" else "native")
                or a.world_model != "lewm" or a.cube_reset != "native"):
            raise SystemExit("P1R1-E7: the refined best-candidate arms with their comparators on the confirmation starts and "
                             "the unfamiliar PushT references, the corrected renderer on PushT, its own roots")
        if (a.cohort == "gca" or a.output_root in cubearm_roots) and (
                a.output_root not in cubearm_roots or a.cohort != "gca" or a.task != "cube" or a.seed not in spec.SEEDS
                or set(arms) - set(spec.E3A_ARMS) or a.goal_source != "render" or a.outline != "native"
                or a.world_model != "lewm"):
            raise SystemExit("P1R1-CONTROLS C3: Cube cell A (gca), rendered goals, the five E3A arms, its own root")
        calibrated = [x for x in arms if x.startswith("gmmc_") or x == "gmm_cal_k300"]
        if (calibrated or a.output_root in gmmcal_roots) and (
                a.output_root not in gmmcal_roots or a.goal_source != "dataset" or a.outline != "native"
                or a.world_model != "lewm"
                or not ((a.cohort == "dev" and a.seed == spec.SEEDS[0] and not set(arms) - set(spec.GMMCAL_DEV_ARMS))
                        or (a.cohort == "p4" and a.seed in spec.SEEDS and not set(arms) - set(spec.GMMCAL_ARMS)))):
            raise SystemExit("P1R1-CONTROLS C2: the development grid (dev, block 6101) or the calibrated mixture with vp_k300 "
                             "(p4), dataset goals, its own root")
        e3b_roots = (spec.E3B_ROOT, spec.E3B_SMOKE_ROOT)
        if a.seed in spec.E3B_SEEDS and (a.cohort != "p4" or set(arms) - set(spec.E3B_ARMS) or a.output_root not in e3b_roots
                                         or a.goal_source != "dataset" or a.outline != "native" or a.world_model != "lewm"):
            raise SystemExit("P1R1-E3B: seeds 6104 and 6105 run the H1-H4 arms on the confirmation cohort, into its own root")
        if a.output_root in e3b_roots and a.seed not in spec.E3B_SEEDS:
            raise SystemExit("P1R1-E3B roots hold seeds 6104 and 6105 only")
        e4_roots = (spec.E4_ROOT, spec.E4_SMOKE_ROOT)
        mppi = any(spec.arm_spec(x).get("family") == "mppi" for x in arms)
        if (mppi or a.output_root in e4_roots) and (
                a.output_root not in e4_roots or a.cohort != "p4" or a.task not in spec.E4_TASKS or a.seed not in spec.SEEDS
                or set(arms) - set(spec.E4_ARMS) or a.goal_source != "dataset" or a.outline != "native"
                or a.world_model != "lewm"):
            raise SystemExit("P1R1-E4: the MPPI arms and the tuned Gaussian, PushT and Cube confirmation starts, its own root")
    out = a.output_root / a.cohort / a.task / f"seed-{a.seed}" / f"shard-{a.shard}"
    out.mkdir(parents=True, exist_ok=True)
    episodes = out / "episodes.jsonl"
    rows = cohorts.read(a.cohort, a.task, a.shard)
    if a.limit is not None:
        rows = rows[: a.limit]
    finished = done_keys(episodes)
    todo = [(r, arm) for r in rows for arm in arms if (arm, r["eval_index"]) not in finished]
    print(json.dumps({"job": os.environ.get("SLURM_JOB_ID"), "out": str(out), "rows": len(rows),
                      "arms": arms, "already_done": len(finished), "todo": len(todo)}), flush=True)
    if not todo:
        return
    torch.set_num_threads(4)
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.use_deterministic_algorithms(True)
    from p1r1.runtime import Runner

    t0 = time.perf_counter()
    runner = Runner(a.task, a.seed, arms, world_model=a.world_model)
    setup = time.perf_counter() - t0
    record = dict(runner.record, outline=a.outline, world_model=a.world_model, cube_reset=a.cube_reset,
                  setup_seconds=setup, gpu=torch.cuda.get_device_name(0), host=platform.node(),
                  python=platform.python_version(), torch=torch.__version__,
                  slurm_job_id=os.environ.get("SLURM_JOB_ID"), started=time.time())
    with (out / f"job-{os.environ.get('SLURM_JOB_ID', 'local')}.json").open("w") as f:
        json.dump(record, f, indent=1, sort_keys=True)
    with torch.inference_mode(), episodes.open("a") as f:
        for r, arm in todo:
            result = runner.run(arm, r, a.cohort, goal_source=a.goal_source, outline=a.outline,
                                cube_reset=a.cube_reset)
            result["gpu"] = record["gpu"]
            f.write(json.dumps(result, sort_keys=True, allow_nan=False) + "\n")
            f.flush()
            os.fsync(f.fileno())
    runner.close()
    print(json.dumps({"finished": len(todo), "seconds": time.perf_counter() - t0}), flush=True)


if __name__ == "__main__":
    sys.exit(main())
