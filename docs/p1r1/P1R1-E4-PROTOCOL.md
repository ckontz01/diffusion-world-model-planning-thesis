# P1R1-E4: PRISM's prior-guided MPPI against the tuned Gaussian (planned extension E4)

Status: fixed on 24 October 2026, before any episode of this study exists. It implements extension E4 of
`STAGE2-HYPOTHESES.md` and adds the details that document leaves open, all fixed here. Code: `p1r1/runtime.py`
and `p1r1/worker.py` (the MPPI arms), `p1r1/analyze_e4.py` (analysis); the planner and the prior heads are E12's
(`cluster/prometheus/gdp_cem_e12_prism_models.py`, Stage-B checkpoints).

## Question

PRISM plans with MPPI from a learned Gaussian prior over action sequences, computed from the frozen encoder's
current and goal latents and fused with the sampling distribution. Does that planner beat the tuned Gaussian
ranked once, on the tasks where its prior head is valid?

## Components

- Prior heads: E12's frozen Stage-B PRISM PriorHeads (the published architecture, beta-NLL, trained per task
  and seed on P1 with the released Le-WM encoder; `results/acid-alternative/gdp-cem-e12/stage-b/<task>/seed-<s>/
  prism-head-<goal>`). Both goal conventions passed E12's training-validity criterion on PushT and Cube for every
  seed and failed it on Reacher, so this study covers PushT and Cube. `h25` (goal at start + 25, the evaluation's
  convention) is the primary prior, as in E12; `endframe` (the published training convention) is a sensitivity arm.
- Planner: E12's `PrismFixedStdMPPISolver` with `PrismHeadConditioner`: the unit base Gaussian in the planner's
  standardized action space is fused with the head's Gaussian by precision addition (prior scale 1, standard
  deviation floor 0.05); MPPI with 128 candidates, 30 iterations, temperature 0.5, top-k 30, the fused standard
  deviation fixed across iterations and the mean updated with the MPPI weights; the unchanged Le-WM terminal goal
  cost; the confirmation study's cadence (five blocks of five actions, replan after 25, budget 50).
- Control: the tuned Gaussian ranked once (`gauss_tuned_k300`: temperature 0.25 with the mean, as frozen).

## Arms and episodes

`prism_h25_k128` (primary), `prism_endframe_k128` (sensitivity), `mppi_k128` (the same MPPI without the prior,
descriptive) and `gauss_tuned_k300`, rerun here so that every arm of a start runs in the same job on the same GPU.
The confirmation cohort's 400 PushT and 400 Cube starts, seeds 6101 to 6103 (each prior head is paired with the
proposers of the same seed and the confirmation streams), clean initialization, dataset goal frames, the native
renderer. The MPPI arms draw from the planner stream. 4 arms x 2 tasks x 400 starts x 3 seeds = 9,600 episodes,
`results/p1r1-e4/p4`.

## Analysis

`p1r1/analyze_e4.py`, the confirmation study's estimator: blocks averaged within start, per-task means, equal
weights over PushT and Cube, 100,000 task-stratified bootstrap draws (seed 2026102002).

Primary contrast: `prism_h25_k128 - gauss_tuned_k300`. Decision (E4): supported if the upper end of its one-sided
95% interval (the 95th percentile) is below +2 points; refuted if PRISM is superior by the confirmation study's
one-sided rule (bootstrap p <= 0.05); otherwise inconclusive. The prediction on time is checked descriptively:
PRISM's median decision time exceeds the tuned Gaussian's.

Secondary and descriptive: `prism_endframe_k128 - gauss_tuned_k300`, `prism_h25_k128 - mppi_k128` (the value of
the prior), `mppi_k128 - gauss_tuned_k300`; per-task and per-seed success; median decision times; world-model
cost calls per decision; the rerun tuned Gaussian against the confirmation study's episodes of the same starts
and seeds (identical outcomes counted).

## Checks before any episode

The six PushT and Cube prior heads of each convention have status ok and their recorded hashes; E12's PoG-fusion
and fixed-variance MPPI tests pass in the run environment; a smoke run of one start per arm, task and seed
completes and is set aside.

## Compute

About 8 GPU-hours, almost all MPPI (3,840 candidates per decision against 9,000 for the confirmation's CEM).
