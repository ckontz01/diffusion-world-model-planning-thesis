# P1R1-OOD: do the conclusions hold for goals unlike the demonstrations?

Status: specified on 2026-10-20, after the P1R1 confirmation and refinement analyses and
before any episode on this cohort exists. All models, samplers, arms and budgets are the
frozen P1R1 ones; only the source of starts and goals changes.

## 1. Motivation

All main evaluations follow LeWorldModel's protocol, as PRISM and SAGE do: the goal is a
recorded frame 24 steps ahead in a held-out expert demonstration, and the proposers are
trained on goals at that offset. Under this protocol a learned proposer executed without the
world model already beats CEM by 11 points. PRISM reports that executing its prior directly
loses 15 to 20 points when its training goals (demonstration final frames) differ from the
test goals, while its planner holds up. The claims about the world model's role
(ranking adds two to five points; CEM refinement adds nothing) may therefore depend on goals
being familiar. This study tests them on goals reached by a different controller.

## 2. Cohort

The frozen independent PushT collection (`INDEPENDENT-PUSHT-DATA-CARD.md`): 6,000 accepted
trajectories of a weak, block-near random controller from uniform clean starts (agent and
block positions and block angle uniform, zero initial velocities), validated by 12,000
reference-action replays. Indices 0-1599 were evaluated by the long-horizon study; indices
1600-5999 were never evaluated. This cohort takes indices 1600-1999 in the collection's
canonical order, which was fixed before any model output (400 starts). Each episode starts
from the reference's exact clean-start request; the goal is the recorded state after 24
controller actions, set through the same fresh initializer, and the goal image is the
environment's render of that state on separate fresh physics. Success, budget (50 actions),
cadence and endpoint are unchanged. Three fixed blocks (seeds 6101-6103) with per-start
streams from `spec.episode_seeds(..., cohort="indep")`. Manifest builder: `p1r1/ood.py`.
Smoke cohort: references 0 and 1 (already evaluated elsewhere; outcomes never analysed).

The start and goal states differ from the demonstrations in distribution; the data card
cautions that this does not prove they lie far from every training state.

## 3. Arms

Twelve frozen arms: `vp_k1`, `vp_k16`, `vp_k300`, `gauss_k300`, `gauss_mean_k1`,
`gauss_tuned_k300`, `gmm_k300`, `plain_cem`, `random_k300`, `vp_cem`, `gauss_tuned_cem`,
`gmm_cem` (definitions in `p1r1/spec.py` and the P1R1 and P1R1-REFINE protocols).
12 x 400 x 3 = 14,400 episodes on RTX A5000 (defq), outputs in `results/p1r1-ood/indep/`.

## 4. Hypotheses and analysis

Primary family (two-sided, Holm across four, alpha 0.05), one contrast per claim:

- O1 `vp_k300 - plain_cem`: do learned proposals still beat iterative CEM?
- O2 `vp_k300 - vp_k1`: how much does the world model's ranking add?
- O3 `vp_cem - vp_k300`: does CEM refinement of learned proposals now help?
- O4 `vp_k300 - gauss_tuned_k300`: does diffusion's expressiveness help on these goals?

Estimator: P1R1's unchanged, one task (blocks averaged within start, 100,000 bootstrap draws
over starts, seed 2026102002). Two-sided p = 2 min(P(draw <= 0), P(draw >= 0)). Reading:
"positive" or "negative" when significant after Holm; otherwise "practically equivalent" if
the 90% interval lies inside (-2, +2) points; otherwise "inconclusive". Validity: P1R1's
clipping rule on every proposal arm.

Secondary: the other contrasts listed in `p1r1/analyze_ood.py`; shift contrasts (each primary
effect, and the Gaussian and mixture refinement effects, on these goals minus the same effect
on the confirmation cohort's PushT starts, with the two cohorts resampled independently);
each arm's change in success between the two goal sources.

Expectations stated in advance, not decision rules: following PRISM's report, the K=1
proposer loses more than the ranked proposer (O2 larger than on familiar goals), refinement
helps more than on familiar goals (O3 shift positive), and the advantage over CEM shrinks.

Code: `p1r1/analyze_ood.py` (analysis), `p1r1/verify_ood.py` (independent check: rates and
points to 1e-9, primary intervals to 0.25 points). Both are fixed in the commit that adds this
file, before launch. All results are reported whatever their direction.

## Amendment 1 (2026-10-20, after the first launch, before any analysis)

The first launch (Slurm array 319300) stopped when R4's PushT initialization check rejected
a reference start (array task 1). R4 requires exact non-position fields and a bounded
block-position round trip (Pymunk stores the body's centre of gravity), and then also exact
equality after recasting to the source dtype. The recast absorbs the round trip for the
float32 dataset states it was written for, but not for these float64 requests: the block x
error was 2.8e-14, inside R4's own bound of 3.4e-13. For reference starts the check now
applies R4's exact non-position fields and its round-trip bound without the recast clause
(`p1r1.runtime.verify_reference_pusht`); the independent collection itself validated these
starts to 1e-10. Nothing else changed. The partial outputs of the first launch were moved
aside unanalysed (`results/p1r1-ood/aborted-319300`), and every episode was rerun from the
corrected snapshot.
