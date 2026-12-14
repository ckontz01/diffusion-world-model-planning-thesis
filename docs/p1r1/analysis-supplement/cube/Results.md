# Cube | Switching to CEM helps early, with an uncertain effect by action 50

**The planned 50-action comparison is inconclusive.** Success on demonstration targets (Fr) reached 100% for both continuations. On scripted push targets (P), switching to CEM after the first 300 diffusion proposals yielded 29 more successes in 1,200 paired trials than drawing 8,700 more diffusion proposals. The estimated change in their difference from Fr to P was **+2.42 percentage points** (95% paired interval **−0.25 to +5.08**). A tie on Fr rules out an observed sign reversal.

| Policy | Evaluations per decision | Fr through 50 | P through 50 | P through 25 |
| :--- | ---: | ---: | ---: | ---: |
| D300 | 300 | 100.00% | 45.33% | 38.83% |
| D9k | 9,000 | 100.00% | 49.58% | 41.75% |
| D+CEM | 9,000 | 100.00% | 52.00% | 50.25% |
| CEM best | 9,000 | 66.92% | 53.25% | 50.67% |

## What changes after the first decision

By action 25, D+CEM had achieved 603 hits on P against D9k’s 501, a gap of **+8.50 points** (95% interval +5.92 to +11.17). Each policy then replanned on its own remaining failures. D9k gained 94 additional successes and D+CEM gained 21. The 102-hit lead fell to 29. The two sets of unsolved starts differ, so this accounting cannot isolate the causal effect of the second decision.

The 50-action point differences were positive in all three blocks (+1.50, +4.00 and +1.75 points). The Bonferroni interval for the change was −0.83 to +5.67 points. Among the 246 starts meeting neither initial predicate, both continuations again solved every Fr trial and the change was +2.85 points (95% interval −0.81 to +6.64). The observed Fr tie leaves little information about performance on harder demonstration goals.

![The 50-action and 25-action continuation contrasts on Cube](continuation.png)

## What the Gaussian-start comparison adds

For a separate question, compare the two diffusion-start policies with CEM run from a Gaussian and returning its best scored candidate. D9k outperformed CEM best by 33.08 points on Fr and trailed by 3.67 on P. The corresponding change was **−36.75 points** (95% interval −42.25 to −31.25). The P interval alone ran from −7.42 to 0.00. D+CEM also led CEM best by 33.08 points on Fr and trailed by 1.25 on P (95% interval −4.50 to +1.92 on P).

This secondary comparison shows that the relative performance of the planners depends strongly on the goal set. It leaves the ordering on P uncertain. CEM best differs from the older CEM baseline, which returned an unscored final mean. Both diffusion-start policies improved on D300 on P, so a comparison against D300 alone cannot attribute the gains to refinement.

## Design and verification

- The [dated plan](code/PROTOCOL.md) used the same 400 physical starts under both goals, three fitted blocks and four policies. The 100,000 paired bootstrap draws resampled starts and held these blocks fixed. The 25-action and Gaussian-start results are secondary. The study reuses the E8 evaluation starts.
- All 9,600 main episodes and 12,624 decisions passed two record checks. The 2,400 first batches and scores matched across D300, D9k and D+CEM. D300 reproduced the archived success flags and action counts in all 2,400 cases. Direct and cached scoring agreed exactly on 81,900 pilot and 14,400 main-run candidates checked, including the ordering of the top 30 in each checked batch.
- Renderer checks flagged four starts. Differences reached one intensity level and at most seven pixels. The planned sharing rule corrected 15 initial observations within the existing tolerance. All starts remain in the main estimate. A [post-run sensitivity check](analysis/render_check.py) dropping those four starts gave +2.44 points (95% interval −0.25 to +5.13).
- The main run consumed 5.899 GPU-hours on two concurrent RTX 6000 Ada GPUs. The technical pilot brought the total to 5.935 GPU-hours. At the same evaluation budget, the median solver call took 0.415 seconds for D+CEM and 1.260 seconds for D9k. These timings include tracing and exclude the first call of each job. Equal evaluation counts per decision do not guarantee equal wall time or episode cost.

See the [full numerical tables](Tables.md), [analysis and replay instructions](README.md), [checked estimates](data/results.json) and [job ledger](data/audit.json).
