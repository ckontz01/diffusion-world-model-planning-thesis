# Goals, planners and the terminal score

[Overview](../README.md) · [Counts](counts.csv) · [Estimates](estimates.csv) · [Analysis code](analysis.py) · [Compute](compute.csv)

## PushT

What changed when the planner ignored the terminal pusher error? With the same weights and candidate budget, DINO-WM lost 162 hits on demonstration goals and 68 on controller goals. The first loss was large enough to put Le-WM ahead on demonstrations.

| CEM configuration | Demonstration (F) | Controller (M16) | DINO-WM minus Le-WM on F | DINO-WM minus Le-WM on M16 |
| --- | ---: | ---: | ---: | ---: |
| Le-WM reference | 990 | 878 | — | — |
| DINO-WM, visual and pusher errors | 1,089 | 1,079 | +8.25 | +16.75 |
| DINO-WM, visual error only | 927 | 1,011 | −5.25 | +11.08 |

Counts are hits by action 50 out of 1,200 trials per goal. Gaps are percentage points. Removing the pusher term changed the M16-minus-F shift by **+7.83 points** [3.58, 12.08], a paired 95% interval. The corresponding change in F success was −21.93 points on 190 starts with block displacement below 20 pixels and −5.87 on the other 210. This split describes the initial distance from the block to its target. Passing the full success test also requires placing the pusher and matching the block angle.

The `upstream` configuration uses the PushT weights released by Zhou et al. in [OSF project bmw48](https://osf.io/bmw48/), file `67e17e214a42e7c96144a340`, archive `outputs.zip`, checkpoint `model_latest.pth`, stored epoch 2. It uses DINOv2 ViT-S/14 patch features and the saved action embedding, proprioceptive embedding and predictor. Current and target pusher position and velocity are standardized. Planner actions are converted to physical relative actions and then standardized in the checkpoint’s coordinates. [Scorer metadata](data/scorers.json) gives digests and normalization constants.

For each sequence the objective is the mean squared error in terminal visual features plus α times the mean squared error in the terminal pusher embedding. The `upstream` study uses α = 1. The `proprio` study reruns only CEM with α = 0. Both use the same sensory inputs, weights, rollout, initialization and target. Different elites can change later proposals and states. The [first-round fingerprints](data/score-pairs.csv) check agreement before this divergence. The comparison isolates this score change within CEM. It cannot tell us what changing the pusher term would do under a different planner.

The earlier `dino` configuration uses [Oberweger et al. weights](../rankings/METHODS.md#checkpoint-sources) with proprioception zeroed. Comparing it with `upstream` changes the weights, inputs, action normalization and score together. The two Le-WM fits `held3073` and `held3074` excluded the evaluation episodes during training. Only the scorer changes when they replace Le-WM. Their diffusion searches retain the released conditioning encoder and original proposer. The single-draw policy `K1` executes one proposal per decision. The code scores it for diagnostics without selecting among alternatives.

## Reacher

Both models ran all three planners on 400 starts. Each start has two goals 24 actions ahead. F is the recorded target. H4 repeats each of six random two-coordinate torque draws for four actions. The [target table](data/reacher-goals.csv) includes initial joint positions and velocities, final target positions and torque seeds. The earlier unequal-budget comparison informed this extension. All CEM outcomes here were collected again on the same GPU family as the two diffusion searches.

| Starts | CEM minus D9k shift | CEM minus D+CEM shift |
| --- | ---: | ---: |
| Original 200 | +5.83 [−3.00, 14.83] | +5.33 [−3.67, 14.33] |
| Additional 200 | +14.00 [5.33, 22.83] | +15.33 [6.33, 24.33] |

The split intervals are descriptive 95% intervals. The pooled 400-start test appears in the [overview](../README.md). Under CEM the estimated gap changed from −3.83 on F to +3.75 on H4. The H4 interval reached zero. The interaction alone does not establish a reversal.

## Trial design

All five studies use 400 starts, two goals and blocks 6101–6103. PushT uses the second cohort (400–799). Reacher uses a separate index space (0–399). The [earlier methods](../rankings/METHODS.md) describe sampling and success criteria. PushT F uses a demonstration frame 24 actions ahead and M16 uses 16 random-controller actions. A PushT hit requires a joint pusher and block position error below 20 pixels and wrapped angle error below 20 degrees. Reacher requires each joint error below 0.05 radians. An initial match stays in the sample. Success requires a hit after an action.

| Study key | New trials | Paired controls |
| --- | ---: | --- |
| `one` | 2,400 | Earlier PushT shared searches versus one draw |
| `held` | 9,600 | Two episode-excluded fits under D9k and D+CEM paired with their earlier CEM and the original DINO-WM |
| `upstream` | 7,200 | Zhou et al. DINO-WM under all three planners versus the earlier Le-WM |
| `reacher` | 14,400 | Both models and all three planners evaluated anew |
| `proprio` | 2,400 | CEM with α = 0 versus the `upstream` CEM and earlier Le-WM |

A decision plans 25 actions in five groups of five. A trial still unresolved at 25 replans once. CEM samples 300 candidates per round for 30 rounds, retains 30 elites and executes the final elite mean. D9k samples from the diffusion proposer in all 30 rounds. D+CEM draws the first round from that proposer and refits the search distribution thereafter. Both return the best scored sequence. The two diffusion searches share the Le-WM-conditioned proposer within each task.

## Analysis

The four initial follow-ups were planned locally on December 17, 2026 after earlier comparisons. The CEM score experiment was planned on December 20 after seeing interim results with the Zhou et al. configuration. It is an exploratory intervention on the same starts. Neither plan was publicly preregistered. The score experiment retained its first 20 production starts after a technical check. All recorded production trials enter the analysis.

The gap is DINO-WM success minus Le-WM success. The shift subtracts the F gap from the M16 or H4 gap. An interaction subtracts the D9k or D+CEM shift from the CEM shift. The score effect subtracts α = 1 from α = 0. The score experiment’s primary contrast is the difference of those shifts at action 50. The fixed Le-WM reference cancels. All differences use percentage points and are computed before rounding.

[Analysis code](analysis.py) averages three blocks per start and, for `heldMean`, the two fits within each trial. The 100,000 paired draws resample whole starts in ascending index order, holding all models, goals, blocks and time limits together. Within each draw the two displacement groups use their resampled sizes. Intervals use NumPy’s linear percentile interpolation. They condition on the tested weights and proposer fits. Seeds are 2026121411 for PushT, 2026121901 for all Reacher starts, 2026121422 for the original 200 and 2026121902 for the additional 200.

In [estimates.csv](estimates.csv), `primary=1` marks the two planned action-50 interactions for each of `held`, `upstream` and `reacher` (use `lo975`, `hi975` for 97.5% intervals), plus the single score contrast (use `lo95`, `hi95`). All other comparisons, including action 25, individual fits and split cohorts, use pointwise 95% intervals. No adjustment spans studies. The `n` column counts physical starts. `gain_over_K1` subtracts the one-draw success rate. `interaction_change_vs_released` subtracts the earlier DINO-WM versus Le-WM interaction. Repeated controls in separate tables refer to the same observations.

## Reproduce from trial records

From the [package root](../README.md), run `python verify.py --followup-only`. To save the three regenerated CSVs in a new directory, run `python followup/verify.py --output reproduced`.

- [Trials](data/trials.csv) have unique keys `study,index,block,goal,system,planner`. The two α settings share the system name `upstream`. The counts table labels the α = 0 rows `alpha0`. Use both `success=1` and `actions<=cap` for a hit. Misses also end at 50. The `initial` flag records reset matches.
- [Record checks](records.py) join 14,400 [earlier PushT trials](../rankings/data/trials.csv), 4,800 [held-out CEM trials](../rankings/data/heldout/trials.csv), [displacements](../rankings/data/displacements.csv) and [original Reacher targets](../rankings/data/reacher_goals.csv) by identity. No earlier Reacher outcome enters the new estimates.
- Each `opening` is a digest of the first batch, or the first sequence for K1. PushT comparisons use [earlier CEM digests](../rankings/data/reference-openings.csv) and [shared diffusion digests](data/shared-banks.csv). [Score pairs](data/score-pairs.csv) compare the original α = 1 score vector with its recomputation during the α = 0 run, and the scores used at α = 0 with the visual term. Digests test recorded agreement without reconstructing the underlying tensors.
- [Allocations](data/allocations.csv) map to trials by study and production slot. Each GPU allocation used one RTX A5000 (24 GB), four CPUs and 24 GiB host memory. The [ledger](compute.csv) sums allocation seconds, including 30 pilot episodes outside the analysis and 18 GPU-seconds for target preparation. Worker elapsed time and peak allocated tensor bytes are separate measurements. The 36,000 production episodes and these overheads account for **732.77 GPU-hours**.
