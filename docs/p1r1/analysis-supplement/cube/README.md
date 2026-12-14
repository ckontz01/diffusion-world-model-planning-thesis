# Le-WM follow-up on Cube

This experiment asks whether the benefit of switching from diffusion to CEM after 300 common proposals changes between a rendered demonstration target (Fr) and a scripted push target (P). The [dated protocol](code/PROTOCOL.md) was written before executing these new policies. The E8 outcomes and the related Le-WM PushT analysis were already known.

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

To regenerate the plot, install Matplotlib and run `python analysis/figure.py`. The point estimates use unrounded counts.

## Experimental design

Each of 400 starts appears in both goal sets, with three fixed training and random-stream blocks and four policies. Both goals and all four policies run on the same GPU for each start and block. The simulator tests the position predicate after each primitive action, stops on a hit and allows at most 50 actions. If the task is still unsolved at action 25 the policy makes a second decision. Different first choices can lead to different second states and random streams.

- `vp_k300` (D300) ranks a single batch of 300 diffusion proposals.
- `diff9000` (D9k) draws 29 more batches of 300 diffusion samples, with 9,000 candidates in total.
- `vp_refine` (D+CEM) takes the same 300 proposals and continues with CEM. Each of the next 29 rounds uses the 30 elites of the previous batch to fit a diagonal Gaussian, then scores the mean and 299 sampled sequences.
- `cem_best` (CEM best) starts from a standard Gaussian with its mean inserted. It uses 30 rounds, 300 candidates per round. The historical standard CEM baseline executed an unscored final elite mean and is reported separately.

Each 9,000-evaluation arm retains the lowest-cost candidate encountered and keeps the earlier one on an exact tie between rounds. The learned proposals use the bounds and sampling settings of the original Cube evaluation. At the first decision of an episode the three diffusion arms have identical first-batch candidates and scores. The methods can diverge after execution. This comparison changes the family of subsequent proposals, updates it and inserts additional means. It estimates the difference between complete policies.

The [reference loop](code/reference_loop.py) is the PushT file from the [v1.4 archive](https://github.com/ckontz01/diffusion-world-model-planning-thesis/blob/v1.4-p1r1-20261213/docs/p1r1/analysis-supplement/budget/experiment/evaluate.py). The [Cube loop](code/evaluate.py) uses the Cube action width and original E8 cleared reset. It tests cached scores against the model's direct cost for all rounds of pilot start 0 and the first batch of each main job. The maximum absolute error must be at most 0.0001, with identical top-30 order. The first observation is shared within a start, goal and block after checking the renderer tolerance of 2 intensity levels and 50 pixels. Subsequent observations follow each policy's actions. The pilot contributes no outcomes to the main estimates.

## Analysis definitions

For one goal, the continuation effect is the D+CEM success percentage minus the D9k percentage. The primary effect is this difference on P minus the same difference on Fr. Positive values indicate more benefit from switching on P. Whether the better policy changes requires inspecting both within-goal effects. The Gaussian-start comparisons test whether the same evaluation budget would be better spent running CEM from the beginning. An empirical interval at a ceiling cannot establish equivalence.

The resampling unit is the physical start, with all associated goals, arms and blocks retained as one row. We average the three blocks within a start. The primary bounds are two-sided 95% percentile bootstrap intervals with 100,000 paired resamples using NumPy default_rng seed 2026121308. The sensitivity intervals in `ci_three_contrasts` use tail probability 0.025/3. The supplementary direct calculation convolves the empirical probability mass of an integer per-start total 400 times, or once per retained start for the subset. Its percentiles can differ slightly from the finite-draw results.

## Data dictionary

[Reduced outcomes](data/paired.npz) can be opened with `numpy.load(path, allow_pickle=False)`. The first four axes of the new observations are physical start (400), goal (Fr, P), block (6101, 6102, 6103) and policy (D300, D9k, D+CEM, CEM best). Order is also stored in `goals`, `blocks` and `arms`. Row numbers match the original evaluation indices.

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
| `historical` | Older E8 Cube D300 and standard CEM trials on RTX 6000 Ada. The final dimensions follow `historical_arms` and [success, actions]. These are historical checks, separate from the matched run. |
| `plan`, `script` | SHA-256 digests of the frozen protocol and main evaluation script. |

[Full numerical summaries](data/results.json) contain the two success measures, paired discordances, block estimates, conditional intervals and timing. [Validation](data/validation.json) gives the checked counts. [Compute](data/compute.json) separates the main run and the technical pilot. Wall time differs from allocated GPU-hours because jobs run concurrently. PyTorch peaks exclude memory managed outside PyTorch.

## Scope of reproducibility

The compact archive reproduces the analysis of stored outcomes. Fresh simulations require the Le-WM Cube model, the three velocity checkpoints, original task data and matched references, and the original software environment. The full local folder additionally contains the private records, program snapshots or their digests, and cluster-specific scripts. None of the cluster commands are invoked by `verify.py`. The controller paths in these scripts are specific to the original Prometheus installation.

The original study's [asset register](https://github.com/ckontz01/diffusion-world-model-planning-thesis/blob/v1.4-p1r1-20261213/docs/p1r1/analysis-supplement/ASSETS.md) and [E8 protocol](https://github.com/ckontz01/diffusion-world-model-planning-thesis/blob/v1.4-p1r1-20261213/docs/p1r1/P1R1-E8-PROTOCOL.md) document the checkpoint origin, model loading and conditioning. The [tagged analysis supplement](https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/v1.4-p1r1-20261213/docs/p1r1/analysis-supplement) supplies the previously released comparison data.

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
python analysis/tables.py --build
```

All validation commands assume normal Python mode, with assertions enabled. References to the comparison data use tag `v1.4-p1r1-20261213`. The two bootstrap implementations are computational checks of the same observations. They provide no additional independent trials.
