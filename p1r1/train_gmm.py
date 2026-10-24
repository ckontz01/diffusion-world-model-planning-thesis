#!/usr/bin/env python3
"""Train one P1R1 conditional GMM proposer on P1 only.

Mirrors the E10M Gaussian path of train_gdp_cem_e10m_models.py exactly (same latent
and sequence caches, P1 train rows, action standardizer, backbone, AdamW, learning-rate
schedule, EMA, 30,000 updates at batch 1,024, bf16 autocast, gradient clipping, the
same 8,192 checkpoint-validation rows and best-validation checkpointing). Only the
output head and the objective (exact mixture NLL) differ. No P2/P3/P4 data is read.
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import os
import platform
import time
from pathlib import Path

import h5py
import numpy as np
import torch

import train_gdp_cem_e10m_models as e10m
import train_gdp_cem_proposal as e7train
import train_gdp_cem_vp_proposal as e10v
from p1r1 import spec
from p1r1.models import ConditionalGMM, gmm_nll_per_dim

CACHES = {  # run_gdp_cem_e10m_train.slurm
    "pusht": ("lewm-hf-22b330c", 296628, 0, "b98c17f107cbfd5daca8d387d83e034460ff8f2535113a3c05467f68442ef9cb"),
    "reacher": ("lewm", 296647, 1, "e0e202cd5da1d057b0cb6ba423eae1971f15dd38a871ad581c4f683c8eec9479"),
    "cube": ("lewm-hf-b0747c5", 296666, 2, "dede8e8d6941008fbb7c910fa2f07666e8e77c93924c007e244f1a890790a80b"),
}


def cache_paths(task: str):
    artifact, latent_job, index, manifest_sha = CACHES[task]
    base = spec.STABLEWM / f"derived/acid-alternative-v1/{task}/{artifact}"
    latent = base / f"p1-flat-latents-job-{latent_job}"
    sequence = base / f"gdp-cem-sequence-cache-job-297698-{index}"
    return latent, sequence, manifest_sha


@torch.inference_mode()
def validate(model, store, positions, device) -> dict:
    model.eval()
    losses = []
    for start in range(0, len(positions), e10m.VALIDATION_BATCH_SIZE):
        current, goal, clean = store.batch(positions[start:start + e10m.VALIDATION_BATCH_SIZE], validation=True)
        current, goal, clean = current.to(device), goal.to(device), clean.to(device)
        with torch.autocast("cuda", dtype=torch.bfloat16):
            logits, means, log_stds = model(current, goal)
        losses.append(gmm_nll_per_dim(logits, means, log_stds, clean).cpu())
    nll = float(torch.cat(losses).double().mean())
    return {"mixture_nll_per_dim": nll}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--task", choices=spec.TASKS, required=True)
    p.add_argument("--seed", type=int, choices=spec.ALL_SEEDS, required=True)  # P1R1-E3B adds seeds 6104 and 6105
    p.add_argument("--modes", type=int, choices=(4, 8), required=True)
    p.add_argument("--output-dir", type=Path, required=True)
    a = p.parse_args()
    if a.output_dir.exists() and any(a.output_dir.iterdir()):
        raise SystemExit("refusing nonempty GMM training output")
    latent_dir, sequence_dir, manifest_sha = cache_paths(a.task)
    seq_manifest_path = sequence_dir / "manifest.json"
    if e10v.sha256_file(seq_manifest_path) != manifest_sha:
        raise RuntimeError("sequence-cache manifest differs from the E10M binding")
    started = time.time()
    with h5py.File(latent_dir / "latents.h5", "r") as h:
        latents = np.asarray(h["latent"][:], dtype=np.float32)
    with h5py.File(sequence_dir / "sequences.h5", "r") as h:
        source_index = np.asarray(h["source_index"][:], dtype=np.int64)
        goal_index = np.asarray(h["goal_index"][:], dtype=np.int64)
        role = np.asarray(h["role"][:], dtype=np.uint8)
        macro_actions = np.asarray(h["action"][:], dtype=np.float32)
        latent_mean = np.asarray(h["stats/latent_mean"][:], dtype=np.float32)
        latent_std = np.asarray(h["stats/latent_std"][:], dtype=np.float32)
        robust_low = np.asarray(h["stats/p1_train_action_robust_low"][:], dtype=np.float32)
        robust_high = np.asarray(h["stats/p1_train_action_robust_high"][:], dtype=np.float32)
    seq_manifest = json.loads(seq_manifest_path.read_text())
    dim = int(seq_manifest["primitive_action_dim"])
    actions = macro_actions.reshape(len(macro_actions), e10v.ACTION_HORIZON, dim)
    action_mean, action_std = e7train.fit_action_standardizer(actions, role, dim)
    store = e7train.ArrayStore(
        condition="diffusion_true", task=a.task, latents=latents, source_index=source_index,
        goal_index=goal_index, actions=actions, role=role, latent_mean=latent_mean,
        latent_std=latent_std, action_mean=action_mean, action_std=action_std,
    )
    checkpoint_rows, _, _, row_selection = e10m.select_confirmation_rows(store.validation_rows, task=a.task)
    positions = np.searchsorted(store.validation_rows, checkpoint_rows)
    if not np.array_equal(store.validation_rows[positions], checkpoint_rows):
        raise RuntimeError("checkpoint row conversion differs")

    torch.manual_seed(a.seed); np.random.seed(a.seed); torch.cuda.manual_seed_all(a.seed)
    torch.backends.cudnn.benchmark = False; torch.backends.cudnn.deterministic = True
    torch.use_deterministic_algorithms(True)
    device = torch.device("cuda")
    config = {"latent_dim": 192, "primitive_action_dim": dim, "action_horizon": e10v.ACTION_HORIZON,
              "width": e10v.WIDTH, "depth": e10v.DEPTH, "time_embedding_dim": e10v.TIME_EMBEDDING_DIM}
    model = ConditionalGMM(modes=a.modes, **config).to(device)
    ema = copy.deepcopy(model).eval().requires_grad_(False)
    parameter_count = sum(x.numel() for x in model.parameters())
    optimizer = torch.optim.AdamW(model.parameters(), lr=e10v.LEARNING_RATE, betas=(0.9, 0.999),
                                  weight_decay=e10v.WEIGHT_DECAY)
    batch_generator = torch.Generator(device="cpu").manual_seed(
        e10v.derived_seed(f"p1r1-gmm-batches|{a.task}|seed={a.seed}|m={a.modes}"))
    a.output_dir.mkdir(parents=True, exist_ok=True)
    trace_path, ckpt = a.output_dir / "training.jsonl", a.output_dir / "best.pt"
    best, best_step, best_val = math.inf, -1, None
    with trace_path.open("x") as trace:
        for step in range(1, e10v.TRAIN_STEPS + 1):
            model.train()
            pos = torch.randint(len(store.train_rows), (e10v.BATCH_SIZE,), generator=batch_generator).numpy()
            current, goal, clean = store.batch(pos, validation=False)
            current, goal, clean = current.to(device), goal.to(device), clean.to(device)
            optimizer.zero_grad(set_to_none=True)
            with torch.autocast("cuda", dtype=torch.bfloat16):
                logits, means, log_stds = model(current, goal)
            loss = gmm_nll_per_dim(logits, means, log_stds, clean).mean()
            if not torch.isfinite(loss):
                raise RuntimeError("GMM loss is non-finite")
            loss.backward()
            grad = torch.nn.utils.clip_grad_norm_(model.parameters(), e10v.GRADIENT_CLIP)
            if not torch.isfinite(grad):
                raise RuntimeError("GMM gradient norm is non-finite")
            rate = e10v.learning_rate(step)
            for g in optimizer.param_groups:
                g["lr"] = rate
            optimizer.step()
            e10v.update_ema(ema, model)
            if step % e10v.VALIDATION_EVERY == 0:
                metrics = validate(ema, store, positions, device)
                trace.write(json.dumps({"step": step, "train_nll_per_dim": float(loss.detach().cpu()),
                                        "gradient_norm": float(grad.detach().cpu()), "learning_rate": rate,
                                        "validation": metrics}, sort_keys=True) + "\n")
                trace.flush()
                if metrics["mixture_nll_per_dim"] < best:
                    best, best_step, best_val = metrics["mixture_nll_per_dim"], step, metrics
                    payload = {
                        "kind": "p1r1_gmm_checkpoint", "proposal_kind": "gmm", "task": a.task, "seed": a.seed,
                        "modes": a.modes, "model_config": config,
                        "state_dict": e10v.cpu_state_dict(model), "ema_state_dict": e10v.cpu_state_dict(ema),
                        "latent_mean": torch.from_numpy(latent_mean), "latent_std": torch.from_numpy(latent_std),
                        "action_mean": torch.from_numpy(action_mean), "action_std": torch.from_numpy(action_std),
                        "robust_low": torch.from_numpy(robust_low), "robust_high": torch.from_numpy(robust_high),
                        "best_step": best_step, "best_validation": best_val, "parameter_count": parameter_count,
                        "row_selection": row_selection,
                    }
                    e10v.atomic_torch_save(ckpt, payload)
    summary = {
        "status": "ok", "kind": "p1r1_gmm_training", "task": a.task, "seed": a.seed, "modes": a.modes,
        "model_config": config, "parameter_count": parameter_count, "best_step": best_step,
        "best_validation": best_val, "checkpoint": str(ckpt), "checkpoint_sha256": e10v.sha256_file(ckpt),
        "training_trace_sha256": e10v.sha256_file(trace_path),
        "sequence_manifest_sha256": manifest_sha, "elapsed_seconds": time.time() - started,
        "optimization": {"optimizer": "AdamW", "peak_learning_rate": e10v.LEARNING_RATE,
                         "batch_size": e10v.BATCH_SIZE, "train_steps": e10v.TRAIN_STEPS, "ema_decay": e10v.EMA_DECAY},
        "runtime": {"python": platform.python_version(), "torch": torch.__version__,
                    "gpu": torch.cuda.get_device_name(0), "host": platform.node(),
                    "slurm_job_id": os.environ.get("SLURM_JOB_ID")},
        "data_partitions_read": ["P1"],
    }
    (a.output_dir / "summary.json").write_text(json.dumps(summary, indent=1, sort_keys=True))
    print(json.dumps(summary, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
