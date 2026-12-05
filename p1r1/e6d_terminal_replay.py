#!/usr/bin/env python3
"""P1R1-E6D Terminal Replay: Full-horizon 25-step candidate replay + block-only predicate + realized terminal latent cost.

Validates bitwise/numerical agreement on costs, chosen candidate, and first-hit step against saved P1R1-E6D banks,
then runs all 25 actions without breaking on first hit to measure:
  - hit_step (anytime native joint predicate; verified == saved E6D)
  - terminal_success (native joint predicate at action 25)
  - block_only_hit_step (anytime block xy < 20 & rot < pi/9)
  - block_only_terminal_success (block-only at action 25)
  - terminal_dist_4d, terminal_block_dist, terminal_rot (at action 25)
  - realized_latent_cost: ||E(o_25) - z_g||_2^2 via frozen Le-WM encoder (separates dynamics error vs encoder/objective)
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import sys
import time
import warnings
from pathlib import Path

warnings.filterwarnings("ignore", category=UserWarning)

import numpy as np
import torch
from torchvision import tv_tensors

from p1r1 import cohort as cohorts
from p1r1 import spec
from p1r1.candidates import TASK, rotation, unfold

BLOCK_DIST_THRESH = 20.0
ROT_THRESH = float(np.pi / 9.0)


def batch_encode_frames(wm, transform, frames: list[np.ndarray], device: torch.device, batch_size: int = 64) -> torch.Tensor:
    embs = []
    for i in range(0, len(frames), batch_size):
        chunk = frames[i : i + batch_size]
        xs = [transform(tv_tensors.Image(np.transpose(im, (2, 0, 1)))) for im in chunk]
        x = torch.stack(xs, dim=0).unsqueeze(1).to(device)  # (B, 1, C, H, W)
        e = wm.encode({"pixels": x})["emb"][:, -1].float().cpu()  # (B, D)
        embs.append(e)
    return torch.cat(embs, dim=0)


def replay_bank(runner, arm: str, row: dict, cohort: str, goal_source: str, saved_bank: dict | None) -> dict:
    from dtv_success_cost.episode import success as endpoint
    from p1r1.outline import environment

    seeds = spec.episode_seeds(TASK, runner.seed, row["eval_index"], spec.seed_cohort(cohort))
    data, target, pixels = runner.source(row)
    np.random.seed(seeds["environment"])
    torch.manual_seed(seeds["planner"])
    torch.cuda.manual_seed_all(seeds["planner"])
    world, reset = environment(TASK, data, target, seeds["environment"])
    t0 = time.perf_counter()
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
        policy = swm.policy.WorldModelPolicy(
            solver,
            swm.PlanConfig(horizon=5, receding_horizon=5, action_block=5),
            process={"action": runner.action_scaler},
            transform=runner.transform,
        )
        world.set_policy(policy)
        reset()
        native = world.envs.unwrapped.envs[0].unwrapped
        runner._verify_initial(native, data)
        goal = (
            runner.rendered_goal(world, row, target, seeds, start=data)
            if (pixels is None or goal_source == "render")
            else pixels[None, None]
        )
        goal_img = np.asarray(goal[0, 0], dtype=np.uint8)
        info = dict(world.infos)
        info["goal"] = goal
        _ = policy.get_action(info)
        cands, costs, plan = seen["candidates"][0], seen["costs"][0], seen["plan"][0]
        chosen = [i for i in range(len(cands)) if torch.equal(cands[i], plan)][0]
        shape = world.envs.action_space.shape
        goal_state = np.asarray(target["state"], dtype=np.float64)

        # Verify render parity between world.infos["pixels"] and native.render() on start frame
        start_world = np.asarray(world.infos["pixels"][0, 0], dtype=np.uint8)
        start_native = np.asarray(native.render(), dtype=np.uint8)
        if start_native.shape != start_world.shape:
            from PIL import Image
            resize_needed = start_world.shape[:2]
            start_native_r = np.asarray(Image.fromarray(start_native).resize((resize_needed[1], resize_needed[0])))
        else:
            resize_needed = None
            start_native_r = start_native
        render_parity_max_diff = int(np.abs(start_native_r.astype(np.int16) - start_world.astype(np.int16)).max())

        hit_step = []
        term_succ = []
        blk_hit_step = []
        blk_term_succ = []
        term_dist_4d = []
        term_blk_dist = []
        term_rot = []
        term_frames = []

        from PIL import Image

        for c in cands:
            reset()
            hs = 0
            bhs = 0
            last_found = False
            last_blk = False
            for t, a in enumerate(unfold(c, shape, runner.action_scaler)):
                native.step(a[0])
                found = endpoint(TASK, runner._evidence(native))
                s = np.asarray(native._get_obs(), dtype=np.float64)
                bdist = float(np.linalg.norm(goal_state[2:4] - s[2:4]))
                rot = rotation(goal_state[4], s[4])
                blk_ok = bool((bdist < BLOCK_DIST_THRESH) and (rot < ROT_THRESH))
                if found and hs == 0:
                    hs = t + 1
                if blk_ok and bhs == 0:
                    bhs = t + 1
                last_found = bool(found)
                last_blk = blk_ok
            s = np.asarray(native._get_obs(), dtype=np.float64)
            hit_step.append(hs)
            term_succ.append(1 if last_found else 0)
            blk_hit_step.append(bhs)
            blk_term_succ.append(1 if last_blk else 0)
            term_dist_4d.append(round(float(np.linalg.norm(goal_state[:4] - s[:4])), 4))
            term_blk_dist.append(round(float(np.linalg.norm(goal_state[2:4] - s[2:4])), 4))
            term_rot.append(round(rotation(goal_state[4], s[4]), 5))
            fr = np.asarray(native.render(), dtype=np.uint8)
            if resize_needed is not None:
                fr = np.asarray(Image.fromarray(fr).resize((resize_needed[1], resize_needed[0])))
            term_frames.append(fr)

        # Encode goal frame + all 300 realized terminal frames with frozen Le-WM encoder
        transform = runner.transform["goal"]
        z_g = batch_encode_frames(runner.wm, transform, [goal_img], runner.device, batch_size=1)[0]  # (D,)
        z_term = batch_encode_frames(runner.wm, transform, term_frames, runner.device, batch_size=64)  # (300, D)
        diff_sq = (z_term - z_g[None, :]) ** 2
        real_cost_mean = diff_sq.mean(dim=1).tolist()
        real_cost_sum = diff_sq.sum(dim=1).tolist()

        # Validation against saved E6D bank
        val = {"saved_found": saved_bank is not None}
        if saved_bank is not None:
            val["hit_step_exact"] = (hit_step == saved_bank["hit_step"])
            val["chosen_exact"] = (chosen == int(saved_bank["chosen"]))
            val["cost_max_abs_diff"] = float(np.max(np.abs(np.asarray(costs.tolist()) - np.asarray(saved_bank["costs"]))))
            if not val["hit_step_exact"] or not val["chosen_exact"] or val["cost_max_abs_diff"] > 1e-3:
                raise RuntimeError(f"E6D validation mismatch for {cohort}/{arm}/{runner.seed}/{row['eval_index']}: {val}")

        return {
            "study": "P1R1-E6D-TERMINAL-REPLAY",
            "cohort": cohort,
            "task": TASK,
            "seed": runner.seed,
            "arm": arm,
            "eval_index": row["eval_index"],
            "episode_id": row.get("episode_id"),
            "start_step": row.get("start_step"),
            "chosen": chosen,
            "costs_pred": [round(float(x), 6) for x in costs.tolist()],
            "costs_real_mean": [round(float(x), 6) for x in real_cost_mean],
            "costs_real_sum": [round(float(x), 4) for x in real_cost_sum],
            "hit_step": hit_step,
            "terminal_success": term_succ,
            "block_only_hit_step": blk_hit_step,
            "block_only_terminal_success": blk_term_succ,
            "terminal_dist_4d": term_dist_4d,
            "terminal_blk_dist": term_blk_dist,
            "terminal_rot": term_rot,
            "render_parity_max_diff": render_parity_max_diff,
            "validation": val,
            "replay_seconds": round(time.perf_counter() - t0, 3),
        }
    finally:
        world.close()


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--cohort", choices=("p4", "gpp"), required=True)
    p.add_argument("--seed", type=int, choices=spec.SEEDS, required=True)
    p.add_argument("--shard", type=int, required=True)
    p.add_argument("--arms", default="vp_k300,gauss_tuned_k300,gauss_k300")
    p.add_argument("--limit", type=int, default=None)
    p.add_argument("--output-root", type=Path, required=True)
    a = p.parse_args()
    arms = [x for x in a.arms.split(",") if x]
    goal_source = "render" if a.cohort == "p4" else "dataset"

    # Load saved E6D banks for strict validation
    saved_path = spec.E6D_ROOT / a.cohort / TASK / f"seed-{a.seed}" / f"shard-{a.shard}" / "banks.jsonl"
    saved_map = {}
    if saved_path.exists():
        for line in saved_path.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                saved_map[(r["arm"], r["eval_index"])] = r

    out = a.output_root / a.cohort / TASK / f"seed-{a.seed}" / f"shard-{a.shard}"
    out.mkdir(parents=True, exist_ok=True)
    banks = out / "replay_banks.jsonl"
    done = set()
    if banks.exists():
        done = {(r["arm"], r["eval_index"]) for r in map(json.loads, banks.read_text().splitlines()) if r}
    rows = cohorts.read(a.cohort, TASK, a.shard)[: a.limit]
    todo = [(r, arm) for r in rows for arm in arms if (arm, r["eval_index"]) not in done]
    print(json.dumps({"job": os.environ.get("SLURM_JOB_ID"), "out": str(out), "todo": len(todo)}), flush=True)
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
    with torch.inference_mode(), banks.open("a") as f:
        for r, arm in todo:
            rec = replay_bank(runner, arm, r, a.cohort, goal_source, saved_map.get((arm, r["eval_index"])))
            rec["gpu"] = gpu
            f.write(json.dumps(rec, sort_keys=True, allow_nan=False) + "\n")
            f.flush()
            os.fsync(f.fileno())
            print(
                f"  ok {a.cohort}/{arm}/idx={r['eval_index']} {rec['replay_seconds']}s parity={rec['render_parity_max_diff']} val={rec['validation']}",
                flush=True,
            )
    runner.close()


if __name__ == "__main__":
    main()
