#!/usr/bin/env python3
"""Clean P1R1 episode worker wrapping frozen p1r1.runtime.Runner without overwriting any historical P1R1 roots.

Supports:
  - Standard P1R1 arms (random_k300, prism_h25_k128, prism_endframe_k128, mppi_k128, gauss_tuned_k300, etc.)
  - Optional custom proposer checkpoint directory (--proposer-dir) for E6 retrained diffusion & Gaussian checkpoints.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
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


def load_custom_proposer(ckpt_path: Path, device: torch.device):
    from gdp_cem_models import ConditionalDiagonalGaussian, VelocityActionDiffusion

    payload = torch.load(ckpt_path, map_location="cpu", weights_only=False)
    pk = payload["proposal_kind"]
    cfg = payload["model_config"]
    model = VelocityActionDiffusion(**cfg) if pk == "velocity_diffusion" else ConditionalDiagonalGaussian(**cfg)
    model.load_state_dict(payload["ema_state_dict"], strict=True)
    model = model.to(device).eval().requires_grad_(False)
    return model, payload


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--cohort", required=True)
    p.add_argument("--task", choices=spec.TASKS, required=True)
    p.add_argument("--seed", type=int, choices=spec.ALL_SEEDS, required=True)
    p.add_argument("--shard", type=int, required=True)
    p.add_argument("--arms", required=True)
    p.add_argument("--limit", type=int, default=None)
    p.add_argument("--output-root", type=Path, required=True)
    p.add_argument("--goal-source", choices=("dataset", "render"), default="dataset")
    p.add_argument("--outline", choices=("native", "dataset"), default="dataset")
    p.add_argument("--study-tag", default="P1R1-EXT")
    p.add_argument("--proposer-dir", type=Path, default=None, help="Directory holding {vp_true,gaussian_true}/seed-{seed}/best.pt")
    p.add_argument("--clip-bounds", choices=("fitted", "original"), default="fitted",
                   help="Action-clipping bounds when loading custom proposers: fitted (checkpoint) or original (base P1)")
    a = p.parse_args()

    # Safety guard: NEVER write into any historical p1r1* directory
    if "p1r1-ext" not in str(a.output_root):
        raise SystemExit(f"Refusing non-p1r1-ext output_root: {a.output_root}")

    arms = [x for x in a.arms.split(",") if x]
    out_dir = a.output_root / a.cohort / a.task / f"seed-{a.seed}" / f"shard-{a.shard}"
    out_dir.mkdir(parents=True, exist_ok=True)
    ep_path = out_dir / "episodes.jsonl"
    done = done_keys(ep_path)
    rows = cohorts.read(a.cohort, a.task, a.shard)[: a.limit]
    todo = [(r, arm) for r in rows for arm in arms if (arm, r["eval_index"]) not in done]
    print(json.dumps({"job": os.environ.get("SLURM_JOB_ID"), "out": str(out_dir), "todo": len(todo)}), flush=True)
    if not todo:
        return

    torch.set_num_threads(4)
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.use_deterministic_algorithms(True)
    from p1r1.runtime import Runner

    runner = Runner(a.task, a.seed, arms)
    if a.proposer_dir is not None:
        # Swap in custom E6 trained diffusion / Gaussian checkpoints (each keeps its own trained normalization;
        # optional --clip-bounds original enforces the base P1 action-clipping bounds as a common-bound control).
        if "velocity" in runner.models:
            orig_vp_payload = runner.models["velocity"][1]
            vp_ckpt = a.proposer_dir / "vp_true" / f"seed-{a.seed}" / "best.pt"
            vp_model, vp_payload = load_custom_proposer(vp_ckpt, runner.device)
            if a.clip_bounds == "original":
                vp_payload = dict(vp_payload, robust_low=orig_vp_payload["robust_low"], robust_high=orig_vp_payload["robust_high"])
            runner.models["velocity"] = (vp_model, vp_payload)
            runner.record["custom_velocity_ckpt"] = str(vp_ckpt)
            runner.record["velocity_clip_bounds_mode"] = a.clip_bounds
            runner.record["velocity_robust_low"] = [float(x) for x in vp_payload["robust_low"]]
            runner.record["velocity_robust_high"] = [float(x) for x in vp_payload["robust_high"]]
        if "gaussian" in runner.models:
            orig_g_payload = runner.models["gaussian"][1]
            g_ckpt = a.proposer_dir / "gaussian_true" / f"seed-{a.seed}" / "best.pt"
            g_model, g_payload = load_custom_proposer(g_ckpt, runner.device)
            if a.clip_bounds == "original":
                g_payload = dict(g_payload, robust_low=orig_g_payload["robust_low"], robust_high=orig_g_payload["robust_high"])
            runner.models["gaussian"] = (g_model, g_payload)
            runner.record["custom_gaussian_ckpt"] = str(g_ckpt)
            runner.record["gaussian_clip_bounds_mode"] = a.clip_bounds
            runner.record["gaussian_robust_low"] = [float(x) for x in g_payload["robust_low"]]
            runner.record["gaussian_robust_high"] = [float(x) for x in g_payload["robust_high"]]

    gpu = torch.cuda.get_device_name(0)
    with (out_dir / f"job-{os.environ.get('SLURM_JOB_ID', 'local')}.json").open("w") as f:
        json.dump(dict(runner.record, study=a.study_tag, gpu=gpu, host=platform.node(), cohort=a.cohort, started=time.time()), f, indent=1)

    t0 = time.perf_counter()
    with torch.inference_mode(), ep_path.open("a") as f:
        for r, arm in todo:
            ep = runner.run(arm, r, a.cohort, goal_source=a.goal_source, outline=a.outline)
            ep["study"] = a.study_tag
            ep["gpu"] = gpu
            f.write(json.dumps(ep, sort_keys=True, allow_nan=False) + "\n")
            f.flush()
            os.fsync(f.fileno())
    runner.close()
    print(json.dumps({"finished": len(todo), "seconds": round(time.perf_counter() - t0, 2)}), flush=True)


if __name__ == "__main__":
    main()
