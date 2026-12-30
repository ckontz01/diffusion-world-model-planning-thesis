"""Five-action round-trip consistency check for the frozen Le-WM benchmarks."""

from pathlib import Path

import torch
from torch import nn

BLOCK = 5
FORMAT = "lewm-rtc-block-sum-v1"
POLICIES = {
    "pusht": "pusht/lewm_hf_22b330c",
    "reacher": "reacher/lewm",
    "cube": "cube/lewm_hf_b0747c5",
}


class RTC(nn.Module):
    """Predict the sum of five planner-space actions from two native latents."""

    def __init__(self, latent_dim, primitive_mean, primitive_std):
        super().__init__()
        mean = torch.as_tensor(primitive_mean, dtype=torch.float64).detach().clone()
        std = torch.as_tensor(primitive_std, dtype=torch.float64).detach().clone()
        if (mean.ndim != 1 or mean.numel() < 1 or std.shape != mean.shape or
                not torch.isfinite(mean).all() or not torch.isfinite(std).all() or
                (std <= 0).any()):
            raise ValueError("Invalid planner primitive-action statistics")
        self.latent_dim = int(latent_dim)
        self.action_dim = mean.numel()
        self.register_buffer("primitive_mean", mean)
        self.register_buffer("primitive_std", std)
        self.head = nn.Sequential(
            nn.Linear(2 * self.latent_dim, 512), nn.GELU(),
            nn.Linear(512, 512), nn.GELU(),
            nn.Linear(512, self.action_dim),
        )

    def forward(self, current, nxt):
        if current.shape != nxt.shape or current.shape[-1] != self.latent_dim:
            raise ValueError("Unaligned latent pair")
        return self.head(torch.cat((current, nxt - current), dim=-1))


def block_sum(actions, action_dim):
    """Sum the five primitive action vectors along time and keep axis order."""
    if actions.shape[-1] != BLOCK * action_dim:
        raise ValueError("Expected five flattened primitive actions, time-major")
    return actions.reshape(*actions.shape[:-1], BLOCK, action_dim).sum(dim=-2)


@torch.inference_mode()
def rtc_cost(model, trajectory, actions):
    """Raw residual, lower is better. Apply population scaling once in the planner."""
    if (trajectory.ndim < 2 or trajectory.shape[:-2] != actions.shape[:-2]
            or trajectory.shape[-2] != 6 or actions.shape[-2] != 5):
        raise ValueError("Expected (...,6,Z) and (...,5,5*A) in the same order")
    with torch.autocast(device_type=trajectory.device.type, enabled=False):
        z = trajectory.float()
        inferred = model(z[..., :-1, :], z[..., 1:, :])
        target = block_sum(actions.float(), model.action_dim)
        return (inferred - target).square().sum(dim=-1).mean(dim=-1)


def load_rtc(path, device="cpu", *, task=None, seed=None, primitive_mean=None,
             primitive_std=None, checkpoint_sha256=None):
    """Load an RTC checkpoint and optionally verify the planner's identities."""
    data = torch.load(Path(path), map_location="cpu", weights_only=True)
    if data["format"] != FORMAT or data["task"] not in POLICIES:
        raise ValueError("Unsupported RTC checkpoint")
    for key, expected in (("task", task), ("seed", seed),
                          ("checkpoint_sha256", checkpoint_sha256)):
        if expected is not None and data[key] != expected:
            raise ValueError(f"Unexpected {key} in RTC checkpoint")
    state = data["state_dict"]
    for key, expected in (("primitive_mean", primitive_mean),
                          ("primitive_std", primitive_std)):
        if expected is not None:
            e = torch.as_tensor(expected, device="cpu", dtype=torch.float64).flatten()
            if e.shape != state[key].shape or not torch.allclose(
                    e, state[key], rtol=2e-6, atol=1e-8):
                raise ValueError(f"Planner {key} disagrees with RTC")
    # Model loading must not perturb the planner's random sequence.
    with torch.random.fork_rng(devices=[]):
        model = RTC(data["latent_dim"], state["primitive_mean"], state["primitive_std"])
    model.load_state_dict(state, strict=True)
    if any(not torch.isfinite(p).all() for p in model.parameters()):
        raise ValueError("Nonfinite RTC parameters")
    return model.requires_grad_(False).eval().to(device)
