# Le-WM on Cube | numerical results

Each goal and policy has 1,200 episodes from 400 starts and three fixed blocks. Fr uses rendered demonstration targets and P uses scripted push targets. Success requires a hit after an action. The episode ends on the first hit or after action 50.

## Success counts and percentages

| Goal and policy | Through 50 | Through 25 | 6101 at 50 | 6102 at 50 | 6103 at 50 |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Fr · D300 | 1,200 (100.00%) | 1,200 (100.00%) | 100.00% | 100.00% | 100.00% |
| Fr · D9k | 1,200 (100.00%) | 1,200 (100.00%) | 100.00% | 100.00% | 100.00% |
| Fr · D+CEM | 1,200 (100.00%) | 1,200 (100.00%) | 100.00% | 100.00% | 100.00% |
| Fr · CEM best | 803 (66.92%) | 798 (66.50%) | 68.00% | 67.50% | 65.25% |
| P · D300 | 544 (45.33%) | 466 (38.83%) | 45.50% | 45.25% | 45.25% |
| P · D9k | 595 (49.58%) | 501 (41.75%) | 50.25% | 48.25% | 50.25% |
| P · D+CEM | 624 (52.00%) | 603 (50.25%) | 51.75% | 52.25% | 52.00% |
| P · CEM best | 639 (53.25%) | 608 (50.67%) | 53.75% | 52.00% | 54.00% |

## Paired continuation effects

D+CEM minus D9k, in percentage points. The change is P minus Fr. Positive within-goal estimates favor switching to CEM. The primary endpoint is the change through 50 actions. The adjusted column uses 98.33% intervals for the three through-50 comparisons by Bonferroni correction.

| Horizon and goal | Difference [95% CI] | Adjusted CI | 6101 | 6102 | 6103 |
| :--- | ---: | ---: | ---: | ---: | ---: |
| 50 · Fr | 0.00 [0.00, 0.00] | [0.00, 0.00] | 0.00 | 0.00 | 0.00 |
| 50 · P | +2.42 [−0.25, +5.08] | [−0.83, +5.67] | +1.50 | +4.00 | +1.75 |
| 50 · P minus Fr | +2.42 [−0.25, +5.08] | [−0.83, +5.67] | +1.50 | +4.00 | +1.75 |
| 25 · Fr | 0.00 [0.00, 0.00] | — | 0.00 | 0.00 | 0.00 |
| 25 · P | +8.50 [+5.92, +11.17] | — | +7.50 | +10.50 | +7.50 |
| 25 · P minus Fr | +8.50 [+5.92, +11.17] | — | +7.50 | +10.50 | +7.50 |

## Paired outcomes

Each row counts paired episodes for a common start, goal and block. The two middle columns count discordant pairs.

| Horizon and goal | Both hit | D+CEM only | D9k only | Neither hit |
| :--- | ---: | ---: | ---: | ---: |
| 50 · Fr | 1200 | 0 | 0 | 0 |
| 50 · P | 523 | 101 | 72 | 504 |
| 25 · Fr | 1200 | 0 | 0 | 0 |
| 25 · P | 481 | 122 | 20 | 577 |

## Sensitivity to initial matches

The initial predicate was true for 151 starts on Fr and 11 on P. Removing the union leaves 246 starts that met neither target. The following contrasts use success through action 50.

| Goal or change | Difference [95% CI] | 6101 | 6102 | 6103 |
| :--- | ---: | ---: | ---: | ---: |
| Fr | 0.00 [0.00, 0.00] | 0.00 | 0.00 | 0.00 |
| P | +2.85 [−0.81, +6.64] | +2.85 | +5.69 | 0.00 |
| P minus Fr | +2.85 [−0.81, +6.64] | +2.85 | +5.69 | 0.00 |

## Additional comparisons

Differences in success through action 50, in percentage points with unadjusted paired 95% intervals. D300 has a smaller budget. Each other new policy scores 9,000 sequences per decision.

| Policy contrast | Fr | P | P minus Fr |
| :--- | ---: | ---: | ---: |
| D9k minus D300 | 0.00 [0.00, 0.00] | +4.25 [+2.42, +6.17] | +4.25 [+2.42, +6.17] |
| D+CEM minus D300 | 0.00 [0.00, 0.00] | +6.67 [+3.67, +9.75] | +6.67 [+3.67, +9.75] |
| CEM best minus D300 | −33.08 [−37.25, −28.92] | +7.92 [+3.92, +11.92] | +41.00 [+35.25, +46.75] |
| D9k minus CEM best | +33.08 [+28.92, +37.25] | −3.67 [−7.42, 0.00] | −36.75 [−42.25, −31.25] |
| D+CEM minus CEM best | +33.08 [+28.92, +37.25] | −1.25 [−4.50, +1.92] | −34.33 [−39.67, −29.08] |

## Historical controls

Original D300 success is compared with the rerun by paired episode. The old standard CEM policy returned its final elite mean. The last column is included for context only.

| Goal | Old D300 | New D300 | Changed outcome | Changed length | Old CEM |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Fr | 100.00% | 100.00% | 0 | 0 | 68.08% |
| P | 45.33% | 45.33% | 0 | 0 | 52.50% |

## First-decision cost check

Lower predicted cost counts on the initial observation. These descriptive counts compare the selected sequences before either policy has acted. Predicted cost values from subsequent decisions are omitted because the observations can differ.

| Goal | D+CEM lower | D9k lower | Cost tied | Same sequence |
| :--- | ---: | ---: | ---: | ---: |
| Fr | 1098 | 100 | 2 | 2 |
| P | 1173 | 27 | 0 | 0 |

## Timing and resource use

The median and interquartile range exclude the first solver invocation of each job. Solver times include trace collection. The decision and candidate counts include all main episodes. Early stopping can change total evaluations between policies.

| Policy | Decisions | Scored sequences | Median seconds | Middle 50% in seconds |
| :--- | ---: | ---: | ---: | ---: |
| D300 | 3,134 | 940,200 | 0.086 | [0.086, 0.087] |
| D9k | 3,099 | 27,891,000 | 1.260 | [1.256, 1.265] |
| D+CEM | 2,997 | 26,973,000 | 0.415 | [0.412, 0.419] |
| CEM best | 3,394 | 30,546,000 | 0.364 | [0.359, 0.369] |

| Phase | Jobs | GPU-hours | Wall hours | Median job seconds |
| :--- | ---: | ---: | ---: | ---: |
| Main experiment | 48 | 5.899 | 3.025 | 441.0 |
| Pilot | 1 | 0.036 | 0.036 | 130.0 |

Total allocation across all phases was 5.935 GPU-hours. Each main job used one NVIDIA RTX 6000 Ada Generation (47.51 GiB visible), 4 CPUs and 32 GiB of requested host memory. Peak concurrent main jobs reached 2. The highest main PyTorch allocation was 0.523 GiB. It excludes memory managed outside PyTorch.

## Inference

Intervals resample physical starts jointly over goals, policies and the three blocks, using 100,000 draws and seed 2026121308. They condition on the fitted blocks. The empirical bootstrap cannot infer unobserved variation at a ceiling. Secondary intervals are unadjusted. See the [dated analysis plan](code/PROTOCOL.md), [definitions](README.md) and [full results](data/results.json).
