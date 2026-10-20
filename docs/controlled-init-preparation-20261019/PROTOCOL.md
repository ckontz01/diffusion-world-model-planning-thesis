# Controlled-initialization robustness comparison

Preparation for review, 19 October 2026. **No research execution is authorized.**

## Question and population

Under one specified already-installed cluster runtime, common controlled initialization, and policy observations corresponding to the actual initialized simulator, does the original true-goal velocity-diffusion proposer outperform the original conditional diagonal-Gaussian proposer?

Use exactly the original main-comparison 400 source parents per task (PushT, Reacher, single Cube), fixed blocks 6101/6102/6103, and both methods. This is 7,200 new episodes, 1,200 source clusters, 18 original proposer checkpoints and three original task-specific Le-WM checkpoints. No second-comparison cohort, favorable-source selection, new training, ACID, pixel diffusion, shuffled/unconditional arm, or historical-outcome substitution is allowed.

`GRID.json` contains all ordered source identifiers, selected-row hashes, 72 ordered paired jobs and all 7,200 episode assignments. Every goal is **start+24**, the last row of the original 25-row interval. Each task/block retains eight contiguous 50-start shards. The source-order commitment is `6cb9b9947b8c527d7dfc8200996ab3d443a10481b4cd87dda4a766348444dc5f`.

The fresh named partition-table reads reproduce the original partition hashes. All 1,200 selected identifiers join to P3 and have valid goal indices. These sources have already been exposed. This is an outcome-informed robustness follow-up, **not an untouched-source confirmation**. The historical retrieval label is not the method's reader-facing name.

## Frozen scientific comparison

The authenticated recovered source and used-artifact identities outrank later defaults. `INPUTS.json` binds the 18 proposer paths/hashes, their original summary hashes, three Le-WM paths/hashes, datasets, original source and observed installed source. Current checkpoint availability was stat-checked, not rehashed or deserialized. A future authenticated freeze must recheck the actual selected bytes and loaded class/configuration.

Retain original model architecture, saved tensor dtypes, evaluation mode, feature extraction, native nonvisual preprocessing, proposal training-only statistics, robust bounds and transform order. Image processing is ToImage → float32/scale → installed ImageNet normalization → Resize(224). The pinned installed statistics source gives mean [0.485,0.456,0.406], std [0.229,0.224,0.225]. This is not proof of an August runtime identity. Dataset-wide native scaler coefficients remain unbound. No refit is performed or authorized here.

At each lane planning decision:

- Generate exactly 300 complete 25-command candidates once. Velocity uses five DDIM reverse steps, guidance 1.5, thus ten denoiser forwards at shape 300, not five. Gaussian retains its original mean/log-std plus sampled-noise implementation.
- Preserve robust clipping, including velocity's intermediate clean-estimate clipping and the shared final clipping/action conversion.
- Use the original Le-WM terminal squared latent-distance cost: unreduced terminal MSE summed over terminal-time/latent coordinates. No trajectory-minimum, continuation, value model, verifier, or auxiliary score.
- Return the actual candidate in the first position of `torch.topk(costs,k=30,largest=False)`, as the original `return_mode="best"` path did. Do not replace tie behavior with a lowest-index or stable-sort convention. Save the selected index/cost and tied-minimum metadata. Native topk ordering must be checked on the pinned runtime at the original shape.
- No CEM refinement, unused CEM Gaussian draw, reserved mean candidate, candidate-bank reuse, Gaussian tuning, precision/kernel search, or cache optimization.

The original layout is 50 environment lanes but solver `batch_size=1`, hence a 1×300 candidate scoring tensor per lane. Policy history defaults to one actual frame; predictor context limit three is not an invented three-frame initial history. Five groups of five distinct actions decode to 25 delivered commands, replan at command 26, maximum 50 delivered commands. See the initialization contract for terminal lane masking. Keep the intended lane slots; padding computation is charged but never advances a terminal simulator.

## New evaluation interface

Every arm/source/block receives fresh environment, wrapper, policy, buffer and RNG state. Model sharing is disallowed until absence of mutable cache/RNG leakage is proved; the proposed jobs use separate owned arm children. Arm order is fixed by task/block/shard parity, four shards of each order per task/block, never by outcomes.

Environment seeds are separately SHA-256 namespaced by task/block/source and identical across paired arms. Original planner and family-specific proposal streams are retained exactly as derived in `GRID.json`. Construction/reset/goal rendering must not consume the proposal streams. Separate Gaussian and velocity proposal streams remain separate; candidate banks and subsequent trajectories need not agree across methods.

Initial observations come from the actual canonical world, with the same-length repeated fresh history, not a dataset-image overlay. Historical goal records remain the policy goals. Auxiliary native goal rendering, unavailable dynamic-state defaults, native reset preparation and the observation/interface changes are disclosed in `INITIALIZATION-AND-ENDPOINTS.md` and the change ledger. They prevent attributing any historical/new difference solely to one reset function.

## Technical stage and no-peeking rule

Nine separately counted technical allocations are proposed, one per task/fixed block. Each uses the identifier-chosen original shard 0 and four fresh 50-lane arm blocks in A,B,B,A order (A/B are the identifier-balanced first/second methods). Restore the same original per-arm proposal seed before its repeat. Capture the first selected plan without executing it, then deliver at most five prespecified zero-vector native commands for a common-action initialization trace. These are 1,800 additional technical episode instances, **not new source clusters or primary outcomes**. All resets, preparation steps, renders, model calls and allocations are counted.

The main episodes also save their pre-action consistency record without an extra policy call. No gate uses historical success rates, relative arm success, a desired effect size or observed new efficacy. No main efficacy summary may be opened until all 7,200 primary episodes have complete independent technical acceptance. Technical failure stops dispatch; it never silently reduces the study or triggers automatic retries. Failed and ambiguous attempts remain charged and retained.

## Locked analysis

For each task/source, average the three paired fixed-block binary differences, velocity minus Gaussian. Average the 400 source effects within task, then weight the three tasks equally. Report both absolute equal-task success rates, every task rate/effect, every fixed-block/arm rate, and every source difference. Technical repeat outcomes are excluded by identity, not outcome.

Use exactly one two-sided 95% task-stratified paired-source percentile bootstrap, 100,000 draws, seed **2026101901**. Resample 400 sources with replacement within each task, retaining all three blocks and the arm pairing together. Use the shipped NumPy generator/chunk order and linear 2.5/97.5 percentiles. Report every task's descriptive interval, including saturation. Intervals condition on these fixed tasks/models, assume the source clusters support the stated resampling interpretation, and have approximate rather than guaranteed finite-sample coverage. Do not add a bootstrap replacement, seed-population claim, historical-effect-change significance test, interim look, or post-outcome sample-size increase.

The original proposal diagnostics are retained for both methods: boundary fraction is the fraction of clipped candidate coordinates equal to either normalized bound; diversity is mean candidate-coordinate standard deviation (`std(dim=1)` in the original implementation). Require finite proposals, positive diversity, and mean boundary fraction **<0.25 in every task/block/arm** for the narrow integrity-qualified claim. Report the mean boundary fraction and minimum call-level diversity, with all original per-call diagnostics. The frozen original protocol's boundary rule was part of a velocity mechanism gate. Applying its same threshold descriptively to both arms here is declared; it is not Gaussian retuning.

NaN/Inf, wrong counts or invalid identity/shape are technical faults. Finite boundary-limited or collapsed proposal distributions remain scientifically adverse findings: retain every case and finish the fixed study if otherwise safe. Do not delete, retune or opportunistically stop on an effect. Report any failed distribution criterion and limit the claim. No unrelated ACID fallback/harm/non-inferiority margin enters this comparison.

A positive aggregate interval, with all technical and distribution requirements, supports only this fixed-interface contrast. An interval crossing zero is inconclusive for superiority, not equivalence. A negative contrast is a valid completed outcome. Task heterogeneity limits broader claims. Nothing here automatically validates historical ACID/pixel comparisons or reconstructs undocumented historical states.

Timing is secondary: record complete episode wall time separately from planning-region time, proposal time, model/cost calls, candidate trajectories, native actions and initialization/evidence overhead. Allocation accounting includes setup, warmup if any (none proposed), all failures and preservation. Historical batch evaluation timings are scenario inputs, not single-episode latency or an inherited speedup claim.

## Stop condition

Return this preparation, its artificial-test evidence, published commit and verified small SSD package for review. No real technical gate, native initialization, neural inference, simulation, fitting, allocation, monitor or submission starts from this package. Tested production bindings, independently reviewed authenticated freeze and separate explicit execution approval remain mandatory.
