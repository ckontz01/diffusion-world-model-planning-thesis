#!/usr/bin/env python3
"""P1R1-E1 proposers on DINO-WM latents (docs/p1r1/P1R1-E1-PROTOCOL.md).

The confirmation study's E10M training loop (cluster/prometheus/train_gdp_cem_e10m_models.py) with one change,
the conditioning latent: the E1 cache's DINO-WM latents (p1r1.e1_cache) and their training
statistics replace LeWorldModel's. Everything else is the confirmation study's: the PushT sequence cache's
indices, actions, roles and robust bounds, the action standardiser, the FiLM residual backbone, the
optimisation, the EMA, the fixed validation rows and banks, the checkpoint rule and the derived
random streams.

  python -m p1r1.e1_train --grid G --condition vp_true|gaussian_true --seed 6101|6102|6103
  python -m p1r1.e1_train --select   (pilot rule: the grid whose seed-6101 velocity model has the
                                      lower fixed validation objective, conditional_velocity_mse)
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

from p1r1 import dino, spec

CONDITIONS = ("vp_true", "gaussian_true")


def select() -> None:
    if spec.E1_POOLING.exists():
        raise SystemExit("the pooling is already selected")
    objective = {}
    for g in spec.E1_GRIDS:
        d = spec.e1_checkpoint_dir(g, "vp_true", 6101)
        summary = json.loads((d / "summary.json").read_text())
        if summary.get("status") != "ok" or summary.get("grid") != g or dino.sha(d / "best.pt") != summary["checkpoint_sha256"]:
            raise RuntimeError(f"pilot model for grid {g} is incomplete")
        objective[g] = {"conditional_velocity_mse": summary["best_validation"]["conditional_velocity_mse"],
                        "best_step": summary["best_step"], "checkpoint_sha256": summary["checkpoint_sha256"]}
    grid = min(spec.E1_GRIDS, key=lambda g: (objective[g]["conditional_velocity_mse"], g))
    record = {"study": "P1R1-E1", "rule": "lower seed-6101 velocity validation objective (conditional_velocity_mse)",
              "grid": grid, "pilot": {str(g): v for g, v in objective.items()}, "selected_at": time.time()}
    spec.E1_POOLING.parent.mkdir(parents=True, exist_ok=True)
    spec.E1_POOLING.write_text(json.dumps(record, indent=1, sort_keys=True))
    print(json.dumps(record, indent=1, sort_keys=True))


def main() -> None:
    import train_gdp_cem_e10m_models as e10m
    import train_gdp_cem_proposal as e7train
    import train_gdp_cem_vp_proposal as e10v
    from gdp_cem_models import ConditionalDiagonalGaussian, CosineDiffusionSchedule, VelocityActionDiffusion

    p = argparse.ArgumentParser()
    p.add_argument("--grid", type=int, choices=spec.E1_GRIDS)
    p.add_argument("--condition", choices=CONDITIONS)
    p.add_argument("--seed", type=int, choices=spec.SEEDS)
    p.add_argument("--select", action="store_true")
    a = p.parse_args()
    if a.select:
        return select()
    if a.grid is None or a.condition is None or a.seed is None:
        raise SystemExit("--grid, --condition and --seed are required")
    if a.seed != 6101 or a.condition != "vp_true":  # every model after the pilot uses the selected grid
        if dino.selected_grid() != a.grid:
            raise SystemExit("only the selected grid is trained beyond the pilot")
    out = spec.e1_checkpoint_dir(a.grid, a.condition, a.seed)
    if out.exists() and any(out.iterdir()):
        raise SystemExit("refusing nonempty E1 training output")
    task = "pusht"

    cache_h5, cache_manifest_path = dino.cache_paths(a.grid)
    cache_manifest = json.loads(cache_manifest_path.read_text())
    sequence_h5, sequence_manifest_path = spec.P1_SEQUENCES / "sequences.h5", spec.P1_SEQUENCES / "manifest.json"
    sequence_manifest = json.loads(sequence_manifest_path.read_text())
    cache_sha, sequence_sha = dino.sha(cache_h5), dino.sha(sequence_h5)
    if (cache_manifest.get("status") != "ok" or not cache_manifest.get("complete")
            or cache_manifest["output_h5_sha256"] != cache_sha
            or cache_manifest["paper_latent_h5_sha256"] != sequence_manifest.get("latent_h5_sha256")
            or sequence_manifest.get("status") != "ok" or sequence_manifest.get("output_h5_sha256") != sequence_sha
            or sequence_manifest.get("kind") != "gdp_cem_p1_goal_conditioned_action_sequence_cache"):
        raise RuntimeError("E1 training input lineage differs")

    started = time.time()
    with h5py.File(cache_h5, "r") as f:
        latents = np.asarray(f["latent"][:], dtype=np.float32)
        latent_mean = np.asarray(f["stats/latent_mean"][:], dtype=np.float32)
        latent_std = np.asarray(f["stats/latent_std"][:], dtype=np.float32)
    with h5py.File(sequence_h5, "r") as f:
        source_index = np.asarray(f["source_index"][:], dtype=np.int64)
        goal_index = np.asarray(f["goal_index"][:], dtype=np.int64)
        role = np.asarray(f["role"][:], dtype=np.uint8)
        macro_actions = np.asarray(f["action"][:], dtype=np.float32)
        robust_low = np.asarray(f["stats/p1_train_action_robust_low"][:], dtype=np.float32)
        robust_high = np.asarray(f["stats/p1_train_action_robust_high"][:], dtype=np.float32)
    if latents.shape != (cache_manifest["rows"], spec.E1_LATENT_DIM) or source_index.max() >= len(latents) \
            or goal_index.max() >= len(latents):
        raise RuntimeError("E1 latent cache does not cover the sequence cache")
    primitive_action_dim = int(sequence_manifest["primitive_action_dim"])
    actions = macro_actions.reshape(len(macro_actions), e10v.ACTION_HORIZON, primitive_action_dim)
    action_mean, action_std = e7train.fit_action_standardizer(actions, role, primitive_action_dim)
    store_arguments = {"task": task, "latents": latents, "source_index": source_index, "goal_index": goal_index,
                       "actions": actions, "role": role, "latent_mean": latent_mean, "latent_std": latent_std,
                       "action_mean": action_mean, "action_std": action_std}
    store = e7train.ArrayStore(condition="diffusion_true", **store_arguments)
    alternate_store = e7train.ArrayStore(condition="diffusion_shuffled_goal", **store_arguments)
    if (len(store.train_rows), len(store.validation_rows)) != (1_183_514, 129_488):
        raise RuntimeError("the confirmation study's PushT sequence partition differs")
    checkpoint_rows, final_rows, confirmation_rows, row_selection = e10m.select_confirmation_rows(
        store.validation_rows, task=task)
    checkpoint_positions = np.searchsorted(store.validation_rows, checkpoint_rows)
    if not np.array_equal(store.validation_rows[checkpoint_positions], checkpoint_rows):
        raise RuntimeError("checkpoint row conversion differs")

    torch.manual_seed(a.seed)
    np.random.seed(a.seed)
    torch.cuda.manual_seed_all(a.seed)
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    torch.use_deterministic_algorithms(True)
    device = torch.device("cuda")
    config = {"latent_dim": spec.E1_LATENT_DIM, "primitive_action_dim": primitive_action_dim,
              "action_horizon": e10v.ACTION_HORIZON, "width": e10v.WIDTH, "depth": e10v.DEPTH,
              "time_embedding_dim": e10v.TIME_EMBEDDING_DIM}
    velocity = a.condition == "vp_true"
    model = (VelocityActionDiffusion(**config) if velocity else ConditionalDiagonalGaussian(**config)).to(device)
    ema = copy.deepcopy(model).eval().requires_grad_(False)
    parameter_count = sum(x.numel() for x in model.parameters())
    optimizer = torch.optim.AdamW(model.parameters(), lr=e10v.LEARNING_RATE, betas=(0.9, 0.999),
                                  weight_decay=e10v.WEIGHT_DECAY)
    schedule = CosineDiffusionSchedule.build(e10v.DIFFUSION_STEPS)
    alpha_bar = schedule.alpha_bar.to(device)
    # E10M's stream labels, so each seed sees E10M's batches, noise and dropout masks.
    batch_generator = torch.Generator(device="cpu").manual_seed(e10v.derived_seed(f"gdp-e10m-batches|{task}|seed={a.seed}"))
    diffusion_generator = torch.Generator(device=device).manual_seed(
        e10v.derived_seed(f"gdp-e10m-diffusion|{task}|seed={a.seed}"))
    dropout_generator = torch.Generator(device=device).manual_seed(e10v.derived_seed(f"gdp-e10m-dropout|{task}|seed={a.seed}"))
    validation_generator = torch.Generator(device="cpu").manual_seed(
        e10v.derived_seed(f"gdp-e10m-validation|{task}|seed={a.seed}"))
    validation_timestep = torch.randint(0, e10v.DIFFUSION_STEPS, (e10v.VALIDATION_COUNT,), generator=validation_generator)
    validation_noise = torch.randn(e10v.VALIDATION_COUNT, e10v.ACTION_HORIZON, primitive_action_dim,
                                   generator=validation_generator)

    out.mkdir(parents=True, exist_ok=True)
    trace_path, checkpoint_path = out / "training.jsonl", out / "best.pt"
    best_objective, best_step, best_validation = math.inf, -1, None
    torch.cuda.reset_peak_memory_stats(device)
    with trace_path.open("x", encoding="utf-8") as trace:
        for step in range(1, e10v.TRAIN_STEPS + 1):
            model.train()
            positions = torch.randint(len(store.train_rows), (e10v.BATCH_SIZE,), generator=batch_generator).numpy()
            current, goal, clean = store.batch(positions, validation=False)
            current, goal, clean = current.to(device), goal.to(device), clean.to(device)
            optimizer.zero_grad(set_to_none=True)
            if velocity:
                timestep = torch.randint(0, e10v.DIFFUSION_STEPS, (e10v.BATCH_SIZE,), generator=diffusion_generator,
                                         device=device)
                noise = torch.randn(clean.shape, generator=diffusion_generator, device=device, dtype=clean.dtype)
                conditioned = torch.rand(e10v.BATCH_SIZE, generator=dropout_generator, device=device) >= e10v.CONDITION_DROPOUT
                alpha = alpha_bar[timestep].view(-1, 1, 1)
                noisy = alpha.sqrt() * clean + (1.0 - alpha).sqrt() * noise
                target = alpha.sqrt() * noise - (1.0 - alpha).sqrt() * clean
                with torch.autocast("cuda", dtype=torch.bfloat16):
                    prediction = model(current, goal, noisy, timestep, conditioned=conditioned)
                    loss = (prediction.float() - target).square().mean()
            else:
                with torch.autocast("cuda", dtype=torch.bfloat16):
                    mean, log_std = model(current, goal)
                    standardized = (clean - mean.float()) / log_std.float().exp()
                    loss = (0.5 * standardized.square() + log_std.float()).mean()
            if not torch.isfinite(loss):
                raise RuntimeError("E1 training loss is non-finite")
            loss.backward()
            gradient_norm = torch.nn.utils.clip_grad_norm_(model.parameters(), e10v.GRADIENT_CLIP)
            if not torch.isfinite(gradient_norm):
                raise RuntimeError("E1 gradient norm is non-finite")
            rate = e10v.learning_rate(step)
            for group in optimizer.param_groups:
                group["lr"] = rate
            optimizer.step()
            e10v.update_ema(ema, model)

            if step % e10v.VALIDATION_EVERY == 0:
                metrics = (e10v.validate(ema, store=store, alternate_store=alternate_store, positions=checkpoint_positions,
                                         timestep_bank=validation_timestep, noise_bank=validation_noise,
                                         schedule=schedule, device=device)
                           if velocity else
                           e10m.validate_gaussian(ema, store=store, positions=checkpoint_positions, device=device))
                objective_key = "conditional_velocity_mse" if velocity else "conditional_gaussian_nll"
                trace.write(json.dumps({"step": step, "train_objective": float(loss.detach().cpu()),
                                        "gradient_norm": float(gradient_norm.detach().cpu()), "learning_rate": rate,
                                        "validation": metrics}, sort_keys=True) + "\n")
                trace.flush()
                if metrics[objective_key] < best_objective:
                    best_objective, best_step, best_validation = metrics[objective_key], step, metrics
                    payload = {
                        "kind": "p1r1_e1_dino_proposal_checkpoint", "study": "P1R1-E1",
                        "proposal_kind": "velocity_diffusion" if velocity else "gaussian",
                        "prediction_type": "velocity" if velocity else None,
                        "condition": a.condition, "task": task, "seed": a.seed, "grid": a.grid,
                        "model_config": config, "state_dict": e10v.cpu_state_dict(model),
                        "ema_state_dict": e10v.cpu_state_dict(ema),
                        "latent_mean": torch.from_numpy(latent_mean), "latent_std": torch.from_numpy(latent_std),
                        "action_mean": torch.from_numpy(action_mean), "action_std": torch.from_numpy(action_std),
                        "robust_low": torch.from_numpy(robust_low), "robust_high": torch.from_numpy(robust_high),
                        "diffusion_steps": e10v.DIFFUSION_STEPS if velocity else None,
                        "condition_dropout": e10v.CONDITION_DROPOUT if velocity else None,
                        "best_step": best_step, "best_validation": best_validation,
                        "parameter_count": parameter_count, "row_selection": row_selection,
                        "checkpoint_rows": torch.from_numpy(checkpoint_rows),
                        "e10v_final_rows": torch.from_numpy(final_rows),
                        "confirmation_rows": torch.from_numpy(confirmation_rows),
                        "latent_cache_sha256": cache_sha, "sequence_h5_sha256": sequence_sha,
                    }
                    e10v.atomic_torch_save(checkpoint_path, payload)
    if best_step < 0 or best_validation is None or not checkpoint_path.is_file():
        raise RuntimeError("E1 training produced no checkpoint")
    torch.cuda.synchronize()
    summary = {
        "status": "ok", "study": "P1R1-E1", "kind": "p1r1_e1_dino_proposal_training", "task": task,
        "condition": a.condition, "seed": a.seed, "grid": a.grid,
        "proposal_kind": "velocity_diffusion" if velocity else "gaussian",
        "model_config": config, "parameter_count": parameter_count,
        "optimization": {"optimizer": "AdamW", "peak_learning_rate": e10v.LEARNING_RATE, "batch_size": e10v.BATCH_SIZE,
                         "train_steps": e10v.TRAIN_STEPS, "ema_decay": e10v.EMA_DECAY,
                         "condition_dropout": e10v.CONDITION_DROPOUT if velocity else None},
        "best_step": best_step, "best_validation": best_validation, "row_selection": row_selection,
        "train_rows": int(len(store.train_rows)), "validation_rows": int(len(store.validation_rows)),
        "checkpoint": str(checkpoint_path), "checkpoint_sha256": dino.sha(checkpoint_path),
        "training_trace": str(trace_path), "training_trace_sha256": dino.sha(trace_path),
        "latent_cache_sha256": cache_sha, "sequence_h5_sha256": sequence_sha,
        "trainer_source_sha256": dino.sha(Path(__file__)), "elapsed_seconds": time.time() - started,
        "peak_cuda_memory_allocated_bytes": int(torch.cuda.max_memory_allocated(device)),
        "runtime": {"python": platform.python_version(), "torch": torch.__version__, "gpu": torch.cuda.get_device_name(0),
                    "hostname": platform.node(), "slurm_job_id": os.environ.get("SLURM_JOB_ID"),
                    "slurm_array_task_id": os.environ.get("SLURM_ARRAY_TASK_ID")},
    }
    e10v.atomic_json(out / "summary.json", summary)
    print(json.dumps(summary, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
