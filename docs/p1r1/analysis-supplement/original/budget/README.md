# Equal-budget PushT follow-up

Companion to *Evaluation Goals Reverse What Matters in Frozen World-Model Planning*.

## Verify the numbers

For this comparison alone, open a terminal in the directory containing this file and run the following command with Python 3.10 and NumPy 1.26.4. The [combined verification command](../README.md) runs this check as well.

    python verify.py

The check validates the packaged file hashes and recalculates the numerical entries in results.json. To print those estimates as JSON, run the following command.

    python verify.py --json

No network, GPU, external model, simulator, or site-specific path is needed for either command. The reference analysis used Python 3.10 and NumPy 1.26.4. The data support these paired analyses. They omit the dynamics, raw episodes, image sequences, policy parameters and candidate trajectories required to repeat collection.

## Equal-budget follow-up

The new PushT experiment uses a frozen Le-WM, 400 physical starts, three sources of rendered goals, three trained-instance and random-stream blocks and seven planners. The 25,200 outcomes exclude the pilot and diagnostic episodes. See experiment/PROTOCOL.md for the design and changes from the previous study.

The first four axes of budget.npz are start, goal (F, M16, P20), block (6101, 6102, 6103) and planner. Goal order and planner order are included in the file. The same row always refers to the same physical start.

| Key | Definition |
| --- | --- |
| success | Binary success within 50 actions, with a second decision after 25 actions if needed |
| steps | Number of actions actually executed |
| original | Earlier outcomes for ranked diffusion at 300 and plain CEM, in that order |
| timing | Solver time in seconds with an additional decision axis of length two. An unused second decision is zero |
| warmup | Indicator to omit the first timed decision of each job from the latency summary. All outcomes remain in the success analysis |
| first_min | Minimum predicted cost in the first 300-candidate group on the first decision |
| init | Initial success predicate, shared across arms for a start, goal and block |
| hardware | Device code for that comparison. 1 denotes RTX A5000 and 2 denotes RTX 6000 Ada |

| Planner identifier | Candidates and output |
| --- | --- |
| vp_k300 | Best of 300 diffusion proposals |
| diff9000 | Best of 30 independent batches of 300 diffusion proposals |
| iid9000 | Best of a zero sequence and 8,999 independent standard Gaussian draws |
| vp_refine | Best sequence over a diffusion batch and 29 adaptive CEM batches |
| cem_best | Best scored sequence over the 30 standard CEM batches |
| plain_cem | Final elite mean from standard CEM |
| rm_mean | Final elite mean from CEM constrained to repeat each two-dimensional action over five primitive steps |

Each list of five contrast rows in results.json reports F, M16, P20, the change from F to M16, and the change from F to P20. Each row gives the point estimate in percentage points followed by the lower and upper limits of a two-sided 95% interval. Intervals use 100,000 paired resamples of the physical starts, conditional on the three blocks. The intervals are unadjusted. The arithmetic comparison of execution rules uses paired outcomes, including the second decision when necessary. These were follow-up questions. No tuning or stopping depended on observed success.

The script reports latency separately by device as a pair of decision count and median seconds. The evaluation implementation caches image embeddings within a decision and uses a CUDA graph for the predictor. Compare latency only within this follow-up. Pilot initialization and direct scoring tests do not constitute additional planning candidates.

## Additional checks of the earlier analyses

* legacy.npz carries the seven PushT count arrays from [the earlier supplement](https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/v1.1-p1r1-20261212/docs/p1r1/analysis-supplement). The shared and separate entries in results.json give ranked diffusion minus CEM and ranked diffusion minus one draw, respectively in the first and second rows of each entry. Resampling preserves common rows across M16, M24 and P20. U, StackT and Antigoal have independent starts. Each selected set has equal weight.
* seed-estimates.json contains the unrounded three-block estimates for the ten contrasts in the paper's crossed sensitivity table. They come from the [tagged crossed analysis](https://github.com/ckontz01/diffusion-world-model-planning-thesis/blob/v1.0-p1r1-20261206/docs/p1r1/p1r1-outcomes/reanalysis-crossed-instance.json). The additional t intervals assume independent normal block effects, treating starts as fixed. Agreement on whether an interval contains zero does not establish repeated-sample coverage.
* allocations.json lists elapsed seconds from Slurm for each reported group of successful one-GPU jobs. Unsuccessful unlearned jobs are shown separately. Training process time is a subset of the time reserved for those jobs. Neither quantity should be counted twice.
* execution.json records per-job validation totals and PyTorch peak memory in bytes. Its pilot checks are separate. The maximum absolute score differences summarize comparisons recorded during evaluation. Individual prediction tensors are omitted.

## Cross-device diagnostic

After the comparison finished, we used the original evaluator to replay every P20 episode with a changed binary outcome for either rerun baseline. These 46 selected episodes were run once per GPU type. They contribute no new observations to any success rate. The exercise tests replication on matched hardware and cannot estimate the frequency of disagreement in a new population.

The archive contains both device-specific outcomes in hardware.json. Each native row holds block seed, start index, planner identifier, binary success, actions executed and the earlier action count. The durations cover only the six diagnostic jobs. The file experiment/differences.json selects those 46 cases by the same row number used in budget.npz. The original, unchanged solvers are called by experiment/check_original.py. This check is separate from the 25,200-episode comparison and from the technical pilot.

## Repeating collection with the original environment

The [study index](https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/v1.0-p1r1-20261206/docs/p1r1) records how the P4 starts and [random-controller](https://github.com/ckontz01/diffusion-world-model-planning-thesis/blob/v1.0-p1r1-20261206/docs/p1r1/P1R1-GOALPROP-PROTOCOL.md) and [scripted-pusher](https://github.com/ckontz01/diffusion-world-model-planning-thesis/blob/v1.0-p1r1-20261206/docs/p1r1/P1R1-GOALPROP-PUSH-PROTOCOL.md) goals were constructed. The four P1R1 modules runtime.py, spec.py, refine.py and cohort.py in the frozen snapshot match the [versioned source](https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/v1.0-p1r1-20261206/p1r1).

[The evaluation driver](experiment/evaluate.py) uses the same sampler, seeds, scoring and execution logic as the cluster run. Its descriptive output label has been standardized. The driver requires the original simulation environment and asset paths, the P4, GPK and GPP cohorts, the Le-WM checkpoint and the three frozen proposer instances. The original Slurm environment is site-specific. The [example launcher](experiment/example.sbatch) expects P1R1_SRC and BUDGET_SOURCE to point to a provisioned source tree and a writable copy of the evaluation driver, respectively. Both must be visible to the container.

From the budget directory in a fresh copy, run the following in a provisioned GPU environment. Each invocation of the evaluator uses a single GPU. The main slots can also be distributed as the example Slurm array. Run the pilot separately, then the main array. Each slot writes to a separate directory and resumes from any existing episode records.

```sh
python experiment/evaluate.py pilot 0
for slot in $(seq 0 143)
do
    python experiment/evaluate.py main "$slot" || exit 1
done
python experiment/reduce.py . rebuilt
```

The [reducer](experiment/reduce.py) reconstructs all seven new planner outcomes, timings, first-batch costs and execution summaries from pilot/0 and main/0 through main/143. It reads only the two earlier baseline outcomes from the reference budget.npz. It checks matching physical starts, seeds, action and evaluation counts, goal construction and the first-batch minima. It writes budget.npz and execution.json in a new directory. Its public outputs omit site-specific paths, job IDs and original episode identifiers.

To recompute estimates for a new run, place the two rebuilt files in a separate working copy of this directory and run `python verify.py --json`. The time ledger, old baselines and hardware replay refer to the archived run. The replay check assumes the same set of 46 differences. If a new run produces other differences, use the `budgets()` function in verify.py for that run alone. From the working copy, execute `python -c "import json, verify; print(json.dumps(verify.budgets(), indent=2))"`. A new run will have different timings. Hardware can also affect individual outcomes. The supplied checksums and reference statistics apply to the archived files.

For the diagnostic only, run `python experiment/check_original.py SLOT` with slots 0, 1 and 2 once each on the two GPU types. The script reads the supplied differences.json and writes new files under diagnostic/A5000 or diagnostic/Ada. It will not overwrite an existing diagnostic file.

The [MIT License](../LICENSE) covers the original software and documentation. No weights or third-party source distributions are included in this supplement.
