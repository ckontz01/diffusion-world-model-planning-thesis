# P1R1-GOALPROP-PUSH: do purposeful but undemonstrated pushes change the PushT conclusions too?

Status: fixed on 22 October 2026, before any reference, pilot rollout on the confirmation starts,
or episode of this study exists. Code: `p1r1/pusher.py` (controller), `p1r1/goalprop_push.py`
(calibration, references, validation, manifest), `p1r1/runtime.py` and `p1r1/worker.py` (cohort
`gpp`), `p1r1/analyze_goalprop_push.py` (analysis).

## Question

P1R1-GOALPROP located the PushT changes in the motion that produces the goal: from the
demonstrator's own starts and at matched distance, goals reached by the P1R1-OOD controller, a
block-near random controller, changed all four contrasts, and P1R1-OUTLINE-GOALPROP confirmed this
with the corrected renderer. A random controller differs from the demonstrator in two ways at
once: its motions are undirected, and they are not the demonstrator's. This study replaces it with
a purposeful scripted pusher whose motions are directed but still not the demonstrator's, and asks
whether the same changes appear. If they do, the write-up's account (familiar-goal evaluations
mislead when test goals call for motions the demonstrations lack) does not depend on randomness.

## Controller

`p1r1/pusher.py`. At the start it draws a target for the T's centre: a direction within 60 degrees
either side of the line from the pusher through the T's centre, and a distance of 100 to 200
units, kept 90 units inside the arena. Each action moves the pusher toward a point behind the T as
seen from the target, going around the T when the pusher is on the wrong side, and then advances
along the line through the T's centre toward the target, pushing the T wherever its face is. The
demonstrator always pushes the T toward one fixed pose; this controller pushes it somewhere
different in every episode and never aims at an orientation. Its only randomness is the target,
drawn once per reference from the reference's seed; actions follow the native relative convention
of the P1R1-OOD controller.

Calibration, before this protocol and on state statistics only: 200 starts drawn like the
confirmation starts from episodes outside the confirmation cohort, 24 actions each, no model
(`p1r1-outcomes/goalprop-push-calibration.json`). The first version pushed toward uniformly random
directions and spent most actions going around the T (median block displacement 2 units after 16
actions); the second stopped short of the T's bar face. The fixed version moves the T a median 37
units by 16 actions and 51 by 20, 83% of runs push it at least 20 units toward their target by 20
actions, and the goal-step rule below picks k = 20 on these starts. Nothing about planners or
outcomes entered the calibration.

## References and cell

As in P1R1-GOALPROP, with the controller replaced and nothing else changed:

- For each of the 400 confirmation PushT starts, the clean start is the dataset state at its start
  row, set through the fresh initializer; the pusher runs 24 actions with the generator seeded by
  `derived("p1r1-goalprop-push|reference|i|a")`, a = 0 first, every state recorded; an attempt is
  rejected only if a state is not finite or a position leaves the arena, up to 10 attempts.
- Every reference is replayed from its start with its recorded actions in a fresh environment and
  must reproduce every state exactly, and its first state must equal the confirmation episode's
  initial state. A failure stops the study.
- The goal step k is chosen before any model output, on the confirmation starts and state
  statistics only, by P1R1-GOALPROP's rule: one pilot rollout per start (seed
  `derived("p1r1-goalprop-push|pilot|i")`), and k in {4, 8, 12, 16, 20, 24} whose median distance
  from the start in the success metric's space is closest to the familiar goals' median, ties to the
  larger k.
- Cell P: the confirmation starts with the pusher's state after k actions as the goal (cohort `gpp`),
  the environment's render of the goal state as the goal image, the corrected renderer of
  P1R1-OUTLINE, the confirmation cohort's random streams (seed key `p4`), the three blocks and the five
  arms of P1R1-GOALPROP (`vp_k1`, `vp_k300`, `gauss_k300`, `gauss_tuned_k300`, `plain_cem`): 6,000
  episodes, `results/p1r1-goalprop-push/gpp`, every episode checked against cell F for identical seeds
  and start.

## Analysis

`p1r1/analyze_goalprop_push.py`, with P1R1-GOALPROP's estimator: blocks averaged within start,
100,000 bootstrap draws over starts, seed 2026102002, two-sided p, readings "positive" or
"negative" if significant after Holm, otherwise "practically_equivalent" if the 90% interval lies
inside (-2, +2) points, otherwise "inconclusive". Cells F and Mk are P1R1-OUTLINE-GOALPROP's
(corrected renderer), so all three cells share renderer, starts and streams.

- Contrasts in every cell: O1 `vp_k300 - plain_cem`, O2 `vp_k300 - vp_k1`,
  O4 `vp_k300 - gauss_tuned_k300`, S `gauss_tuned_k300 - gauss_k300`.
- Primary family: the change of each contrast from F to P, paired by start, Holm across four.
- Secondary family: the change from Mk to P (the pusher against the random controller at matched
  distance), paired by start, Holm across four.
- Descriptive: every arm's success in every cell, each arm's change from F to P, the change from F
  to Mk recomputed on the same draws, and the state statistics of the build.

Decision rule, fixed now. With the corrected renderer the random controller's motion step gave
O1 negative, O2 positive, O4 positive and S negative. The pusher reproduces the changes if all four
primary readings are the same; it reproduces them in part if at least one is the same and none is
significant in the opposite direction; otherwise it does not reproduce them.

Expectation, stated in advance and not a decision rule: if the account is right, the pusher
reproduces the changes. A partial or failed reproduction would mean that what changes the
conclusions is narrower than "motions the demonstrations lack", and the write-up would scope the
claim to the random controller.

## Reporting

The write-up reports the result in the main text whatever it is, beside P1R1-GOALPROP.

## Hardware

The build runs on CPU; the episodes on the `defq` partition (RTX A5000), the GPU model of cells F
and Mk; every episode records its GPU.

## Amendment 1 (22 October 2026, after the first build attempt and before any episode)

The first build (Slurm job 319804) stopped at confirmation start 328, whose T lies in a corner of
the arena: in all ten attempts the controller's way around the T commanded the pusher to points
outside the walls, the pusher was driven out of the arena, and every attempt was rejected
(`position_outside_arena`, confirmed by rerunning that start). The controller now clips every
commanded pusher position to the arena interior (25 to 487 units, `pusher.INSIDE`); with this
change all ten attempts at start 328 are valid. Nothing else changed. The partial outputs of the
first build, references only and no episode or model output, were moved aside unused
(`experiments/goalprop-push-pusht/aborted-319804`). The calibration rerun with the corrected
controller (`p1r1-outcomes/goalprop-push-calibration-amendment1.json`) gives the same figures as
above to within 0.5 units, with no rejected start, and the goal-step rule again picks k = 20 on
the calibration starts.

## Amendment 2 (22 October 2026, after the build and before any episode of cell P)

Every RTX A5000 on the `defq` partition is held by multi-day jobs of other users, and the
scheduler estimated the first start in about 13 hours. Cell P therefore runs on the `a6000`
partition (RTX 6000 Ada), as P1R1-RENDER step 2 did. Cells F and Mk ran on RTX A5000 GPUs. The
analysis compares cell P with them across different goals on the same starts, so the GPU model
enters only as numerical noise; rerunning confirmation episodes on the RTX 6000 Ada reproduced 199
of 200 outcomes (P1R1-RENDER amendment 1). Nothing else changed.
