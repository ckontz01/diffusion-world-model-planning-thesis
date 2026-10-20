# P1R1-RENDER: goal-image source control for the unfamiliar-goal study

Status: fixed on 2026-10-20 before any output of either step exists. Code: `p1r1/render_check.py`
(step 1), `p1r1/runtime.py` and `p1r1/worker.py` (`--goal-source render`, step 2),
`p1r1/analyze_render.py` (step 2 analysis).

## Question

The unfamiliar-goal cohort (P1R1-OOD) gives the planners a goal image rendered by the environment
from the goal state (`world.infos["goal"]`, drawn on separate fresh physics at reset). The
confirmation cohort gives the recorded dataset frame at start+24. Both cohorts use environment
renders for the current observation. If the rendered and recorded goal images differ in a way the
world model registers, part of the familiar-to-unfamiliar change could come from the goal-image
source rather than from goal familiarity. This control measures that on the familiar starts.

## Step 1: image comparison (no planning, no outcomes)

For each of the 400 PushT confirmation starts, reset the clean-initialization environment exactly
as P1R1 does (environment seed of block 6101), and take the rendered goal and start images. Compare
them with the dataset goal frame and the dataset start frame:

- exact equality, mean absolute pixel difference, fraction of pixels that differ;
- in the frozen LeWorldModel latent (CLS projection after the planning transform; squared Euclidean
  distance, the planning cost's metric): rendered versus dataset goal, set beside the start-to-goal
  distance (the task scale) and the distance between the dataset goal and the dataset frame one step
  earlier (one step of motion).

Decision rule: if every rendered goal is bitwise identical to its dataset frame, the control is
complete and step 2 is not run. Otherwise step 2 runs, whatever the size of the difference.

## Step 2: rendered goals on familiar starts

The same 400 PushT confirmation starts, three trained instances and per-start random streams as
the confirmation cohort (seed key `p4`), and the same code path, with one change: the goal image is
the environment's render of the dataset goal state, as in the unfamiliar-goal cohort. Arms:
`vp_k300`, `vp_k1`, `gauss_tuned_k300`, `plain_cem` (4 x 1,200 = 4,800 episodes). Output:
`results/p1r1-render/p4`.

Analysis (`p1r1/analyze_render.py`), with P1R1's estimator: blocks averaged within start, 100,000
bootstrap draws over starts, seed 2026102002, two-sided p = 2 min(P(draw <= 0), P(draw >= 0)).

- Render effect, one per arm: rendered-goal minus dataset-goal success, paired by start. Holm over
  the four arms. Reading: "positive"/"negative" if significant after Holm; otherwise
  "practically_equivalent" if the 90% interval lies inside (-2, +2) points; otherwise "inconclusive".
- Contrasts under rendered goals: O1 `vp_k300 - plain_cem`, O2 `vp_k300 - vp_k1`,
  O4 `vp_k300 - gauss_tuned_k300`, each with its change from the dataset-goal value (paired by
  start). Holm over the three changes; same readings.
- Descriptive only: each arm's render effect beside its familiar-to-unfamiliar change from
  P1R1-OOD.

Pairing checks: every step-2 episode must have the same recorded seeds and initial predicate as the
confirmation-cohort episode of the same arm, block and start, and must record
`goal_source = "render"`. Any mismatch stops the analysis.

## Reporting

If the four render effects are practically equivalent to zero and the three contrasts keep their
familiar values, the write-up reports the control in one sentence. Otherwise it reports the render
effects and attribute that part of the familiar-to-unfamiliar change to the goal-image source.

## Amendment 1 (2026-10-20, after step 1, before any step-2 episode)

Step 1 found no bitwise-identical goal (`step2_required: true`). At launch every GPU of the `defq`
partition was allocated to other users' jobs with 16 to 21 hours left, so step 2 runs on the
`a6000` partition (QoS `normal-a6000`), not on the RTX A5000s of the confirmation cohort.
(Correction after the smoke run: despite the partition's name, its GPUs report as
"NVIDIA RTX 6000 Ada Generation"; the amendment first said RTX A6000.) Code, cohort, arms, streams and analysis are unchanged (frozen snapshot
`p1r1-render-frozen-4e13586fafde`).

GPU-model control (descriptive, no test): one job on the same partition reruns block 6101, shard 0
(50 starts, the four arms) with the dataset goal frame, to `results/p1r1-render/gpu-control`.
`p1r1/gpu_agreement.py` compares each episode with the confirmation record of the same arm, block
and start (success, actions, decisions) and reports the agreement. The write-up reports it with the
render effects.
