#!/usr/bin/env python3
"""P1R1-E6D: availability and selection of the first-decision candidate banks (STAGE2-HYPOTHESES.md, E6 amendment 1 (i)),
for the original proposers, run before the Stage 1 submission (docs/p1r1/P1R1-E6D-PROTOCOL.md).

For one (cohort, block, shard) of PushT and each requested K = 300 proposal arm: at each start's first decision, the bank
of 300 candidates the arm draws (its own streams, exactly as in its episodes), the world model's cost of each, and the
candidate the arm executes. Every candidate is then executed open-loop from the start state for the 25 primitive actions
the planner would execute from it (its first five planning steps unfolded and inverse-transformed by the planner's action
scaler, as swm.policy.WorldModelPolicy does) on the unwrapped environment, which reproduces stepping through the wrapped
one bitwise (checked before this study). A candidate is useful if the native success condition holds after any of its
actions. The arm's closed-loop episode runs in the same job as a check: its success within its first 25 actions must equal
the usefulness of the executed candidate, whose actions it executes.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import sys
import time
from pathlib import Path

import numpy as np
import torch

from p1r1 import cohort as cohorts
from p1r1 import spec

TASK = "pusht"


def unfold(candidate: torch.Tensor, shape, scaler) -> list[np.ndarray]:
    """The primitive actions WorldModelPolicy executes for one plan (horizon 5, receding horizon 5, action block 5)."""
    plan = candidate[None, :5].reshape(1, spec.CADENCE, -1)
    return [scaler.inverse_transform(a.reshape(*shape).numpy()) for a in plan.transpose(0, 1)]


def rotation(a: float, b: float) -> float:
    return float(abs((a - b + np.pi) % (2 * np.pi) - np.pi))


def first_decision(runner, arm: str, row: dict, cohort: str, goal_source: str) -> dict:
    from dtv_success_cost.episode import success as endpoint
    from p1r1.outline import environment  # the corrected renderer, as the goal-property cells

    seeds = spec.episode_seeds(TASK, runner.seed, row["eval_index"], spec.seed_cohort(cohort))
    data, target, pixels = runner.source(row)
    np.random.seed(seeds["environment"])
    torch.manual_seed(seeds["planner"])
    torch.cuda.manual_seed_all(seeds["planner"])
    world, reset = environment(TASK, data, target, seeds["environment"])
    started = time.perf_counter()
    try:
        solver, _, cost = runner.solver(arm, seeds)
        seen: dict = {}
        get_cost, solve = cost.get_cost, solver.solve

        def capture_cost(info, candidates):
            out = get_cost(info, candidates)
            if "candidates" not in seen:
                seen["candidates"] = candidates.detach().cpu().clone()
                seen["costs"] = out.detach().float().cpu().clone()
            return out

        def capture_solve(info, init_action=None):
            out = solve(info, init_action=init_action)
            seen.setdefault("plan", out["actions"].detach().cpu().clone())
            return out

        cost.get_cost, solver.solve = capture_cost, capture_solve
        swm = runner.swm
        policy = swm.policy.WorldModelPolicy(solver, swm.PlanConfig(horizon=5, receding_horizon=5, action_block=5),
                                             process={"action": runner.action_scaler}, transform=runner.transform)
        world.set_policy(policy)
        reset()
        native = world.envs.unwrapped.envs[0].unwrapped
        runner._verify_initial(native, data)
        goal = runner.rendered_goal(world, row, target, seeds, start=data) if (pixels is None or goal_source == "render") \
            else pixels[None, None]
        info = dict(world.infos)
        info["goal"] = goal
        first_action = policy.get_action(info)
        cands, costs, plan = seen["candidates"][0], seen["costs"][0], seen["plan"][0]
        if cands.shape[0] != 300:
            raise RuntimeError(f"bank of {cands.shape[0]} candidates")
        chosen = [i for i in range(len(cands)) if torch.equal(cands[i], plan)]
        if not chosen:
            raise RuntimeError("the executed plan is not in the bank")
        shape = world.envs.action_space.shape
        if not np.array_equal(unfold(plan, shape, runner.action_scaler)[0], first_action):
            raise RuntimeError("the unfolded first action differs from the policy's")
        goal_state = np.asarray(target["state"], dtype=np.float64)
        hit, metric, rot = [], [], []
        for c in cands:
            reset()
            step = 0
            for t, a in enumerate(unfold(c, shape, runner.action_scaler)):
                native.step(a[0])
                found = endpoint(TASK, runner._evidence(native))
                if found != runner._native_success(native):
                    raise RuntimeError("native success and independent endpoint differ")
                if found:
                    step = t + 1
                    break
            s = np.asarray(native._get_obs(), dtype=np.float64)
            hit.append(step)
            metric.append(round(float(np.linalg.norm(goal_state[:4] - s[:4])), 4))
            rot.append(round(rotation(goal_state[4], s[4]), 5))
        return {"chosen": chosen[0], "chosen_ties": len(chosen), "costs": costs.tolist(),
                "hit_step": hit, "metric": metric, "rotation": rot, "bank_seconds": time.perf_counter() - started}
    finally:
        world.close()


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--cohort", choices=("p4", "gpp"), required=True)
    p.add_argument("--seed", type=int, choices=spec.SEEDS, required=True)
    p.add_argument("--shard", type=int, required=True)
    p.add_argument("--arms", required=True)
    p.add_argument("--limit", type=int, default=None)
    p.add_argument("--output-root", type=Path, default=spec.E6D_ROOT)
    p.add_argument("--goal-source", choices=("dataset", "render"), default="dataset")
    p.add_argument("--outline", choices=("dataset",), default="dataset")
    a = p.parse_args()
    arms = [x for x in a.arms.split(",") if x]
    if set(arms) - set(spec.E6D_ARMS) or a.output_root not in (spec.E6D_ROOT, spec.E6D_SMOKE_ROOT) or (
            a.cohort == "p4" and a.goal_source != "render"):
        raise SystemExit("P1R1-E6D: the K = 300 proposal arms, cells F (p4, rendered goals) and P (gpp), its own roots")
    out = a.output_root / a.cohort / TASK / f"seed-{a.seed}" / f"shard-{a.shard}"
    out.mkdir(parents=True, exist_ok=True)
    banks = out / "banks.jsonl"
    done = set()
    if banks.exists():
        done = {(r["arm"], r["eval_index"]) for r in map(json.loads, banks.read_text().splitlines()) if r}
    rows = cohorts.read(a.cohort, TASK, a.shard)[: a.limit]
    todo = [(r, arm) for r in rows for arm in arms if (arm, r["eval_index"]) not in done]
    print(json.dumps({"job": os.environ.get("SLURM_JOB_ID"), "out": str(out), "rows": len(rows), "todo": len(todo)}),
          flush=True)
    if not todo:
        return
    torch.set_num_threads(4)
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.use_deterministic_algorithms(True)
    from p1r1.runtime import Runner

    runner = Runner(TASK, a.seed, arms)
    gpu = torch.cuda.get_device_name(0)
    with (out / f"job-{os.environ.get('SLURM_JOB_ID', 'local')}.json").open("w") as f:
        json.dump(dict(runner.record, gpu=gpu, host=platform.node(), cohort=a.cohort, started=time.time()), f, indent=1)
    with torch.inference_mode(), banks.open("a") as f:
        for r, arm in todo:
            bank = first_decision(runner, arm, r, a.cohort, a.goal_source)
            ep = runner.run(arm, r, a.cohort, goal_source=a.goal_source, outline=a.outline)
            first_chunk = bool(ep["success"] and ep["actions"] <= spec.CADENCE)
            executed = bank["hit_step"][bank["chosen"]] > 0
            rec = {"study": "P1R1-E6D", "cohort": a.cohort, "task": TASK, "seed": a.seed, "arm": arm,
                   "eval_index": r["eval_index"], "episode_id": r.get("episode_id"), "start_step": r.get("start_step"),
                   **({"controller": r["controller"], "goal_step": r["goal_step"]} if "goal_step" in r else {}),
                   **bank, "episode_success": bool(ep["success"]), "episode_actions": ep["actions"],
                   "episode_first_chunk_success": first_chunk, "executed_matches_episode": first_chunk == executed,
                   "gpu": gpu}
            f.write(json.dumps(rec, sort_keys=True, allow_nan=False) + "\n")
            f.flush()
            os.fsync(f.fileno())
    runner.close()


if __name__ == "__main__":
    sys.exit(main())
