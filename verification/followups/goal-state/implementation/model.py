"""State-only VAE penalty adapted to 192-dimensional Le-WM embeddings.

See Jing and Boularias, arXiv:2508.06096, Eqs. 3-4. Use squared
reconstruction errors for the five individual predicted successors.
Our vector network, beta, posterior-mean decoding and train-only scaling
are implementation choices. Apply per-round cost weighting in the planner.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import torch
from torch import nn


DIM = 192
WIDTH = 384
CODE = 32
BETA = 0.01
SEEDS = (6101, 6102, 6103)
SMOKE = 20
ENDPOINT = 100_000
BATCH = 512
WARMUP = 1_000
LR = 1e-4
DECAY = 1e-4

# Frozen source artifacts shared with the crossed-input fits.
SOURCES = ("cube", "pusht")
HASHES = {
    "cube": {
        "latent_h5": "81eb8b967168c5f30b25a99f1f766579f40adcdd71a77861f84ffaf20f3ac69d",
        "latent_manifest": "255ee1ab73152f7609a0606bd194d0f698f16043bbf406710fc77110be166404",
        "transition_h5": "6b80c957821d285141fe85524d2ac8206bd3699049997a01971b36b869d611eb",
        "transition_manifest": "3eb4df46fb4c458b822e4f33e7b19647ef8fab3c4426e2a6deff7df9c0fddfe1",
    },
    "pusht": {
        "latent_h5": "5c8ad694712c202ce6114f68d8155a41e2cf88c1c86d1dd442f70e29dc90e7e8",
        "latent_manifest": "d8e7dd2080edcf7dec20b57bccc929cc7a4a62691e4325244782ef414a9de2a7",
        "transition_h5": "f21c7db64df174c73ab5f7c278c136590f378371ed668291dfecb59d6c6989f5",
        "transition_manifest": "cd9cc114942538c9af40f27f53cf7c77d42e62ff42282210c1b6b706953193ca",
    },
}


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(4 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def identity(task, seed, steps):
    if task not in SOURCES or seed not in SEEDS or steps not in (SMOKE, ENDPOINT):
        raise ValueError("Invalid VAE task, seed or endpoint")
    return dict(
        format_version=1, model_name="state_vae", task=task, seed=seed,
        step=steps, steps=steps, smoke=steps == SMOKE, digests=HASHES[task],
        model_config=dict(input_dim=DIM, width=WIDTH, hidden_per_side=2,
                          activation="SiLU", code_dim=CODE, logvar_clip=[-12, 8]),
        training_design=dict(
            inputs="individual_real_states", normalization="train_frame_mean_std",
            loss="mean_state_mse_plus_beta_times_mean_kl_per_code_coordinate",
            beta=BETA, batch_size=BATCH, optimizer="AdamW", peak_lr=LR, weight_decay=DECAY,
            warmup=WARMUP, schedule="linear_warmup_cosine", gradient_clip=1.,
            scoring="posterior_mean_native_mse_sum_over_successors", endpoint="final"),
        model_sha256=sha256(__file__),
        trainer_sha256=sha256(Path(__file__).with_name("train.py")),
    )


class StateVAE(nn.Module):
    """One encoder/decoder per task. No actions, goals or neighboring states."""

    def __init__(self):
        super().__init__()
        self.register_buffer("latent_mean", torch.zeros(DIM))
        self.register_buffer("latent_std", torch.ones(DIM))
        self.encoder = nn.Sequential(
            nn.Linear(DIM, WIDTH), nn.SiLU(), nn.Linear(WIDTH, WIDTH),
            nn.SiLU(), nn.Linear(WIDTH, 2 * CODE))
        self.decoder = nn.Sequential(
            nn.Linear(CODE, WIDTH), nn.SiLU(), nn.Linear(WIDTH, WIDTH),
            nn.SiLU(), nn.Linear(WIDTH, DIM))

    def encode(self, x):
        loc, logvar = self.encoder(x).chunk(2, dim=-1)
        return loc.float(), logvar.float().clamp(-12., 8.)

    def forward(self, state):
        """Deterministic native-coordinate reconstruction, including during CEM."""
        normalized = (state.float() - self.latent_mean) / self.latent_std
        loc, _ = self.encode(normalized)
        return self.decoder(loc).float() * self.latent_std + self.latent_mean


@torch.inference_mode()
def vae_cost(model, trajectory):
    """Return one scalar per plan [batch, candidates]. No sampling or weights."""
    if trajectory.ndim != 4 or trajectory.shape[2:] != (6, DIM):
        raise ValueError("Expected Le-WM trajectory [B,N,6,192], including initial state")
    states = trajectory[:, :, 1:, :].float()
    reconstruction = model(states.reshape(-1, DIM)).reshape_as(states)
    return (reconstruction - states).square().mean(dim=-1).sum(dim=-1)


def restore(path, *, task, seed, device, steps):
    packet = torch.load(path, map_location="cpu", weights_only=True)
    metadata = packet["metadata"]
    if any(metadata.get(k) != v for k, v in identity(task, seed, steps).items()):
        raise ValueError("VAE task, seed, endpoint or provenance mismatch")
    with torch.random.fork_rng(devices=[]):
        model = StateVAE()
    model.load_state_dict(packet["state_dict"], strict=True)
    if not all(torch.isfinite(t).all() for t in model.state_dict().values()):
        raise ValueError("Nonfinite VAE weights or statistics")
    if (model.latent_std <= 1e-6).any():
        raise ValueError("Invalid latent scales")
    return model.to(device).eval().requires_grad_(False), metadata


def load_vae(path, *, task, seed, device, allow_smoke=False):
    """Load model.pt after checking the matching summary and source identity."""
    path = Path(path)
    summary = json.loads(path.with_name("summary.json").read_bytes())
    if (path.name != "model.pt" or summary.get("checkpoint") != path.name
            or summary.get("status") != "ok" or sha256(path) != summary.get("checkpoint_sha256")):
        raise ValueError("Invalid VAE checkpoint or digest")
    steps = summary["step"]
    if steps != ENDPOINT and not (allow_smoke and steps == SMOKE):
        raise ValueError("VAE requires the full training endpoint")
    model, metadata = restore(path, task=task, seed=seed, device=device, steps=steps)
    if any(summary.get(k) != v for k, v in metadata.items()):
        raise ValueError("VAE summary differs from checkpoint")
    return model
