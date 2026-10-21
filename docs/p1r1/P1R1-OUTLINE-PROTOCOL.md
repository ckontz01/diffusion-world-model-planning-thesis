# P1R1-OUTLINE: clean PushT renders with the target outline where the dataset draws it

Status: fixed on 21 October 2026, before any output of either step exists. Code: `p1r1/outline.py`
(the corrected environment), `p1r1/runtime.py` and `p1r1/worker.py` (`--outline dataset`),
`p1r1/render_check.py --outline dataset` (step 1), `p1r1/analyze_outline.py` (step 2 analysis).

## Question

The clean initialization used by every confirmation episode draws PushT's target outline at the
episode's goal pose. Every dataset frame, including all training frames, shows it at the
environment's own fixed target pose. The confirmation cohort's PushT observations therefore
contain an element the world model and the proposers never saw in training (P1R1-RENDER step 1:
no clean render matched its dataset frame). This study removes the difference and asks whether
the confirmation cohort's PushT results and its main contrasts change.

## The correction

`p1r1/outline.py` subclasses the fresh-initialization PushT environment and changes one thing: every
render draws the outline at the pose the environment's variation space gives it (its fixed target
pose), not at the episode's goal pose. Physics, the reset path, the initial-state check, the info
dictionary and the success test, which compares positions with `goal_state` and never uses the
outline, are unchanged.

## Step 1: does the corrected render reproduce the dataset frames (no planning, no outcomes)

`p1r1/render_check.py --task pusht --outline dataset` on the 400 confirmation PushT starts, as in
P1R1-RENDER step 1 and on the same CPU path: exact equality, pixel differences and LeWorldModel
latent distances between the corrected renders of the start and goal states and the dataset start
and goal frames.

Rule: step 2 runs if the median latent distance between the corrected start render and the dataset
start frame is at most a quarter of the same median for the original renders (14.15, P1R1-RENDER
step 1), that is, if the correction removes most of the difference as the world model sees it.
The step 1 job exits with an error when the rule fails, and the step 2 jobs are submitted to start
only after it succeeds. If the rule fails, the study stops and the write-up reports that the
correction failed.

## Step 2: the confirmation cohort's PushT episodes with corrected renders

The 400 confirmation PushT starts, the three blocks, the twelve P1R1 arms (`spec.P4_ARMS`), the
confirmation cohort's random streams (seed key `p4`) and its dataset goal frames, with the corrected
environment (14,400 episodes, `results/p1r1-outline/p4`). Every episode must carry the same seeds,
episode and start as its confirmation counterpart; any mismatch stops the analysis.

Reproduction control (600 episodes, `results/p1r1-outline/native-control`): the original renderer,
all twelve arms, block 6101, the first shard's 50 starts, on the confirmation cohort's GPU model.
It shows how far a plain rerun reproduces the confirmation episodes, so that differences in step 2
can be attributed to the renderer.

Analysis (`p1r1/analyze_outline.py`), with P1R1's estimator (blocks averaged within start, 100,000
draws over starts, seed 2026102002):

- Primary family, two-sided, Holm across six: the change in each PushT contrast from the original
  to the corrected renders, paired by start: H1 `vp_k300 - gauss_k300`, H2
  `vp_k300 - gauss_tuned_k300`, H3 `vp_k300 - gmm_k300`, H4 `vp_k300 - vp_k1`, L1
  `vp_k300 - plain_cem`, L2 `vp_k300 - acid_cem`. Readings: "positive" or "negative" if
  significant after Holm; otherwise "practically_equivalent" if the 90% interval lies inside
  (-2, +2) points; otherwise "inconclusive".
- Descriptive: every arm's PushT success with both renderers and its paired change; the PushT
  contrasts with corrected renders; the confirmation cohort's equal-task results recomputed with
  the corrected PushT episodes in place of the original ones (Reacher and Cube unchanged), with H1
  to H4 read by P1R1's rule (one-sided superiority with Holm across four, then the equivalence
  margin); proposal validity; and the agreement of each rerun episode with its confirmation
  counterpart (same success; same success, ending, action count, decision count, boundary fraction
  and proposal diversity).

## Reporting

The confirmation cohort as run stays the main result, because its protocol was fixed first. The
write-up reports the corrected values beside it. If any of the six changes is not practically
equivalent to zero, the write-up says so in the main text and gives the corrected value of that
contrast. The unfamiliar-goal and goal-property studies are compared within one renderer and are
not rerun.

## Hardware

Step 1 runs on CPU, as P1R1-RENDER step 1 did. Step 2 and the control run on the `defq` partition
(RTX A5000), the GPU model of every confirmation PushT episode; every episode records its GPU.
