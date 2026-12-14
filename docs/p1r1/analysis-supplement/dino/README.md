# DINO-WM follow-up on PushT

This experiment asks whether the benefit of switching from diffusion to CEM after 300 common proposals changes between a rendered demonstration target (F) and a goal reached by a random controller after 16 actions (M16). The [dated protocol](code/PROTOCOL.md) was written before executing these new policies. The Le-WM results, the historical DINO-WM experiments and the evaluation starts were already known.

## Reproduce the numerical results

The following commands run from the root of the results folder or the extracted analysis archive. They use Python 3.10 and NumPy 1.26.4. No GPU, cluster access, private trajectories or checkpoints are needed for this step.

```text
python -m pip install -r requirements.txt
python verify.py
```

The script verifies the reduced data, recomputes summaries and checks the paired contrasts by a second implementation. To run the components separately, use the commands below.

```text
python analysis/analyze.py --check data/results.json
python analysis/independent.py
```

To regenerate the plot, install Matplotlib and run `python analysis/figure.py`. The point estimates use unrounded counts. The Le-WM confidence limits are recomputed with the same bootstrap draws as for DINO-WM to make the paired comparison possible. Relative to the published Le-WM analysis, the seed changes and the point estimates remain the same.

## Experimental design

Each start appears in both goal sets, with three fixed training and random-stream blocks and three policies. A pair of goals and all three policies run together on a single GPU for each start and block. The independent sampling and CEM continuations each score 9,000 sequences every time a decision is needed. The control stops after the first 300. The simulator tests success after every primitive action, stops on a hit and allows at most 50 actions. If the task is still unsolved at action 25, the policy makes a second decision. Different first choices can lead to different second states and random streams.

- `vp_k300` (D300) is the original policy that ranks a single batch of 300 diffusion proposals.
- `diff9000` (D9k) draws another 29 batches of 300 diffusion samples, with 9,000 candidates in total.
- `vp_refine` (D+CEM) uses the frozen E7 best-of-any-round refiner. It fits a diagonal Gaussian to the 30 elites in each batch, then includes its mean and 299 sampled sequences in the next batch. It also scores 9,000 candidates in total.

Both continuations retain the lowest-cost candidate encountered and keep the earlier one on an exact tie between rounds. The learned proposals use the bounds and sampling settings of the original DINO-WM evaluation. This comparison changes the family of subsequent proposals, updates it and inserts additional means. It estimates the difference between two complete policies.

The [reference loop](code/reference_loop.py) is the file from the [v1.4 archive](https://github.com/ckontz01/diffusion-world-model-planning-thesis/blob/v1.4-p1r1-20261213/docs/p1r1/analysis-supplement/budget/experiment/evaluate.py). The [technical cross-check](code/parity.py) passes those decisions through the frozen DINO-WM cost. The [pilot verification](code/verify_pilot.py) compares ordered candidates and scores in every round, as well as native outcomes, action counts and first-batch agreement. This tests solver parity on the pilot. Pilot and parity episodes do not enter the main estimates.

## Analysis definitions

For one goal, the continuation effect is the D+CEM success percentage minus the D9k percentage. The primary effect is this difference on M16 minus the same difference on F. Positive values indicate more benefit from switching on M16. Whether the better policy actually changes requires inspecting both within-goal effects. The cross-model contrast subtracts Le-WM's change from DINO-WM's change. Model-specific proposers and scores also differ.

The resampling unit is the physical start, with all associated goals, arms, blocks and models retained as one row. We average the three blocks within a start. The primary bounds are two-sided 95% percentile bootstrap intervals with 100,000 paired resamples using NumPy default_rng seed 2026121307. The sensitivity intervals in `ci_three_contrasts` use tail probability 0.025/3. The supplementary direct calculation convolves the empirical probability mass of an integer per-start total 400 times, or once per retained start for the subset. Its percentiles can differ slightly from the finite-draw results.

## Data dictionary

[Reduced outcomes](data/paired.npz) can be opened with `numpy.load(path, allow_pickle=False)`. The first four axes of the new observations are physical start (400), goal (F, M16), block (6101, 6102, 6103) and policy (D300, D9k, D+CEM). Order is also stored in `goals`, `blocks` and `arms`. Row numbers match the original evaluation indices.

| Array | Meaning |
|---|---|
| `success`, `steps` | Binary episode success and primitive actions executed. A successful episode can finish on the last allowed action. |
| `initial` | Initial predicate by start, goal and block. An initial match alone never counts as a success. |
| `timing` | Solver wall time in seconds. An extra two-element axis records the first and optional second decisions. Missing durations are NaN. |
| `warmup` | The first episode executed by a job. Its first decision is excluded from summaries of decision time. |
| `episode_seconds` | Wall time recorded by the simulator loop for each episode, including construction. |
| `winner` | Zero-based round of the selected plan, with two slots per episode and −1 for an absent decision. |
| `first_min`, `best_min`, `last_min` | Minimum predicted cost in the first, all and final batches, by decision. |
| `bank_hash`, `score_hash`, `chosen_hash` | SHA-256 digests of the first batch of ordered candidate values, the corresponding scores and the chosen action sequence at the first decision. |
| `lewm` | Matched Le-WM F and M16 outcomes. The last two dimensions are policy in `lewm_arms` order and [success, actions]. |
| `historical` | Older DINO-WM D300 and standard CEM trials on RTX 6000 Ada. The final dimensions follow `historical_arms` and [success, actions]. These are historical checks, separate from the matched run. |
| `plan`, `script` | SHA-256 digests of the frozen protocol and main evaluation script. |

[Full numerical summaries](data/results.json) contain the two success measures, paired discordances, block estimates, conditional intervals and timing. [Validation](data/validation.json) gives the checked counts. [Compute](data/compute.json) separates the main run, the technical pilot and the solver comparison. Wall time differs from allocated GPU-hours because jobs run concurrently. PyTorch peaks exclude memory managed outside PyTorch.

## Scope of reproducibility

The compact archive reproduces the analysis of stored outcomes. Fresh simulations require the DINO-WM assets, the three E1 velocity checkpoints and input caches, the original task data and matched references, and the original software environment. The full local folder additionally contains the private records, program snapshots or their digests, and cluster-specific scripts. None of the cluster commands are invoked by `verify.py`. The controller paths in these scripts are specific to the original Prometheus installation.

The original study's [asset register](https://github.com/ckontz01/diffusion-world-model-planning-thesis/blob/v1.4-p1r1-20261213/docs/p1r1/analysis-supplement/ASSETS.md) and [DINO-WM protocol](https://github.com/ckontz01/diffusion-world-model-planning-thesis/blob/v1.4-p1r1-20261213/docs/p1r1/P1R1-E1-PROTOCOL.md) document the checkpoint origin, model loading and conditioning. The [tagged analysis supplement](https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/v1.4-p1r1-20261213/docs/p1r1/analysis-supplement) supplies the two sets of previously published comparison data.

## Verification details

[Allocation and input records](data/audit.json) list per-task scheduler seconds, peak PyTorch allocation, input digests and technical checks. The main entries cover each start and block exactly once. [Independent estimates](data/independent.json) compare direct index resampling with the specified calculation and give percentiles of the empirical bootstrap distribution by convolution.

[First-decision diagnostics](data/diagnostics.json) are descriptive. They count how often each continuation found a lower predicted cost for the common first observation. They also count successes by action 25 and changes relative to the original D300 episodes. Second decisions take place in potentially different states, so their predicted costs are never compared across policies. The cost diagnostics were added after launch. They do not determine the main conclusion.

## Rebuilding from the private records

The commands below are for a copy of the complete local directory. They require the original simulator outputs in `raw/main`, the scheduler export in `meta`, the technical records, and a checkout of the tagged analysis supplement. They rewrite the derived files. Replace `SUPPLEMENT` with the path to the checkout's `docs/p1r1/analysis-supplement` folder. Reproduction from the compact archive uses only `python verify.py` after installing the requirements.

```text
python code/verify_pilot.py
python analysis/anchors.py SUPPLEMENT
python analysis/reduce_runs.py
python analysis/accounting.py
python analysis/provenance.py --build
python analysis/diagnostics.py --build
python analysis/analyze.py --write data/results.json
python analysis/independent.py --raw --write data/independent.json
python analysis/control_replay.py --build
python analysis/tables.py --build
```

All validation commands assume normal Python mode, with assertions enabled. References to the comparison data use tag `v1.4-p1r1-20261213`. The two bootstrap implementations are computational checks of the same observations. They provide no additional independent trials.

## Checking the control on the original hardware

[The additional control protocol](replay/code/REPLAY.md) was written after the discrepancy with the archived D300 outcomes was observed. It does not modify the [main comparison](code/PROTOCOL.md). All 2,400 D300 episodes were repeated on the original RTX 6000 Ada GPU family, and a fixed 36-episode subset was repeated on A5000 to check instrumentation. The [observer](replay/code/replay.py) calls a byte-identical copy of [the main evaluator](code/evaluate.py). For a check of the underlying noise, it clones the generator’s starting state and repeats the velocity sampler’s first random tensor draw in the clone. The cloned and live generators must agree on their ending states. The two generators occupy distinct storage.

[Replay summaries](data/control_replay.json) and [reduced records](data/control_replay.npz) are separate from the primary observations. The `outcome` and `length` arrays are indexed by start, goal and block. The `ada_bank`, `ada_score` and `ada_selected` digests record each first decision. The `ada_index` and `main_index` arrays hold the zero-based winning candidate index. The `same_pixels` and `same_goal` arrays compare the two initial image hashes with the main run. The `observations` array contains hashes from the 36 controls observed on both devices. Its axes are device (Ada, A5000), the six starts in `sample`, goal, block and stage (normalized current embedding, normalized goal embedding, reconstructed noise, generator state, sampled bank). The `allocations` field contains a JSON table with elapsed seconds for the replay and its observer check. These diagnostics are additional to the main study and technical pilots in [compute.json](data/compute.json).

The compact verification rechecks the digest comparisons and recomputes the replay counts. To rebuild them in a copy of the complete private directory, use `python analysis/control_replay.py --build` after rebuilding the main analysis. The check requires the separate `replay` folder, unaggregated main records and original input manifests.
