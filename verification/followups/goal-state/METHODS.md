# How to read and reproduce the follow-ups

## Protocol

Each test reused one start per episode. Cube has 300 starts outside the goal on the recorded task. Each has a second goal from a controller that can release a held cube, move behind it and attempt a push. Both targets are 24 commands ahead. The scripted target is the state actually reached. All 300 exceeded the 4 cm displacement threshold, and the controller entered its push phase on 296. This flag alone cannot establish contact. The two goals can differ in pose, height, image and displacement. The original controller check replayed the recorded commands and compared the resulting state arrays exactly. The reference arrays are outside this distribution.

PushT has 300 starts with two goals each. The recorded goal is 24 commands ahead. The random-controller goal is 16 commands ahead. Five controller goals already met the success condition at reset. Success requires a hit after at least one command. The state VAE comparison uses the recorded Cube goals and both PushT goals.

The frozen model receives each candidate's own commands. The cross-entropy method scores 300 candidates per round for 30 rounds, keeping the best 30. Each plan contains five blocks of five commands. After 25 commands the system can replan once. Each penalty enters in proportion to the sample standard deviation of the terminal cost divided by the penalty's sample standard deviation, floored at 1e-8 in the denominator. The start and opening proposals match across goals and methods for a given fit. Later proposals depend on the scores. Frozen does not imply that the original world model never saw these episodes in training.

### Two ways to score a prediction without commands

The copy-only denoiser sees the current latent state and a noisy copy of the proposed change. It reconstructs the clean change. The state baseline adapts the [WM-VAE](https://arxiv.org/abs/2508.06096) idea to LeWorldModel. It reconstructs the five predicted successor states individually. At planning time it decodes the posterior mean, restores the native coordinate scale and sums the five mean squared errors. The two networks differ in architecture and training objective as well as inputs.

For each task we fitted three VAEs using seeds 6101–6103. We took the union of the source and destination frame indices of training transitions, removed duplicates and sampled batches with replacement. Each input has 192 standardized embedding coordinates. Encoder and decoder each have two 384-unit SiLU hidden layers. The latent code is a 32-dimensional diagonal Gaussian. The loss is standardized reconstruction MSE plus 0.01 times the mean KL divergence per code dimension to a standard normal. We used the final checkpoint after 100,000 AdamW updates of 512 frames, with 1,000 warm-up updates, a peak learning rate of 0.0001, cosine decay, weight decay of 0.0001 and a gradient norm limit of one.

On 50 development starts per task and seed 6101, we selected the lowest weight tied for the most successes. On PushT the two goals count equally. Plain search supplied the zero-weight rows for both methods. We reused the earlier choice for the copy-only denoiser and checked it from the earlier development records. The fixed-weight comparison uses 0.25 for both. The state VAE was evaluated at the selected weight and 0.25. We never choose a weight from test successes.

## Estimation

The [plan](PLAN.md) specifies two primary contrasts. For each one we report a two-sided 97.5% percentile interval, accounting for the two planned tests. Other intervals are descriptive 95% intervals. The script resets PCG64 to 20261230 per panel, sorts starts by index and draws 50,000 bootstrap samples of the same size with replacement. Each draw keeps all three seeds, relevant goals and arms together. It uses linear quantile interpolation. The extra height analysis uses the same procedure within each group. The [checks](checks.py) independently verify the primary and sensitivity intervals by directly indexing starts.

- **Change of goal.** Subtract plain search from the copy-only verifier for each goal, then subtract the recorded advantage from the scripted advantage on each start. The displacement check keeps absolute differences in straight-line start-to-target distances of at most 5 cm. The height check separates scripted targets over 4 cm lower from targets within 4 cm vertically. The latter grouping was chosen after the aggregate tests.
- **State reconstruction.** Subtract state VAE success from copy-only success at each method's selected weight on recorded Cube goals. The report also shows both methods against plain search. On PushT, pooled estimates keep both goals in each resampled start.

There are 900 trials per condition and goal (300 starts times three fits). Pooled PushT uses 1,800 paired trial outcomes per condition. In [contrasts](tables/contrasts.csv), `positive` and `negative` count trial differences above and below zero. For differences of differences, a trial can contribute two units. Use `net` for the signed sum.

## Trial and audit records

The key for [trials.csv](data/trials.csv) is `study, goal, index, block, arm, weight`. The filtered Cube and PushT identifiers agree with the prior archive. Keep the study and goal when joining, since both tasks use F.

| Field | Meaning |
|---|---|
| study, goal | cube or push. F is the recorded goal, P24 the scripted Cube goal, M16 the random-controller PushT goal. |
| index, episode, start | Evaluation index, source episode and start step. |
| block | Verifier fit and paired planning stream, 6101–6103. |
| arm | plain is unpenalized CEM. p_free sees only the current state and noise level. p_act adds commands. d_free adds the noisy change instead. d_act sees both. vae reconstructs individual states. |
| weight | Penalty multiplier. Plain search uses zero. |
| success, actions | Hit within 50 commands and number of commands executed. |

- [decisions.csv](data/decisions.csv) uses the same key. It reports success by command 25, the first-solve time in seconds for each trial, minimum verifier spread (absent for plain search), a plan digest and a public batch label. The [batch table](data/batches.csv) records software, peak tensor allocations, hardware and the frozen model digest.
- [openings.csv](data/openings.csv) collapses the repeated opening fields by study, goal, index and block. Before collapsing we checked exact agreement across methods. It retains seeds, initial status, state and target digests, and digests for opening commands and unpenalized costs. These support cross-record checks. A digest cannot reconstruct an image, candidate bank or command sequence.
- [screen.json](data/screen.json) retains the source and target indices, reference identifiers, coordinates in metres and controller phase flags. The historical field `declared_goal_offset` is the 25-frame window length. The difference between the recorded goal row and source row is 24. Names ending in .npz identify reference files outside this package.
- [dev.json](data/dev.json) contains 1,200 new VAE evaluations plus 150 archived plain-search trials. [counts.json](data/counts.json) indexes Cube F, PushT F and PushT M16 as 0, 1 and 2. [selection.json](data/selection.json) holds the frozen VAE choices. [copy_dev.csv](data/copy_dev.csv) contains the corresponding copy-only and plain records from the earlier release, including the same 150 plain trials.
- [training.json](data/training.json) records the six fits. Its source hashes identify the original training and model files. The [implementation](implementation/) replaces installation paths with explicit input folders, so its public source hashes differ. [allocations.csv](data/allocations.csv) lists elapsed seconds and GPU count per allocation. CPU-only cancellations do not contribute GPU time.

## Provenance and limits

The analysis uses the [earlier archive](https://github.com/ckontz01/diffusion-world-model-planning-thesis/releases/tag/v1.8.0) under the following paths. We retain all original outcome and stopping-time values for the selected cells.

| Earlier input under analysis/data | Records reused |
|---|---|
| factor26/trials.csv | Recorded Cube, plain plus four input conditions at the common weight |
| inputs26/ivresults-*/trials.csv | Both PushT goals, same five conditions |
| follow27/pt27-results-*/trials.csv | Both PushT goals, copy only at 0.10 |
| factor26/dev.csv and follow27/pt27-results-*/dev.csv | Development rows for copy only and plain search |

[SHA256SUMS.txt](SHA256SUMS.txt) covers the public package. Before preparing the release we checked the original data manifest and the agreement of trial keys and outcomes with the pairing records. We replaced local batch identifiers and removed machine paths, hostnames, timestamps and scheduler metadata. One local checkpoint identifier in the dated plan is replaced by a description in brackets. No test outcome, fit assignment or analysis rule changed.

The CPU program does not repeat simulation, fit neural networks or recreate the original command banks. Those steps need the original LeWorldModel assets, OGBench and PushT environments, controller, trajectory files, training caches, frozen checkpoints and rollout software. No third-party model, training trajectory or checkpoint is bundled. The analysis verifies the reported results conditional on these trials and learned fits.
