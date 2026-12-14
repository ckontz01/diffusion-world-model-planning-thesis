# DINO-WM on PushT | numerical results

Each goal and policy has 1,200 episodes from 400 starts and three fixed blocks. F uses rendered demonstration targets and M16 uses targets reached by a random controller after 16 actions. Success requires a hit after an action. The episode ends on the first hit or after action 50.

## Success counts and percentages

| Goal and policy | Through 50 | Through 25 | 6101 at 50 | 6102 at 50 | 6103 at 50 |
| :--- | ---: | ---: | ---: | ---: | ---: |
| F · D300 | 1,143 (95.25%) | 1,078 (89.83%) | 95.25% | 95.50% | 95.00% |
| F · D9k | 1,161 (96.75%) | 1,124 (93.67%) | 97.50% | 96.75% | 96.00% |
| F · D+CEM | 1,171 (97.58%) | 1,156 (96.33%) | 98.00% | 97.25% | 97.50% |
| M16 · D300 | 806 (67.17%) | 577 (48.08%) | 67.00% | 66.00% | 68.50% |
| M16 · D9k | 930 (77.50%) | 710 (59.17%) | 77.00% | 76.00% | 79.50% |
| M16 · D+CEM | 1,013 (84.42%) | 879 (73.25%) | 84.25% | 83.75% | 85.25% |

## Paired continuation effects

D+CEM minus D9k, in percentage points. The change is M16 minus F. Positive within-goal estimates favor switching to CEM. The primary endpoint is the change through 50 actions. The adjusted column uses 98.33% intervals for the three through-50 comparisons by Bonferroni correction.

| Horizon and goal | Difference [95% CI] | Adjusted CI | 6101 | 6102 | 6103 |
| :--- | ---: | ---: | ---: | ---: | ---: |
| 50 · F | +0.83 [−0.25, +1.92] | [−0.42, +2.17] | +0.50 | +0.50 | +1.50 |
| 50 · M16 | +6.92 [+4.42, +9.50] | [+3.83, +10.08] | +7.25 | +7.75 | +5.75 |
| 50 · M16 minus F | +6.08 [+3.33, +8.83] | [+2.75, +9.50] | +6.75 | +7.25 | +4.25 |
| 25 · F | +2.67 [+1.08, +4.33] | — | +1.50 | +3.00 | +3.50 |
| 25 · M16 | +14.08 [+11.33, +16.92] | — | +16.00 | +13.25 | +13.00 |
| 25 · M16 minus F | +11.42 [+8.33, +14.50] | — | +14.50 | +10.25 | +9.50 |

## Paired outcomes

Each row counts paired episodes for a common start, goal and block. The two middle columns count discordant pairs.

| Horizon and goal | Both hit | D+CEM only | D9k only | Neither hit |
| :--- | ---: | ---: | ---: | ---: |
| 50 · F | 1149 | 22 | 12 | 17 |
| 50 · M16 | 877 | 136 | 53 | 134 |
| 25 · F | 1106 | 50 | 18 | 26 |
| 25 · M16 | 672 | 207 | 38 | 283 |

## Sensitivity to initial matches

The initial predicate held at 1 start on F and 2 on M16. Removing the union leaves 397 starts that met neither target. The following contrasts use success through action 50.

| Goal or change | Difference [95% CI] | 6101 | 6102 | 6103 |
| :--- | ---: | ---: | ---: | ---: |
| F | +0.84 [−0.25, +1.93] | +0.50 | +0.50 | +1.51 |
| M16 | +7.05 [+4.53, +9.66] | +7.30 | +7.81 | +6.05 |
| M16 minus F | +6.21 [+3.44, +8.98] | +6.80 | +7.30 | +4.53 |

## Additional comparisons

Differences in success through action 50, in percentage points with unadjusted paired 95% intervals. D300 has a smaller budget. Each other new policy scores 9,000 sequences per decision.

| Policy contrast | F | M16 |
| :--- | ---: | ---: |
| D9k minus D300 | +1.50 [+0.42, +2.67] | +10.33 [+7.92, +12.75] |
| D+CEM minus D300 | +2.33 [+1.00, +3.75] | +17.25 [+14.42, +20.17] |

## Comparison with the archived Le-WM results

Each model uses its own fitted diffusion proposers and cost. The comparison pairs both sets of results by the same starts. The final row subtracts the Le-WM continuation effects from the DINO-WM effects.

| Through 50 | F | M16 | M16 minus F |
| :--- | ---: | ---: | ---: |
| DINO-WM | +0.83 [−0.25, +1.92] | +6.92 [+4.42, +9.50] | +6.08 [+3.33, +8.83] |
| Le-WM | −4.33 [−6.33, −2.50] | +4.42 [+1.42, +7.42] | +8.75 [+5.25, +12.33] |
| DINO-WM minus Le-WM | +5.17 [+3.00, +7.42] | +2.50 [−1.00, +6.00] | −2.67 [−6.83, +1.50] |

## Historical controls

Original D300 success is compared with the rerun by paired episode. The old standard CEM policy returned its final elite mean. The last column is included for context only.

| Goal | Old D300 | New D300 | Changed outcome | Changed length | Old CEM |
| :--- | ---: | ---: | ---: | ---: | ---: |
| F | 95.67% | 95.25% | 23 | 333 | 79.67% |
| M16 | 65.92% | 67.17% | 123 | 448 | 86.58% |

## First-decision cost check

Lower predicted cost counts on the initial observation. These descriptive counts compare the selected sequences before either policy has acted. Predicted cost values from subsequent decisions are omitted because the observations can differ.

| Goal | D+CEM lower | D9k lower | Cost tied | Same sequence |
| :--- | ---: | ---: | ---: | ---: |
| F | 1166 | 34 | 0 | 0 |
| M16 | 1062 | 134 | 4 | 4 |

## Timing and resource use

The median and interquartile range exclude the first solver invocation of each job. Solver times include trace collection. The decision and candidate counts include all main episodes. Early stopping can change total evaluations between policies.

| Policy | Decisions | Scored sequences | Median seconds | Middle 50% in seconds |
| :--- | ---: | ---: | ---: | ---: |
| D300 | 3,145 | 943,500 | 3.658 | [3.649, 3.666] |
| D9k | 2,966 | 26,694,000 | 109.009 | [108.763, 109.272] |
| D+CEM | 2,765 | 24,885,000 | 108.198 | [107.955, 108.457] |

| Phase | Jobs | GPU-hours | Wall hours | Median job seconds |
| :--- | ---: | ---: | ---: | ---: |
| Main experiment | 240 | 177.698 | 7.731 | 2674.0 |
| Pilot | 2 | 0.136 | 0.068 | 245.0 |
| Reference check | 2 | 0.133 | 0.067 | 240.0 |

Total allocation before the separate D300 replay was 177.967 GPU-hours. Each main job used one NVIDIA RTX A5000 (23.68 GiB visible), 4 CPUs and 24 GiB of requested host memory. Peak concurrent main jobs reached 24. The highest main PyTorch allocation was 6.318 GiB. It excludes memory managed outside PyTorch.

## Separate hardware replay of D300

These control checks were added after seeing the outcome discrepancy. The matched estimates above use the original A5000 observations throughout.

| Goal | Ada replay hits | Archived hits | A5000 hits | Outcome changes vs archive | Length changes vs archive | Outcome changes vs A5000 | Length changes vs A5000 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| F | 1148 | 1148 | 1143 | 0 | 0 | 23 | 333 |
| M16 | 791 | 791 | 806 | 0 | 0 | 123 | 448 |

Counts of first-decision differences between the Ada control replay and A5000 main run, out of 1,200 per goal. Equality here means exact digest or index equality.

| Goal | Start image | Goal image | Candidate batch | Score vector | Winning index | Selected sequence |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| F | 0 | 0 | 1200 | 1200 | 531 | 1200 |
| M16 | 0 | 0 | 1200 | 1200 | 494 | 1200 |

On six fixed starts per block, the two GPU configurations were instrumented to compare 36 first decisions. The following counts are digest differences between devices.

| Scope | Generator state | Recreated noise | Current encoding | Goal encoding | Candidate batch |
| :--- | ---: | ---: | ---: | ---: | ---: |
| 36 control episodes | 0 | 0 | 36 | 36 | 36 |

| Replay hardware | Jobs | Episodes | GPU-hours | Peak PyTorch GiB |
| :--- | ---: | ---: | ---: | ---: |
| NVIDIA RTX A5000 | 3 | 36 | 0.069 | 6.318 |
| NVIDIA RTX 6000 Ada Generation | 12 | 2400 | 2.347 | 6.318 |

Replays added 2.416 GPU-hours. Total DINO-WM allocation including checks was 180.383 GPU-hours. See [replay details](data/control_replay.json).

## Inference

Intervals resample physical starts jointly over goals, policies and the three blocks, using 100,000 draws and seed 2026121307. They condition on the fitted blocks. The empirical bootstrap cannot infer unobserved variation at a ceiling. Secondary intervals are unadjusted. See the [dated analysis plan](code/PROTOCOL.md), [definitions](README.md) and [full results](data/results.json).
