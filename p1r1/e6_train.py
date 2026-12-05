#!/usr/bin/env python3
"""P1R1-E6: train velocity-diffusion and Gaussian proposers on e6_ctrl and e6_demo_ctrl.

Exact confirmation E10M training recipe (30,000 steps, batch 1,024, AdamW lr=2e-4 cosine, EMA 0.999,
fixed 129,488 P1_val validation rows & checkpoint selection, seeds 6101/6102/6103).
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import os
import platform
import time
from pathlib import Path

import h5py
import numpy as np
import torch


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def main() -> None:
    import sys
    from p1r1 import spec
    if str(spec.E10M_SNAPSHOT) not in sys.path:
        sys.path.insert(0, str(spec.E10M_SNAPSHOT))
    import train_gdp_cem_e10m_models as e10m
    import train_gdp_cem_proposal as e7train
    import train_gdp_cem_vp_proposal as e10v
    from gdp_cem_models import ConditionalDiagonalGaussian, CosineDiffusionSchedule, VelocityActionDiffusion

    p = argparse.ArgumentParser()
    p.add_argument("--variant", choices=("e6_ctrl", "e6_demo_ctrl"), required=True)
    p.add_argument("--condition", choices=("vp_true", "gaussian_true"), required=True)
    p.add_argument("--seed", type=int, choices=(6101, 6102, 6103), required=True)
    p.add_argument("--cache-dir", type=Path, required=True)
    p.add_argument("--output-root", type=Path, required=True)
    a = p.parse_args()
    if "p1r1-ext" not in str(a.output_root):
        raise SystemExit(f"Refusing non-p1r1-ext output_root: {a.output_root}")

    out = a.output_root / a.variant / a.condition / f"seed-{a.seed}"
    if (out / "summary.json").exists():
        print("Already complete:", out / "summary.json", flush=True)
        return

    task = "pusht"
    h5_path = a.cache_dir / f"{a.variant}.h5"
    started = time.time()

    with h5py.File(h5_path, "r") as f:
        latents = np.asarray(f["latent"][:], dtype=np.float32)
        source_index = np.asarray(f["source_index"][:], dtype=np.int64)
        goal_index = np.asarray(f["goal_index"][:], dtype=np.int64)
        role = np.asarray(f["role"][:], dtype=np.uint8)
        macro_actions = np.asarray(f["action"][:], dtype=np.float32)
        latent_mean = np.asarray(f["stats/latent_mean"][:], dtype=np.float32)
        latent_std = np.asarray(f["stats/latent_std"][:], dtype=np.float32)
        robust_low = np.asarray(f["stats/p1_train_action_robust_low"][:], dtype=np.float32)
        robust_high = np.asarray(f["stats/p1_train_action_robust_high"][:], dtype=np.float32)

    primitive_action_dim = 2
    latent_dim = int(latents.shape[1])
    actions = macro_actions.reshape(len(macro_actions), e10v.ACTION_HORIZON, primitive_action_dim)
    action_mean, action_std = e7train.fit_action_standardizer(actions, role, primitive_action_dim)

    store_arguments = {
        "task": task,
        "latents": latents,
        "source_index": source_index,
        "goal_index": goal_index,
        "actions": actions,
        "role": role,
        "latent_mean": latent_mean,
        "latent_std": latent_std,
        "action_mean": action_mean,
        "action_std": action_std,
    }
    store = e7train.ArrayStore(condition="diffusion_true", **store_arguments)
    alternate_store = e7train.ArrayStore(condition="diffusion_shuffled_goal", **store_arguments)
    if len(store.validation_rows) != 129_488:
        raise RuntimeError(f"Expected 129,488 P1_val rows, got {len(store.validation_rows)}")

    checkpoint_rows, final_rows, confirmation_rows, row_selection = e10m.select_confirmation_rows(
        store.validation_rows, task=task
    )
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

    config = {
        "latent_dim": latent_dim,
        "primitive_action_dim": primitive_action_dim,
        "action_horizon": e10v.ACTION_HORIZON,
        "width": e10v.WIDTH,
        "depth": e10v.DEPTH,
        "time_embedding_dim": e10v.TIME_EMBEDDING_DIM,
    }
    velocity = a.condition == "vp_true"
    model = (VelocityActionDiffusion(**config) if velocity else ConditionalDiagonalGaussian(**config)).to(device)
    ema = copy.deepcopy(model).eval().requires_grad_(False)
    parameter_count = sum(x.numel() for x in model.parameters())
    optimizer = torch.optim.AdamW(
        model.parameters(), lr=e10v.LEARNING_RATE, betas=(0.9, 0.999), weight_decay=e10v.WEIGHT_DECAY
    )
    schedule = CosineDiffusionSchedule.build(e10v.DIFFUSION_STEPS)
    alpha_bar = schedule.alpha_bar.to(device)

    batch_generator = torch.Generator(device="cpu").manual_seed(
        e10v.derived_seed(f"gdp-e10m-batches|{task}|seed={a.seed}")
    )
    diffusion_generator = torch.Generator(device=device).manual_seed(
        e10v.derived_seed(f"gdp-e10m-diffusion|{task}|seed={a.seed}")
    )
    dropout_generator = torch.Generator(device=device).manual_seed(
        e10v.derived_seed(f"gdp-e10m-dropout|{task}|seed={a.seed}")
    )
    validation_generator = torch.Generator(device="cpu").manual_seed(
        e10v.derived_seed(f"gdp-e10m-validation|{task}|seed={a.seed}")
    )
    validation_timestep = torch.randint(0, e10v.DIFFUSION_STEPS, (e10v.VALIDATION_COUNT,), generator=validation_generator)
    validation_noise = torch.randn(
        e10v.VALIDATION_COUNT, e10v.ACTION_HORIZON, primitive_action_dim, generator=validation_generator
    )

    out.mkdir(parents=True, exist_ok=True)
    trace_path, checkpoint_path = out / "training.jsonl", out / "best.pt"
    best_objective, best_step, best_validation = math.inf, -1, None
    torch.cuda.reset_peak_memory_stats(device)
    print(f"Training E6 {a.variant}/{a.condition}/seed-{a.seed}: train={len(store.train_rows)}, val={len(store.validation_rows)}", flush=True)

    with trace_path.open("w", encoding="utf-8") as trace:
        for step in range(1, e10v.TRAIN_STEPS + 1):
            model.train()
            positions = torch.randint(len(store.train_rows), (e10v.BATCH_SIZE,), generator=batch_generator).numpy()
            current, goal, clean = store.batch(positions, validation=False)
            current, goal, clean = current.to(device), goal.to(device), clean.to(device)
            optimizer.zero_grad(set_to_none=True)
            if velocity:
                timestep = torch.randint(
                    0, e10v.DIFFUSION_STEPS, (e10v.BATCH_SIZE,), generator=diffusion_generator, device=device
                )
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
                raise RuntimeError("E6 training loss is non-finite")
            loss.backward()
            gradient_norm = torch.nn.utils.clip_grad_norm_(model.parameters(), e10v.GRADIENT_CLIP)
            if not torch.isfinite(gradient_norm):
                raise RuntimeError("E6 gradient norm is non-finite")
            rate = e10v.learning_rate(step)
            for group in optimizer.param_groups:
                group["lr"] = rate
            optimizer.step()
            e10v.update_ema(ema, model)

            if step % e10v.VALIDATION_EVERY == 0:
                metrics = (
                    e10v.validate(
                        ema,
                        store=store,
                        alternate_store=alternate_store,
                        positions=checkpoint_positions,
                        timestep_bank=validation_timestep,
                        noise_bank=validation_noise,
                        schedule=schedule,
                        device=device,
                    )
                    if velocity
                    else e10m.validate_gaussian(ema, store=store, positions=checkpoint_positions, device=device)
                )
                objective_key = "conditional_velocity_mse" if velocity else "conditional_gaussian_nll"
                trace.write(
                    json.dumps(
                        {
                            "step": step,
                            "train_objective": float(loss.detach().cpu()),
                            "gradient_norm": float(gradient_norm.detach().cpu()),
                            "learning_rate": rate,
                            "validation": metrics,
                        },
                        sort_keys=True,
                    )
                    + "\n"
                )
                trace.flush()
                if metrics[objective_key] < best_objective:
                    best_objective, best_step, best_validation = metrics[objective_key], step, metrics
                    payload = {
                        "kind": "p1r1-ext_e6_proposal_checkpoint",
                        "study": "P1R1-E6",
                        "variant": a.variant,
                        "proposal_kind": "velocity_diffusion" if velocity else "gaussian",
                        "prediction_type": "velocity" if velocity else None,
                        "condition": a.condition,
                        "task": task,
                        "seed": a.seed,
                        "model_config": config,
                        "state_dict": e10v.cpu_state_dict(model),
                        "ema_state_dict": e10v.cpu_state_dict(ema),
                        "latent_mean": torch.from_numpy(latent_mean),
                        "latent_std": torch.from_numpy(latent_std),
                        "action_mean": torch.from_numpy(action_mean),
                        "action_std": torch.from_numpy(action_std),
                        "robust_low": torch.from_numpy(robust_low),
                        "robust_high": torch.from_numpy(robust_high),
                        "diffusion_steps": e10v.DIFFUSION_STEPS if velocity else None,
                        "condition_dropout": e10v.CONDITION_DROPOUT if velocity else None,
                        "best_step": best_step,
                        "best_validation": best_validation,
                        "parameter_count": parameter_count,
                    }
                    e10v.atomic_torch_save(checkpoint_path, payload)
                if step % 5000 == 0:
                    print(f"  step {step}/{e10v.TRAIN_STEPS} val={metrics[objective_key]:.5f} best={best_objective:.5f}@{best_step} ({time.time()-started:.1f}s)", flush=True)

    torch.cuda.synchronize()
    summary = {
        "status": "ok",
        "study": "P1R1-E6",
        "variant": a.variant,
        "task": task,
        "condition": a.condition,
        "seed": a.seed,
        "proposal_kind": "velocity_diffusion" if velocity else "gaussian",
        "model_config": config,
        "parameter_count": parameter_count,
        "best_step": best_step,
        "best_validation": best_validation,
        "train_rows": int(len(store.train_rows)),
        "validation_rows": int(len(store.validation_rows)),
        "checkpoint": str(checkpoint_path),
        "checkpoint_sha256": sha(checkpoint_path),
        "elapsed_seconds": round(time.time() - started, 2),
        "gpu": torch.cuda.get_device_name(0),
        "host": platform.node(),
    }
    e10v.atomic_json(out / "summary.json", summary)
    print("FINISHED E6 TRAIN:", json.dumps(summary, indent=1), flush=True)


if __name__ == "__main__":
    main()
