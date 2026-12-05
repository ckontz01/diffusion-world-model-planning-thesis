# P1R1-E7: does refinement help when it executes the best candidate? (planned extension E7)

Status: fixed on 29 October 2026, before any episode of this study exists. It implements extension E7 of
`STAGE2-HYPOTHESES.md` (fixed 25 October 2026), run before the Stage 1 submission instead of after it, and adds the
details that document leaves open, all fixed here. Code: `p1r1/refine.py` (the two rules), `p1r1/spec.py` (arms
`*_cem_bf`, `*_cem_ba`), `p1r1/runtime.py` and `p1r1/worker.py`, `p1r1/analyze_e7.py` (analysis).

## Question

In the refinement study (P1R1-REFINE), passing a learned first population through 29 further rounds of the released CEM
update and executing the final elite mean did not beat ranking the first population once, and on PushT it lowered
success while halving the world model's predicted cost of the best candidate. The elite mean is never scored by the world
model, so the result may come from the execution rule rather than from further search. Does refinement beat ranking once
when it executes the best final-round candidate, or the lowest-cost candidate of any round?

## Design

- Rules. `return_mode="best"` executes the final round's lowest-cost candidate; `"best_any"` the lowest-cost candidate of
  any round, the first included (a tie keeps the earlier round's candidate). Everything else is the refinement study's:
  the same first-round bank as the ranked-once arm (same proposal stream), 29 rounds of the released CEM update (300
  samples around the elite mean with the elite standard deviation, the current mean forced as candidate 0, 30 elites),
  the same planner stream. The rounds do not depend on the rule, so at a start's first decision a proposer's refined
  arms see identical populations; the analysis checks this. The base solver's two rules are unchanged.
- Arms (`spec.E7_ARMS`), all in the same jobs: `vp_cem_bf`, `vp_cem_ba`, `gauss_tuned_cem_bf`, `gauss_tuned_cem_ba`,
  `gmm_cem_bf`, `gmm_cem_ba`; the elite-mean arms `vp_cem` and `gauss_tuned_cem`; the ranked-once comparators `vp_k300`,
  `gauss_tuned_k300`, `gmm_k300`. Rerunning the comparators and the elite-mean arms pairs every comparison within a job
  on one GPU model; the earlier runs used RTX A5000 GPUs, these use RTX 6000 Ada.
- Cohorts: the confirmation starts (`p4`: PushT, Reacher and Cube, the dataset goal frames, 400 starts and three blocks
  per task) and the unfamiliar PushT references (`indep`, 400 starts, three blocks). PushT episodes use the corrected
  renderer (P1R1-OUTLINE), the default `STAGE2-HYPOTHESES.md` fixes for every extension; Reacher and Cube have no outline
  to correct. 11 arms x (3,600 + 1,200) starts and blocks = 52,800 episodes, 38,400 of them refined, into
  `results/p1r1-e7`.
- Recording: every refined decision records its rule, the first-round, final-round and any-round minima of the world
  model's predicted cost, and the predicted cost of the executed plan (none for the elite mean, which is never scored).
- Hardware: the `a6000` partition. PushT (array indices 0 to 23, `OUTLINE=dataset`) and Reacher and Cube (24 to 71) are
  submitted separately because the outline setting applies to a whole submission.
- Smoke, before the full arrays (which depend on it): one start of array index 0 (PushT, block 6101, shard 0) in each
  cohort and one of index 48 (Cube) in `p4`, all eleven arms, into `results/p1r1-e7-smoke`. It must run and write one
  episode per arm, with identical first-decision minima across each proposer's refined arms. Its outcomes are not
  analysed.

## Prediction and decision

As fixed in `STAGE2-HYPOTHESES.md`: on familiar goals, refinement with either rule is not better than ranking once for
diffusion and the tuned Gaussian. Primary family, the confirmation starts with tasks weighted equally and the confirmation
estimator (blocks averaged within start, 100,000 task-stratified bootstrap draws, seed 2026102002): `vp_cem_bf - vp_k300`,
`vp_cem_ba - vp_k300`, `gauss_tuned_cem_bf - gauss_tuned_k300`, `gauss_tuned_cem_ba - gauss_tuned_k300`, each a
one-sided test of superiority, Holm across the four at 0.05. Readings as in the refinement study: "superior" after Holm;
otherwise "practically equivalent" if the 90% interval lies inside (-2, +2) points; otherwise "inconclusive"; "worse" is
flagged when the 95% interval lies entirely below zero. Supported if no contrast is superior; not supported otherwise.

## Descriptive

The mixture's two contrasts; the four execution rules of diffusion and of the tuned Gaussian against each other (ranked
once, elite mean, best final, best of any round); every contrast per task; on the unfamiliar PushT references, every
refined arm minus its ranked-once arm and the rules against each other, which reports the tuned Gaussian's refinement gain
for each rule (+5.9 points with the elite mean and the original renderer in P1R1-OOD); the predicted cost of the executed
plan per rule; decision times; the agreement of the rerun arms with their earlier episodes on the same starts, blocks and
renderer; P1R1's clipping rule for every proposal arm.

## Reading

- Supported: further search does not beat ranking once on familiar goals whichever plan it executes, and the papers'
  refinement statement no longer needs the execution-rule qualification.
- Not supported: refinement helps on familiar goals when it executes the best candidate. The papers report this, and the
  refinement statement is restricted to the elite-mean rule.
- If the best-candidate rules beat the elite mean while staying below or level with ranking once, executing the elite mean
  costs success but further search still does not help; reported as such.

## Analysis

`python -m p1r1.analyze_e7 --output <file>` (defaults: `--root results/p1r1-e7`, earlier episodes from
`results/p1r1-outline`, `results/p1r1-outline-ood`, `results/p1r1` and `results/p1r1-refine`). The analysis was run on
synthetic episode files with the real record layout before this protocol was committed; no study data entered it.
