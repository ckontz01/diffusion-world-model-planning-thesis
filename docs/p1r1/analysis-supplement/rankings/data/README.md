# Data dictionary

[Study guide](../README.md) · [Methods](../METHODS.md) · [Allocation counts](../compute/README.md)

## Trial keys and outcomes

[trials.csv](trials.csv) is the main long-format table. One row represents one evaluation episode for a particular model, planner and device. The unique key is `cohort, index, block, goal, system, planner, proposer, device`. Align by keys, never by row number. Reacher uses a separate index space.

| Field | Interpretation |
| --- | --- |
| `cohort` | `original` (PushT 0–399), `fresh` (PushT 400–799), `reach` (Reacher subset) |
| `index`, `episode`, `start` | Physical start index, source episode and start step |
| `block` | Fixed solver block 6101, 6102 or 6103 |
| `goal` | F, M16, M24 or P20 for PushT. F, R24 or H4 for Reacher. |
| `system` | `dino`, `lewm` or `sensorimotor` (SMWM) |
| `planner` | CEM, D300, D9k or D+CEM |
| `proposer` | `none` for standard CEM. Otherwise the source of the learned action proposals. |
| `device` | A5000 or Ada (RTX 6000 Ada) |
| `initial` | A goal match at reset, retained without counting a success |
| `success`, `actions` | Binary hit and first successful action. On failure `actions=50`. To score at action `t` require both `success=1` and `actions<=t`. |
| `source` | Collection group, listed below |

### Where the 73,200 rows came from

| Source | Rows | Interpretation |
| --- | ---: | --- |
| `prior-lewm`, `prior-dino`, `prior-ada` | 21,600 | Earlier F and M16 measurements. Success flags and lengths agree with the bundled earlier arrays. |
| `goalprop-push`, `outline-goalprop` | 2,400 | Earlier Le-WM P20 and M24 comparators. Success flags agree with the historical arrays. |
| `prior-fresh` | 4,800 | Second-cohort Le-WM D9k and D+CEM, collected before the model comparison and reused there |
| `new-main` | 16,800 | DINO-WM CEM on the original starts plus six conditions on the second cohort |
| `new-third` | 12,000 | SMWM and shared D300 comparisons |
| `new-reach` | 7,200 | Two Reacher models × two searches × three goals × 200 starts × three blocks |
| `goals`, `shared`, `p20_device` | 8,400 | DINO-WM M24 and P20, shared D9k and D+CEM, and a Le-WM P20 hardware repeat |

Of these, 49,200 are new evaluations since v1.5.1 and 24,000 are historical comparisons. The additional 19,128 evaluations in the goal-variant, refit and control tables bring the new total to 68,328. The P20 hardware repeat is counted once as compute and never as an independent increase in sample size. In [paired comparisons](../results/paired-comparisons.csv), `P20` uses the earlier Ada comparator and `P20*` the A5000 repeat.

### Other tasks and targets

- [reacher_goals.csv](reacher_goals.csv) stores initial joint positions and velocities, target positions, displacements and controller seeds. The outcome rows use `cohort=reach` in the main table.
- [anygoal_outcomes.csv](anygoal_outcomes.csv) has one row per goal, start and block with three planner outcomes and lengths. It holds 7,128 trials. The replay flag marks the previously flagged StackT starts.
- The [Cube array](../../cube/data/paired.npz) is reused directly from the earlier study. Its successes and lengths have ordered axes for start, goal, block and planner.
- [displacements.csv](displacements.csv) records the distance from start to target, once per PushT start and goal. [example.json](example.json) stores coordinates for a worked example.

## Decision replays

Load [first.npz](first.npz) and [second.npz](second.npz) with `numpy.load(path, allow_pickle=False)`. The first file has axes `starts × seeds × goals × systems` before its candidate dimensions. Read those four arrays for their order. The sample takes every fourth second-cohort start from 400 through 796. The second file uses one `id` per decision reached after action 25. Join it to [second-identities.csv](second-identities.csv) by `id`.

There are 1,200 first decisions and 419 second decisions. Every decision has 1,201 evaluated sequences. The first 1,200 are four batches of 300, in rounds 1, 5, 15 and 30. The final entry is the executed elite mean.

| Array | Meaning |
| --- | --- |
| `first_hit` | First successful local action 1–25, or 0 for no hit |
| `terminal` | Success at the last state of the candidate sequence |
| `predicted`, `index` | Predicted costs by round and candidate, and selected zero-based indices within each round |
| `observed` | Cost scored from the realized endpoint |
| `distance`, `block`, `angle` | Joint position error and block error in pixels, wrapped angle error in radians |
| `opening`, `initial_frame`, `target_frame` | Digests in the second-decision file |

In [replay counts](../results/replay-counts.csv), `N` is the number of batches, `A` counts batches with an available success, `L` and `S` count hits for candidates minimizing the observed and predicted costs, and `M` counts hits for the executed mean. Within each group, `M` is repeated for comparison with each inspected round. Count it once per decision. Agreement records cover all 30 rounds. The released candidate arrays cover the four named rounds.

[position.csv](position.csv) covers 351 trial pairs still unresolved for both models at action 25 on the second cohort. There are 120 pairs on replay starts and 231 additional reconstructed pairs. Angles in this CSV use degrees. The recovery flags indicate later hits. Conditional comparisons use different subsets on F and M16.

## Training and controls

- [fit-trials.csv](fit-trials.csv) contains 4,800 standard-CEM evaluations of the two random-window Le-WM fits. [training.csv](training.csv), [epochs.csv](epochs.csv) and [exposure.csv](exposure.csv) give weight and partition digests, permutation checks and source-row exposure. [reference-openings.csv](reference-openings.csv) contains the reference input, first-batch and score digests.
- [holdout.json](holdout.json) identifies the 800 evaluation episodes and rows removed in the episode-holdout study. [split.json](split.json) and [epochs/](epochs/) contain counts, scaling, training-order digests and summaries. A digest identifies a recorded input or state. It cannot reconstruct the underlying tensors.
- [paired.csv](paired.csv) joins earlier CEM, rate-matched and refit measurements. In this compact table 1–50 encode first hits, 51 encodes failure, and blanks indicate a condition outside that cohort.
- [rm/trials.csv](rm/trials.csv) holds 2,400 rate-matched DINO-WM trials. [verified-openings.csv](verified-openings.csv) holds the corresponding Le-WM opening checks. [heldout/trials.csv](heldout/trials.csv) contains 4,800 standard-CEM trials from the two episode-holdout fits. Join `job` to the respective [rate-matched](rm/jobs.csv) or [held-out](heldout/jobs.csv) job table and [control allocations](../compute/controls.csv). Job identifiers are local to the release.

## Reading the result tables

The principal gap is DINO-WM minus Le-WM. The explicit `first` and `second` fields take precedence in pairwise tables. `cap` is the action limit, `pp` is percentage points and `rng` identifies the bootstrap seed. The suffixes `95`, `975` and `9833` denote 95%, 97.5% and 98⅓% interval limits. In the [fit summaries](../results/fits.csv), `count` can be a signed difference in hits or an average over the two fits. With 1,200 trials per condition, dividing that count by 12 gives percentage points.
