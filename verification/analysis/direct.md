# Deterministic action-free comparator · 25 December 2026

This is an exploratory extension after inspecting action25. The action25 analysis and the three frozen primary comparisons stand unchanged. No new confirmatory cohort or public registration is claimed.

## Question

How well does a deterministic predictor of the mean latent change work as a planning penalty compared with a denoiser trained without explicit actions? Both scores compare a proposed transition from frozen Le-WM to a learned prediction. The direct predictor consumes only the standardized current state. The denoiser also sees a corrupted version of the candidate change. This comparison tests two scoring recipes. It cannot isolate the effect of injected noise alone.

## Fixed design before training

Reuse the P1 caches, training-only residual statistics, fixed seeds 6101–6103, train/validation separation, 100,000 updates with batch 512, optimizer, sampling stream and final checkpoint rule of the earlier action-free denoiser. Fit PushT and Cube separately. Use the same three residual MLP blocks, width 396 to match roughly 2.04 million parameters with a current-only input. No actions, successors, goal, candidate IDs, or noise enter the prediction network. Command statistics are retained only for verifying the planner coordinates. Learn the standardized five-command latent change by squared error. No contrastive objective. Report validation MSE for diagnosis only. No endpoint selection.

During planning use the original action-conditioned Le-WM forecast. For each of its five predicted transitions compare the standardized latent change with the direct prediction from that transition's current standardized state. Average squared error over coordinates and transitions. Use the previous within-round sample SD ratio and λ = 0.25, with no tuning. Keep the 300 candidates, 30 elites, 30 rounds, 25 commands per decision, one replan, hit after command 1–50, opening actions, goal images and seeds fixed as in action25. Full-run evaluations require successful technical checks on development starts. Do not select by performance or edit old results.

## Cohorts and analysis

Execute 2,793 new trials. The 300 PushT parents contribute 1,800 (two paired goals and three seeds), the 31 additional Cube parents 93, and the 300 older Cube parents 900. Keep all panels separate. The five previous arms come from verified job 9000036 (trials SHA-256 c453d49e28b8f8eecb2b2a467de2479b9f41e48b903370ae79d2ee4d40137b74). Require one-to-one pairing and matching inputs with the original action-free evaluation 9000035. The combined table should have 16,758 rows.

Focus on direct minus free at 50 commands in the 300 PushT parents with goals and seeds averaged within parent. Also report each PushT goal, both Cube groups, initially unmet starts, 25 commands and contrasts against plain CEM and the other arms. All estimates are exploratory. Use pointwise 95% percentile intervals from 50,000 joint paired parent resamples, PCG64 seed 20261225. No equivalence margin. Keep all directions of effect. Stop on technical failures and diagnose before reporting.
