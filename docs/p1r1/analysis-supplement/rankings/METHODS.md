# Study design and analysis

[Results](README.md) · [Data dictionary](data/README.md) · [Compute](compute/README.md)

## PushT trials

Each start comes from a distinct demonstration episode. Every model and planner receives the same initial physical state and the same rendered target for a given start and goal. The three fixed blocks (6101–6103) index solver streams and, where used, proposer fits.

| Goal | Target generation |
| --- | --- |
| F | Frame from the source demonstration 24 actions later |
| M16 | Sixteen random-controller actions with proposed positions clipped to a square around the block |
| M24 | The same controller trajectory after 24 actions |
| P20 | Twenty actions of a scripted pusher |

An action succeeds when the joint Euclidean error across both pusher coordinates and both block coordinates is below 20 pixels and the wrapped block-angle error is below 20 degrees. A reset that already meets the criterion stays in the sample. Success requires a hit after an action. Each decision plans 25 actions in five groups of five. Trials stop at the first hit or replan once after action 25, with a limit of 50 actions.

The original cohort uses indices 0–399. For the second cohort, 1,097 eligible episodes remained after removing those 400. For each episode of length `L`, candidate steps ran from 0 through `L-26`. The sampling rule retained the step with the smallest SHA-256 digest of the null-separated UTF-8 fields `pusht-replication`, `pusht`, `2026121401`, episode ID and step. The 400 smallest episode digests received indices 400–799. At indices 627, 630 and 775 the controller left the arena on all ten attempts. Before planner evaluation the next three eligible episodes took these slots in order. The [sensitivity analysis](results/sensitivity.csv) also omits those slots.

## Scoring and search

Le-WM scores squared endpoint error in its latent space. DINO-WM scores mean squared error over DINOv2 patch features with proprioception zeroed. SMWM uses forward predictions. Comparisons across models use task success because their score scales differ.

| Search | Procedure per decision | Returned sequence |
| --- | --- | --- |
| Standard CEM | 30 rounds. Score the mean and 299 Gaussian draws, then refit a diagonal Gaussian to the 30 lowest costs. | Final elite mean |
| Rate-matched CEM | Same budget and update rule. Repeat each sampled two-dimensional action for five steps. | Final elite mean |
| D300 | Rank 300 diffusion proposals. | Best scored |
| D9k | Draw 30 batches of 300 diffusion proposals. | Best scored across batches |
| D+CEM | Start with the D9k opening batch. Run 29 further rounds of CEM with 300 evaluations each. | Best scored across rounds |

Matching candidate counts leaves runtime, proposal distributions and output rules free to differ. In the native comparisons each model uses its own proposer. In the shared comparisons every scorer uses the same Le-WM proposer for that block. Later observations and adaptive populations can diverge even when opening candidates agree. Earlier [Le-WM](../original/budget/README.md) and [DINO-WM](../dino/README.md) studies document the underlying proposal and evaluation procedures.

## Analysis sequence

The December plans were dated locally. No public preregistration is claimed.

1. **December 14, planner comparison.** After the first cohort, the Le-WM comparison tested whether D+CEM minus D9k was negative on F, positive on M16 and increased from F to M16. All three paired 95% intervals had to exclude zero in those directions. The second cohort met only the F condition.
2. **December 14, model comparison.** The original mixed-device result and the second-cohort Le-WM planner results were known. Before the new model runs, the standard-CEM replication rule required a negative DINO-WM minus Le-WM gap on F, a positive gap on M16 and a positive change, each with a paired 95% interval excluding zero. All three conditions held. The original DINO-WM CEM run was repeated on the same GPU family as Le-WM. The SMWM and Reacher comparisons were exploratory.
3. **December 15, follow-ups.** After seeing the native proposer results, the study added shared D9k and D+CEM, M24 and P20, and replay of the second decision. The direct shared-search comparisons use the existing second-cohort Le-WM trials. The 1,200 additional Le-WM P20 trials check the GPU family. They agree with the earlier A5000 observations and stay separate from the primary comparison.
4. **December 16, training and action controls.** Two fresh Le-WM fits used training seeds 3073 and 3074 with a fixed random-window partition (seed 3072). Two further fits started from the same initializations after excluding all 800 evaluation episodes. Rate-matched CEM used the original cohort. These checks followed the earlier checkpoint comparisons. Pooled timing, log odds, displacement regressions and the breakdown of pusher and block errors are descriptive follow-ups.

## Paired inference

For a fixed planner and goal, the model gap is 100 times the difference in success proportions, first model minus second. The shift is the gap on M16 minus the gap on F. The planner interaction subtracts a second planner’s shift from the CEM shift on the same observations. Differences are formed before rounding.

Average the three blocks within each physical start. Draw the same start indices for every system, goal, block and planner in a comparison. The analyses use 100,000 replacement resamples, NumPy 1.26.4 `default_rng` and linear percentile limits. Pooled PushT draws preserve the two cohort sizes. Conditional analyses recompute denominators within each draw. Intervals describe variation across evaluation starts conditional on the fitted checkpoints and the three blocks. They do not measure variation over training seeds.

The replication rule is a conjunction of directional requirements. The two planned contrasts against CEM use 97.5% intervals within each pair. The exploratory three-model table has no adjustment across model pairs. [Sensitivity estimates](results/sensitivity.csv) also give three-way Bonferroni limits (`lo9833` and `hi9833`). [Log odds](results/log-odds.csv) use the observed proportions without a continuity correction. Two bootstrap draws reached a boundary under native D+CEM. The calculation retained the infinite tails and checked for undefined differences.

| Analysis | Resampling seed |
| --- | --- |
| Original and second Le-WM planner comparisons | 20261213, 2026121401 |
| Second cohort, 397-start subset, original cohort, GPU comparison | 2026121411, 2026121412, 2026121413, 2026121414 |
| Reacher, three-model gaps | 2026121422, 2026121423 |
| Goal horizon, shared-proposer contrasts and log odds | 2026121502, 2026121503 |
| Additional fits, position errors | 2026121601, 2026121602 |
| Rate-matched CEM, held-out fits | 2026121618, 2026121619 |

The same gap can occur in multiple analyses. Different bootstrap seeds can give slightly different limits. Use the `main` rows of [paired comparisons](results/paired-comparisons.csv) for the CEM replication and [all pairs](results/all-pairs.csv) for the exploratory comparison.

## Training and exposure

The proposer training split excludes the evaluation episodes. World-model training has a separate exposure question. Both additional random-window Le-WM fits used frames from all 400 second-cohort episodes, including 383 demonstration target rows per fit. The episode-holdout runs excluded all 800 episodes before refitting the scaler and rebuilding windows. This changed the training sample, the normalization and the number of updates. A change in performance cannot isolate memorization.

The held-out runs retained 17,885 of 18,685 episodes and 1,700,811 training windows. Each ran ten epochs with a global batch of 128 and 132,870 updates. The split audit compares training-order hashes against a reconstruction and reports zero held-out frames and action rows. The [training files](data/README.md#training-and-controls) identify each fit by seed and weight digest. These four refits were evaluated only under standard CEM. DINO-WM uses one checkpoint per task. Its exact training membership is unknown.

## Reacher and other tests

Reacher used 200 distinct starts, selected by sorting the first 200 entries of `default_rng(2026121421).permutation(400)`. Both joint positions and velocities were kept fixed across targets. F uses the recorded trajectory. R24 uses 24 independent two-coordinate uniform draws in [−1, 1]. H4 repeats each of the first six draws four times. H4 was added before inspecting planning outcomes. A hit requires both joint errors below 0.05 radians. CEM and shared D300 are compared at different budgets.

The [Cube study](../cube/README.md) scored cube position within 4 cm using Le-WM. StackT and Antigoal used 392 and 400 starts respectively, with D300 and both 9,000-candidate continuations. The [cross-task script](analysis/cross_task.py) keeps these settings and the one-draw baselines separate.

## Checkpoint sources

- [LeWorldModel](https://github.com/lucas-maes/le-wm/tree/8edfeb336732b5f3ce7b8b210d0ba370a09e2cac) and the [Le-WM collection](https://huggingface.co/collections/quentinll/lewm) supply the reference model family and data.
- The [PushT](https://huggingface.co/fafraob/point-cloud-pusht/tree/664278a4c0b4c5f607d0993744986b2d10b4168e/dino-wm) and [Reacher](https://huggingface.co/fafraob/point-cloud-reacher/tree/e49311dece3de2bf86c8f520e5e601e0e2fbb5ba/dino-wm) DINO-WM checkpoints come from [Oberweger et al.](https://github.com/fafraob/point-lewm/tree/d2ba2f7e3a1cacdddb3b2991dcc7bd463b733a48). The [asset register](../original/ASSETS.md) covers the earlier uses of these assets. Here the Reacher checkpoint also scores action sequences in closed loop.
- The PushT SMWM comparison uses the [AnyGoal weights](https://huggingface.co/HazelNam/anygoal/tree/b27f9dac9c750410d1331d258a95eff0d56570c2) (`sensorimotor_pusht.ckpt`, SHA-256 prefix `11d9c1b6ba48`), [AnyGoal configuration](https://github.com/galilai-group/AnyGoal/tree/f0cf8c28acfe0ae35b5946dbb637cd6e391d8e0e) and [sensorimotor world model implementation](https://github.com/petr-ivashkov/sensorimotor-world-model/tree/9d22bcc15c6ad8af8cc93337a950df2b49a866b9). See [AnyGoal’s attribution terms](https://github.com/galilai-group/AnyGoal#license-and-attribution).

The offline checks operate on exported measurements and recorded identities. They cannot establish training membership for external checkpoints or regenerate simulator histories from hashes.
