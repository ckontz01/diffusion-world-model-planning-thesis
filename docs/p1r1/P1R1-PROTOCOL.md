# P1R1: fresh-initialization controls

Status: calibration rules fixed 2026-10-20 before any development outcome. The full
protocol below is frozen (committed and hashed) before the P4 manifest exists. The
label P1R1 is used because "E20" is reserved in the README for a proposed SAGE study.

## 1. Questions

The earlier evaluation reports, on held-out D3 starts, that a goal-conditioned velocity-diffusion
proposer ranked once by frozen Le-WM (E11) beats a matched conditional Gaussian by
2.75 points and iterative CEM scorers by 7 to 10 points. Four threats remain open:

1. **Ranking.** Does the world model's ranking add anything, or is the proposer acting
   as a goal-conditioned policy? (K=1 was never evaluated; K=16 equalled K=300 in E13.)
2. **Gaussian control.** The E11 Gaussian sampled at unit temperature without its mean,
   and on Reacher it exceeded the 25% clipping limit in all three seeds (28.3/36.8/45.0%).
3. **Mixture control.** No Gaussian-mixture proposer was ever compared in this setting.
4. **Initialization.** E11/E13 restored starts through the native PushT setter, which takes
   a hidden 0.01 s physics step. A corrected initializer (R3) exists.

P1R1 answers all four in one study with clean initialization, on a new held-out cohort,
and re-evaluates the E11 D3 starts under clean initialization.

## 2. Data

- **P4 cohort (main):** 400 starts per task, one per episode, from the P4 partition (the
  master protocol's locked closed-loop confirmation partition), selected by identifier
  hash before any outcome exists (`p1r1/cohort.py`, salt `p1r1-p4`, key `2026102001`).
  Excluded: every episode in R0, D1, D2, D3, D4, the hierarchical P4 queries, and the
  sealed C1 and I1 lists (their identifier files are read only to exclude them; no C1
  or I1 outcome exists or is produced). Eligible capacity: PushT 1,537, Reacher 740,
  Cube 737 episodes.
- **D3 re-evaluation:** the exact 1,200 E11 D3 starts, two arms (vp_k300, gauss_k300),
  to measure the effect of clean initialization on identical starts.
- **Development:** 100 P2 starts per task (salt `p1r1-p2dev`), used only for calibration.
- Goal: dataset frame at start+24, as in E11/E13. Model seeds 6101, 6102, 6103.

## 3. Interface (held fixed)

- Fresh initialization exactly as DTV-EFF1 (`dtv_success_cost.native.environment`): R3
  instantaneous initializer on PushT, native qpos/qvel with forward physics on Reacher
  and Cube. The initial physical state is checked against the recorded state (exact on
  PushT, 1e-12 on Reacher/Cube) before the first action.
- Planner: five blocks of five primitive actions per plan, replan after 25 actions,
  budget 50 actions. Endpoint: native success after any action (checked by the native
  predicate and an independent reimplementation that must agree); the initial state is
  not scored and the t0 predicate is recorded separately (E11 convention).
- Preprocessing: the native action StandardScaler is refit at runtime on the full dataset
  action column in its source dtype with NaN rows removed (E11 recipe; "reconstructed
  preprocessing"). Le-WM encodes pixels only.
- Planning code: the frozen E11 snapshot is first on the import path (samplers,
  `ProposalCEMSolver`, loaders, ACID cost); proposal and scorer checkpoints are verified
  against the E11 hashes.

## 4. Arms (P4)

| Arm | Proposals | K | Notes |
|---|---|---|---|
| vp_k1, vp_k4, vp_k16, vp_k64, vp_k300 | E11 velocity diffusion, 5 steps, guidance 1.5 | 1/4/16/64/300 | one shared stream per start, so smaller K take the first candidates of the K=300 first-decision bank |
| gauss_k300 | E11 Gaussian, unit temperature, no mean | 300 | E11 control, replicated |
| gauss_mean_k1 | E11 Gaussian mean, executed directly | 1 | deterministic Gaussian policy |
| gauss_tuned_k300 | E11 Gaussian, temperature tau*, mean as candidate 0 | 300 | strengthened control |
| gauss_tuned_keq | as above | K_eq | equal median decision time to vp_k300 |
| gmm_k300 | new conditional GMM (M* components), unit temperature | 300 | same backbone/data/recipe as the Gaussian |
| acid_cem | E11 ACID reconstruction, CEM 300x30, 30 elites | 9,000 | scorer comparator |
| plain_cem | released Le-WM CEM, 300x30, 30 elites | 9,000 | scorer comparator |

All proposal arms rank their candidates once with the unchanged Le-WM terminal goal cost
and execute the lowest-cost candidate (`return_mode="best"`, top-k = min(30, K)).

## 5. Calibration rules (fixed before any development outcome)

Only P1 (training/validation) and the P2 development cohort are used. Values are written
to `p1r1/FROZEN-CALIBRATION.json` and committed with this protocol before P4 exists.

1. **GMM modes M\*:** train M in {4, 8} for every task and seed on P1 with the E10M
   Gaussian recipe (30,000 updates, batch 1,024, AdamW, EMA, best P1-validation
   checkpoint on the same 8,192 validation rows). Per task, choose the M with the lower
   mean best-validation mixture NLL per dimension across the three seeds.
2. **Temperature tau\*:** development run, seed 6101, 100 P2 starts per task, arms
   gauss_t025/t050/t075/t100 (temperature 0.25/0.5/0.75/1.0, mean as candidate 0, K=300).
   Among temperatures whose largest per-call clipped fraction is below 0.25 on every
   task, choose the highest equal-task success; differences within 1.0 point are ties,
   broken toward the larger temperature. If none passes, choose the smallest clipped fraction.
3. **Equal-time K_eq:** on 20 P2 starts per task (seed 6101), measure decision times of
   vp_k300 and of the Gaussian (temperature 0.5, mean included) at K in
   {300, 600, 1200, 2400, 4800}. K_eq is the smallest K whose pooled median decision time
   is at least that of vp_k300 (the largest K if none), on the development GPU.
4. The development run also records vp_k300, vp_k1, gauss_k300, gauss_mean_k1 and both
   GMM sizes descriptively. None of these numbers may change any rule above.

## 6. Analysis (`p1r1/analyze.py`, fixed before P4 outcomes)

E11 estimator: average the three blocks within each start, per-task mean of start-level
differences, equal task weights, 100,000 task-stratified bootstrap draws (seed 2026102002).
Two-sided 95% percentile interval; one-sided 95% lower bound (5th percentile); 90%
interval for equivalence.

**Primary family (Holm across the four, one-sided alpha 0.05 on bootstrap p-values):**

- H1 vp_k300 - gauss_k300 (fresh-init replication of E11's mechanism contrast)
- H2 vp_k300 - gauss_tuned_k300
- H3 vp_k300 - gmm_k300
- H4 vp_k300 - vp_k1 (does ranking add value)

A primary contrast that is not superior is called practically equivalent only if its 90%
interval lies within (-2, +2) points; otherwise inconclusive. Validity: each proposal arm
must keep the largest per-call clipped fraction below 0.25 in every task and seed, be
finite and (K > 1) have positive diversity. A contrast whose control fails validity is
reported and flagged; it cannot count as clean support. Everything else is secondary or
descriptive: the K curve, gauss_mean_k1, gauss_tuned_keq, acid_cem, plain_cem, per-task
and per-seed results, timing, the t0 predicate rate, and the D3 re-evaluation (including a
start-level comparison with the historical E11 outcomes).

## 7. Conduct

- No tuning, model change, arm removal or rule change after the P4 manifest exists. All
  arms, tasks and seeds are reported whatever the direction.
- Jobs resume at episode granularity after infrastructure interruptions; every episode
  reseeds all streams from its own key, so a restart reproduces rather than reselects.
  Completed episodes are never rerun or overwritten.
- One smoke test on development data, one main run, one analysis, one independent check
  of the analysis from the raw episode table.

## 8. Frozen values (2026-10-20, before the P4 manifest exists)

Applying section 5 mechanically (`p1r1/calibrate.py`, output `p1r1/FROZEN-CALIBRATION.json`):

- tau\* = 0.25 (development equal-task success 92.3 / 91.0 / 90.3 / 87.7 for temperatures
  0.25 / 0.5 / 0.75 / 1.0, all below the clipping limit).
- K_eq = 600 (median decision time: vp_k300 0.172 s; Gaussian 0.148 s at K=300, 0.231 s at
  K=600, RTX A5000).
- M\* = 8 components on every task (P1 validation NLL per dimension, M=4 / M=8: PushT
  -0.424 / -0.464, Reacher 1.395 / 1.393, Cube 0.291 / 0.254).

Development outcomes (seed 6101, 100 P2 starts per task) were recorded descriptively and
did not change any arm, rule or analysis. Smoke tests found and fixed four implementation
faults before any held-out data existed: the raw Le-WM cost requires the world info dict
(as in E11), OGBench's lazy observation-space reset (DTV-EFF1 R3/R4 fix adopted), the Slurm
export separator for arm lists, and a non-deterministic CUDA categorical draw in the GMM
sampler (replaced by an exact Gumbel-max draw). Hardware: RTX A5000 (defq); every arm for a
given start runs in the same job on the same GPU.
