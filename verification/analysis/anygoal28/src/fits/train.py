#!/usr/bin/env python3
"""Fit PushT change predictors with crossed action and noisy change access."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import time

os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
import h5py
import numpy as np
import torch


PILOT = Path(__file__).resolve().parent / "train_residual_diffusion_pilot_20260816.py"
PILOT_SHA = "871ebc12c4af778031155f78b060e017c7060775d3f2e32bb49dc986925a52ad"
ROOT = Path("research_assets/data/stablewm/derived/acid-alternative-v1")
SOURCES = {"pusht": ("lewm-hf-22b330c", 9000012, 9000013)}
# From a2-analysis-9000027/summary.json. Check the same P1 artifacts even in smoke runs.
HASHES = {
    "pusht": {
        "latent_h5": "5c8ad694712c202ce6114f68d8155a41e2cf88c1c86d1dd442f70e29dc90e7e8",
        "latent_manifest": "d8e7dd2080edcf7dec20b57bccc929cc7a4a62691e4325244782ef414a9de2a7",
        "transition_h5": "f21c7db64df174c73ab5f7c278c136590f378371ed668291dfecb59d6c6989f5",
        "transition_manifest": "cd9cc114942538c9af40f27f53cf7c77d42e62ff42282210c1b6b706953193ca",
    },
}
SEEDS = (6101, 6102, 6103)
ARMS = ("d_act", "d_free", "p_act", "p_free")
SMOKE = 20
ENDPOINT = 100_000


def historical_trainer():
    if hashlib.sha256(PILOT.read_bytes()).hexdigest() != PILOT_SHA:
        raise ValueError("Frozen historical trainer changed")
    spec = importlib.util.spec_from_file_location("factor_historical", PILOT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


base = historical_trainer()


class Factor(base.ResidualDiffusionX0Verifier):
    """Fixed inputs at training and inference. Sigma always reaches the MLP."""

    def __init__(self, *, condition, **config):
        if condition not in ARMS:
            raise ValueError(condition)
        super().__init__(**config)
        self.condition = condition
        self.use_action = condition.endswith("_act")
        self.use_noisy = condition.startswith("d_")

    def forward(self, current, action, noisy_residual, sigma, condition_present):
        # The old availability channel is fixed in every cell. The predictor
        # never switches its own input contract based on a caller's flag.
        a = action if self.use_action else torch.zeros_like(action)
        noisy = noisy_residual if self.use_noisy else torch.zeros_like(noisy_residual)
        return super().forward(current, a, noisy, sigma, current.new_zeros(current.shape[:-1]))


def array_sha(tensor):
    return hashlib.sha256(tensor.detach().contiguous().cpu().numpy().tobytes()).hexdigest()


def initial_state_sha(model):
    h = hashlib.sha256()
    for name, value in sorted(model.state_dict().items()):
        h.update(name.encode())
        h.update(array_sha(value).encode())
    return h.hexdigest()


def read_p1(task, steps):
    artifact, lj, tj = SOURCES[task]
    root = ROOT / task / artifact
    lat, trans = root / f"p1-flat-latents-job-{lj}", root / f"transition-cache-job-{tj}"
    paths = dict(latent_h5=lat / "latents.h5", transition_h5=trans / "transitions.h5",
                 latent_manifest=lat / "manifest.json", transition_manifest=trans / "manifest.json")
    for k, path in paths.items():
        if base.sha256_file(path) != HASHES[task][k]:
            raise ValueError(f"{task} P1 digest mismatch: {path}")
    lm, tm = (json.loads(paths[k].read_bytes()) for k in ("latent_manifest", "transition_manifest"))
    if (lm["partitions"] != ["P1"] or tm["frameskip"] != 5 or
            tm["latent_manifest_sha256"] != HASHES[task]["latent_manifest"]):
        raise ValueError("P1 lineage mismatch")
    with h5py.File(paths["transition_h5"], "r") as f:
        role, episode = f["role"][:], f["episode_idx"][:]
        train, val = [np.flatnonzero(role == i) for i in (0, 1)]
        if (len(train) != tm["train_pairs"] or len(val) != tm["validation_pairs"] or
                len(train) + len(val) != len(role) or min(len(train), len(val)) < 2 or
                np.intersect1d(episode[train], episode[val]).size):
            raise ValueError("Invalid P1 split")
        val = val[:base.VALIDATION_LIMIT if steps == ENDPOINT else 2048]
        src, dst = [np.asarray(f[k][:], np.int64) for k in ("source_index", "target_index")]
        mu, std = [np.asarray(f["stats/" + k][:], np.float32) for k in ("latent_mean", "latent_std")]
        scaler = {k: torch.from_numpy(np.asarray(f["stats/" + k][:], np.float64))
                  for k in ("planner_primitive_action_mean", "planner_primitive_action_std")}
        # Five-command blocks, already standardized by the frozen cache.
        actions = np.asarray(f["action"][:], np.float32)
        n, action_dim = actions.shape
    with h5py.File(paths["latent_h5"], "r") as f:
        z = np.asarray(f["latent"][:], np.float32)
    if (n != len(role) or action_dim != tm["action_block_dim"] or z.shape != (lm["rows"], 192)
            or np.any(src < 0) or np.any(dst >= len(z)) or np.any(dst - src != 5)
            or not all(np.isfinite(v).all() for v in (mu, std, z, actions)) or np.any(std <= 1e-6)):
        raise ValueError("Invalid P1 features or indexing")
    dmu, dstd = base.compute_residual_statistics(z, src, dst, train, mu, std)
    stats = dict(latent_mean=torch.from_numpy(mu), latent_std=torch.from_numpy(std),
                 residual_mean=torch.from_numpy(dmu), residual_std=torch.from_numpy(dstd))
    data = dict(latents=torch.from_numpy(z), source_index=torch.from_numpy(src),
                target_index=torch.from_numpy(dst), actions=torch.from_numpy(actions), **stats)
    return data, torch.from_numpy(train), torch.from_numpy(val), {**stats, **scaler}


def batch(data, rows, device):
    return base.gather(rows, action_pairs=rows, **data, device=device)


@torch.inference_mode()
def validate(model, data, rows, device, seed):
    model.eval()
    rng = torch.Generator(device=device).manual_seed(seed + 303)
    errors = torch.zeros(len(base.SIGMAS), dtype=torch.float64, device=device)
    for i, selected in enumerate(rows.split(base.VALIDATION_BATCH_SIZE)):
        z, x, a = batch(data, selected, device)
        for j, level in enumerate(base.SIGMAS):
            sigma = torch.full((len(selected),), level, device=device)
            noisy = x + sigma[:, None] * torch.randn(x.shape, generator=rng, device=device)
            pred = model(z, a, noisy, sigma, torch.zeros_like(sigma))
            if i == 0:
                flag = torch.ones_like(sigma)
                if not torch.equal(pred, model(z, a, noisy, sigma, flag)):
                    raise ValueError("Flag changed the fixed condition")
                # Only test for leakage through absent channels. A legitimate
                # null result for a present channel must not reject a fit.
                if not model.use_action and not torch.equal(pred, model(z, a+1, noisy, sigma, flag)):
                    raise ValueError("Unavailable action affected prediction")
                if not model.use_noisy and not torch.equal(pred, model(z, a, noisy+1, sigma, flag)):
                    raise ValueError("Unavailable change affected prediction")
            errors[j] += (pred - x).square().mean(-1).double().sum()
    if not torch.isfinite(errors).all():
        raise FloatingPointError("Nonfinite P1 validation")
    return dict(pairs=len(rows), by_sigma=dict(zip(map(str, base.SIGMAS), (errors / len(rows)).tolist())),
                x0_mse=errors.mean().item() / len(rows), absent_channels_checked=True)


def identity(task, seed, steps, action_dim, condition):
    config = dict(latent_dim=192, action_dim=action_dim, width=384, depth=3, noise_embedding_dim=64)
    if task != "pusht" or condition not in ARMS or seed not in SEEDS:
        raise ValueError("Unsupported factorial task, arm or seed")
    design = dict(sigmas=list(base.SIGMAS), condition_dropout=0.0, contrastive_weight=0.0,
                  action_input="recorded" if condition.endswith("_act") else "zeros",
                  change_input="corrupted" if condition.startswith("d_") else "zeros",
                  target="standardized_clean_change", condition_present=0, endpoint="final",
                  batch_size=base.BATCH_SIZE)
    return dict(format_version=1, model_name="residual_diffusion_x0", condition=condition,
                task=task, seed=seed, step=steps, steps=steps, smoke=steps == SMOKE,
                model_config=config, training_design=design, digests=HASHES[task],
                latent_h5_sha256=HASHES[task]["latent_h5"], transition_h5_sha256=HASHES[task]["transition_h5"],
                base_trainer_sha256=PILOT_SHA, trainer_sha256=base.sha256_file(Path(__file__)))


def restore(path, *, device, task, seed, steps, condition):
    p = torch.load(path, map_location="cpu", weights_only=True)
    dim = p["planner_primitive_action_mean"].numel()
    fields = identity(task, seed, steps, 5 * dim, condition)
    if any(p.get(k) != v for k, v in fields.items()):
        raise ValueError("Wrong task, seed, endpoint, model or provenance")
    for prefix, size in (("latent", 192), ("residual", 192), ("planner_primitive_action", dim)):
        for suffix in ("mean", "std"):
            t = p[prefix + "_" + suffix]
            if t.numel() != size or not torch.isfinite(t).all() or (suffix == "std" and (t <= 0).any()):
                raise ValueError("Invalid training statistics")
    if not all(torch.isfinite(t).all() for t in p["state_dict"].values()):
        raise ValueError("Nonfinite parameters")
    with torch.random.fork_rng(devices=[]):
        model = Factor(condition=fields["condition"], **fields["model_config"])
    model.load_state_dict(p["state_dict"], strict=True)
    return model.to(device).eval().requires_grad_(False), p


def load_factor(path, *, device, task, seed, condition, allow_smoke=False):
    """Load an audited final.pt. Only an explicit opt-in permits a 20-step checkpoint."""
    path = Path(path)
    summary = json.loads(path.with_name("summary.json").read_bytes())
    if (task not in SOURCES or seed not in SEEDS or summary.get("status") != "ok"
            or path.name != summary.get("checkpoint") or path.name != "final.pt"
            or base.sha256_file(path) != summary.get("checkpoint_sha256")):
        raise ValueError("Invalid factorial checkpoint or digest")
    steps = summary["step"]
    if steps != ENDPOINT and not (allow_smoke and steps == SMOKE):
        raise ValueError("Factorial model requires full endpoint")
    model, p = restore(path, device=device, task=task, seed=seed, steps=steps, condition=condition)
    if any(summary.get(k) != v for k, v in p.items() if k not in ("state_dict",) and not torch.is_tensor(v)):
        raise ValueError("Checkpoint metadata differs from summary")
    return model, p


def train(args):
    started = time.monotonic()
    device = torch.device(args.device)
    if device.type == "cpu" and args.steps != SMOKE:
        raise ValueError("CPU only allowed for a smoke check")
    if device.type == "cuda" and not torch.cuda.is_bf16_supported():
        raise RuntimeError("CUDA with BF16 support required")
    out = args.output_dir
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise FileExistsError(out)
    with (out / "started.json").open("x") as f:
        json.dump(vars(args), f, default=str)
    base.configure_seed(args.seed)
    data, rows, val, stats = read_p1(args.task, args.steps)
    fields = identity(args.task, args.seed, args.steps, data["actions"].shape[1], args.condition)
    model = Factor(condition=fields["condition"], **fields["model_config"]).to(device)
    fields["initial_state_sha256"] = initial_state_sha(model)
    fields["split_sha256"] = dict(train=array_sha(rows), val=array_sha(val))
    fields["stats_sha256"] = {k: array_sha(t) for k, t in stats.items()}
    row_stream = hashlib.sha256()
    optimizer = torch.optim.AdamW(model.parameters(), lr=base.LEARNING_RATE,
                                  betas=(.9, .999), weight_decay=base.WEIGHT_DECAY)
    sample = torch.Generator(device="cpu").manual_seed(args.seed + 101)
    noise = torch.Generator(device=device).manual_seed(args.seed + 202)
    level = torch.Generator(device=device).manual_seed(args.seed + 204)
    levels = torch.tensor(base.SIGMAS, device=device)
    for step in range(1, args.steps + 1):
        model.train()
        ids = torch.randint(len(rows), (base.BATCH_SIZE,), generator=sample)
        row_stream.update(ids.numpy().tobytes())
        z, x, a = batch(data, rows.index_select(0, ids), device)
        idx = torch.randint(len(levels), (base.BATCH_SIZE,), generator=level, device=device)
        sigma = levels.index_select(0, idx)
        noisy = x + sigma[:, None] * torch.randn(x.shape, generator=noise, device=device)
        lr = base.learning_rate_at_step(step)
        for group in optimizer.param_groups:
            group["lr"] = lr
        optimizer.zero_grad(set_to_none=True)
        with torch.autocast(device_type=device.type, dtype=torch.bfloat16, enabled=device.type == "cuda"):
            pred = model(z, a, noisy, sigma, torch.zeros_like(sigma))
            loss = (pred - x).square().mean(dim=-1).mean()
        if not torch.isfinite(loss):
            raise FloatingPointError(f"Nonfinite loss at step {step}")
        loss.backward()
        norm = torch.nn.utils.clip_grad_norm_(model.parameters(), base.GRADIENT_CLIP, error_if_nonfinite=True)
        optimizer.step()
        if step % base.VALIDATION_INTERVAL and step != args.steps:
            continue
        v = validate(model, data, val, device, args.seed)
        record = dict(step=step, loss=loss.item(), lr=lr, grad_norm=norm.item(), validation=v,
                      elapsed_s=time.monotonic() - started)
        line = json.dumps(record, sort_keys=True, allow_nan=False)
        with (out / "progress.jsonl").open("a") as f:
            f.write(line + "\n")
        print(line, flush=True)

    ckpt = out / "final.pt"
    fields["validation"] = v
    fields["draw_sha256"] = dict(ids=row_stream.hexdigest(), level_final=array_sha(level.get_state()),
                                 noise_final=array_sha(noise.get_state()))
    tmp = out / ".final.pt.partial"
    torch.save(dict(**fields, **stats, state_dict={k: v.detach().cpu() for k, v in model.state_dict().items()}), tmp)
    os.replace(tmp, ckpt)
    saved, _ = restore(ckpt, device=device, task=args.task, seed=args.seed, steps=args.steps,
                       condition=args.condition)
    if validate(saved, data, val, device, args.seed) != v:
        raise ValueError("Final checkpoint revalidation mismatch")
    summary = dict(**fields, status="ok", checkpoint=ckpt.name, checkpoint_sha256=base.sha256_file(ckpt),
                   train_rows=len(rows), validation_rows=len(val), optimizer="AdamW",
                   weight_decay=base.WEIGHT_DECAY, peak_lr=base.LEARNING_RATE, batch_size=base.BATCH_SIZE,
                   parameter_count=base.count_parameters(model), torch_version=str(torch.__version__),
                   elapsed_s=time.monotonic() - started, device=str(device),
                   gpu_name=torch.cuda.get_device_name(device) if device.type == "cuda" else None,
                   peak_allocated_bytes=torch.cuda.max_memory_allocated(device) if device.type == "cuda" else 0)
    base.atomic_json(out / "summary.json", summary)
    return summary


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--task", choices=tuple(SOURCES), required=True)
    p.add_argument("--condition", choices=ARMS, required=True)
    p.add_argument("--seed", type=int, choices=SEEDS, required=True)
    p.add_argument("--steps", type=int, choices=(SMOKE, ENDPOINT), default=ENDPOINT)
    p.add_argument("--output-dir", type=Path, required=True)
    p.add_argument("--device", choices=("cpu", "cuda"), default="cuda")
    return p


if __name__ == "__main__":
    train(parser().parse_args())
