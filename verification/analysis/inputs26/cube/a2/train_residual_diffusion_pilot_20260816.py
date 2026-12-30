#!/usr/bin/env python3
"""Train the frozen v2 residual/classifier-free diffusion pilot."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import random
import sys
import time
from pathlib import Path
from typing import Any

import h5py
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F


EXPECTED_PROTOCOL_SHA256 = (
    "a6c33f33cc20da6e93ccdeb77269438de34869cb60c91b20e6da47801861ebff"
)
SIGMAS = (0.25, 1.0, 4.0)
CONDITION_DROPOUT = 0.20
CONTRASTIVE_MARGIN = 0.05
CONTRASTIVE_WEIGHT = 0.50
MAXIMUM_STEPS = 100_000
WARMUP_STEPS = 1_000
BATCH_SIZE = 512
VALIDATION_BATCH_SIZE = 4096
VALIDATION_INTERVAL = 5_000
VALIDATION_LIMIT = 100_000
LEARNING_RATE = 1.0e-4
WEIGHT_DECAY = 1.0e-4
GRADIENT_CLIP = 1.0
TRAIN_SHUFFLE_OFFSET = 2026081601
VALIDATION_ACTION_PERMUTATION_SEED = 2026081604
VALIDATION_CONTRAST_PERMUTATION_SEED = 2026081605


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def atomic_json(path: Path, value: Any) -> None:
    temporary = path.with_name(f".{path.name}.partial-{os.getpid()}")
    temporary.write_text(
        json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    os.replace(temporary, path)


def atomic_npz(path: Path, **arrays: np.ndarray) -> None:
    temporary = path.with_name(f".{path.name}.partial-{os.getpid()}")
    try:
        with temporary.open("xb") as stream:
            np.savez_compressed(stream, **arrays)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def configure_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    torch.use_deterministic_algorithms(True)


def sinusoidal_embedding(value: torch.Tensor, dimension: int) -> torch.Tensor:
    if dimension <= 0 or dimension % 2:
        raise ValueError("noise embedding dimension must be positive and even")
    half = dimension // 2
    frequency = torch.exp(
        -math.log(10_000.0)
        * torch.arange(half, device=value.device, dtype=value.dtype)
        / max(half - 1, 1)
    )
    phase = value[..., None] * frequency
    return torch.cat((torch.sin(phase), torch.cos(phase)), dim=-1)


class ResidualMLPBlock(nn.Module):
    def __init__(self, width: int, expansion: int = 2) -> None:
        super().__init__()
        self.norm = nn.LayerNorm(width)
        self.network = nn.Sequential(
            nn.Linear(width, width * expansion),
            nn.SiLU(),
            nn.Linear(width * expansion, width),
        )

    def forward(self, value: torch.Tensor) -> torch.Tensor:
        return value + self.network(self.norm(value))


class ResidualDiffusionX0Verifier(nn.Module):
    """Classifier-free action-conditioned clean-residual predictor."""

    def __init__(
        self,
        latent_dim: int,
        action_dim: int,
        *,
        width: int = 384,
        depth: int = 3,
        noise_embedding_dim: int = 64,
    ) -> None:
        super().__init__()
        if min(latent_dim, action_dim, width, depth, noise_embedding_dim) <= 0:
            raise ValueError("model dimensions must be positive")
        self.latent_dim = int(latent_dim)
        self.action_dim = int(action_dim)
        self.width = int(width)
        self.depth = int(depth)
        self.noise_embedding_dim = int(noise_embedding_dim)
        input_dim = (
            2 * self.latent_dim
            + self.action_dim
            + self.noise_embedding_dim
            + 1
        )
        self.input_projection = nn.Linear(input_dim, self.width)
        self.blocks = nn.ModuleList(
            [ResidualMLPBlock(self.width) for _ in range(self.depth)]
        )
        self.output_norm = nn.LayerNorm(self.width)
        self.output = nn.Linear(self.width, self.latent_dim)

    def forward(
        self,
        current: torch.Tensor,
        action: torch.Tensor,
        noisy_residual: torch.Tensor,
        sigma: torch.Tensor,
        condition_present: torch.Tensor,
    ) -> torch.Tensor:
        if current.shape != noisy_residual.shape or current.shape[-1] != self.latent_dim:
            raise ValueError("invalid current/noisy-residual shape")
        if action.shape[:-1] != current.shape[:-1] or action.shape[-1] != self.action_dim:
            raise ValueError("invalid action shape")
        leading = current.shape[:-1]
        sigma_flat = torch.as_tensor(sigma, device=current.device).expand(leading).reshape(-1)
        condition_flat = (
            torch.as_tensor(condition_present, device=current.device, dtype=current.dtype)
            .expand(leading)
            .reshape(-1, 1)
        )
        embedding = sinusoidal_embedding(
            torch.log(sigma_flat.clamp_min(1.0e-8)), self.noise_embedding_dim
        ).to(dtype=current.dtype)
        inputs = torch.cat(
            (
                current.reshape(-1, self.latent_dim),
                action.reshape(-1, self.action_dim),
                noisy_residual.reshape(-1, self.latent_dim),
                embedding,
                condition_flat,
            ),
            dim=-1,
        )
        hidden = self.input_projection(inputs)
        for block in self.blocks:
            hidden = block(hidden)
        return self.output(self.output_norm(hidden)).reshape(*leading, self.latent_dim)


def count_parameters(model: nn.Module) -> int:
    return sum(parameter.numel() for parameter in model.parameters())


def fixed_derangement(length: int, *, seed: int) -> torch.Tensor:
    if length < 2:
        raise ValueError("derangement needs two or more elements")
    generator = torch.Generator(device="cpu").manual_seed(seed)
    cycle = torch.randperm(length, generator=generator)
    mapping = torch.empty(length, dtype=torch.int64)
    mapping[cycle] = cycle.roll(-1)
    if torch.any(mapping == torch.arange(length)):
        raise RuntimeError("derangement construction produced a fixed point")
    return mapping


def minibatch_derangement(
    length: int, *, generator: torch.Generator, device: torch.device
) -> torch.Tensor:
    cycle = torch.randperm(length, generator=generator, device=device)
    mapping = torch.empty(length, dtype=torch.int64, device=device)
    mapping[cycle] = cycle.roll(-1)
    if torch.any(mapping == torch.arange(length, device=device)):
        raise RuntimeError("minibatch derangement produced a fixed point")
    return mapping


def learning_rate_at_step(step: int) -> float:
    if step <= WARMUP_STEPS:
        return LEARNING_RATE * step / WARMUP_STEPS
    progress = (step - WARMUP_STEPS) / (MAXIMUM_STEPS - WARMUP_STEPS)
    return LEARNING_RATE * 0.5 * (1.0 + math.cos(math.pi * progress))


def checkpoint_parameter_count(path: Path, expected_name: str) -> tuple[int, str]:
    digest = sha256_file(path)
    payload = torch.load(path, map_location="cpu", weights_only=False)
    if payload.get("model_name") != expected_name:
        raise RuntimeError(f"reference checkpoint is not {expected_name}: {path}")
    count = sum(value.numel() for value in payload["state_dict"].values())
    return count, digest


def compute_residual_statistics(
    latents: np.ndarray,
    source_index: np.ndarray,
    target_index: np.ndarray,
    train_pairs: np.ndarray,
    latent_mean: np.ndarray,
    latent_std: np.ndarray,
    *,
    chunk_size: int = 65_536,
) -> tuple[np.ndarray, np.ndarray]:
    total = np.zeros(latents.shape[1], dtype=np.float64)
    square = np.zeros(latents.shape[1], dtype=np.float64)
    count = 0
    for start in range(0, len(train_pairs), chunk_size):
        selected = train_pairs[start : start + chunk_size]
        current = (latents[source_index[selected]] - latent_mean) / latent_std
        nxt = (latents[target_index[selected]] - latent_mean) / latent_std
        residual = (nxt - current).astype(np.float64)
        total += residual.sum(axis=0)
        square += np.square(residual).sum(axis=0)
        count += len(residual)
    mean = total / count
    variance = square / count - np.square(mean)
    if np.any(variance <= 0):
        raise RuntimeError("transition residual has nonpositive population variance")
    std = np.sqrt(variance)
    if np.any(std <= 1.0e-6) or not np.isfinite(std).all():
        raise RuntimeError("transition residual standardization is degenerate")
    return mean.astype(np.float32), std.astype(np.float32)


def gather(
    selected_pairs: torch.Tensor,
    *,
    action_pairs: torch.Tensor,
    latents: torch.Tensor,
    source_index: torch.Tensor,
    target_index: torch.Tensor,
    actions: torch.Tensor,
    latent_mean: torch.Tensor,
    latent_std: torch.Tensor,
    residual_mean: torch.Tensor,
    residual_std: torch.Tensor,
    device: torch.device,
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    source = source_index.index_select(0, selected_pairs)
    target = target_index.index_select(0, selected_pairs)
    current = (latents.index_select(0, source) - latent_mean) / latent_std
    nxt = (latents.index_select(0, target) - latent_mean) / latent_std
    residual = (nxt - current - residual_mean) / residual_std
    action = actions.index_select(0, action_pairs)
    return (
        current.to(device, non_blocking=True),
        residual.to(device, non_blocking=True),
        action.to(device, non_blocking=True),
    )


def self_test() -> None:
    configure_seed(123)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = ResidualDiffusionX0Verifier(8, 4, width=32, depth=2).to(device)
    current = torch.randn(7, 8, device=device)
    action = torch.randn(7, 4, device=device)
    clean = torch.randn(7, 8, device=device)
    sigma = torch.tensor(
        [0.25, 1.0, 4.0, 0.25, 1.0, 4.0, 1.0], device=device
    )
    noise = torch.randn(clean.shape, device=device)
    prediction = model(
        current,
        action,
        clean + sigma[:, None] * noise,
        sigma,
        torch.ones(7, device=device),
    )
    if prediction.shape != clean.shape or not torch.isfinite(prediction).all():
        raise RuntimeError("model forward self-test failed")
    mapping = minibatch_derangement(
        7,
        generator=torch.Generator(device=device.type).manual_seed(321),
        device=device,
    )
    if torch.any(mapping == torch.arange(7, device=device)):
        raise RuntimeError("derangement self-test failed")
    loss = (prediction - clean).square().mean()
    loss.backward()
    if not all(
        parameter.grad is not None and torch.isfinite(parameter.grad).all()
        for parameter in model.parameters()
    ):
        raise RuntimeError("backward self-test failed")
    print(
        json.dumps(
            {
                "status": "ok",
                "device": str(device),
                "parameter_count": count_parameters(model),
                "loss": float(loss.detach().cpu()),
            },
            sort_keys=True,
        )
    )


@torch.inference_mode()
def validate(
    model: ResidualDiffusionX0Verifier,
    *,
    condition: str,
    validation_pairs: torch.Tensor,
    validation_selected_lookup: torch.Tensor,
    validation_contrast_lookup: torch.Tensor,
    validation_diagnostic_wrong_lookup: torch.Tensor,
    latents: torch.Tensor,
    source_index: torch.Tensor,
    target_index: torch.Tensor,
    actions: torch.Tensor,
    latent_mean: torch.Tensor,
    latent_std: torch.Tensor,
    residual_mean: torch.Tensor,
    residual_std: torch.Tensor,
    device: torch.device,
    seed: int,
    collect_examples: bool = False,
) -> dict[str, Any]:
    model.eval()
    generator = torch.Generator(device=device.type).manual_seed(seed)
    selected_sum = 0.0
    unconditional_sum = 0.0
    hinge_sum = 0.0
    hinge_count = 0
    diagnostic_true_sum = 0.0
    diagnostic_wrong_sum = 0.0
    diagnostic_wins = 0
    total = 0
    by_sigma = {
        sigma: {"true": 0.0, "wrong": 0.0, "wins": 0, "count": 0}
        for sigma in SIGMAS
    }
    example_true = np.zeros(len(validation_pairs), dtype=np.float64)
    example_wrong = np.zeros(len(validation_pairs), dtype=np.float64)

    for start in range(0, len(validation_pairs), VALIDATION_BATCH_SIZE):
        stop = min(start + VALIDATION_BATCH_SIZE, len(validation_pairs))
        local = torch.arange(start, stop, dtype=torch.int64)
        pairs = validation_pairs[start:stop]
        selected_action_pairs = validation_selected_lookup[start:stop]
        contrast_action_pairs = validation_contrast_lookup[start:stop]
        diagnostic_wrong_pairs = validation_diagnostic_wrong_lookup[start:stop]
        current, clean, selected_action = gather(
            pairs,
            action_pairs=selected_action_pairs,
            latents=latents,
            source_index=source_index,
            target_index=target_index,
            actions=actions,
            latent_mean=latent_mean,
            latent_std=latent_std,
            residual_mean=residual_mean,
            residual_std=residual_std,
            device=device,
        )
        _, _, contrast_action = gather(
            pairs,
            action_pairs=contrast_action_pairs,
            latents=latents,
            source_index=source_index,
            target_index=target_index,
            actions=actions,
            latent_mean=latent_mean,
            latent_std=latent_std,
            residual_mean=residual_mean,
            residual_std=residual_std,
            device=device,
        )
        _, _, actual_action = gather(
            pairs,
            action_pairs=pairs,
            latents=latents,
            source_index=source_index,
            target_index=target_index,
            actions=actions,
            latent_mean=latent_mean,
            latent_std=latent_std,
            residual_mean=residual_mean,
            residual_std=residual_std,
            device=device,
        )
        _, _, diagnostic_wrong_action = gather(
            pairs,
            action_pairs=diagnostic_wrong_pairs,
            latents=latents,
            source_index=source_index,
            target_index=target_index,
            actions=actions,
            latent_mean=latent_mean,
            latent_std=latent_std,
            residual_mean=residual_mean,
            residual_std=residual_std,
            device=device,
        )
        count = len(pairs)
        for sigma_value in SIGMAS:
            sigma = torch.full((count,), sigma_value, device=device)
            noise = torch.randn(clean.shape, generator=generator, device=device)
            noisy = clean + sigma[:, None] * noise
            present = torch.ones(count, device=device)
            absent = torch.zeros(count, device=device)
            selected_prediction = model(
                current, selected_action, noisy, sigma, present
            )
            unconditional_prediction = model(
                current, torch.zeros_like(selected_action), noisy, sigma, absent
            )
            selected_error = (selected_prediction - clean).square().mean(dim=-1)
            unconditional_error = (
                (unconditional_prediction - clean).square().mean(dim=-1)
            )
            selected_sum += float(selected_error.sum().item())
            unconditional_sum += float(unconditional_error.sum().item())

            if condition == "true":
                actual_prediction = selected_prediction
            else:
                actual_prediction = model(
                    current, actual_action, noisy, sigma, present
                )
            if condition == "shuffled_action":
                diagnostic_wrong_prediction = selected_prediction
            else:
                diagnostic_wrong_prediction = model(
                    current, diagnostic_wrong_action, noisy, sigma, present
                )
            actual_error = (actual_prediction - clean).square().mean(dim=-1)
            wrong_error = (
                (diagnostic_wrong_prediction - clean).square().mean(dim=-1)
            )
            diagnostic_true_sum += float(actual_error.sum().item())
            diagnostic_wrong_sum += float(wrong_error.sum().item())
            diagnostic_wins += int((actual_error < wrong_error).sum().item())
            by_sigma[sigma_value]["true"] += float(actual_error.sum().item())
            by_sigma[sigma_value]["wrong"] += float(wrong_error.sum().item())
            by_sigma[sigma_value]["wins"] += int(
                (actual_error < wrong_error).sum().item()
            )
            by_sigma[sigma_value]["count"] += count
            if collect_examples:
                example_true[local.numpy()] += actual_error.double().cpu().numpy()
                example_wrong[local.numpy()] += wrong_error.double().cpu().numpy()

            if sigma_value >= 1.0:
                contrast_prediction = model(
                    current, contrast_action, noisy, sigma, present
                )
                contrast_error = (
                    (contrast_prediction - clean).square().mean(dim=-1)
                )
                hinge_sum += float(
                    F.relu(
                        CONTRASTIVE_MARGIN + selected_error - contrast_error
                    ).sum().item()
                )
                hinge_count += count
        total += count

    denominator = total * len(SIGMAS)
    selected_mean = selected_sum / denominator
    unconditional_mean = unconditional_sum / denominator
    hinge_mean = hinge_sum / hinge_count
    result: dict[str, Any] = {
        "composite_loss": (
            (1.0 - CONDITION_DROPOUT) * selected_mean
            + CONDITION_DROPOUT * unconditional_mean
            + CONTRASTIVE_WEIGHT * hinge_mean
        ),
        "selected_condition_cost": selected_mean,
        "unconditional_cost": unconditional_mean,
        "action_contrastive_hinge": hinge_mean,
        "diagnostic_true_action_cost": diagnostic_true_sum / denominator,
        "diagnostic_permuted_action_cost": diagnostic_wrong_sum / denominator,
        "diagnostic_wrong_minus_true_margin": (
            diagnostic_wrong_sum - diagnostic_true_sum
        )
        / denominator,
        "diagnostic_true_action_pairwise_accuracy": diagnostic_wins / denominator,
        "by_sigma": {
            str(sigma): {
                "true_action_cost": values["true"] / values["count"],
                "permuted_action_cost": values["wrong"] / values["count"],
                "wrong_minus_true_margin": (
                    values["wrong"] - values["true"]
                )
                / values["count"],
                "true_action_pairwise_accuracy": values["wins"]
                / values["count"],
                "examples": values["count"],
            }
            for sigma, values in by_sigma.items()
        },
        "examples": total,
    }
    if collect_examples:
        result["_true_cost"] = (example_true / len(SIGMAS)).astype(np.float32)
        result["_wrong_cost"] = (example_wrong / len(SIGMAS)).astype(np.float32)
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--condition", choices=("true", "shuffled_action"), required=True
    )
    parser.add_argument("--latent-h5", type=Path, required=True)
    parser.add_argument("--latent-manifest", type=Path, required=True)
    parser.add_argument("--transition-h5", type=Path, required=True)
    parser.add_argument("--transition-manifest", type=Path, required=True)
    parser.add_argument("--v1-diffusion-checkpoint", type=Path, required=True)
    parser.add_argument("--forward-checkpoint", type=Path, required=True)
    parser.add_argument("--protocol", type=Path, required=True)
    parser.add_argument("--source-manifest", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    args = parser.parse_args()

    if args.seed != 6101:
        raise RuntimeError("this frozen pilot permits only seed 6101")
    for path in (
        args.latent_h5,
        args.latent_manifest,
        args.transition_h5,
        args.transition_manifest,
        args.v1_diffusion_checkpoint,
        args.forward_checkpoint,
        args.protocol,
        args.source_manifest,
    ):
        if not path.is_file():
            raise FileNotFoundError(path)
    if sha256_file(args.protocol) != EXPECTED_PROTOCOL_SHA256:
        raise RuntimeError("frozen residual-diffusion protocol hash mismatch")
    if args.output_dir.exists() and any(args.output_dir.iterdir()):
        raise SystemExit(f"refusing nonempty output directory: {args.output_dir}")
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA is required")

    latent_manifest = json.loads(args.latent_manifest.read_text(encoding="utf-8"))
    transition_manifest = json.loads(
        args.transition_manifest.read_text(encoding="utf-8")
    )
    if (
        latent_manifest.get("status") != "ok"
        or sha256_file(args.latent_h5) != latent_manifest.get("output_h5_sha256")
    ):
        raise RuntimeError("latent cache does not match its manifest")
    if (
        transition_manifest.get("status") != "ok"
        or transition_manifest.get("kind") != "flat_one_model_step_transition_cache"
        or sha256_file(args.transition_h5)
        != transition_manifest.get("output_h5_sha256")
        or transition_manifest.get("latent_h5_sha256")
        != latent_manifest.get("output_h5_sha256")
    ):
        raise RuntimeError("transition cache lineage mismatch")

    configure_seed(args.seed)
    device = torch.device("cuda")
    with h5py.File(args.latent_h5, "r") as handle:
        latents_np = np.asarray(handle["latent"][:], dtype=np.float32)
    with h5py.File(args.transition_h5, "r") as handle:
        source_np = np.asarray(handle["source_index"][:], dtype=np.int64)
        target_np = np.asarray(handle["target_index"][:], dtype=np.int64)
        actions_np = np.asarray(handle["action"][:], dtype=np.float32)
        role_np = np.asarray(handle["role"][:], dtype=np.uint8)
        episode_np = np.asarray(handle["episode_idx"][:], dtype=np.int64)
        step_np = np.asarray(handle["step_idx"][:], dtype=np.int64)
        latent_mean_np = np.asarray(
            handle["stats/latent_mean"][:], dtype=np.float32
        )
        latent_std_np = np.asarray(
            handle["stats/latent_std"][:], dtype=np.float32
        )
        planner_mean_np = np.asarray(
            handle["stats/planner_primitive_action_mean"][:], dtype=np.float64
        )
        planner_std_np = np.asarray(
            handle["stats/planner_primitive_action_std"][:], dtype=np.float64
        )
    train_pairs_np = np.flatnonzero(role_np == 0).astype(np.int64)
    validation_pairs_np = np.flatnonzero(role_np == 1).astype(np.int64)
    validation_pairs_np = validation_pairs_np[: min(VALIDATION_LIMIT, len(validation_pairs_np))]
    if not len(train_pairs_np) or not len(validation_pairs_np):
        raise RuntimeError("empty P1 train or validation split")
    residual_mean_np, residual_std_np = compute_residual_statistics(
        latents_np,
        source_np,
        target_np,
        train_pairs_np,
        latent_mean_np,
        latent_std_np,
    )

    latents = torch.from_numpy(latents_np)
    source_index = torch.from_numpy(source_np)
    target_index = torch.from_numpy(target_np)
    actions = torch.from_numpy(actions_np)
    train_pairs = torch.from_numpy(train_pairs_np)
    validation_pairs = torch.from_numpy(validation_pairs_np)
    latent_mean = torch.from_numpy(latent_mean_np)
    latent_std = torch.from_numpy(latent_std_np)
    residual_mean = torch.from_numpy(residual_mean_np)
    residual_std = torch.from_numpy(residual_std_np)

    train_shuffled_lookup = train_pairs
    if args.condition == "shuffled_action":
        mapping = fixed_derangement(
            len(train_pairs), seed=TRAIN_SHUFFLE_OFFSET + args.seed
        )
        train_shuffled_lookup = train_pairs.index_select(0, mapping)
    diagnostic_permutation = fixed_derangement(
        len(validation_pairs), seed=VALIDATION_ACTION_PERMUTATION_SEED
    )
    contrast_permutation = fixed_derangement(
        len(validation_pairs), seed=VALIDATION_CONTRAST_PERMUTATION_SEED
    )
    diagnostic_wrong_lookup = validation_pairs.index_select(
        0, diagnostic_permutation
    )
    if args.condition == "true":
        validation_selected_lookup = validation_pairs
        validation_contrast_lookup = diagnostic_wrong_lookup
    else:
        validation_selected_lookup = diagnostic_wrong_lookup
        validation_contrast_lookup = validation_pairs.index_select(
            0, contrast_permutation
        )

    model = ResidualDiffusionX0Verifier(
        latent_dim=latents.shape[1], action_dim=actions.shape[1]
    ).to(device)
    parameter_count = count_parameters(model)
    v1_count, v1_hash = checkpoint_parameter_count(
        args.v1_diffusion_checkpoint, "diffusion"
    )
    forward_count, forward_hash = checkpoint_parameter_count(
        args.forward_checkpoint, "forward"
    )
    v1_difference = abs(parameter_count - v1_count) / v1_count
    forward_difference = abs(parameter_count - forward_count) / forward_count
    if v1_difference > 0.02 or forward_difference > 0.02:
        raise RuntimeError("residual diffusion is not capacity matched within 2%")

    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=LEARNING_RATE,
        betas=(0.9, 0.999),
        weight_decay=WEIGHT_DECAY,
    )
    sampling_generator = torch.Generator(device="cpu").manual_seed(args.seed + 101)
    noise_generator = torch.Generator(device="cuda").manual_seed(args.seed + 202)
    dropout_generator = torch.Generator(device="cuda").manual_seed(args.seed + 203)
    sigma_generator = torch.Generator(device="cuda").manual_seed(args.seed + 204)
    contrast_generator = torch.Generator(device="cuda").manual_seed(args.seed + 205)
    sigma_values = torch.tensor(SIGMAS, device=device, dtype=torch.float32)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    checkpoint_path = args.output_dir / "best.pt"
    log_path = args.output_dir / "training.jsonl"
    started = time.time()
    best_loss = float("inf")
    best_step = -1
    last_validation: dict[str, Any] | None = None

    for step in range(1, MAXIMUM_STEPS + 1):
        model.train()
        local_positions = torch.randint(
            len(train_pairs),
            (BATCH_SIZE,),
            generator=sampling_generator,
        )
        selected_pairs = train_pairs.index_select(0, local_positions)
        selected_action_pairs = train_shuffled_lookup.index_select(
            0, local_positions
        )
        current, clean, action = gather(
            selected_pairs,
            action_pairs=selected_action_pairs,
            latents=latents,
            source_index=source_index,
            target_index=target_index,
            actions=actions,
            latent_mean=latent_mean,
            latent_std=latent_std,
            residual_mean=residual_mean,
            residual_std=residual_std,
            device=device,
        )
        sigma_index = torch.randint(
            len(SIGMAS),
            (BATCH_SIZE,),
            generator=sigma_generator,
            device=device,
        )
        sigma = sigma_values.index_select(0, sigma_index)
        noise = torch.randn(
            clean.shape, generator=noise_generator, device=device, dtype=clean.dtype
        )
        noisy = clean + sigma[:, None] * noise
        dropped = (
            torch.rand(BATCH_SIZE, generator=dropout_generator, device=device)
            < CONDITION_DROPOUT
        )
        present = torch.ones(BATCH_SIZE, device=device)

        lr = learning_rate_at_step(step)
        for group in optimizer.param_groups:
            group["lr"] = lr
        optimizer.zero_grad(set_to_none=True)
        with torch.autocast(device_type="cuda", dtype=torch.bfloat16):
            conditional_prediction = model(
                current, action, noisy, sigma, present
            )
            base_error = (
                (conditional_prediction - clean).square().mean(dim=-1)
            )
            if dropped.any():
                drop_index = torch.nonzero(dropped, as_tuple=False).flatten()
                unconditional_prediction = model(
                    current.index_select(0, drop_index),
                    torch.zeros_like(action.index_select(0, drop_index)),
                    noisy.index_select(0, drop_index),
                    sigma.index_select(0, drop_index),
                    torch.zeros(len(drop_index), device=device),
                )
                base_error = base_error.clone()
                base_error[drop_index] = (
                    (
                        unconditional_prediction
                        - clean.index_select(0, drop_index)
                    )
                    .square()
                    .mean(dim=-1)
                )
            high = sigma >= 1.0
            if not high.any():
                raise RuntimeError("unexpected batch without high-noise examples")
            mapping = minibatch_derangement(
                BATCH_SIZE, generator=contrast_generator, device=device
            )
            high_index = torch.nonzero(high, as_tuple=False).flatten()
            wrong_action = action.index_select(0, mapping).index_select(
                0, high_index
            )
            wrong_prediction = model(
                current.index_select(0, high_index),
                wrong_action,
                noisy.index_select(0, high_index),
                sigma.index_select(0, high_index),
                torch.ones(len(high_index), device=device),
            )
            true_error_high = (
                (
                    conditional_prediction.index_select(0, high_index)
                    - clean.index_select(0, high_index)
                )
                .square()
                .mean(dim=-1)
            )
            wrong_error_high = (
                (wrong_prediction - clean.index_select(0, high_index))
                .square()
                .mean(dim=-1)
            )
            contrastive = F.relu(
                CONTRASTIVE_MARGIN + true_error_high - wrong_error_high
            ).mean()
            loss = base_error.mean() + CONTRASTIVE_WEIGHT * contrastive
        if not torch.isfinite(loss):
            raise RuntimeError(f"non-finite loss at step {step}")
        loss.backward()
        gradient_norm = torch.nn.utils.clip_grad_norm_(
            model.parameters(), GRADIENT_CLIP
        )
        if not torch.isfinite(torch.as_tensor(gradient_norm)):
            raise RuntimeError(f"non-finite gradient at step {step}")
        optimizer.step()

        if step == MAXIMUM_STEPS or step % VALIDATION_INTERVAL == 0:
            last_validation = validate(
                model,
                condition=args.condition,
                validation_pairs=validation_pairs,
                validation_selected_lookup=validation_selected_lookup,
                validation_contrast_lookup=validation_contrast_lookup,
                validation_diagnostic_wrong_lookup=diagnostic_wrong_lookup,
                latents=latents,
                source_index=source_index,
                target_index=target_index,
                actions=actions,
                latent_mean=latent_mean,
                latent_std=latent_std,
                residual_mean=residual_mean,
                residual_std=residual_std,
                device=device,
                seed=args.seed + 303,
            )
            record = {
                "step": step,
                "training_loss": float(loss.detach().cpu()),
                "training_base_loss": float(base_error.mean().detach().cpu()),
                "training_contrastive_loss": float(contrastive.detach().cpu()),
                "validation": last_validation,
                "learning_rate": lr,
                "gradient_norm": float(
                    torch.as_tensor(gradient_norm).detach().cpu()
                ),
                "elapsed_seconds": time.time() - started,
            }
            with log_path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(record, sort_keys=True) + "\n")
            print(json.dumps(record, sort_keys=True), flush=True)
            if last_validation["composite_loss"] < best_loss:
                best_loss = float(last_validation["composite_loss"])
                best_step = step
                payload = {
                    "format_version": 1,
                    "model_name": "residual_diffusion_x0",
                    "condition": args.condition,
                    "model_config": {
                        "name": "residual_diffusion_x0",
                        "latent_dim": int(latents.shape[1]),
                        "action_dim": int(actions.shape[1]),
                        "width": 384,
                        "depth": 3,
                        "noise_embedding_dim": 64,
                        "target": "P1_train_standardized_successor_minus_current_latent",
                        "prediction": "clean_residual_x0",
                        "condition_flag": True,
                    },
                    "state_dict": {
                        key: value.detach().cpu()
                        for key, value in model.state_dict().items()
                    },
                    "latent_mean": latent_mean,
                    "latent_std": latent_std,
                    "residual_mean": residual_mean,
                    "residual_std": residual_std,
                    "planner_primitive_action_mean": torch.from_numpy(
                        planner_mean_np
                    ),
                    "planner_primitive_action_std": torch.from_numpy(
                        planner_std_np
                    ),
                    "step": step,
                    "validation": last_validation,
                    "seed": args.seed,
                    "training_design": {
                        "sigmas": list(SIGMAS),
                        "condition_dropout": CONDITION_DROPOUT,
                        "contrastive_margin": CONTRASTIVE_MARGIN,
                        "contrastive_weight": CONTRASTIVE_WEIGHT,
                        "train_shuffle_seed": (
                            TRAIN_SHUFFLE_OFFSET + args.seed
                            if args.condition == "shuffled_action"
                            else None
                        ),
                        "validation_action_permutation_seed": VALIDATION_ACTION_PERMUTATION_SEED,
                        "validation_contrast_permutation_seed": VALIDATION_CONTRAST_PERMUTATION_SEED,
                    },
                    "transition_h5_sha256": transition_manifest[
                        "output_h5_sha256"
                    ],
                    "latent_h5_sha256": latent_manifest["output_h5_sha256"],
                    "protocol_sha256": EXPECTED_PROTOCOL_SHA256,
                    "source_manifest_sha256": sha256_file(args.source_manifest),
                }
                temporary = checkpoint_path.with_name(
                    f".{checkpoint_path.name}.partial-{os.getpid()}"
                )
                torch.save(payload, temporary)
                os.replace(temporary, checkpoint_path)

    if not checkpoint_path.is_file() or last_validation is None:
        raise RuntimeError("training completed without a selected checkpoint")
    best_payload = torch.load(checkpoint_path, map_location=device, weights_only=False)
    model.load_state_dict(best_payload["state_dict"], strict=True)
    final_validation = validate(
        model,
        condition=args.condition,
        validation_pairs=validation_pairs,
        validation_selected_lookup=validation_selected_lookup,
        validation_contrast_lookup=validation_contrast_lookup,
        validation_diagnostic_wrong_lookup=diagnostic_wrong_lookup,
        latents=latents,
        source_index=source_index,
        target_index=target_index,
        actions=actions,
        latent_mean=latent_mean,
        latent_std=latent_std,
        residual_mean=residual_mean,
        residual_std=residual_std,
        device=device,
        seed=args.seed + 303,
        collect_examples=True,
    )
    true_cost = final_validation.pop("_true_cost")
    wrong_cost = final_validation.pop("_wrong_cost")
    if abs(
        final_validation["composite_loss"]
        - float(best_payload["validation"]["composite_loss"])
    ) > 1.0e-9:
        raise RuntimeError("reloaded checkpoint did not reproduce validation")
    if not np.isfinite(true_cost).all() or true_cost.std(ddof=1) <= 1.0e-8:
        raise RuntimeError("validation score distribution collapsed")
    validation_path = args.output_dir / "validation-examples.npz"
    atomic_npz(
        validation_path,
        pair_index=validation_pairs_np,
        episode_idx=episode_np[validation_pairs_np],
        step_idx=step_np[validation_pairs_np],
        true_action_cost=true_cost,
        permuted_action_cost=wrong_cost,
        wrong_minus_true=wrong_cost - true_cost,
    )

    summary = {
        "status": "ok",
        "kind": "residual_diffusion_x0_pilot_training",
        "analysis_role": "P1-only post-v1 architectural development",
        "condition": args.condition,
        "seed": args.seed,
        "model_config": best_payload["model_config"],
        "parameter_count": parameter_count,
        "capacity_match": {
            "v1_diffusion_parameter_count": v1_count,
            "relative_difference_to_v1_diffusion": v1_difference,
            "v1_diffusion_checkpoint": str(args.v1_diffusion_checkpoint),
            "v1_diffusion_checkpoint_sha256": v1_hash,
            "forward_parameter_count": forward_count,
            "relative_difference_to_forward": forward_difference,
            "forward_checkpoint": str(args.forward_checkpoint),
            "forward_checkpoint_sha256": forward_hash,
        },
        "optimization": {
            "maximum_steps": MAXIMUM_STEPS,
            "warmup_steps": WARMUP_STEPS,
            "batch_size": BATCH_SIZE,
            "validation_batch_size": VALIDATION_BATCH_SIZE,
            "validation_interval": VALIDATION_INTERVAL,
            "validation_limit": VALIDATION_LIMIT,
            "learning_rate": LEARNING_RATE,
            "weight_decay": WEIGHT_DECAY,
            "gradient_clip": GRADIENT_CLIP,
            "mixed_precision": "bf16",
            "sigmas": list(SIGMAS),
            "condition_dropout": CONDITION_DROPOUT,
            "contrastive_margin": CONTRASTIVE_MARGIN,
            "contrastive_weight": CONTRASTIVE_WEIGHT,
        },
        "train_pairs": int(len(train_pairs)),
        "validation_pairs_total": int(np.sum(role_np == 1)),
        "validation_pairs_evaluated": int(len(validation_pairs)),
        "residual_statistics": {
            "minimum_std": float(residual_std_np.min()),
            "maximum_std": float(residual_std_np.max()),
            "mean_l2": float(np.linalg.norm(residual_mean_np)),
        },
        "best_step": best_step,
        "best_validation_composite": best_loss,
        "final_validation": final_validation,
        "checkpoint": str(checkpoint_path),
        "checkpoint_sha256": sha256_file(checkpoint_path),
        "validation_examples": str(validation_path),
        "validation_examples_sha256": sha256_file(validation_path),
        "validation_score_std": float(true_cost.std(ddof=1)),
        "training_log": str(log_path),
        "training_log_sha256": sha256_file(log_path),
        "latent_h5": str(args.latent_h5),
        "latent_h5_sha256": latent_manifest["output_h5_sha256"],
        "transition_h5": str(args.transition_h5),
        "transition_h5_sha256": transition_manifest["output_h5_sha256"],
        "confirmation_data_read": False,
        "protocol": str(args.protocol),
        "protocol_sha256": sha256_file(args.protocol),
        "source_manifest": str(args.source_manifest),
        "source_manifest_sha256": sha256_file(args.source_manifest),
        "elapsed_seconds": time.time() - started,
        "runtime": {
            "python": platform.python_version(),
            "torch": torch.__version__,
            "device": str(device),
            "gpu": torch.cuda.get_device_name(device),
            "hostname": platform.node(),
            "slurm_job_id": os.environ.get("SLURM_JOB_ID"),
            "peak_cuda_memory_allocated_bytes": int(
                torch.cuda.max_memory_allocated(device)
            ),
        },
    }
    atomic_json(args.output_dir / "summary.json", summary)
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    else:
        main()
