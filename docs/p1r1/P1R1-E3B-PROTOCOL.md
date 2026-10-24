# P1R1-E3B: five trained instances per proposer (planned extension E3, part b)

Status: fixed on 24 October 2026, before any model or episode of this study exists. It implements
part (b) of extension E3 of `STAGE2-HYPOTHESES.md` and adds the details that document leaves open,
all fixed here. Code: `p1r1/e3b_train.py` (training), `p1r1/e3b.py` (training record and loader),
`p1r1/runtime.py` and `p1r1/worker.py` (seeds 6104 and 6105), `p1r1/analyze_e3b.py` (analysis).

## Question

The confirmation study's readings of H1 to H4 rest on three trained instances of each proposer, and
its intervals describe variation over starts, not over retraining. Do the readings hold with five
instances and intervals that resample instances as well as starts?

## Instances

Two more instances, seeds 6104 and 6105, of each proposer in the primary family: the velocity
diffusion model (`vp_true`), the conditional diagonal Gaussian (`gaussian_true`) and the conditional
Gaussian mixture (M = 8 on every task, as frozen). Every recipe is the confirmation study's:

- Diffusion and Gaussian: the E10M training script that trained seeds 6102 and 6103, run from its
  frozen snapshot (`snapshots/gdp-cem-e10m-3231a9d92fc7f6eb`, source manifest 3231a9d9...,
  protocol 02606573...) with its own inputs per task (the P1 latent and sequence caches named in
  `run_gdp_cem_e10m_train.slurm`). The only change is the list of accepted seeds; the derived
  random streams follow from the seed exactly as for 6102 and 6103.
- Mixture: `p1r1/train_gmm.py` unchanged, M = 8.
- Checkpoint rule, validation rows, optimisation and EMA as in those scripts. No model is
  selected, discarded or retrained on any outcome.

After training, `python -m p1r1.e3b --freeze` checks all eighteen models (status, task, condition,
seed, checkpoint hash) and writes `results/p1r1-e3b/train/TRAINED.json`; episodes load only
models listed there. Training traces and the record are copied to the repository before any episode.

## Episodes

The confirmation cohort's 400 starts per task (P4 manifests, unchanged), clean initialization,
dataset goal frames, the native renderer, the confirmation streams (seed key `p4`) for the new
seeds. Arms: `vp_k1`, `vp_k300`, `gauss_k300`, `gauss_tuned_k300` (temperature 0.25 with the mean,
as frozen), `gmm_k300`, i.e. every arm of H1 to H4. 2 seeds x 3 tasks x 400 starts x 5 arms =
12,000 episodes, `results/p1r1-e3b/p4`. Seeds 6101 to 6103 are the confirmation study's existing
episodes of these arms (`results/p1r1/p4`), unchanged. Every arm of a start runs in the same job;
jobs run on whichever of `defq` and `a6000` has free GPUs. The confirmation ran on RTX A5000; the
new seeds may run on RTX 6000 Ada, which reproduced 199 of 200 confirmation outcomes in the
P1R1-RENDER check. Within-instance contrasts are unaffected.

## Analysis

`p1r1/analyze_e3b.py`. Per start, the contrast is averaged over the five instances; per-task means;
equal task weights. Primary interval: 100,000 bootstrap draws (seed 2026102002) that resample the
five instances with replacement (one multiset per draw, shared by tasks and arms) and the starts
within each task with replacement. Two-sided 95% percentile interval, 90% interval, one-sided
bootstrap p = (draws <= 0, plus one) / (draws, plus one).

Primary family: H1 vp_k300 - gauss_k300, H2 vp_k300 - gauss_tuned_k300, H3 vp_k300 - gmm_k300,
H4 vp_k300 - vp_k1, Holm across the four, one-sided alpha 0.05. Readings exactly as in the
confirmation study: superior after Holm; otherwise practically equivalent if the 90% interval lies
inside (-2, +2) points; otherwise inconclusive. Validity as there, over all five instances: every
proposal arm keeps the largest per-call clipped fraction below 0.25 in every task and seed, finite
proposals and (K > 1) positive diversity; a contrast whose control fails validity is flagged.

Decision (E3b): supported if all four readings equal the three-instance readings of the
confirmation study (H1 superior, H2 inconclusive, H3 superior, H4 superior); otherwise not
supported, and the write-up reports which readings depend on the number of instances.

Descriptive: the same four contrasts on five instances with the confirmation study's start-only
bootstrap; the three-instance analysis recomputed by the same code (it must reproduce the
confirmation study's numbers); every arm's success per task and seed; the spread of the per-seed
contrasts.

## Checks before any episode

All eighteen models trained and frozen; a smoke run of one start per arm, task and new seed
completes and is set aside; the analysis code reproduces the confirmation study's three-instance
readings from its episodes.

## Compute

About 2 GPU-hours of training (about 7 minutes per E10M model) and 2 to 3 GPU-hours of episodes.
