# P1R1-OUTLINE-GOALPROP: the goal-property cells with renders like the training frames

Status: fixed on 21 October 2026, after the P1R1-OUTLINE-OOD results and before any episode of
this study exists. Code: `p1r1/outline.py` (the corrected environment, unchanged),
`p1r1/worker.py` (`--outline dataset` now also on the goal-property cohorts and with rendered
goals on the confirmation starts), `p1r1/analyze_outline_goalprop.py` (analysis).

## Question

P1R1-GOALPROP changed one property of the unfamiliar PushT goals at a time, along the chain F
(familiar starts and goals), M16 and M24 (the same starts, goals from the P1R1-OOD controller
after 16 or 24 actions) and U (the unfamiliar episodes). All four contrasts changed at the motion
step (F to M16), none at the distance step (M16 to M24), and two moved back toward their familiar
values at the start step (M24 to U). Every cell used the original renders, which draw the target
outline at the episode's goal pose. P1R1-OUTLINE-OOD has since shown that with the corrected
renderer the unfamiliar-goal changes persist and grow. This study reruns the chain with the
corrected renderer and asks whether the step effects hold.

## Cells

All cells are PushT with the corrected environment, the environment's render of the goal state
as the goal image (as in P1R1-GOALPROP), the clean initialization, the 50-action budget, the
25-action cadence, the three blocks and five arms: `vp_k1`, `vp_k300`, `gauss_k300`,
`gauss_tuned_k300`, `plain_cem`.

| Cell | Starts and goals | Data |
|---|---|---|
| F | the 400 confirmation starts, the dataset state 24 steps later | new, `results/p1r1-outline-goalprop/p4` (goal source `render`) |
| M16 | the same starts, P1R1-GOALPROP's references after 16 actions | new, `results/p1r1-outline-goalprop/gpk` |
| M24 | the same starts, the same references after 24 actions | new, `results/p1r1-outline-goalprop/gp24` |
| U | the 400 P1R1-OOD references | P1R1-OUTLINE-OOD, `results/p1r1-outline-ood/indep` |

F, M16 and M24 use the confirmation cohort's random streams (seed key `p4`), as in
P1R1-GOALPROP, so they are paired with each other and with their P1R1-GOALPROP counterparts;
every episode must carry the same seeds and start as its counterpart. 18,000 new episodes.

Reproduction control: the original renderer, the five arms, block 6101 and the first shard's 50
starts of M16 (250 episodes, `results/p1r1-outline-goalprop/native-control/gpk`), compared with
P1R1-GOALPROP's episodes.

## Analysis

`p1r1/analyze_outline_goalprop.py` applies P1R1-GOALPROP's analysis unchanged to the corrected
chain: contrasts O1 `vp_k300 - plain_cem`, O2 `vp_k300 - vp_k1`, O4 `vp_k300 - gauss_tuned_k300`
and S `gauss_tuned_k300 - gauss_k300` in every cell; primary family, the change of each contrast
across the motion, distance and start steps, 12 tests Holm-corrected together; paired steps
resample starts once, the start step resamples the two cohorts independently; blocks averaged
within start, 100,000 draws, seed 2026102002; two-sided p; readings "positive" or "negative" if
significant after Holm, otherwise "practically_equivalent" if the 90% interval lies inside
(-2, +2) points, otherwise "inconclusive".

Descriptive: every arm's success in every corrected cell; the decomposition of each contrast's
change from F to U; the original chain recomputed by the same code beside the corrected one; the
renderer's effect in each cell (corrected minus original, paired by start; P1R1-GOALPROP's cell F
ran on RTX 6000 Ada GPUs, so in that cell the effect also contains the GPU model); the goal-image
source with the corrected renderer (cell F against P1R1-OUTLINE's episodes with dataset goal
frames, same starts, streams and GPU model, for the five arms and four contrasts); the
reproduction control.

## Expectations, stated in advance and not decision rules

The renderer does not change the motions that produce the goals, so we expect the motion step to
change all four contrasts in the same directions as before and the distance step to change none
significantly. With the corrected renderer the rendered and dataset goal images nearly coincide,
so we expect the goal-image source to matter little in cell F.

## Reporting

All results are reported whatever their direction. P1R1-GOALPROP stays in the write-up as run, with
the corrected values beside it. If a step's reading for any contrast differs between the two
renderers, the write-up says so in the main text.

## Hardware

The `defq` partition (RTX A5000), the GPU model of P1R1-GOALPROP's M16 and M24 cells and of
P1R1-OUTLINE-OOD; every episode records its GPU.
