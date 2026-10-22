# P1R1-E1: the goal-property motion step with DINO-WM as the frozen world model (Stage 2 hypothesis E1)

Status: fixed on 22 October 2026, before any DINO feature cache, proposer or episode of this study
exists. It implements extension E1 of `STAGE2-HYPOTHESES.md` and adds the design details that
document leaves open, all fixed here. Code: `p1r1/dino.py` (world-model wrapper), `p1r1/e1_parity.py`
(check against the diagnostics study's loader), `p1r1/e1_cache.py` (DINO latent caches),
`p1r1/e1_train.py` (proposer training and the pooling choice), `p1r1/runtime.py` and
`p1r1/worker.py` (`--world-model dino`), `p1r1/analyze_e1.py` (analysis).

## Question

With LeWorldModel, goals that a random controller reaches from the demonstrator's own starts change
all four PushT contrasts at the motion step (P1R1-GOALPROP, P1R1-OUTLINE-GOALPROP). Do the same
changes appear with a different frozen world model, or are they a property of LeWorldModel?

## World model

The third-party DINO-WM release used by the world-model diagnostics study (fafraob/point-lewm,
PushT model revision 664278a4, predictor bundle SHA256 14489cfd..., DINOv2 ViT-S/14 encoder SHA256
b938bf1b...), loaded as that study's campaign loaded it and frozen: patch tokens of a 196-pixel image
(196 tokens of 384 features), zero proprioception, a context of one observed frame, five predictor
steps per five-action chunk, and the release's planning objective, the mean squared difference
between the predicted and the goal patch features after the last chunk. Images use the release's
transform (resize and centre-crop to 224, normalise by 0.5). The planner's normalised action space
is the confirmation study's (the native standardiser of the dataset actions); the wrapper converts candidates
exactly to the release's action normalisation before forecasting. The release was trained by its
author on about 90% of the PushT episodes, so, like LeWorldModel, it is not held out from the
evaluation starts; the proposers are trained on the P1 training partition only.

## Proposers

The confirmation study's recipes, unchanged except for the conditioning latent: velocity diffusion with goal
dropout 0.15, guidance weight 1.5 and five DDIM steps, and the conditional diagonal Gaussian, with
the confirmation study's FiLM residual backbone (width 512, depth 4), optimisation and checkpoint rule, on the
confirmation study's PushT training and validation sequences (1,183,514 and 129,488), seeds 6101 to 6103.

Conditioning latent. DINO-WM has no single image vector, so each frame's patch grid is reduced to
192 numbers, the size of LeWorldModel's latent: the 14 x 14 grid is average-pooled, and the pooled
features are projected onto their first 192 principal components, fitted on 100,000 training-partition
frames drawn with a fixed seed. Two poolings are built, 4 x 4 and 7 x 7. The velocity proposer with
seed 6101 is trained on each, and the pooling whose fixed validation objective (the confirmation study's
conditional velocity error on its fixed validation rows) is lower is used for every proposer. The
latent statistics are those of the training rows, as in the confirmation study.

Implementation, fixed here. The caches hold the frames of the confirmation study's PushT latent cache, the same
rows in the same order, so the confirmation study's sequence cache (its indices, actions, roles and robust bounds)
is used unchanged. Frames pass through the release's transform and the frozen encoder under bfloat16
autocast, exactly as the planner sees them. The statistics rows are the unique training rows of the
transition cache from which the confirmation study computed its latent statistics; the job first reproduces the
confirmation study's statistics from LeWorldModel's latents on these rows and stops if they differ. The 100,000
PCA frames are drawn from these rows without replacement (seed key `p1r1-e1|pca-frames`); the
components are the top eigenvectors of the float64 covariance of the pooled features, each signed so
that its largest entry is positive. All six models use the confirmation study's E10M training loop (the recipe of
its seed-6102 and 6103 models) with E10M's random-stream labels, changing only the latent cache.

Arms: `vp_k1`, `vp_k300`, `gauss_k300` (unit temperature, no mean), `gauss_tuned_k300` (temperature
0.25 with the mean, the confirmation study's calibration, not recalibrated) and `plain_cem` (300 samples, 30
elites, 30 rounds, DINO-WM's objective).

## Episodes

As in P1R1-OUTLINE-GOALPROP, with DINO-WM in place of LeWorldModel: the 400 confirmation PushT
starts, the corrected renderer, the environment's render of the goal state as the goal image, the
confirmation streams (seed key `p4`), the three trained instances; cell F with the dataset goal 24
steps ahead and cell M16 with P1R1-GOALPROP's references after 16 actions. 12,000 episodes,
`results/p1r1-e1/{p4,gpk}`; every episode must carry the same seeds and start as its LeWorldModel
counterpart.

## Analysis

`p1r1/analyze_e1.py`, P1R1-GOALPROP's estimator (blocks averaged within start, 100,000 bootstrap
draws over starts, seed 2026102002, two-sided p). Contrasts in each cell: O1 `vp_k300 - plain_cem`,
O2 `vp_k300 - vp_k1`, O4 `vp_k300 - gauss_tuned_k300`, S `gauss_tuned_k300 - gauss_k300`. Primary
family: the change of each from F to M16, paired by start, Holm across four. Decision (E1):
supported if O1 and S fall and O2 and O4 rise, all significant after Holm; partly supported if at
least one does and none is significant in the opposite direction; otherwise not supported, and the
write-up attributes the PushT changes to LeWorldModel rather than to the goals. Descriptive: every arm's
success in both cells, beside LeWorldModel's (P1R1-OUTLINE-GOALPROP).

## Checks before any episode

The wrapper's forecasts must equal those of the diagnostics study's loader on fixed inputs to
within bfloat16 tolerance; a smoke run of one start per arm must complete; the proposers' training
traces and selection must be recorded.

## Compute

About 90 GPU-hours, almost all CEM (one round of 300 candidates takes about 2 seconds on an RTX
6000 Ada). Jobs run on whichever of `defq` and `a6000` has free GPUs; all arms of a start run in the
same job, so the GPU model does not enter the paired comparisons, and every episode records its GPU.
