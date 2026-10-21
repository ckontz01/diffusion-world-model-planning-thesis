# P1R1-GOALPROP: which property of the unfamiliar PushT goals changes what matters

Status: fixed on 21 October 2026, before any reference, pilot rollout or episode of this study
exists. Code: `p1r1/goalprop.py` (pilot, references, validation, state statistics, manifests),
`p1r1/runtime.py` and `p1r1/worker.py` (cohorts `gpk` and `gp24`), `p1r1/analyze_goalprop.py`
(analysis).

## Question

On PushT, goals reached by a different controller from uniformly random starts (P1R1-OOD) changed
three conclusions: learned proposals no longer beat CEM, ranking mattered twice as much, and
diffusion beat the sharpened Gaussian, which sharpening now hurt. On Reacher they did not
(P1R1-OOD-REACHER), and goal coverage by the demonstrations did not separate the PushT cases.
Those episodes differ from the familiar ones in three ways at once: the start (dataset states
against uniformly random states), the kind of motion that reaches the goal (the demonstrator's
against a block-near random controller's), and how far the goal is. This study changes one of
them at a time.

## Cells

All cells are PushT, use the environment's render of the goal state as the goal image, the
clean initialization, the 50-action budget, the 25-action cadence and the three blocks.

| Cell | Starts | Goal | Data |
|---|---|---|---|
| F | the 400 confirmation PushT starts | the dataset state 24 steps later | P1R1-RENDER (`results/p1r1-render/p4`) and, new here, `gauss_k300` with the rendered goal |
| Mk | the same 400 starts | the state after k actions of the P1R1-OOD controller | new (`gpk`) |
| M24 | the same 400 starts | the state after 24 actions of that controller | new (`gp24`) |
| U | the 400 P1R1-OOD starts (uniformly random) | the state after 24 actions of that controller | P1R1-OOD (`results/p1r1-ood/indep`) |

The steps F to Mk (the kind of motion, at matched distance), Mk to M24 (distance, same motion)
and M24 to U (the start, same motion and offset) change one property each, and together they lead
from the familiar to the unfamiliar episodes. F, Mk and M24 share their starts and the
confirmation cohort's random streams (seed key `p4`), so the first two steps are paired.

Arms: `vp_k1`, `vp_k300`, `gauss_k300`, `gauss_tuned_k300`, `plain_cem` (5 x 1,200 episodes in Mk
and in M24; 1,200 new `gauss_k300` episodes for F). If the rule below chooses k = 24, Mk equals
M24, Mk is not run, and the first step becomes F to M24.

## References

- Controller: the P1R1-OOD controller unchanged (`independent_pusht_collect.weak_action`): each
  action moves toward a random point within 100 units of the pusher, clipped to within 100 units
  of the block.
- For each confirmation start i: the clean start is the dataset state at its start row, set
  through the fresh initializer exactly as the confirmation episodes are; the controller then
  runs 24 actions with the random generator seeded by `derived("p1r1-goalprop|reference|i|a")`,
  a = 0 for the first attempt, and every state is recorded. An attempt is rejected only if a
  state is not finite or a position leaves the arena (the P1R1-OOD rules); the next attempt then
  uses a + 1, up to 10.
- Validation before any model output: every reference is replayed from its start with its
  recorded actions in a fresh environment and must reproduce every recorded state exactly, and
  its first state must equal the confirmation episode's initial state. A failure stops the study.
  References and manifests are written once and made read-only.

The goal step k is chosen before any model output, on state statistics only: for each start, one
pilot rollout of 24 actions with seeds `derived("p1r1-goalprop|pilot|i")`; for each k in
{4, 8, 12, 16, 20, 24}, the median over starts of the distance between start and the state after
k actions, measured in the success metric's space (the Euclidean norm of the pusher and block
positions); k is the candidate whose median is closest to the same median over the familiar goals
(dataset states 24 steps after each start), ties going to the larger k.

State statistics reported for every cell (not a gate): the distance in the success metric's
space, the block displacement and rotation, the pusher displacement, and the fraction of starts
that already satisfy their goal.

## Analysis

`p1r1/analyze_goalprop.py`, with P1R1's estimator: blocks averaged within start, 100,000 bootstrap
draws over starts, seed 2026102002, two-sided p = 2 min(P(draw <= 0), P(draw >= 0)).

- Contrasts in every cell: O1 `vp_k300 - plain_cem`, O2 `vp_k300 - vp_k1`,
  O4 `vp_k300 - gauss_tuned_k300`, and S `gauss_tuned_k300 - gauss_k300` (sharpening).
- Primary family: the change of each contrast across each step: motion (Mk minus F), distance
  (M24 minus Mk) and start (U minus M24); 12 tests (8 if k = 24), Holm-corrected together.
  Paired steps resample starts once for both cells; the start step resamples the two cohorts
  independently. Readings: "positive" or "negative" if significant after Holm; otherwise
  "practically_equivalent" if the 90% interval lies inside (-2, +2) points; otherwise
  "inconclusive".
- Descriptive: success of every arm in every cell, each arm's change across each step, and each
  contrast's decomposition: the three step changes add up to the change from F to U.

What each account predicts, recorded before any data: if the start drives the PushT changes, they
appear at the start step; if the kind of motion does, at the motion step; if the distance does, at
the distance step. Several can contribute.

## Hardware and reporting

Jobs run on whichever of the `defq` and `a6000` partitions has free GPUs; every episode records
its GPU. The write-up reports the decomposition, whatever it shows.
