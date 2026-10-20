# P1R1-REFINE: does CEM refinement add anything on top of learned proposals?

Status: specified on 2026-10-20, after the P1R1 confirmation-cohort (P4) primary analysis
and before any refinement episode exists. This is a secondary study on the same P4 starts.
Its outcomes cannot change any P1R1 primary reading.

## 1. Motivation

P1R1 ranks learned proposals once (300 world-model evaluations per decision). SAGE
(Cheng et al., arXiv 2607.17973), the closest published system (same frozen LeWM, same
PushT and Cube tasks), uses its learned Gaussian-mixture proposals as the first CEM
population and then refines them for 30 rounds (9,000 evaluations). At a 25-step goal SAGE
uses no subgoal, so its short-horizon mechanism is exactly "learned proposals seeding CEM".
The question is whether that refinement improves on ranking the same proposals once.

## 2. Arms (new)

All use the frozen LeWM cost, 300 candidates per round and 30 elites.

| Arm | Round 1 | Rounds 2-30 | Executed plan |
|---|---|---|---|
| `vp_cem` | the exact `vp_k300` bank (same velocity stream) | released CEM update | final elite mean |
| `gauss_tuned_cem` | the exact `gauss_tuned_k300` bank (tau = 0.25, mean included) | released CEM update | final elite mean |
| `gmm_cem` | the exact `gmm_k300` bank (M = 8, unit temperature) | released CEM update | final elite mean |
| `random_k300` | the released CEM first round (N(0, I), mean as candidate 0) | none | best candidate |

"Released CEM update" means: sample 300 sequences around the elite mean with the elite
standard deviation, force the current mean as candidate 0, refit to the 30 lowest-cost
candidates. Executing the final elite mean is what the released CEM and SAGE do. Code:
`p1r1/refine.py` (subclass of the frozen E11 `ProposalCEMSolver`), arms in `p1r1/spec.py`.

Together with the existing P4 arms `vp_k300`, `gauss_tuned_k300`, `gmm_k300` (learned,
ranked once) and `plain_cem` (random start, 30 rounds), this gives a 2x2 of
{random, learned} first round x {ranked once, 30 rounds}.

## 3. Data and execution

The 400 P4 starts per task and the three fixed blocks (seeds 6101-6103) of P1R1, with the
same per-start streams (`spec.episode_seeds`, cohort `p4`), clean initialization and
endpoint. The comparator arms are the frozen P4 episodes; they are not re-run. New arms run
on RTX A5000 (defq) like P4, with outputs in `results/p1r1-refine/p4/`. 4 x 3,600 = 14,400
episodes.

Smoke test on development starts only (dev cohort, 2 starts per task, seed 6101), before
any P4 refinement episode: (a) every new arm runs; (b) the smoke-only arms
`vp_cem_r1`, `gauss_tuned_cem_r1`, `gmm_cem_r1` (one round, best returned) must reproduce
their ranked-once arms exactly (success, actions, reason, decisions, boundary fraction and
diversity), which shows that round 1 of each refinement arm evaluates the same bank.

## 4. Hypotheses and analysis

Primary family (Holm across three, one-sided alpha 0.05, refinement superior):

- R1 `vp_cem - vp_k300`
- R2 `gauss_tuned_cem - gauss_tuned_k300`
- R3 `gmm_cem - gmm_k300`

Estimator: P1R1's unchanged (blocks averaged within start, tasks weighted equally,
100,000 task-stratified bootstrap draws, seed 2026102002). Reading: "superior" after Holm;
otherwise "practically equivalent" if the 90% interval lies inside (-2, +2) points;
otherwise "inconclusive". Separately, a primary contrast is flagged "worse" if its 95%
interval lies entirely below zero. Validity: P1R1's rule (first-round proposal banks keep
the max per-call boundary fraction below 0.25 in every task and seed).

Secondary: learned versus random first round under identical CEM (`*_cem - plain_cem`);
CEM search from a random start (`plain_cem - random_k300`); learned proposals without
search (`*_k300 - random_k300`); `vp_cem - gauss_tuned_cem`, `gmm_cem - gauss_tuned_cem`,
`gmm_cem - gauss_tuned_k300`, `vp_cem - acid_cem`. Interactions (difference of paired
differences): refinement gain versus CEM-search gain from a random start, for each family;
refinement gain for the GMM versus for the tuned Gaussian and for diffusion.

Expectation, stated in advance and not a decision rule: refinement helps the
over-dispersed GMM more than the sharp proposers (tuned Gaussian, guided diffusion).

Descriptive: median decision time; the world model's predicted cost of the best
first-round candidate versus after refinement (`decision_costs`), per arm and task.

Code: `p1r1/analyze_refine.py` (analysis), `p1r1/verify_refine.py` (independent check:
rates and points to 1e-9, primary intervals to 0.15 points). Both are fixed in the commit
that adds this file, before launch. All results are reported whatever their direction.
