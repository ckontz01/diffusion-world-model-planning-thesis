# P1R1-E6D: does the bank hold a success, and does the world model pick it? (E6 amendment 1 (i), original proposers)

Status: fixed on 29 October 2026, before any bank of this study exists. It runs the availability and selection diagnostic
of extension E6's amendment 1 (i) (`STAGE2-HYPOTHESES.md`) for the original proposers, before the Stage 1 submission; E6's
retrained proposers, its data control and its decision rule stay in Stage 2 (E6 amendment 2). Code:
`p1r1/candidates.py`, `p1r1/slurm/candidates.sbatch`, `p1r1/analyze_e6d.py` (analysis).

## Question

From the familiar PushT goals to the goals a scripted pusher reaches from the same starts at matched distance, diffusion's
lead over CEM falls by 12.5 points and the value of ranking rises by 20.3 (P1R1-GOALPROP-PUSH). Either the learned
proposals seldom contain a candidate that reaches these goals (availability), or they contain one that the world model's
cost does not pick (selection). Which one, and how does sharpening the Gaussian change it?

## Design

- Cells: P1R1-OUTLINE-GOALPROP's cell F (cohort `p4`: the confirmation PushT starts, the environment's render of the
  familiar goal state as the goal image, the corrected renderer) and P1R1-GOALPROP-PUSH's cell P (cohort `gpp`: the
  pusher's state after 20 actions from the same starts, rendered), 400 starts and three blocks each, the confirmation
  streams.
- Arms: the K = 300 proposal arms of the goal-property study, `vp_k300`, `gauss_tuned_k300` and `gauss_k300`.
- Banks. For every start, block and arm, at the first decision: the 300 candidates the arm draws (its own streams, as in
  its episodes), the world model's cost of each (captured from the planner's own cost call) and the executed candidate
  (the planner's output, located in the bank).
- Rollouts. Each candidate is executed open-loop from the start state for the 25 primitive actions the planner would
  execute from it: its first five planning steps unfolded and inverse-transformed by the planner's action scaler, as
  `stable_worldmodel.policy.WorldModelPolicy` does. The rollouts step the unwrapped environment; a probe before this
  protocol (one confirmation start, random actions, no planner and no outcome) showed that stepping it reproduces stepping
  through the wrapped environment bitwise and is 24 times faster. A candidate is useful if the native success condition
  holds after any of its 25 actions. Recorded per candidate: the step of success (0 if none), and after the rollout the
  success-metric distance to the goal state (the norm over the first four state entries, as in P1R1-GOALPROP) and the
  block's rotation difference.
- Check, in the same job: the arm's closed-loop episode, whose first 25 actions are the executed candidate's. Its success
  within those actions must equal the executed candidate's usefulness for every bank.
- Hardware: the `a6000` partition. 2 cells x 3 arms x 1,200 = 7,200 banks, 2.16 million candidate rollouts, into
  `results/p1r1-e6d`.
- Smoke, before the full arrays: array index 0 (block 6101, shard 0) with one start in each cell, into
  `results/p1r1-e6d-smoke`; it must pass the check and write one bank per arm and cell. Its outcomes are not analysed.

## Quantities and reading

Per cell, arm and budget K in {1, 4, 16, 64, 300}, from the first K candidates of each bank (the K-candidate arms of a
shared stream draw exactly these): availability (at least one of the K is useful), selection (the K candidate with the
lowest world-model cost is useful; at K = 300 the executed candidate) and conditional selection (selection among the banks
whose K candidates hold a useful one). Means over starts (three blocks averaged within a start) with 95% bootstrap
intervals (100,000 draws, seed 2026102002); the change from F to P paired by start; the Spearman correlation between the
world model's cost and the success-metric distance within each bank; the closed-loop success of the same arms and its
agreement with the goal-property cells' earlier episodes. There is no decision rule. The reading is E6 amendment 1
(iii)'s: if availability holds on the pusher's goals but selection falls, the world model's ranking limits them; if
availability falls, the proposals lack the candidates; both can hold. These are one-decision quantities from the start,
read beside episode success and not in place of it: an episode that fails its first 25 actions can still succeed after
replanning.

## Analysis

`python -m p1r1.analyze_e6d --output <file>` (defaults: `--root results/p1r1-e6d`, earlier episodes from
`results/p1r1-outline-goalprop` and `results/p1r1-goalprop-push`). The analysis was run on synthetic bank files with the
real record layout before this protocol was committed; no study data entered it.
