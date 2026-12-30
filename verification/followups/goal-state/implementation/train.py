#!/usr/bin/env python3
"""Train a Le-WM state-reconstruction VAE from cached real training frames."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import time

os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
import h5py
import numpy as np
import torch

if __package__:
    from . import model as vae
else:
    import model as vae


def array_hash(t):
    return hashlib.sha256(np.ascontiguousarray(t).tobytes()).hexdigest()


def read_frames(task, data_root):
    """Use exactly the frame union underlying the existing train-only statistics."""
    lat = data_root / task / "frames"
    trans = data_root / task / "transitions"
    paths = dict(latent_h5=lat / "latents.h5", transition_h5=trans / "transitions.h5",
                 latent_manifest=lat / "manifest.json", transition_manifest=trans / "manifest.json")
    for k, path in paths.items():
        if vae.sha256(path) != vae.HASHES[task][k]:
            raise ValueError(f"{task} input digest mismatch: {path}")
    lm, tm = (json.loads(paths[k].read_bytes()) for k in ("latent_manifest", "transition_manifest"))
    if (lm["partitions"] != ["P1"] or tm["frameskip"] != 5 or
            tm["latent_manifest_sha256"] != vae.HASHES[task]["latent_manifest"]):
        raise ValueError("Invalid training cache lineage")
    with h5py.File(paths["transition_h5"], "r") as f:
        # Membership only. Do not fetch action labels, goals or rollout predictions.
        role, episode = f["role"][:], f["episode_idx"][:]
        train, val = [np.flatnonzero(role == i) for i in (0, 1)]
        if (len(train) != tm["train_pairs"] or len(val) != tm["validation_pairs"] or
                len(train) + len(val) != len(role) or min(len(train), len(val)) < 2 or
                np.intersect1d(episode[train], episode[val]).size):
            raise ValueError("Invalid training and validation episode split")
        src, dst = [np.asarray(f[k][:], np.int64) for k in ("source_index", "target_index")]
        mean, std = [np.asarray(f["stats/" + k][:], np.float32) for k in ("latent_mean", "latent_std")]
    with h5py.File(paths["latent_h5"], "r") as f:
        states = np.asarray(f["latent"][:], np.float32)
    if (states.shape != (lm["rows"], vae.DIM) or mean.shape != (vae.DIM,) or std.shape != mean.shape
            or src.shape != role.shape or dst.shape != role.shape or np.any(src < 0)
            or np.any(dst >= len(states)) or np.any(dst - src != 5)
            or not all(np.isfinite(v).all() for v in (mean, std, states)) or np.any(std <= 1e-6)):
        raise ValueError("Invalid frame indexing or latent coordinates")
    tr, va = [np.unique(np.concatenate([src[rows], dst[rows]])) for rows in (train, val)]
    if np.intersect1d(tr, va, assume_unique=True).size:
        raise ValueError("Training and validation frames overlap")
    counts = dict(train_frames=len(tr), validation_frames=len(va),
                  train_episodes=len(np.unique(episode[train])), validation_episodes=len(np.unique(episode[val])),
                  split_sha256=dict(train=array_hash(tr), val=array_hash(va)),
                  statistics_sha256=dict(mean=array_hash(mean), std=array_hash(std)))
    return tuple(torch.from_numpy(x) for x in (states[tr], states[va], mean, std)), counts


def lr_at(step):
    if step <= vae.WARMUP:
        return vae.LR * step / vae.WARMUP
    progress = (step - vae.WARMUP) / (vae.ENDPOINT - vae.WARMUP)
    return vae.LR * .5 * (1. + math.cos(math.pi * progress))


def kl_per_dim(loc, logvar):
    return .5 * (loc.square() + logvar.exp() - 1. - logvar)


@torch.inference_mode()
def validate(model, frames):
    """Describe the final posterior-mean reconstruction on all held-out states."""
    model.eval()
    totals = frames.new_zeros(4, dtype=torch.float64)
    for z in frames.split(4096):
        x = (z - model.latent_mean) / model.latent_std
        loc, logvar = model.encode(x)
        pred = model.decoder(loc)
        delta = pred - x
        metrics = ((delta * model.latent_std).square(), delta.square(),
                   (z - model.latent_mean).square(), kl_per_dim(loc, logvar))
        totals += torch.stack([x.mean(-1).double().sum() for x in metrics])
    values = (totals / len(frames)).tolist()
    if not all(map(math.isfinite, values)):
        raise FloatingPointError("Nonfinite validation metrics")
    return dict(frames=len(frames), native_mse=values[0], standardized_mse=values[1],
                constant_mean_native_mse=values[2], kl_per_code_dimension=values[3])


def atomic_json(path, data):
    tmp = path.with_suffix(".json.partial")
    tmp.write_text(json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def train(args):
    started = time.monotonic()
    device = torch.device(args.device)
    if device.type == "cpu" and args.steps != vae.SMOKE:
        raise ValueError("CPU only allowed for a smoke check")
    fields = vae.identity(args.task, args.seed, args.steps)
    folder = args.output_dir
    folder.mkdir(parents=True, exist_ok=True)
    if any(folder.iterdir()):
        raise FileExistsError(folder)
    with (folder / "started.json").open("x", encoding="utf-8") as f:
        json.dump(fields, f, sort_keys=True)
    torch.manual_seed(args.seed)
    torch.use_deterministic_algorithms(True)
    torch.backends.cuda.matmul.allow_tf32 = False
    (frames, heldout, mean, std), counts = read_frames(args.task, args.data_root)
    fields.update(counts)
    model = vae.StateVAE()
    model.latent_mean.copy_(mean)
    model.latent_std.copy_(std)
    model.to(device)
    # A single resident array lets all 100k updates draw uniformly from the full split.
    frames = frames.to(device).sub_(model.latent_mean).div_(model.latent_std)
    heldout = heldout.to(device)
    sample = torch.Generator(device=device).manual_seed(args.seed + 101)
    noise = torch.Generator(device=device).manual_seed(args.seed + 202)
    optimizer = torch.optim.AdamW(model.parameters(), lr=vae.LR, betas=(.9, .999), weight_decay=vae.DECAY)
    print(json.dumps(dict(**counts, task=args.task, seed=args.seed)), flush=True)
    for step in range(1, args.steps + 1):
        ids = torch.randint(len(frames), (vae.BATCH,), generator=sample, device=device)
        x = frames.index_select(0, ids)
        lr = lr_at(step)
        for group in optimizer.param_groups:
            group["lr"] = lr
        optimizer.zero_grad(set_to_none=True)
        loc, logvar = model.encode(x)
        eps = torch.randn(loc.shape, generator=noise, device=device)
        pred = model.decoder(loc + (.5 * logvar).exp() * eps)
        mse = (pred - x).square().mean()
        kl = kl_per_dim(loc, logvar).mean()
        loss = mse + vae.BETA * kl
        loss.backward()
        norm = torch.nn.utils.clip_grad_norm_(model.parameters(), 1., error_if_nonfinite=True)
        optimizer.step()
        if step % 5000 and step != args.steps:
            continue
        validation = validate(model, heldout)
        model.train()
        record = dict(step=step, loss=loss.item(), mse=mse.item(), kl=kl.item(), lr=lr,
                      grad_norm=norm.item(), validation=validation, elapsed_s=time.monotonic() - started)
        line = json.dumps(record, sort_keys=True, allow_nan=False)
        with (folder / "progress.jsonl").open("a", encoding="utf-8") as f:
            f.write(line + "\n")
        print(line, flush=True)

    fields.update(validation=validation, parameter_count=sum(p.numel() for p in model.parameters()),
                  rng_final_sha256=dict(indices=array_hash(sample.get_state().cpu().numpy()),
                                        noise=array_hash(noise.get_state().cpu().numpy())))
    path = folder / "model.pt"
    tmp = folder / ".model.pt.partial"
    torch.save(dict(metadata=fields, state_dict={k: v.detach().cpu() for k, v in model.state_dict().items()}), tmp)
    os.replace(tmp, path)
    saved, _ = vae.restore(path, device=device, task=args.task, seed=args.seed, steps=args.steps)
    if validate(saved, heldout) != validation:
        raise ValueError("Reloaded VAE validation differs from the original")
    summary = dict(**fields, status="ok", checkpoint=path.name, checkpoint_sha256=vae.sha256(path),
                   elapsed_s=time.monotonic() - started, device=str(device), torch_version=str(torch.__version__),
                   gpu_name=torch.cuda.get_device_name(device) if device.type == "cuda" else None,
                   peak_allocated_bytes=torch.cuda.max_memory_allocated(device) if device.type == "cuda" else 0)
    atomic_json(folder / "summary.json", summary)
    return summary


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--task", choices=tuple(vae.SOURCES), required=True)
    p.add_argument("--seed", type=int, choices=vae.SEEDS, required=True)
    p.add_argument("--data-root", type=Path, required=True)
    p.add_argument("--out", "--output-dir", dest="output_dir", type=Path, required=True)
    p.add_argument("--device", choices=("cpu", "cuda"), default="cuda")
    steps = p.add_mutually_exclusive_group()
    steps.add_argument("--steps", type=int, choices=(vae.SMOKE, vae.ENDPOINT), default=vae.ENDPOINT)
    steps.add_argument("--smoke", action="store_const", const=vae.SMOKE, dest="steps")
    return p


if __name__ == "__main__":
    train(parser().parse_args())
