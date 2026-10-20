# Controlled-initialization robustness comparison — consolidated v2

Preparation only. Reviewed parent: `71972dbad238885386f085707e69b1479c843ff8`. This is a new correction/binding addendum, not an edit of v1 or of any historical experiment. `V2-INPUT-BINDING.json` fixes the exact v1 GRID/INPUTS bytes. No episode, selected source, goal (start+24), model, block, arm, sample count, score or action budget is replaced.

The unchanged main grid is 7,200 episodes: 1,200 selected source clusters, three tasks, three fixed trained-model blocks, velocity and Gaussian arms. The 18 original proposers and three original LeWM objects remain fixed. Each proposal call has 300 candidate trajectories, five groups of five distinct primitive actions, two 25-command planning cycles, at most 50 delivered commands. Native score, minimum-cost selection and `torch.topk(k=30, largest=False)` first-returned-index behavior remain unchanged. There is no lowest-index tie convention. The original estimator, fixed source-cluster bootstrap and task weighting are reused byte-for-byte from the reviewed v1 model-free contracts.

## Corrected distribution interpretation

For EACH task/block/arm, retain all original call-level diagnostic records across eight shards. Each main shard has 50 original slots and two cycles, solver batch size one: 800 calls per task/block/arm, including charged inactive padding. The **maximum call-level boundary fraction** across all those calls must be strictly `< 0.25`. The arithmetic mean is descriptive only and cannot authorize the interpretation. The minimum call-level mean-coordinate standard deviation must be `> 0`; original per-call finite and 300-candidate checks remain required.

The boundary coordinate definition is unchanged: after original normalized robust clipping, count exact equality to either normalized lower or upper robust bound, then take the mean over the coordinates of that original call. The diversity computation stays the original `clipped.flatten(2).std(dim=1).mean()` with its original torch convention. Do not replace it with another estimator, epsilon boundary band or new clipping rule.

The original main-study analyzer (`analyze_gdp_cem_e11_d3.py`, SHA-256 `64443caee718e2ad69e542949dba7d049d383e110488adc2482256cf868d3d81`, lines 849–875) applied the maximum/minimum rule to the **treatment arm only**. Applying it to BOTH new comparison arms is explicitly NEW. V2 does not retroactively upgrade the historical control analysis.

Finite distributions that fail either threshold remain retained scientific outcomes, included in the fixed complete analysis. They limit the distribution-qualified claim; they do not permit deletion, tuning, another checkpoint, a favorable subset or a retry. Missing/nonfinite/incorrect-count evidence is a technical fault rather than a negative scientific result. No partial-efficacy decision is authorized.

## Initial lifecycle and primary endpoint

Record initial native predicate success separately from post-action success. A genuinely success-terminal reset, authenticated from the native lifecycle plus the complete initial record, gets no command. Its empty trace is valid; post-action success is false because there was no post-action event. Report it as initial success-terminal, **not failure to reach the goal**. Retain the source in the fixed denominator and report initial categories separately.

A nonterminal reset executes normally even when its initial predicate is true. Never manufacture terminal flags from predicate truth. Missing evidence, initialization crash, unexpected truncation or an unreviewed failure-terminal reset cannot use the empty-trace exception. All other traces must finish by native success termination or all 50 commands. Unexpected truncation is a technical rejection, not an accepted negative.

Paired arms must have matching initial lifecycle categories before aggregation: nonterminal/initial-nonsuccess, nonterminal/initial-success, or authentic success-terminal reset. A mismatch stops technical acceptance and preserves both records; it does not remove the pair. Production must externally authenticate each record's source/task/block/arm/runtime association and closed native reset evidence. `acceptance_v2.py` is a model-free consumer of that external binding, not an observer or proof of logger honesty.

## Streams, layout and controls

Construct one proposal generator per task/block/arm/shard using the exact v1 GRID proposal seed. Keep it alive through all 50 lanes and both cycles. Constructing fresh environments must not construct/reseed that generator per source. Preserve lane order 0..49, cycle order 0 then 1, original candidate indexing, solver batch_size=1 and exact native topk return order. No new batching, chunking or cross-batch numerical invariance demand is introduced.

Environment construction, task/variation/action RNGs and auxiliary goal rendering use only isolated environment streams. GRID environment seeds remain unchanged and paired across arms. Cube's explicit child streams are derived in `streams_v2.environment_subseed`; this new reset adapter stream definition is not an assertion about historical hidden state. No proposal randomness is consumed by environment preparation. Capture both domains' before/after states independently.

Keep inactive/terminal lanes in their original slots, with frozen actual observation/state. Run the original dense sampler and score consumption for inactive padding and retain its diagnostics; charge every such call. Do not deliver any physical command to an inactive lane or let a vector wrapper autoreset it. If all lanes terminate, the declared second-cycle padding still consumes its fixed stream/call envelope. A t0-terminal lane can therefore have charged model padding but zero delivered physical commands. The future technical tranche must verify this explicit new-driver behavior.

The separate nine technical jobs retain their four fresh 50-lane arm blocks in A,B,B,A order. Restore the whole per-arm shard stream only at the intended repeated arm-block boundary, not for each source. Technical calls are separately retained/counted and not substituted for main-study distribution records.

## Scope and stopping point

`INITIALIZATION-AND-ENDPOINTS.md` binds each task's public reset/controller sequence. `SCALER-RECOVERY.json` is the ONE disabled scaler access specification. `RESOURCE-ARITHMETIC.json` reconciles its proposed cost and full runtime inventory without approving them. The 81-GPU-job / 20.25-GPU-hour / 86-GB proposal remains UNAPPROVED.

No full-column extraction, protected payload access, neural forward, fitting, simulator, renderer, Slurm job, GPU allocation, monitor or campaign launch is performed or authorized by this package. Source-compatible recipe bodies are artificially guarded; removing that guard is not an execution authorization. Return for review and stop.
