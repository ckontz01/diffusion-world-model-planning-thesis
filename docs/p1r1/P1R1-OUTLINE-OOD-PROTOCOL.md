# P1R1-OUTLINE-OOD: the unfamiliar PushT goals with renders like the training frames

Status: fixed on 21 October 2026, after the P1R1-OUTLINE results and before any episode of this
study exists. Code: `p1r1/outline.py` (the corrected environment of P1R1-OUTLINE, unchanged),
`p1r1/worker.py` (`--outline dataset` now also on the unfamiliar cohort),
`p1r1/analyze_outline_ood.py` (analysis).

## Question

P1R1-OOD found that on PushT goals reached by a weak random controller, learned proposals no
longer beat CEM (O1), the world model's ranking adds more (O2), and diffusion beats the sharpened
Gaussian (O4), because sharpening now hurts (S). Those episodes, and the familiar episodes they
were compared with, used the original clean renders, which draw the target outline at the
episode's goal pose. P1R1-OUTLINE drew the outline where the training frames show it and found
that every arm's familiar PushT success rises by 2.7 to 7.4 points and that some PushT contrasts
move by up to 2.5 points. This study reruns the unfamiliar cohort with the corrected renderer and
asks whether the unfamiliar-goal results, and their changes from familiar goals, hold when every
image follows the training frames.

With the corrected renderer the unfamiliar goal images, which are renders of the goal state, also
show the outline at the fixed pose. The goal-image difference measured by P1R1-RENDER therefore
mostly disappears as well: the median latent distance between a corrected render of a goal state
and the dataset frame of the same state is 0.35 (P1R1-OUTLINE step 1), against 33.8 for the
original renders.

## Episodes

1. Unfamiliar cohort with the corrected renderer: the 400 P1R1-OOD references (independent
   references 1600 to 1999), the three blocks, P1R1-OOD's random streams (seed key `indep`) and
   the corrected environment, six arms: `vp_k1`, `vp_k300`, `gauss_k300`, `gauss_tuned_k300`,
   `plain_cem`, `vp_cem` (7,200 episodes, `results/p1r1-outline-ood/indep`). Every episode must
   carry the same seeds, reference and initial predicate as its P1R1-OOD counterpart.
2. The refinement arm on the familiar starts with the corrected renderer: `vp_cem` on the 400
   confirmation PushT starts, three blocks, dataset goal frames, the confirmation streams (seed
   key `p4`), the corrected environment (1,200 episodes, `results/p1r1-outline-ood/p4`), each
   paired with its P1R1-REFINE episode. The other five arms' familiar episodes with the corrected
   renderer are P1R1-OUTLINE's.
3. Reproduction control: the original renderer, the six arms, block 6101 and the first shard's
   50 references (300 episodes, `results/p1r1-outline-ood/native-control/indep`), to show that a
   plain rerun reproduces P1R1-OOD's episodes, so that paired differences can be attributed to
   the renderer.

## Analysis

`p1r1/analyze_outline_ood.py`, with P1R1-OOD's estimator (blocks averaged within start, 100,000
bootstrap draws over starts, seed 2026102002, two-sided p = 2 min(P(draw <= 0), P(draw >= 0))).

- Primary family, P1R1-OOD's (two-sided, Holm across four), on the unfamiliar cohort with the
  corrected renderer: O1 `vp_k300 - plain_cem`, O2 `vp_k300 - vp_k1`, O3 `vp_cem - vp_k300`,
  O4 `vp_k300 - gauss_tuned_k300`. Readings as in P1R1-OOD: "positive" or "negative" when
  significant after Holm; otherwise "practically_equivalent" if the 90% interval lies inside
  (-2, +2) points; otherwise "inconclusive".
- Secondary: S `gauss_tuned_k300 - gauss_k300` on the same episodes; the shift of O1 to O4 and S
  from familiar to unfamiliar goals, both with the corrected renderer, with the two cohorts
  resampled independently as in P1R1-OOD (95% intervals); each arm's change in success from
  familiar to unfamiliar goals with the corrected renderer.
- Descriptive: the renderer's effect on the unfamiliar cohort (corrected minus original, paired
  by reference) for each arm and each of the five contrasts; the same for `vp_cem` on the
  familiar starts; the P1R1-OOD values beside the corrected ones; proposal validity; the agreement
  of each rerun episode with its original; the reproduction control.

## Expectations, stated in advance and not decision rules

P1R1-GOALPROP located the PushT changes in the motion that produces the goal, which the renderer
does not change. We therefore expect unfamiliar goals to stay much harder for every arm, O1 not to
be positive, O2 and O4 to stay positive, and the shifts of O1, O2 and O4 to keep their signs.

## Reporting

All results are reported whatever their direction. P1R1-OOD stays in the write-up as run, with the
corrected values beside it. If a primary reading differs between P1R1-OOD and this study, or a
shift of O1, O2 or O4 changes sign, the write-up says so in the main text.

## Hardware

The `defq` partition (RTX A5000), the GPU model of every P1R1-OOD and confirmation episode; every
episode records its GPU.
