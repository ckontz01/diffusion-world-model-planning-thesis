# Paired evaluations of world models and planners

[Run the analysis](../README.md#reproduce-the-results) · [Methods](METHODS.md) · [Trial records](data/README.md) · [Compute](compute/README.md)

## Two different replication questions

**Did the world models change order under CEM?** Yes. On the original 400 PushT starts DINO-WM trailed Le-WM by 6.50 percentage points on demonstration goals (F) and led by 11.00 on controller goals (M16). On the second 400 starts the corresponding gaps were −6.92 and +12.17. Both cohorts used the same GPU family for these comparisons.

**Did the two planners change order again for Le-WM?** The reversal did not replicate. On the original starts, replacing continued diffusion sampling (D9k) with refinement (D+CEM) cost 4.33 points on F and gained 4.42 on M16. On the second cohort the changes were −3.83 and −0.42. The M16 interval included zero.

| Contrast, M16 minus F | Original 400 | Second 400 |
| --- | ---: | ---: |
| [DINO-WM minus Le-WM under CEM](results/paired-comparisons.csv) | +17.50 [12.33, 22.75] | +19.08 [13.25, 24.83] |
| [D+CEM minus D9k with Le-WM](results/planner-replication.csv) | +8.75 [5.33, 12.25] | +3.42 [−0.08, 7.00] |

Entries are percentage points with paired 95% intervals. A change in the gap alone does not establish a reversal. The [replication rules](METHODS.md#analysis-sequence) also require opposite, resolved signs on the two goal sets.

## Where the planner mattered

On the second cohort, changing the search altered the goal shift most in the two comparisons involving DINO-WM. Here all diffusion searches use the same Le-WM proposer. Each column gives the change in the first model’s lead from F to M16, in points.

| Model pair | Standard CEM | D9k | D+CEM |
| --- | ---: | ---: | ---: |
| DINO-WM minus Le-WM | +19.08 | +3.67 | +5.25 |
| SMWM minus DINO-WM | −26.17 | −12.00 | −11.58 |
| SMWM minus Le-WM | −7.08 | −8.33 | −6.33 |

See [all model pairs](results/all-pairs.csv) for the individual gaps and [planner contrasts](results/planner-contrasts.csv) for paired differences between columns. For DINO-WM minus Le-WM, the CEM shift exceeded the D9k shift by 15.42 points [8.50, 22.50] and the D+CEM shift by 13.83 [6.83, 20.83]. These are 97.5% intervals for the two contrasts within the pair. The three-pair comparison is exploratory.

Most of the difference between CEM and shared D+CEM came from demonstrations. DINO-WM gained 276 successes on F and Le-WM gained 101. On M16 the gains were nine and zero. The [per-goal estimates](results/components.txt) also show how these gains varied with block movement. The [log-odds check](results/log-odds.csv) addresses the high success rates on F. The direction of a shift can depend on the scale.

## What the controls test

| Change | Evidence and scope |
| --- | --- |
| Extend controller goals to 24 actions | [M24 and P20](results/paired-comparisons.csv) include a horizon match to F and a scripted pusher. DINO-WM led by 11.50 points on M24. |
| Remove three feasibility replacements | [Sensitivity estimates](results/sensitivity.csv) give a +18.72 point CEM shift [13.01, 24.52] on the other 397 starts. |
| Hold each sampled action for five steps | [Rate-matched CEM](results/rm/contrasts.csv) kept the opposite signs on the original cohort. |
| Vary training and exposure | [Two Le-WM fits](results/fits.csv) used a random window split. [Two further fits](results/heldout/contrasts.csv) excluded all 800 evaluation episodes. Both held-out fits preserved the reversal under standard CEM. These fits were tested under CEM only. |
| Stop at 25 actions or continue to 50 | [Cumulative hits](results/timing.csv) and [pooled comparisons](results/pooled.txt) show when each checkpoint reached the target. Truncating a recorded trial leaves the chosen plan unchanged. |
| Inspect the states reached after 25 actions | [Position errors](results/position-summary.csv) and [goal displacements](results/geometry.txt) describe the states of the pusher and block. These associations do not isolate a cause. |

## When a second decision was needed

For 100 second-cohort starts, the replay records cover all 1,200 first decisions and the 419 trials that reached a second one. Among the 54 paired demonstration trials where both models still needed a second decision, the opening batch contained a successful sequence in 30 cases from Le-WM’s state and 11 from DINO-WM’s. The models could have reached different states by then.

Use [replay counts](results/replay-counts.csv) for candidate availability and selection, [joint misses](results/joint-misses.csv) for paired recovery, and the [array dictionary](data/README.md#decision-replays) for denominators and units.

## Beyond the main PushT comparison

- **Reacher** compared two models on 200 starts. Under CEM the gap shifted by +8.67 points [1.50, 15.83] from F to held torques (H4). The H4 gap itself was +3.67 [−1.83, 9.17]. The difference between the CEM and D300 shifts was +7.83 [−1.33, 17.17]. This comparison used unequal budgets of 9,000 and 300 candidates. [Reacher estimates](results/reacher.csv)
- **OGBench Cube** tested planners with Le-WM on 400 starts. Both long searches solved all demonstration trials. On scripted pushes the refinement advantage narrowed from +8.50 points at action 25 to +2.42 [−0.25, 5.08] at action 50. [Cube study](../cube/README.md)
- **StackT and Antigoal** are PushT goal variants. With Le-WM, refinement changed success by +1.87 [−2.04, 5.78] and +0.92 [−3.17, 5.00] points respectively. Both 97.5% intervals include zero. [Trials](data/anygoal_outcomes.csv) · [Cross-task calculations](results/cross-task.txt)

The matched-budget comparison across multiple world models is on PushT. Cube and the two goal variants test how planners behave with one model.
