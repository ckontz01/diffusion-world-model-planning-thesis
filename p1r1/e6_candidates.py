#!/usr/bin/env python3
"""P1R1-E6 Amendment 1(i): First-decision candidate-bank availability & selection for retrained E6 proposers."""
from __future__ import annotations

import argparse
import json
import os
import platform
import sys
import time
import warnings
from pathlib import Path

import torch

warnings.filterwarnings("ignore", category=UserWarning)

from p1r1 import cohort as cohorts
from p1r1 import spec
from p1r1.candidates import TASK, first_decision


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
    p.add_argument("--cohort", choices=("p4", "gpp"), required=True)
    p.add_argument("--seed", type=int, choices=spec.SEEDS, required=True)
    p.add_argument("--shard", type=int, required=True)
    p.add_argument("--arms", default="vp_k300,gauss_tuned_k300,gauss_k300")
    p.add_argument("--proposer-dir", type=Path, required=True)
    p.add_argument("--output-root", type=Path, required=True)
    p.add_argument("--goal-source", choices=("dataset", "render"), default="dataset")
    p.add_argument("--study-tag", default="P1R1-E6-BANKS")
    a = p.parse_args()
    if "p1r1-ext" not in str(a.output_root):
        raise SystemExit(f"Refusing non-p1r1-ext output_root: {a.output_root}")

    arms = [x for x in a.arms.split(",") if x]
    out = a.output_root / a.cohort / TASK / f"seed-{a.seed}" / f"shard-{a.shard}"
    out.mkdir(parents=True, exist_ok=True)
    banks = out / "banks.jsonl"
    done = set()
    if banks.exists():
        done = {(r["arm"], r["eval_index"]) for r in map(json.loads, banks.read_text().splitlines()) if r}
    rows = cohorts.read(a.cohort, TASK, a.shard)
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
    if "velocity" in runner.models:
        vp_ckpt = a.proposer_dir / "vp_true" / f"seed-{a.seed}" / "best.pt"
        runner.models["velocity"] = load_custom_proposer(vp_ckpt, runner.device)
        runner.record["custom_velocity_ckpt"] = str(vp_ckpt)
    if "gaussian" in runner.models:
        g_ckpt = a.proposer_dir / "gaussian_true" / f"seed-{a.seed}" / "best.pt"
        runner.models["gaussian"] = load_custom_proposer(g_ckpt, runner.device)
        runner.record["custom_gaussian_ckpt"] = str(g_ckpt)

    gpu = torch.cuda.get_device_name(0)
    t0 = time.perf_counter()
    with torch.inference_mode(), banks.open("a") as f:
        for r, arm in todo:
            bank = first_decision(runner, arm, r, a.cohort, a.goal_source)
            rec = {
                "study": a.study_tag,
                "cohort": a.cohort,
                "task": TASK,
                "seed": a.seed,
                "arm": arm,
                "eval_index": r["eval_index"],
                "episode_id": r.get("episode_id"),
                "start_step": r.get("start_step"),
                **bank,
                "gpu": gpu,
            }
            f.write(json.dumps(rec, sort_keys=True, allow_nan=False) + "\n")
            f.flush()
            os.fsync(f.fileno())
    runner.close()
    print(json.dumps({"finished": len(todo), "seconds": round(time.perf_counter() - t0, 2)}), flush=True)


if __name__ == "__main__":
    sys.exit(main())
