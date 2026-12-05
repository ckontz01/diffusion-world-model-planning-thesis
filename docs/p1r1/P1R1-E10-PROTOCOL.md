# P1R1-E10: do the familiar-goal conclusions change on AnyGoal's goals? (extension E10)

Status: fixed on 1 November 2026, before any reference or episode of this study exists. It adds extension E10 to
`STAGE2-HYPOTHESES.md` and runs it before the Stage 1 submission. Code: `p1r1/anygoal.py` (references),
`p1r1/runtime.py` and `p1r1/worker.py` (cohorts `agst`, `agag`, `agcd`), `p1r1/analyze_e10.py` (analysis).

## Question

The goal-property studies changed only the controller that produced the goals, with goals built by this project.
AnyGoal (Nam, Mahajan, Le Lidec, Balestriero and Klindt, arXiv 2610.26844, concurrent work) published goal-shifted test
sets for the LeWorldModel tasks, collected by its own scripted experts whose behavior is rare in the expert rollouts the
proposers and the world model were trained on. Do the changes seen on goals from other controllers (diffusion's lead over
CEM falls, the value of ranking rises) appear on these independently built goals?

## Feasibility check (before this protocol; no planner, proposer or world model was run)

- Data: `stackt_test.h5`, `pusht_antigoal_test.h5` and `cube_diagonal_test.h5` from the Hugging Face dataset
  `HazelNam/anygoal` (Apache-2.0), 400 episodes each, checked against the published SHA-256 (`spec.E10_VARIANTS`).
  AnyGoal's code is not installed or run; only its data are used.
- Layout: the Stable World-Model HDF5 layout of the LeWorldModel datasets the pipeline already reads (PushT `state`,
  `proprio`, `action`, `pixels`; Cube `qpos`, `qvel` and the privileged block pose).
- Physics: AnyGoal's environments subclass the base PushT and Cube environments and change their reset distributions,
  goal markers and audits, not the physics. Replaying the 24 recorded actions from a recorded state in the P1R1 clean-start
  environments, on up to 24 windows per set, reproduced the recorded state 24 rows later to within 0.12 PushT pixels and
  0.2 mm of cube position.
- Distance: goals 24 steps after a start lie as far from it as the familiar ones. The median distance in PushT's success
  metric is 131 (StackT) and 138 (Antigoal) against 136 in PushT's expert data, and the median cube displacement 8.7 cm
  against 8.9 cm.
- Not used: AvoidT (episodes partly shorter than the goal offset, and an objective of avoiding the block), CubeHop (the
  cube is not moved, so Cube's success test would hold at the start), TwoRoom Route (no TwoRoom proposers exist yet) and
  the peg tasks (not among the three tasks).

## Design

- Cohorts: `agst` (StackT) and `agag` (PushT Antigoal) on PushT, `agcd` (CubeDiagonal) on Cube. From each test set, one
  start per episode whose goal row (start + 24) lies inside the episode, chosen by the confirmation cohort's hash rule with
  this study's salt (`p1r1/anygoal.py`: salt `p1r1-e10`, seed 2026110101), at most 400 per cohort. The goal is the
  recorded state 24 steps after the start, the familiar cells' offset (AnyGoal's own evaluation takes the state 25 steps
  after the start). The goal image is the environment's render of the goal state.
- Build (`python -m p1r1.anygoal build`, before any episode): the SHA-256 checks; the selection; the 24-action replay of
  every selected window in the clean-start environments against the recorded goal state, with bounds of 1 pixel and
  0.02 rad on PushT and 5 mm of cube position on Cube (a reference beyond them is kept and flagged); state statistics
  beside the familiar cells'; the manifests. The build record is committed before the first episode.
- Episodes: the five P1R1-GOALPROP arms (`vp_k1`, `vp_k300`, `gauss_k300`, `gauss_tuned_k300`, `plain_cem`), the three
  trained instances (blocks 6101 to 6103) and each cohort's own random streams. PushT uses the corrected renderer
  (P1R1-OUTLINE, the default `STAGE2-HYPOTHESES.md` fixes for every extension) and Cube the native renderer and reset, as
  the familiar cells do. About 3 x 400 x 5 x 3 = 18,000 episodes into `results/p1r1-e10`, on the `a6000` partition.
- Familiar cells, not rerun: on PushT, P1R1-OUTLINE-GOALPROP's cell F (the confirmation starts with rendered familiar
  goals and the corrected renderer); on Cube, P1R1-E3A's cell F_r (rendered familiar goals, native renderer and reset).
  They share every setting with the new cells except the starts and the goals.
- Smoke, before the full arrays: one start of each cohort (block 6101, shard 0), all five arms, into
  `results/p1r1-e10-smoke`. It must run and record the rendered goals; its outcomes are not analysed.

## Prediction and decision

From the working account of the papers: AnyGoal's goals call for behavior the demonstrations lack (the T pushed onto the
visible goal head to head or away from it toward a corner, the cube grasped across its diagonal), so the changes seen on
goals from other controllers appear. From the familiar cell to each AnyGoal cell, O1 (diffusion at K = 300 minus CEM)
falls and O2 (diffusion at K = 300 minus K = 1) rises.

Test: each change one-sided in the predicted direction. The cells hold different starts, so the bootstrap resamples each
cell's starts independently (blocks averaged within start, 100,000 draws, seed 2026102002). Holm across the six changes at
0.05. Supported if all six hold; partly supported if at least one holds and no change's 95% interval lies entirely on the
other side of zero; not supported otherwise. Each AnyGoal cell is also read on its own: both, one or neither of its two
changes holds.

An expectation for the reading, not part of the rule: CubeDiagonal's goals differ from the familiar ones mainly in the
arm's grasp, while the cube's targets come from the familiar task, so its changes may be smaller than the PushT ones.

## Descriptive

The changes of O4 and S; every arm's success and change; each cell's four contrasts; the fraction of starts whose goal is
met at the start; the primary changes on the starts whose goal is not met at the start, and without the starts whose
replay was flagged; the build's state statistics beside the familiar cells'; the Cube start-frame check; AnyGoal's
published CEM results beside the CEM arm's.

## Reading

- Supported: the familiar-goal conclusions change on goals built independently of this project, as on the project's own.
- Partly supported or not supported: reported with the cell-by-cell readings. A cell where the changes do not appear is
  reported as such, and the papers' claim is restricted to the goal sets where they do.
- Limits: the AnyGoal cells differ from the familiar cells in their starts as well as their goals (AnyGoal's reset
  distributions), so unlike in the goal-property studies a change cannot be attributed to the goals alone; distance is
  matched only in median.

## Analysis

`python -m p1r1.analyze_e10 --build <BUILD.json> --output <file>` (defaults: `--root results/p1r1-e10`,
`--pusht-familiar-root results/p1r1-outline-goalprop`, `--cube-familiar-root results/p1r1-e3a`, `--manifest-root
manifests/p1r1-e10`). The analysis was run on synthetic episode files with the real record layout, one scenario with the
predicted changes and one without, before this protocol was committed; no study data entered it.
