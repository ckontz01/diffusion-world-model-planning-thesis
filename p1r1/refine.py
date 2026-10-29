"""Released CEM refinement on top of a learned first-round proposal bank (P1R1-REFINE).

Round 1 evaluates exactly the K-candidate bank that the ranked-once arm evaluates
(full proposal bank drawn from the same proposal stream, no forced mean candidate).
Rounds 2..n_steps apply the released CEM update unchanged: sample around the elite
mean with the elite standard deviation, force the current mean as candidate 0, refit
to the top-k. The executed plan is the final elite mean (return_mode="mean"), as in the
released CEM and in SAGE. With proposal_sampler=None, round 1 is the released CEM's own
first round (standard normal around the initial mean, mean forced as candidate 0); with
n_steps=1 and return_mode="best" that is random shooting ranked once.

The E11 ProposalCEMSolver is subclassed, not edited: configuration, the action
distribution initialization and the candidate/info handling are inherited or copied
verbatim, so the only behavioral differences from E11's solver are the ones above.
"""
from __future__ import annotations

import time
from typing import Any

import numpy as np
import torch

from gdp_cem_models import ProposalCEMSolver


class RefinedProposalCEMSolver(ProposalCEMSolver):
    def __init__(self, *args: Any, return_mode: str = "mean", **kwargs: Any) -> None:
        # P1R1-E7: return_mode "best" executes the best final-round candidate and "best_any" the lowest-cost candidate
        # of any round. The base class accepts "mean" and "best" only, so "best_any" is passed to it as "best" and the
        # final selection below reads self.best_any. The CEM rounds themselves do not depend on the rule.
        if return_mode not in ("mean", "best", "best_any"):
            raise ValueError(f"unknown return_mode {return_mode!r}")
        self.best_any = return_mode == "best_any"
        super().__init__(*args, return_mode="best" if self.best_any else return_mode, **kwargs)
        self.decision_costs: list[dict[str, float]] = []

    @torch.inference_mode()
    def solve(self, info_dict: dict[str, Any], init_action: torch.Tensor | None = None) -> dict[str, Any]:
        started = time.time()
        outputs: dict[str, Any] = {"costs": [], "mean": [], "var": []}
        mean, var = self.init_action_distrib(init_action)
        mean = mean.to(self.device)
        var = var.to(self.device)
        for start_idx in range(0, self.n_envs, self.batch_size):
            end_idx = min(start_idx + self.batch_size, self.n_envs)
            current_bs = end_idx - start_idx
            batch_mean = mean[start_idx:end_idx]
            batch_var = var[start_idx:end_idx]
            batch_info = {
                key: value[start_idx:end_idx] if torch.is_tensor(value) or isinstance(value, np.ndarray) else value
                for key, value in info_dict.items()
            }
            expanded_infos: dict[str, Any] = {}
            for key, value in batch_info.items():
                if torch.is_tensor(value):
                    expanded_infos[key] = value.unsqueeze(1).expand(current_bs, self.num_samples, *value.shape[1:])
                elif isinstance(value, np.ndarray):
                    expanded_infos[key] = np.repeat(value[:, None, ...], self.num_samples, axis=1)
                else:
                    expanded_infos[key] = value
            context = self.proposal_sampler.prepare(batch_info) if self.proposal_sampler is not None else None
            first_min = final_min = None
            final_batch_cost = None
            final_topk_candidates = None
            best_any = best_any_cost = None
            for step in range(self.n_steps):
                proposal_seconds = 0.0
                if step == 0 and context is not None:
                    # Exactly E11's full-bank path: an empty bank overwritten by the proposals.
                    candidates = torch.empty(current_bs, self.num_samples, self.horizon, self.action_dim,
                                             device=self.device)
                    proposal_started = time.perf_counter()
                    proposed = self.proposal_sampler.sample(context, count=self.num_samples,
                                                            generator=self.proposal_gen)
                    proposal_seconds = time.perf_counter() - proposal_started
                    expected = (current_bs, self.num_samples, self.horizon, self.action_dim)
                    if tuple(proposed.shape) != expected:
                        raise RuntimeError(f"refinement proposal shape {tuple(proposed.shape)} != {expected}")
                    candidates[:, 0:self.num_samples] = proposed
                else:
                    candidates = torch.randn(current_bs, self.num_samples, self.horizon, self.action_dim,
                                             generator=self.torch_gen, device=self.device)
                    candidates = candidates * batch_var.unsqueeze(1) + batch_mean.unsqueeze(1)
                    candidates[:, 0] = batch_mean
                costs = self.model.get_cost(expanded_infos.copy(), candidates)
                if costs.shape != (current_bs, self.num_samples):
                    raise RuntimeError("refinement cost shape differs")
                topk_vals, topk_inds = torch.topk(costs, k=self.topk, dim=1, largest=False)
                batch_indices = torch.arange(current_bs, device=self.device).unsqueeze(1).expand(-1, self.topk)
                topk_candidates = candidates[batch_indices, topk_inds]
                batch_mean = topk_candidates.mean(dim=1)
                batch_var = topk_candidates.std(dim=1)
                final_batch_cost = topk_vals.mean(dim=1).cpu().tolist()
                final_topk_candidates = topk_candidates
                minimum = topk_vals[:, 0].cpu().tolist()
                if step == 0:
                    first_min = minimum
                final_min = minimum
                # P1R1-E7: the lowest-cost candidate of any round so far (a tie keeps the earlier round's candidate)
                if step == 0:
                    best_any, best_any_cost = topk_candidates[:, 0].clone(), topk_vals[:, 0].clone()
                else:
                    better = topk_vals[:, 0] < best_any_cost
                    best_any = torch.where(better[:, None, None], topk_candidates[:, 0], best_any)
                    best_any_cost = torch.where(better, topk_vals[:, 0], best_any_cost)
                self.diagnostic_history.append({
                    "batch_start": start_idx, "iteration": step + 1,
                    "proposal_active": step == 0 and context is not None,
                    "proposal_count": self.num_samples if step == 0 and context is not None else 0,
                    "proposal_seconds": proposal_seconds,
                })
            assert final_topk_candidates is not None and final_batch_cost is not None
            if self.return_mode == "mean":
                selected = batch_mean
            elif self.best_any:
                selected = best_any
            else:
                selected = final_topk_candidates[:, 0]
            mean[start_idx:end_idx] = selected
            var[start_idx:end_idx] = batch_var
            outputs["costs"].extend(final_batch_cost)
            best_any_list = best_any_cost.cpu().tolist()
            rule = "best_any" if self.best_any else self.return_mode
            for b in range(current_bs):
                self.decision_costs.append({
                    "first_round_min": float(first_min[b]),
                    "final_round_min": float(final_min[b]),
                    "final_elite_mean": float(final_batch_cost[b]),
                    # P1R1-E7: the rule, the lowest cost of any round, and the predicted cost of the executed plan
                    # (the elite mean itself is never scored, so it has none)
                    "rule": rule,
                    "any_round_min": float(best_any_list[b]),
                    "executed_cost": (None if rule == "mean" else
                                      float(best_any_list[b]) if rule == "best_any" else float(final_min[b])),
                })
        outputs["actions"] = mean.detach().cpu()
        outputs["mean"] = [mean.detach().cpu()]
        outputs["var"] = [var.detach().cpu()]
        outputs["solver_seconds"] = time.time() - started
        return outputs
