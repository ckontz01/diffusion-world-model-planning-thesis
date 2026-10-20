# P1R1-OOD-REACHER: unfamiliar goals on Reacher

Status: fixed on 21 October 2026, before any reference trajectory, pilot rollout or model output on
these goals exists. It extends P1R1-OOD (PushT) to a second task with the same arms, blocks,
estimator and contrasts. Code: `p1r1/reacher_ood.py` (pilot, collection, validation, difficulty
comparison, manifests), `p1r1/runtime.py` (Reacher reference starts and rendered goals),
`p1r1/analyze_ood.py --task reacher` and `p1r1/verify_ood.py --task reacher` (analysis),
`p1r1/render_check.py --task reacher` and `p1r1/analyze_render.py --task reacher` (goal-image
control).

## Question

On PushT, goals reached by a different controller changed three conclusions: learned proposals no
longer beat CEM, the world model's ranking mattered twice as much, and diffusion beat the
sharpened Gaussian. This study asks whether the same changes appear on Reacher.

## References

Environment: the evaluator's Reacher environment (`dtveff1/Reacher-v0`, the stable-worldmodel
`ReacherDMControlWrapper` with task `qpos_match`, default variations, two physics steps of 0.02 s
per action). No planner, proposer or world model is involved in making the references.

- Reference i (i = 0, ..., 401) uses the seed `derived("p1r1-ood-reacher|reference|i")`
  (`p1r1.spec.derived`). References 0 and 1 form the smoke cohort, whose outcomes are never
  analysed; references 2 to 401 form the cohort, in index order.
- Start: shoulder angle uniform on [−π, π), wrist angle uniform on [−2.7925, 2.7925] rad (its
  ±160° joint range), zero velocity: the support of the environment's own random initialization.
  Each episode starts from exactly this state (clean initialization).
- Controller: piecewise-constant random torques. Every h actions it draws a torque uniformly from
  [−1, 1]² and holds it for h actions. It runs 50 actions and records the joint positions and
  velocities after every action.
- Goal: the recorded state after 24 actions, the offset of the confirmation cohort's goals.
  Success is the native `qpos_match` condition (both joints within 0.05 rad of the goal) after any
  action within the 50-action budget; the initial state is not scored.

The hold length h is the only free design parameter. It is chosen from {1, 2, 4, 8, 24} before any
model output, by one rule on state statistics only: for each candidate, simulate 200 pilot
rollouts with seeds `derived("p1r1-ood-reacher|pilot|h|j")`, compute the median joint-space
distance between start and goal (the Euclidean norm of the joint-angle difference after 24
actions), and take the candidate whose median is closest to the same median over the 400
confirmation-cohort Reacher starts (dataset states at the start and goal rows); ties go to the
smaller h. The aim is goals about as far from their starts as the familiar ones, so that the
comparison is about where the goals lie and not about how far they are.

Validation, before any model output: every reference is replayed from its start with its recorded
actions in a fresh environment and must reproduce all 50 recorded states exactly; all values
must be finite and all torques inside [−1, 1]. A failure stops the study; no reference is dropped
or replaced. The collection (one `.npz` file per reference and `COLLECTION.json` with SHA-256
hashes) is written once, made read-only and never edited.

State-only difficulty comparison (reported, not a gate): the distributions of the shoulder and
wrist displacement and of the joint-space distance over the 24-action offset, and the fraction
of starts that already satisfy the goal, for both cohorts.

## Evaluation

The twelve arms of P1R1-OOD (`spec.OOD_ARMS`): diffusion at K = 1, 16 and 300; the Gaussian at
unit temperature, its mean, and tuned (τ = 0.25, mean included) at K = 300; the GMM (M = 8);
plain CEM; the released CEM first round ranked once; and diffusion, the tuned Gaussian and the GMM
refined by CEM. The three blocks (trained instances 6101 to 6103 with their own streams), the
frozen Reacher world model and proposers, the 50-action budget and the 25-action cadence are
unchanged. Streams are keyed `indep|reacher|block|eval_index`. All arms of a start run in the same
job on the same GPU. 400 references × 12 arms × 3 blocks = 14,400 episodes.

Goal image: the environment's render of the goal state, made on a separate fresh environment set
to the goal state through the same path that renders the start observation. There is no dataset
frame for these goals.

## Analysis

`p1r1/analyze_ood.py --task reacher`, the frozen P1R1-OOD estimator unchanged: blocks averaged
within start, 100,000 bootstrap draws over starts, seed 2026102002.

- Primary family, two-sided, Holm across four, alpha 0.05: O1 `vp_k300 - plain_cem`, O2
  `vp_k300 - vp_k1`, O3 `vp_cem - vp_k300`, O4 `vp_k300 - gauss_tuned_k300`. Readings:
  "positive" or "negative" if significant after Holm; otherwise "practically_equivalent" if the
  90% interval lies inside (−2, +2) points; otherwise "inconclusive".
- Shift contrasts (secondary): each primary effect on these goals minus the same effect on the
  confirmation cohort's Reacher starts (`results/p1r1/p4` and `results/p1r1-refine/p4`), cohorts
  resampled independently; and each arm's success-rate change.
- Validity: P1R1's clipping rule on every proposal arm.
- Independent check: `p1r1/verify_ood.py --task reacher` recomputes every rate and primary point
  exactly and the primary intervals to within 0.25 points.

Expectations from PushT, recorded before any data and read from the shift contrasts: the
advantage of learned proposals over CEM shrinks (O1 shift below zero), ranking adds more (O2 shift
above zero), and diffusion gains on the tuned Gaussian (O4 shift above zero). They are
descriptive; the primary family is O1 to O4.

## Goal-image control

The familiar Reacher goals are dataset frames and the unfamiliar ones are renders, as on PushT.
Step 1 (no planning): `p1r1/render_check.py --task reacher` renders each of the 400 confirmation
Reacher goal states with the evaluator's environment on fresh physics and compares it with the
dataset goal frame, as P1R1-RENDER step 1 did for PushT. If every render is bitwise identical to
its frame, the control is complete. Otherwise step 2 reruns `vp_k1`, `vp_k300`,
`gauss_tuned_k300` and `plain_cem` on the confirmation Reacher starts with the same streams and
the rendered goal (4,800 episodes, `results/p1r1-render-reacher/p4`), analysed by
`p1r1/analyze_render.py --task reacher` with the P1R1-RENDER rules: render effects in one Holm
family of four, contrast changes in one Holm family of three, two-sided, the same readings, and
the same pairing checks.

## Hardware

Jobs run on whichever of the `defq` (RTX A5000) and `a6000` (RTX 6000 Ada) partitions has free
GPUs at launch. Every episode records its GPU. P1R1-RENDER's check reproduced 199 of 200 outcomes
across the two GPU models.

## Reporting

The write-up reports the primary contrasts, their shifts and the goal-image control, whatever their
direction.
