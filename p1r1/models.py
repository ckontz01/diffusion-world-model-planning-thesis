"""New P1R1 proposal families: a capacity-matched conditional GMM and a tempered
Gaussian sampler. Both reuse the E11 sampler's encoding (prepare), clipping,
boundary/diversity diagnostics and planner mapping unchanged."""
from __future__ import annotations

import hashlib
import math
from typing import Any

import torch
from torch import nn

from gdp_cem_models import (
    ConditionalDiagonalGaussian,
    GoalConditionedProposalSampler,
    JointActionBackbone,
)


class ConditionalGMM(nn.Module):
    """Same backbone, query input and log-std clamp as ConditionalDiagonalGaussian,
    with an M-component diagonal mixture over the whole standardized 25-step sequence."""

    def __init__(self, *, modes: int, **config: int) -> None:
        super().__init__()
        if modes < 1:
            raise ValueError("invalid GMM mode count")
        self.modes = int(modes)
        self.backbone = JointActionBackbone(**config)
        self.query = nn.Parameter(
            torch.zeros(1, self.backbone.action_horizon, self.backbone.primitive_action_dim)
        )
        self.head = nn.Linear(self.backbone.width, self.modes * (2 * self.backbone.sequence_dim + 1))

    @property
    def latent_dim(self) -> int:
        return self.backbone.latent_dim

    @property
    def primitive_action_dim(self) -> int:
        return self.backbone.primitive_action_dim

    @property
    def action_horizon(self) -> int:
        return self.backbone.action_horizon

    def forward(self, current: torch.Tensor, goal: torch.Tensor):
        batch = current.shape[0]
        query = self.query.expand(batch, -1, -1)
        timestep = torch.zeros(batch, device=current.device, dtype=torch.long)
        features = self.backbone.forward_features(current, goal, query, timestep)
        out = self.head(features)
        m, h, d = self.modes, self.action_horizon, self.primitive_action_dim
        logits = out[:, :m]
        params = out[:, m:].reshape(batch, m, 2, h, d)
        means = params[:, :, 0]
        log_stds = params[:, :, 1].clamp(-5.0, 2.0)
        return logits, means, log_stds


def gmm_nll_per_dim(logits, means, log_stds, target) -> torch.Tensor:
    """Exact mixture negative log-likelihood per sequence dimension, per row (float32)."""
    logits, means, log_stds, target = (x.float() for x in (logits, means, log_stds, target))
    z = (target[:, None] - means) / log_stds.exp()
    dims = target.shape[1] * target.shape[2]
    component = (-0.5 * z.square() - log_stds).sum(dim=(2, 3)) - 0.5 * dims * math.log(2 * math.pi)
    log_prob = torch.logsumexp(torch.log_softmax(logits, dim=-1) + component, dim=-1)
    return -log_prob / dims


def gaussian_nll_per_dim(mean, log_std, target) -> torch.Tensor:
    """Same normalization for the diagonal Gaussian, for a like-for-like report."""
    mean, log_std, target = (x.float() for x in (mean, log_std, target))
    z = (target - mean) / log_std.exp()
    return (0.5 * z.square() + log_std).mean(dim=(1, 2)) + 0.5 * math.log(2 * math.pi)


def _finish(sampler: GoalConditionedProposalSampler, normalized: torch.Tensor, count: int,
            state_before: str, generator: torch.Generator, extra: dict[str, Any]) -> torch.Tensor:
    """Byte-for-byte the tail of GoalConditionedProposalSampler.sample (gdp_cem_models.py L700-741)."""
    normalized_low = ((sampler.robust_low - sampler.action_mean) / sampler.action_std).reshape(1, 1, 1, -1)
    normalized_high = ((sampler.robust_high - sampler.action_mean) / sampler.action_std).reshape(1, 1, 1, -1)
    clipped = torch.maximum(torch.minimum(normalized, normalized_high), normalized_low)
    boundary = torch.logical_or(clipped == normalized_low, clipped == normalized_high).float().mean()
    diversity = clipped.flatten(2).std(dim=1).mean() if count > 1 else torch.zeros((), device=clipped.device)
    sampler.diagnostic_history.append(
        {
            "call": len(sampler.diagnostic_history),
            "kind": sampler.kind,
            "candidate_count": int(count),
            "guidance_scale": sampler.guidance_scale,
            "boundary_fraction": float(boundary.cpu()),
            "mean_coordinate_std": float(diversity.cpu()),
            "generator_state_before_sha256": state_before,
            "generator_state_after_sha256": hashlib.sha256(
                generator.get_state().cpu().numpy().tobytes()
            ).hexdigest(),
            **extra,
        }
    )
    planner = clipped * sampler.action_std + sampler.action_mean
    planner = torch.maximum(torch.minimum(planner, sampler.robust_high), sampler.robust_low)
    batch = planner.shape[0]
    planner = planner.reshape(batch, count, 5, 5 * sampler.proposal_model.primitive_action_dim)
    if not torch.isfinite(planner).all():
        raise RuntimeError("P1R1 planner proposal is non-finite")
    return planner


class TemperedGaussianSampler(GoalConditionedProposalSampler):
    """Conditional Gaussian with temperature tau and, optionally, its mean as candidate 0.
    tau=1 without the mean reproduces the E11 Gaussian draw exactly."""

    def __init__(self, *args: Any, temperature: float, include_mean: bool, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        if not isinstance(self.proposal_model, ConditionalDiagonalGaussian):
            raise TypeError("tempered sampler requires the E11 conditional Gaussian")
        if not math.isfinite(temperature) or temperature < 0.0:
            raise ValueError("invalid temperature")
        self.temperature = float(temperature)
        self.include_mean = bool(include_mean)

    @torch.inference_mode()
    def sample(self, context, *, count: int, generator: torch.Generator) -> torch.Tensor:
        current, goal = context
        before = hashlib.sha256(generator.get_state().cpu().numpy().tobytes()).hexdigest()
        mean, log_std = self.proposal_model(current, goal)
        noise = torch.randn(
            (current.shape[0], count, self.proposal_model.action_horizon, self.proposal_model.primitive_action_dim),
            generator=generator, device=current.device, dtype=current.dtype,
        )
        value = mean[:, None] + self.temperature * log_std.exp()[:, None] * noise
        if self.include_mean:
            value[:, 0] = mean
        if not torch.isfinite(value).all():
            raise RuntimeError("tempered Gaussian sample is non-finite")
        return _finish(self, value, count, before, generator,
                       {"temperature": self.temperature, "include_mean": self.include_mean})


class GMMSampler(GoalConditionedProposalSampler):
    """Ancestral sampling from the conditional GMM at unit temperature."""

    def __init__(self, world_model, proposal_model, **kwargs: Any) -> None:
        # The parent only type-checks the three E11 kinds; "gmm" reuses its buffers and checks.
        super().__init__(world_model, proposal_model, kind="gmm", **kwargs)
        if not isinstance(proposal_model, ConditionalGMM):
            raise TypeError("GMM sampler requires ConditionalGMM")

    @torch.inference_mode()
    def sample(self, context, *, count: int, generator: torch.Generator) -> torch.Tensor:
        current, goal = context
        before = hashlib.sha256(generator.get_state().cpu().numpy().tobytes()).hexdigest()
        logits, means, log_stds = self.proposal_model(current, goal)
        batch, modes, h, d = means.shape
        # Exact categorical draw by the Gumbel-max trick: uniform noise and argmax are
        # deterministic on CUDA, unlike torch.multinomial (cumsum).
        log_probs = torch.log_softmax(logits.float(), dim=-1)
        u = torch.rand((batch, count, modes), generator=generator, device=current.device, dtype=torch.float32)
        gumbel = -torch.log(-torch.log(u.clamp(1e-12, 1.0 - 1e-7)))
        component = torch.argmax(log_probs[:, None, :] + gumbel, dim=-1)
        noise = torch.randn((batch, count, h, d), generator=generator, device=current.device, dtype=current.dtype)
        index = component[:, :, None, None].expand(-1, -1, h, d)
        value = torch.gather(means, 1, index) + torch.gather(log_stds, 1, index).exp() * noise
        if not torch.isfinite(value).all():
            raise RuntimeError("GMM sample is non-finite")
        used = torch.bincount(component.reshape(-1).cpu(), minlength=self.proposal_model.modes)
        return _finish(self, value, count, before, generator,
                       {"modes": self.proposal_model.modes,
                        "components_used": int((used > 0).sum().cpu()),
                        "max_component_share": float((used.max().float() / used.sum()).cpu())})


class TemperedGMMSampler(GMMSampler):
    """The conditional GMM with within-component temperature tau and, optionally, its M component means, ordered by
    mixture weight, as the first M candidates (P1R1-CONTROLS C2). The random draws are GMMSampler's, in the same order,
    so tau=1 without means reproduces its candidates exactly."""

    def __init__(self, world_model, proposal_model, *, temperature: float, include_means: bool, **kwargs: Any) -> None:
        super().__init__(world_model, proposal_model, **kwargs)
        if not math.isfinite(temperature) or temperature < 0.0:
            raise ValueError("invalid temperature")
        self.temperature = float(temperature)
        self.include_means = bool(include_means)

    @torch.inference_mode()
    def sample(self, context, *, count: int, generator: torch.Generator) -> torch.Tensor:
        current, goal = context
        before = hashlib.sha256(generator.get_state().cpu().numpy().tobytes()).hexdigest()
        logits, means, log_stds = self.proposal_model(current, goal)
        batch, modes, h, d = means.shape
        log_probs = torch.log_softmax(logits.float(), dim=-1)
        u = torch.rand((batch, count, modes), generator=generator, device=current.device, dtype=torch.float32)
        gumbel = -torch.log(-torch.log(u.clamp(1e-12, 1.0 - 1e-7)))
        component = torch.argmax(log_probs[:, None, :] + gumbel, dim=-1)
        noise = torch.randn((batch, count, h, d), generator=generator, device=current.device, dtype=current.dtype)
        index = component[:, :, None, None].expand(-1, -1, h, d)
        value = torch.gather(means, 1, index) + self.temperature * torch.gather(log_stds, 1, index).exp() * noise
        if self.include_means:
            if count < modes:
                raise ValueError("fewer candidates than mixture components")
            order = torch.sort(log_probs, dim=-1, descending=True, stable=True).indices
            value[:, :modes] = torch.gather(means, 1, order[:, :, None, None].expand(-1, -1, h, d))
        if not torch.isfinite(value).all():
            raise RuntimeError("tempered GMM sample is non-finite")
        used = torch.bincount(component.reshape(-1).cpu(), minlength=self.proposal_model.modes)
        return _finish(self, value, count, before, generator,
                       {"modes": self.proposal_model.modes, "temperature": self.temperature,
                        "include_means": self.include_means,
                        "components_used": int((used > 0).sum().cpu()),
                        "max_component_share": float((used.max().float() / used.sum()).cpu())})
