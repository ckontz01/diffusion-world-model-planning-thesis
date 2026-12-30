# Transition verification results

[Analysis guide](README.md) · [Trial records](analysis/data/) · [Command gains](command-gains.csv) · [Compute and timing](#compute-and-provenance)

Start with the [Cube comparison](#four-verifier-inputs-on-cube), the [PushT comparison](#first-pusht-comparison-with-the-four-verifier-inputs) and the [adjusted intervals](#three-previously-planned-comparisons). For the earlier experiments, see the [initial comparison](#initial-leworldmodel-screen) and the [DINO-WM analysis](#visual-dino-wm).

## What do commands add to a transition verifier?

On 300 Cube starts outside the goal, plain search succeeded in 473 (52.56%) of 900 trials. A denoiser trained without commands raised that count to 714 (79.33%). It saw a noisy copy of the change in state predicted by the world model. Supplying the commands as well added 0.44 percentage points (pp). When the verifier had to predict that change without a copy, commands added 27.44 pp. On PushT the corresponding gains were 3.67 and 5.28 pp. Their difference remains uncertain. We did not test a between-task difference.

The frozen LeWorldModel always received the intended commands. All four verifiers predicted the same standardized change and received the current state and noise level. **P0** saw neither the commands nor the noisy copy. **P+** saw the commands, **D0** the copy and **D+** both. The main four-way comparison used a common weight of 0.25. We count success on any of commands 1–50. The cross-entropy method (CEM) scores 300 candidates per round for 30 rounds. It may replan after command 25.

## Additional checks on Cube and PushT

On the same 300 initially unmet Cube goals, the copy-only verifier solved 714 of 900 trials. ACID solved 583, round trip 590 and Forward 688. The corresponding leads were **14.56 [9.44, 19.78]**, **13.78 [9.33, 18.44]** and **2.89 [0.44, 5.44]** points. These intervals adjust for three comparisons. We planned the three runs after seeing the earlier sample and the copy-only and plain CEM outcomes on this sample. The [paired analysis](followups/cube-comparisons/) gives the results for both samples, the [plan](followups/cube-comparisons/PLAN.md) and the [seed counts](followups/cube-comparisons/tables/cube-rates.csv).

When a scripted controller supplied the Cube goals, the gain from the copy alone over plain search fell from 26.78 to 10.56 points. The drop was 16.22 [10.67, 21.78]. On recorded goals the tuned copy-only verifier beat a tuned state reconstruction penalty by 5.78 [2.78, 8.89] points. Both intervals use 97.5% coverage. See [goal construction, weight selection and results](followups/goal-state/RESULTS.md).

On four shifted PushT sets at a common weight of 0.25, commands alone gained 7.89 points over a verifier given only the current state but just 0.31 over plain CEM. The copy alone lost 4.33 points against plain CEM and both inputs gained 1.00. This [exploratory summary](followups/cube-comparisons/tables/pusht.csv) gives equal weight to the two controller samples, Antigoal and StackT.

## Cube-Diagonal and PushT weight selection

On Cube-Diagonal we kept all 231 windows outside the goal among the 400 from the rankings study. We used the same four verifier fits per seed as on standard Cube, each at weight 0.25. We repeated plain CEM with the same starting conditions and draws. We scored cube position alone. The arm need not repeat the demonstration's grasp. This test changes the episodes and the grasps together. Copy only gained +23.67 pp over CEM (97.5% interval [+18.61, +28.86]). Providing the commands as well added +3.17 pp (descriptive 95% interval [+0.43, +6.06]).

On PushT the rows below use a separate weight per verifier, selected on development trials. They use the same test starts as the fixed-weight study. The state-only verifier tied with plain CEM in development. The tie rule selected zero, so these rows use plain search for that condition.

| Study and goal | CEM | State only | Commands only | Copy only | Both inputs |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cube-Diagonal (693 per method) | 327 | 353 | 510 | 491 | 513 |
| PushT demonstration (900) | 773 | 773 | 808 | 815 | 814 |
| PushT controller (900) | 678 | 678 | 701 | 673 | 720 |
| PushT pooled (1,800) | 1451 | 1451 | 1509 | 1488 | 1534 |

| Effect, percentage points | Estimate | 95% interval | 97.5% interval |
| --- | ---: | ---: | ---: |
| Cube-Diagonal, copy only minus CEM | +23.67 | [+19.19, +28.28] | [+18.61, +28.86] |
| Cube-Diagonal, command gain without the copy | +22.66 | [+18.47, +26.98] | — |
| Cube-Diagonal, command gain with the copy | +3.17 | [+0.43, +6.06] | — |
| Cube-Diagonal, difference in gains | +19.48 | [+14.57, +24.53] | — |
| PushT controller, tuned copy only minus CEM | -0.56 | [-3.44, +2.33] | [-3.78, +2.78] |
| PushT demonstration, tuned copy only minus CEM | +4.67 | [+2.44, +6.89] | — |
| PushT controller, copy only at 0.10 minus 0.25 | +2.89 | [+0.67, +5.11] | — |
| PushT controller, D+ at 0.25 minus D0 at 0.10 | +5.22 | [+2.33, +8.11] | — |
| PushT demonstration, D+ at 0.25 minus D0 at 0.10 | -0.11 | [-1.89, +1.67] | — |
| PushT pooled, difference in gains at selected weights | +0.67 | [-1.61, +2.94] | — |

The two 97.5% intervals cover the planned contrasts in this pair of follow-ups. Other intervals are descriptive. All preserve complete starts, with 50,000 percentile bootstrap draws using PCG64 seed 20261227. Dropping the two Cube-Diagonal starts flagged in earlier reference replays left 229 starts and a gain of +23.73 points (97.5% interval [+18.63, +28.97]) for copy only relative to plain CEM.

### Weight selection on 50 paired PushT starts

Counts are successes out of 100 development trials per entry with seed 6101. The largest count wins, with ties going to the smaller weight. The selected weights apply across goals and test seeds.

| Inputs | 0 | .005 | .04 | .07 | .10 | .25 | .50 | 1 | 2 | Choice |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| State only | 79 | 79 | 78 | 78 | 79 | 73 | 75 | 59 | 36 | 0.00 |
| Commands only | 79 | 78 | 81 | 83 | 86 | 85 | 82 | 75 | 31 | 0.10 |
| Copy only | 79 | 80 | 80 | 80 | 83 | 79 | 79 | 59 | 37 | 0.10 |
| Both inputs | 79 | 79 | 83 | 82 | 82 | 85 | 82 | 64 | 22 | 0.25 |

The controller result for copy only changed from −3.44 points relative to plain search at the common weight to −0.56 at the selected weight. Its paired improvement of 2.89 points uses unrounded rates. With individually selected weights, D+ exceeded D0 by 5.22 pp on controller goals and trailed by 0.11 pp on demonstrations. These differences combine command access with a change in weight. The fixed-weight comparison isolates the input change.

The two studies used 3,465 Cube-Diagonal evaluations, 3,200 PushT development trials, 3,600 further PushT evaluations and 30 checks. The PushT study reused 100 development controls and 5,400 evaluation rows. It counted each row only once within its assigned condition. GPU allocations added 29.07 hours. See the [dated plans and analysis sources](analysis/follow27/).

## Antigoal and StackT at a lower weight, 29 December

Would a smaller penalty remove the losses for the copy-only verifier on two external PushT datasets? We reused the same 300 windows per dataset and the same three fits of each denoiser. Both ran at 0.10, the weight selected for D0 on ordinary PushT development starts. We chose no weights on Antigoal or StackT. We had already seen the results at 0.25, so this is a post hoc sensitivity check.

On Antigoal, D0 still trailed plain CEM by 5.11 pp at 0.10. D+ recovered 7.11 pp relative to D0, but its 2.00 pp lead over CEM was uncertain. On StackT, the intervals for both comparisons with CEM and the difference between denoisers at 0.10 include zero. Neither dataset establishes that D+ improves on plain search.

Each cell gives the number of successes **by command 25 / by command 50**, followed by the success rate at 50. The final column excludes three StackT windows flagged in earlier replays.

| Verifier | Antigoal (900) | StackT (900) | StackT excluding flags (891) |
| --- | ---: | ---: | ---: |
| Plain CEM | 317 / 488 (54.22%) | 231 / 444 (49.33%) | 231 / 443 (49.72%) |
| D0 at 0.25 | 271 / 427 (47.44%) | 184 / 398 (44.22%) | 184 / 396 (44.44%) |
| D+ at 0.25 | 338 / 502 (55.78%) | 195 / 412 (45.78%) | 195 / 412 (46.24%) |
| D0 at 0.10 | 299 / 442 (49.11%) | 226 / 426 (47.33%) | 226 / 426 (47.81%) |
| D+ at 0.10 | 338 / 506 (56.22%) | 219 / 437 (48.56%) | 219 / 436 (48.93%) |

| Difference, pp [95% interval] | Antigoal | StackT | StackT excluding flags |
| --- | ---: | ---: | ---: |
| D0 at 0.25 minus Plain CEM | -6.78 [-10.67, -2.89] | -5.11 [-8.78, -1.44] | -5.27 [-8.98, -1.57] |
| D+ at 0.25 minus Plain CEM | +1.56 [-2.11, +5.22] | -3.56 [-7.11, +0.00] | -3.48 [-7.07, +0.11] |
| D0 at 0.10 minus Plain CEM | -5.11 [-8.67, -1.56] | -2.00 [-5.22, +1.22] | -1.91 [-5.16, +1.23] |
| D+ at 0.10 minus Plain CEM | +2.00 [-1.22, +5.22] | -0.78 [-3.56, +2.00] | -0.79 [-3.59, +2.02] |
| D0 at 0.10 minus D0 at 0.25 | +1.67 [-1.44, +4.78] | +3.11 [+0.00, +6.22] | +3.37 [+0.22, +6.51] |
| D+ at 0.10 minus D+ at 0.25 | +0.44 [-2.67, +3.44] | +2.78 [+0.11, +5.44] | +2.69 [+0.00, +5.39] |
| D+ at 0.10 minus D0 at 0.10 | +7.11 [+3.78, +10.44] | +1.22 [-1.67, +4.11] | +1.12 [-1.80, +4.04] |
| D+ at 0.25 minus D0 at 0.25 | +8.33 [+4.89, +11.89] | +1.56 [-1.56, +4.56] | +1.80 [-1.23, +4.83] |
| D+ at 0.25 minus D0 at 0.10 | +6.67 [+3.33, +10.00] | -1.56 [-5.22, +2.00] | -1.57 [-5.16, +2.02] |

The intervals are descriptive. We resampled starts 50,000 times within each dataset, keeping all seeds and conditions for a start together. The final row compares the two configurations selected separately on ordinary PushT. It changes both command access and weight.

These runs added 3,600 evaluations to 5,400 archived outcomes for plain CEM and both denoisers at 0.25. We used the same checkpoints, starting images, goals and opening candidate populations. See the [dated plan](analysis/anygoal28/src/PLAN.md) and [analysis script](analysis/verify_anygoal28.py).

## Three previously planned comparisons

| Planned contrast by 50 | pp | 95% CI | Adjusted 98.33% CI |
| --- | ---: | ---: | ---: |
| PushT, command gain without the copy minus gain with it | +1.61 | [-0.83, 4.00] | [-1.39, 4.56] |
| Cube, reassigned scores minus permuted commands | +4.44 | [1.00, 7.89] | [0.22, 8.78] |
| Cube, command gain at σ = 4 minus gain at σ = 0.25 | +5.78 | [3.11, 8.44] | [2.56, 9.11] |

These three contrasts were specified privately after the earlier Cube comparisons. The first uses a separate PushT cohort. The others reuse the 300 Cube starts outside the goal. The adjusted intervals control the familywise error rate at 5% by Bonferroni. Each bootstrap resampled 300 starts 50,000 times, keeping the three seeds and both PushT goals together. Intervals condition on the fitted networks. The 25-command and per-seed estimates are descriptive.

| Contrast | By 25, pp [95% CI] | By 50, 6101 | 6102 | 6103 |
| --- | ---: | ---: | ---: | ---: |
| PushT, command gain without the copy minus gain with it | +4.56 [1.94, 7.22] | +1.67 | +3.00 | +0.17 |
| Cube, reassigned scores minus permuted commands | +5.22 [1.67, 8.78] | +8.33 | +4.00 | +1.00 |
| Cube, command gain at σ = 4 minus gain at σ = 0.25 | +5.67 [3.00, 8.33] | +4.33 | +6.00 | +7.00 |


## Tests of the frozen verifier fits on 27 December

We evaluated the same 12 PushT fits, three for each input condition. The first experiment replayed the 300 paired starts of the original action intervention. The second used 300 windows each from two external PushT datasets previously evaluated in the companion study. The studies add 18,000 executions and 40 pilot trials. The repeat of a previously run control does not increase the number of independent starts.

The two command effects below were specified in advance in a private plan. Both compare the two networks that see the noisy change at weight 0.25, with the command-free success rate subtracted from the command-conditioned rate at 50 commands, in percentage points. Intervals use a Bonferroni correction across the two comparisons.

| Comparison | Effect [97.5% interval] |
| --- | ---: |
| Replay controller | +3.33 [-0.11, 6.89] |
| Equal mean across the two AnyGoal sets | +4.94 [2.33, 7.61] |

Each success count is out of 900. All three fits remain together within a sampled start. The last three columns use descriptive 95% intervals. The interaction subtracts the command gain with a copy from the gain without it.

| Sample | Plain | State | State and command | State and copy | All | Gain without copy | Gain with copy | Interaction |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Replay, demonstration | 777 | 812 | 820 | 811 | 806 | +0.89 [-1.56, 3.33] | -0.56 [-2.67, 1.56] | +1.44 [-1.44, 4.33] |
| Replay, controller | 694 | 637 | 693 | 676 | 706 | +6.22 [2.67, 9.78] | +3.33 [0.33, 6.44] | +2.89 [-1.11, 6.89] |
| Antigoal | 488 | 409 | 510 | 427 | 502 | +11.22 [7.33, 15.22] | +8.33 [4.89, 11.78] | +2.89 [-1.33, 7.11] |
| StackT | 444 | 365 | 401 | 398 | 412 | +4.00 [0.22, 7.78] | +1.56 [-1.44, 4.56] | +2.44 [-1.56, 6.44] |

| Success relative to plain CEM, points | State | State and command | State and copy | All |
| --- | ---: | ---: | ---: | ---: |
| Demonstration | +3.89 [1.22,6.67] | +4.78 [2.44,7.22] | +3.78 [1.22,6.33] | +3.22 [0.89,5.67] |
| Controller | -6.33 [-9.78,-2.78] | -0.11 [-3.11,2.89] | -2.00 [-5.00,1.00] | +1.33 [-1.56,4.22] |
| Antigoal | -8.78 [-12.89,-4.67] | +2.44 [-1.33,6.22] | -6.78 [-10.67,-2.89] | +1.56 [-2.11,5.22] |
| StackT | -8.78 [-12.56,-5.00] | -4.78 [-8.33,-1.22] | -5.11 [-8.78,-1.44] | -3.56 [-7.11,0.00] |

The allocation for these two studies and their pilots was 46.94 GPU-hours. The earlier matched denoiser used additional masking, a missing-command flag and a comparison loss. Plain CEM and the command-free denoiser reproduced all 1,800 archived plan hashes each. The command benefit on the replayed controller starts differed by +1.67 points [−0.44, 3.89] between the two training procedures. With the same four networks, the replayed controller effect was 4.78 points smaller than on the separate factorial sample (difference −4.78 [−9.11, −0.33]). These secondary intervals are descriptive. Across the external tasks the command-conditioned denoiser averaged −1.00 points [−3.56, 1.56] relative to plain search. Omitting three flagged StackT windows gave a mean command benefit of +5.06 [2.72, 7.40] points with equal weight on the two datasets. No new weights were fitted in these checks. See the [dated plan](analysis/transfer27/PLAN.md) and [recorded outcomes](analysis/data/transfer27/).

## First PushT comparison with the four verifier inputs

**Selection history.** The original exclusion rule left zero eligible parents. All 1,810 episodes in partition P3 had appeared in an earlier candidate study and its physical replay. An unrelated action proposer had also trained on P3. After verifier training began, we amended eligibility twice using identifiers, before constructing the new goals or running the evaluation. The first amendment admitted those historical exposures. A further check found that excluding repeated starts still left overlaps with earlier targets. No evaluation used that provisional list.

We finally excluded any parent whose fixed start or demonstration goal matched either endpoint of the earlier replay, along with the other recorded exclusions. This left 838 episodes. We selected the first 300 in the prespecified order, one offset per parent. Prior exposure to the episodes remains. The four verifiers trained on partition P1.

Each start supplied a demonstration goal 24 commands later and a controller goal reached in 16 commands. All demonstration goals and 295 of the 300 controller goals were initially unmet. An initially satisfied goal still required a hit after reset. Each verifier faced 1,800 trials, 600 per seed. The last three columns count successes by 50 for each seed. Comparisons with plain CEM refer to command 50.

| Method | By 25 | By 50 | vs plain by 50, pp [95% CI] | 6101 | 6102 | 6103 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Plain CEM | 1,153 | 1,451 (80.61%) | — | 493 | 476 | 482 |
| P0 | 1,100 | 1,435 (79.72%) | -0.89 [-2.94, 1.17] | 484 | 471 | 480 |
| P+ | 1,201 | 1,530 (85.00%) | +4.39 [2.50, 6.33] | 511 | 515 | 504 |
| D0 | 1,184 | 1,468 (81.56%) | +0.94 [-1.22, 3.17] | 489 | 484 | 495 |
| D+ | 1,203 | 1,534 (85.22%) | +4.61 [2.61, 6.67] | 506 | 510 | 518 |

### Results by goal

| PushT by 50 | Demo / 900 | vs plain, pp [95% CI] | Controller / 900 | vs plain, pp [95% CI] |
| --- | ---: | ---: | ---: | ---: |
| Plain CEM | 773 (85.89%) | — | 678 (75.33%) | — |
| P0 | 815 (90.56%) | +4.67 [2.00, 7.44] | 620 (68.89%) | -6.44 [-9.78, -3.11] |
| P+ | 819 (91.00%) | +5.11 [2.33, 7.89] | 711 (79.00%) | +3.67 [0.89, 6.44] |
| D0 | 821 (91.22%) | +5.33 [2.56, 8.11] | 647 (71.89%) | -3.44 [-6.89, -0.11] |
| D+ | 814 (90.44%) | +4.56 [1.89, 7.33] | 720 (80.00%) | +4.67 [1.89, 7.56] |

| Goals by 50 | P+ − P0, pp [95% CI] | Wins/losses | D+ − D0, pp [95% CI] | Wins/losses | Difference, pp [95% CI] |
| --- | ---: | ---: | ---: | ---: | ---: |
| Both | +5.28 [3.28, 7.28] | 170/75 | +3.67 [1.89, 5.50] | 131/65 | +1.61 [-0.83, 4.00] |
| Demo | +0.44 [-1.33, 2.22] | 31/27 | -0.78 [-2.56, 1.00] | 26/33 | +1.22 [-1.11, 3.44] |
| Controller | +10.11 [6.56, 13.67] | 139/48 | +8.11 [5.00, 11.33] | 105/32 | +2.00 [-2.44, 6.44] |

On controller goals D+ gained 8.11 pp over D0 and 4.67 pp over plain search. D0 itself trailed plain search. On demonstrations the 95% intervals for both command gains include zero. Wins/losses count trials solved only by the first or only by the second method.

**Exploratory paired contrast.** After inspecting these results, we compared controller and demonstration goals within each start. The command gain increased by 9.67 pp [5.78, 13.67] without the copy and by 8.89 pp [5.33, 12.56] with it. These are descriptive 95% intervals. The goal types also differ in generation horizon and movement.

By command 25 the pooled difference in command gains was +4.56 [1.94, 7.22] pp. At the planned 50-command endpoint it was +1.61 [-0.83, 4.00] pp. The earlier horizon is descriptive. There was no equivalence test for PushT.

## Cube controls on the 300 initially unmet starts

The original **Matched** verifier learned to handle missing commands. **Masked** uses that option. The newer **D+** never trained with command masking. Feeding it zeros in standardized coordinates supplies the mean command under the common action scaler, with no missing flag. The separately trained **D0** measures performance without access to commands throughout fitting and planning.

**Permuted** supplies another candidate's entire command sequence to the verifier, leaving the world model's commands intact. **Reassigned** starts from those same mismatched scores and randomly redistributes the 300 scalar values within each round. The shuffle preserves the values in that pool. Later candidate pools can diverge. We applied the control separately to each network.

All counts are out of 900 trials, 300 per seed. The last three columns give successes at 50 commands. The earlier outcomes for plain search, Matched, Masked, the original Permuted, D+ and D0 were reused.

| Method | By 25 | By 50 | vs plain by 50, pp [95% CI] | 6101 | 6102 | 6103 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Plain CEM | 464 | 473 (52.56%) | — | 161 | 155 | 157 |
| Original matched | 708 | 714 (79.33%) | +26.78 [22.67, 30.89] | 240 | 240 | 234 |
| Original masked | 704 | 711 (79.00%) | +26.44 [22.33, 30.56] | 238 | 233 | 240 |
| Original permuted | 392 | 409 (45.44%) | -7.11 [-10.67, -3.67] | 128 | 138 | 143 |
| Original reassigned | 439 | 449 (49.89%) | -2.67 [-5.44, 0.11] | 153 | 150 | 146 |
| D+ | 712 | 718 (79.78%) | +27.22 [23.00, 31.44] | 242 | 236 | 240 |
| D0 | 707 | 714 (79.33%) | +26.78 [22.78, 30.89] | 241 | 238 | 235 |
| D+ zeroed | 452 | 466 (51.78%) | -0.78 [-4.22, 2.67] | 155 | 149 | 162 |
| D+ permuted | 383 | 401 (44.56%) | -8.00 [-11.67, -4.44] | 133 | 124 | 144 |
| D+ reassigned | 399 | 409 (45.44%) | -7.11 [-9.89, -4.33] | 131 | 138 | 140 |

| Contrast | By 25, pp [95% CI] | By 50, pp [95% CI] | Wins/losses by 50 |
| --- | ---: | ---: | ---: |
| Original matched − permuted | +35.11 [31.00, 39.22] | +33.89 [29.67, 38.11] | 318/13 |
| Original reassigned − permuted | +5.22 [1.67, 8.78] | +4.44 [1.00, 7.89] | 127/87 |
| D+ − zeroed | +28.89 [24.44, 33.44] | +28.00 [23.44, 32.56] | 260/8 |
| D+ − permuted | +36.56 [32.33, 40.89] | +35.22 [30.89, 39.67] | 331/14 |
| D+ zeroed − permuted | +7.67 [3.67, 11.78] | +7.22 [3.11, 11.44] | 153/88 |
| D+ reassigned − permuted | +1.78 [-1.89, 5.44] | +0.89 [-2.89, 4.67] | 121/113 |
| D+ zeroed − D0 | -28.33 [-32.89, -23.89] | -27.56 [-32.11, -23.11] | 9/257 |

For the original network, random reassignment recovered 40 net successes relative to permuted commands. Its adjusted lower bound was only 0.22 pp. Both methods finished below plain search numerically. For D+ the exploratory reassignment comparison remained uncertain.

Zeroing commands at test time cost D+ 28.00 pp. Training without commands cost 0.44 pp at this common weight. A network can rely on the command input once trained even when a separate network performs similarly without it.

### One noise level per search

For each noise level we ran the full planner with D0 and with D+ on the same starts. We kept the fitted weights, penalty strength and eight noise draws for that level. The earlier pooled score used eight draws at each of three levels. Comparisons with the pooled score also change the number of draws. This experiment varies the score at planning time. It does not test retraining or the necessity of denoising.

| Method | By 25 | By 50 | vs plain by 50, pp [95% CI] | 6101 | 6102 | 6103 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| D0, σ = 0.25 | 720 | 729 (81.00%) | +28.44 [24.33, 32.67] | 243 | 241 | 245 |
| D+, σ = 0.25 | 711 | 717 (79.67%) | +27.11 [22.89, 31.33] | 242 | 234 | 241 |
| D0, σ = 1 | 722 | 735 (81.67%) | +29.11 [25.00, 33.33] | 246 | 246 | 243 |
| D+, σ = 1 | 708 | 716 (79.56%) | +27.00 [22.78, 31.22] | 241 | 239 | 236 |
| D0, σ = 4 | 666 | 673 (74.78%) | +22.22 [18.22, 26.33] | 227 | 222 | 224 |
| D+, σ = 4 | 708 | 713 (79.22%) | +26.67 [22.55, 30.89] | 239 | 233 | 241 |

| Contrast | By 25, pp [95% CI] | By 50, pp [95% CI] | Wins/losses by 50 |
| --- | ---: | ---: | ---: |
| D+ − D0, σ = 0.25 | -1.00 [-2.56, 0.56] | -1.33 [-2.89, 0.22] | 17/29 |
| D+ − D0, σ = 1 | -1.56 [-3.22, 0.00] | -2.11 [-3.78, -0.44] | 18/37 |
| D+ − D0, σ = 4 | +4.67 [2.22, 7.11] | +4.44 [2.00, 6.89] | 70/30 |

The command gain was 5.78 pp larger at σ = 4 than at σ = 0.25. Most of the change came from D0. It lost 56 net successes between the two levels, while D+ lost four. D0 solved more trials at σ = 1 than at either extreme. The high-minus-low contrast alone cannot establish a monotonic trend.

### Diagnostic checks after the earlier results

The table gives mean squared error for reconstructing the standardized change on validation pairs, averaged over the three fits. The same four input conditions apply. A lower reconstruction error need not increase the planner's success.

| Verifier | Pairs per level and seed | σ = 0.25 | σ = 1 | σ = 4 |
| --- | ---: | ---: | ---: | ---: |
| Cube P0 | 100,000 | 0.51668 | 0.51671 | 0.51670 |
| Cube P+ | 100,000 | 0.01239 | 0.01239 | 0.01239 |
| Cube D0 | 100,000 | 0.00909 | 0.02474 | 0.13291 |
| Cube D+ | 100,000 | 0.00746 | 0.00900 | 0.01252 |
| PushT P0 | 100,000 | 0.24454 | 0.24455 | 0.24455 |
| PushT P+ | 100,000 | 0.03090 | 0.03090 | 0.03090 |
| PushT D0 | 100,000 | 0.01608 | 0.03173 | 0.12032 |
| PushT D+ | 100,000 | 0.01541 | 0.02161 | 0.03395 |

The next table counts paired outcomes at command 50 for the pooled noise score. P+ predicts the change from the state and commands. D0 receives the noisy copy instead of the commands. Their 152 shared Cube failures differ from the 157 shared failures of the earlier Matched and Copy only. Shared failures alone do not establish a performance ceiling.

| Pair by 50 | Both won | First only | Second only | Both missed |
| --- | ---: | ---: | ---: | ---: |
| Cube, P+ vs D0 | 689 | 34 | 25 | 152 |
| Cube, D+ vs D0 | 686 | 32 | 28 | 154 |
| PushT both, P+ vs D0 | 1397 | 133 | 71 | 199 |
| PushT both, D+ vs D0 | 1403 | 131 | 65 | 201 |
| PushT demo, P+ vs D0 | 792 | 27 | 29 | 52 |
| PushT demo, D+ vs D0 | 788 | 26 | 33 | 53 |
| PushT controller, P+ vs D0 | 605 | 106 | 42 | 147 |
| PushT controller, D+ vs D0 | 615 | 105 | 32 | 148 |

## Four verifier inputs on Cube

The main four-way comparison used the same 300 initially unmet Cube starts as the controls above. With the penalty weight fixed at 0.25, giving the predictor the commands raised the number of successes from 476 to 723 when the proposed change was hidden. When a noisy copy of the proposed change was visible, supplying the commands raised the count from 714 to 718. The difference between those two improvements was **+27.00 percentage points** (paired 95% interval [22.44, 31.78]).

The experiment used a frozen LeWorldModel. It always received each plan's own commands. The four verifiers predicted the same standardized change, and every score compared the prediction with that candidate's change. Only the inputs differed. The **P** and **D** networks both saw the current state and noise level. Only **D** received a noisy copy of the proposed change. The suffix **+** denotes access to the five commands and **0** means that the command inputs were set to zero throughout training and planning. In all four conditions the action-presence flag stayed at zero. Within each of three seeds we matched initial parameters, batches and noise draws. All twelve networks minimized squared error for 100,000 updates with a batch size of 512.

### Primary comparison at the common weight

For each condition we counted successes across 300 starts and three seeds. Success means reaching the goal in the first 50 commands. The planner can replan once after command 25. Plain CEM uses the same search budget without a verifier.

| Verifier | Weight | By 25 / 900 | By 50 / 900 | vs plain at 50, pp [95% CI] |
| --- | ---: | ---: | ---: | ---: |
| Plain CEM | 0 | 464 (51.56%) | 473 (52.56%) | — |
| P+ | 0.25 | 714 (79.33%) | 723 (80.33%) | +27.78 [23.67, 32.00] |
| P0 | 0.25 | 473 (52.56%) | 476 (52.89%) | +0.33 [-3.11, 3.78] |
| D+ | 0.25 | 712 (79.11%) | 718 (79.78%) | +27.22 [23.00, 31.44] |
| D0 | 0.25 | 707 (78.56%) | 714 (79.33%) | +26.78 [22.78, 30.89] |

The primary contrast is (P+ − P0) − (D+ − D0). Here and below a difference is measured in percentage points (pp). Wins/losses count trials in which only the first or only the second method succeeded. The last two rows below measure the effect of seeing the noisy change with and without commands.

| Contrast by 50 | pp | 95% CI | Wins/losses |
| --- | ---: | ---: | ---: |
| P+ − P0 | +27.44 | [22.89, 32.11] | 256/9 |
| D+ − D0 | +0.44 | [-1.33, 2.22] | 32/28 |
| D+ − P+ | -0.56 | [-1.78, 0.56] | 17/22 |
| D0 − P0 | +26.44 | [22.00, 31.11] | 251/13 |

D0 improved on plain search by +26.78 [22.78, 30.89] pp. In a separate prespecified test the 90% interval for D+ − D0 was **[-1.00, 1.89] pp**, strictly inside the ±3 pp tolerance. That tolerance applies only to this pair at weight 0.25 on initially unmet Cube goals. The two verifiers disagreed on 60 trials. This result concerns the explicit command input. The world model's predicted change can itself reveal the command's effects.

### How we selected the starts

The original Cube results suggested this question. Forward and the tuned Direct predictor solved 754 and 641 of the original 900 trials, respectively, whereas Matched and Copy only solved 773 and 775. The older methods also differed in prediction targets, training or selected weights. We recorded the new design privately before fitting the four conditions and running the new comparison.

In the existing OGBench demonstrations we excluded whole parent episodes assigned to earlier planning, calibration, tuning and query work. The two eligible hash bands supplied 551 remaining episodes from P2, previously used for development, and 89 from P3, used for earlier studies. We took one offset per parent and set the target 24 commands later. Of 640 draws, 366 started more than 4 cm from the target. We evaluated the first 300 of those 366 in the fixed hash order. Each episode contributed at most one start. The original sample also included goals met at reset. The audit cannot rule out exposure during pretraining or preprocessing.

### Weight selection and sensitivity

We evaluated seed 6101 on the original 50 development starts, including goals met at reset. For each condition we chose the weight with the most successes by command 50 and broke ties in favor of the smaller weight. The zero column reuses plain CEM.

| Development hits / 50 | 0 | 0.005 | 0.04 | 0.07 | 0.1 | 0.25 | 0.5 | 1 | 2 | Selected |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P+ | 34 | 35 | 43 | 43 | 45 | 46 | 46 | 45 | 43 | 0.25 |
| P0 | 34 | 36 | 36 | 37 | 40 | 38 | 37 | 36 | 35 | 0.1 |
| D+ | 34 | 36 | 42 | 43 | 46 | 46 | 46 | 45 | 44 | 0.1 |
| D0 | 34 | 39 | 43 | 44 | 46 | 47 | 47 | 44 | 41 | 0.25 |

| Verifier | Weight | By 25 / 900 | By 50 / 900 | vs plain at 50, pp [95% CI] |
| --- | ---: | ---: | ---: | ---: |
| P+ selected | 0.25 | 714 (79.33%) | 723 (80.33%) | +27.78 [23.67, 32.00] |
| P0 selected | 0.1 | 474 (52.67%) | 483 (53.67%) | +1.11 [-2.00, 4.22] |
| D+ selected | 0.1 | 672 (74.67%) | 682 (75.78%) | +23.22 [19.56, 27.00] |
| D0 selected | 0.25 | 707 (78.56%) | 714 (79.33%) | +26.78 [22.78, 30.89] |

| Contrast by 50 | pp | 95% CI | Wins/losses |
| --- | ---: | ---: | ---: |
| P+ selected − P0 selected | +26.67 | [22.22, 31.11] | 251/11 |
| D+ selected − D0 selected | -3.56 | [-6.00, -1.22] | 26/58 |

The interaction remained positive after separate weight selection. The action contrast for D changed sign. D+ used 0.10 and D0 used 0.25. For D+ alone the lower weight changed success by -4.00 [-6.22, -1.89] pp. The selected comparison changes both inputs and weights, so the common-weight equivalence result cannot be carried over.

In the following table the two component effects use 0.25. The last two columns give their difference at the common and selected weights, respectively. All estimates except the first row's common-weight interaction are sensitivity checks. The subsets overlap.

| Sample | Starts | Command | P+ − P0 | D+ − D0 | Interaction, fixed [95% CI] | Interaction, selected [95% CI] |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 300 | 50 | +27.44 | +0.44 | +27.00 [22.44, 31.78] | +30.22 [24.78, 35.89] |
| First decision | 300 | 25 | +26.78 | +0.56 | +26.22 [21.67, 31.00] | +30.56 [25.11, 36.22] |
| P2 | 250 | 50 | +26.53 | +0.40 | +26.13 [21.20, 31.20] | +28.67 [22.80, 34.80] |
| P3 | 50 | 50 | +32.00 | +0.67 | +31.33 [19.33, 43.33] | +38.00 [24.00, 52.67] |
| 6101 | 300 | 50 | +29.33 | +0.33 | +29.00 [23.33, 35.00] | +35.33 [28.33, 42.33] |
| 6102 | 300 | 50 | +27.00 | -0.67 | +27.67 [22.00, 33.67] | +28.00 [21.67, 34.67] |
| 6103 | 300 | 50 | +26.00 | +1.67 | +24.33 [18.33, 30.33] | +27.33 [21.00, 34.00] |

### Earlier denoisers on these same 300 starts

We evaluated the original networks and interventions again at weight 0.25. Matched used random masking, a missing-command flag and a contrastive loss in training. At planning time it receives the intended commands. Masked hides them and Permuted substitutes another plan’s commands in the same trained network. Copy only uses the D0 recipe and seeds. We ran that configuration separately for these comparisons and for the four-way test. The success indicators agree on all 900 paired trials at both horizons, though four plan hashes differ. We count this as one set of evidence.

| Verifier | Weight | By 25 / 900 | By 50 / 900 | vs plain at 50, pp [95% CI] |
| --- | ---: | ---: | ---: | ---: |
| Matched | 0.25 | 708 (78.67%) | 714 (79.33%) | +26.78 [22.67, 30.89] |
| Masked | 0.25 | 704 (78.22%) | 711 (79.00%) | +26.44 [22.33, 30.56] |
| Permuted | 0.25 | 392 (43.56%) | 409 (45.44%) | -7.11 [-10.67, -3.67] |
| Copy only | 0.25 | 707 (78.56%) | 714 (79.33%) | +26.78 [22.78, 30.89] |

| Contrast by 50 | pp | 95% CI | Adjusted 98.33% | Wins/losses |
| --- | ---: | ---: | ---: | ---: |
| Matched − Masked | +0.33 | [-1.44, 2.11] | [-1.89, 2.56] | 34/31 |
| Matched − Permuted | +33.89 | [29.67, 38.11] | [28.78, 39.11] | 318/13 |
| Matched − Copy only | 0.00 | [-1.67, 1.67] | [-2.00, 2.00] | 29/29 |
| Masked − Permuted | +33.56 | [29.22, 38.00] | — | 319/17 |

The first three rows form the prespecified secondary family with Bonferroni-adjusted intervals. Matched and Copy only each solved 714 trials and each alone solved 29. Giving the wrong commands cost considerably more than withholding them. The latest controls above add the randomized-score comparison to these same starts.

The next table gives descriptive estimates in percentage points with 95% intervals. Each result column subtracts the named method from Matched.

| Matched minus | Command | Masked | Permuted | Copy only | Plain |
| --- | ---: | ---: | ---: | ---: | ---: |
| All | 50 | +0.33 [-1.44, 2.11] | +33.89 [29.67, 38.11] | 0.00 [-1.67, 1.67] | +26.78 [22.67, 30.89] |
| First decision | 25 | +0.44 [-1.33, 2.22] | +35.11 [31.00, 39.22] | +0.11 [-1.56, 1.78] | +27.11 [23.00, 31.22] |
| P2 | 50 | +0.53 [-1.33, 2.40] | +33.47 [28.80, 38.13] | +0.13 [-1.73, 2.00] | +25.87 [21.47, 30.40] |
| P3 | 50 | -0.67 [-6.67, 4.67] | +36.00 [26.67, 46.00] | -0.67 [-4.00, 2.67] | +31.33 [21.33, 42.00] |
| 6101 | 50 | +0.67 [-2.33, 3.67] | +37.33 [31.67, 43.00] | -0.33 [-3.33, 2.67] | +26.33 [21.00, 31.67] |
| 6102 | 50 | +2.33 [-0.67, 5.33] | +34.00 [28.33, 39.67] | +0.67 [-2.00, 3.33] | +28.33 [23.00, 33.67] |
| 6103 | 50 | -2.00 [-5.00, 1.00] | +30.33 [24.67, 36.00] | -0.33 [-3.33, 2.33] | +25.67 [20.67, 31.00] |

### Inference and record checks

We averaged the three paired seed differences within each parent before resampling 300 whole parents 50,000 times (NumPy PCG64, seed 20261226). Intervals condition on the trained networks and weights. The primary interaction interval was calculated directly from paired differences. All 900 start–seed groups shared the same initial candidate set, opening costs and rendered frame bank across conditions. The archive has 11,700 evaluation rows. Of those, 1,800 reuse results at 0.25 for D0 and P+ in the separately selected comparison. The remaining 9,900 are distinct executions.

## How to read the earlier studies

The earlier interventions use the same definitions of Matched, Masked, Permuted and Copy only. **Direct** predicts the change from the current state without seeing the command or a noisy copy of the proposed change.

Matched minus Masked measures the benefit of supplying the planned command to that network. Matched minus Permuted measures the cost of substituting a different command. Subtracting the first contrast from the second yields Masked minus Permuted. The latter is a descriptive comparison.

Success means reaching the goal at any command from 1 to 50. Meeting it at reset alone does not count. CEM evaluates 300 candidates per round including the mean, selects 30 and runs 30 rounds. It executes up to 25 commands and replans once on a miss. PushT uses a demonstration goal 24 commands ahead and a goal attained by a random controller after 16 commands. Both start from the same state.

Unless marked otherwise, three seeds (6101–6103) are paired within each start. Each earlier planned family uses three Bonferroni-adjusted 98.33% percentile intervals. Other intervals in the earlier studies are descriptive 95%. The bootstrap uses 50,000 resamples of starts, retaining all seeds and both goals together. Intervals condition on these fits, checkpoints and weights. Differences are percentage points (pp).

## Initial LeWorldModel screen

Earlier experiments used a different design. With both weights at 0.07, noise prediction trailed the ACID reconstruction by 3.24 points with three noise levels and 2.74 with one. In August, an exploratory three-task comparison used a conditional versus unconditional score as the primary method. It scored 79.78% against 84.89% for ACID and passed only two of five criteria for continuing development. We stopped that line of development. The secondary change-reconstruction score reached 80.67% at weight 0.005, while ACID used 0.07. The later studies address different questions and leave the August decision unchanged.

The initial 300 starts per task give 900 trials per method and goal. The mean gives each task equal weight after averaging PushT goals. A dagger marks a weight of zero and reuse of the plain result. Shuffled training breaks the command pairing during fitting and uses the intended commands during planning. This differs from permuting commands during search.

| Penalty | PushT demo | PushT controller | Reacher | Cube | Task mean |
| --- | ---: | ---: | ---: | ---: | ---: |
| Plain CEM | 86.22 | 77.44 | 80.00 | 72.67 | 78.17 |
| ACID | 86.22† | 77.44† | 82.89 | 78.89 | 81.20 |
| Round trip | 91.89 | 82.11 | 80.00† | 81.33 | 82.78 |
| Forward | 91.33 | 82.22 | 80.00† | 83.78 | 83.52 |
| Noise prediction | 88.22 | 79.22 | 80.00† | 83.89 | 82.54 |
| Matched | 90.56 | 80.44 | 80.00† | 85.89 | 83.80 |
| Shuffled training | 90.67 | 79.00 | 80.00† | 85.89 | 83.57 |
| Action RMS | 86.22† | 77.44† | 85.67 | 74.11 | 80.54 |

| Task mean, first minus second | pp | 98.33% CI |
| --- | ---: | ---: |
| Matched − ACID | +2.59 | [0.67, 4.52] |
| Matched − Forward | +0.28 | [-0.67, 1.26] |
| ACID − Action RMS | +0.67 | [-1.11, 2.52] |

Cube action identification fell from 99.92% to 50.11% with shuffled training. Both networks solved 773 of 900 trials. Each solved 21 that the other missed. This observation motivated the input intervention. On Reacher the selected denoiser weight was zero, so it could not test the action input.

## Earlier LeWorldModel intervention on PushT and the original Cube cohorts

PushT uses 300 further starts, separate from the screen. Cube reuses the 300 original starts and reports 31 further starts separately. The original Cube results prompted the study. Only 14 of the 31 further starts were initially outside the goal. The matched, masked, permuted, refitted and randomized conditions use weight 0.25. Direct 0.07 is the separately selected Cube comparison.

### Successes by command 50

| Condition | PushT / 1,800 | Demo / 900 | Controller / 900 | Cube / 900 | Extra Cube / 93 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Plain CEM | 1471 (81.72%) | 777 (86.33%) | 694 (77.11%) | 654 (72.67%) | 79 (84.95%) |
| Matched | 1507 (83.72%) | 816 (90.67%) | 691 (76.78%) | 773 (85.89%) | 83 (89.25%) |
| Masked | 1480 (82.22%) | 804 (89.33%) | 676 (75.11%) | 772 (85.78%) | 82 (88.17%) |
| Permuted | 1435 (79.72%) | 759 (84.33%) | 676 (75.11%) | 624 (69.33%) | 76 (81.72%) |
| Copy only | 1487 (82.61%) | 811 (90.11%) | 676 (75.11%) | 775 (86.11%) | 84 (90.32%) |
| Randomized scores | 1466 (81.44%) | 771 (85.67%) | 695 (77.22%) | 636 (70.67%) | 77 (82.80%) |
| Direct 0.25 | 1434 (79.67%) | 801 (89.00%) | 633 (70.33%) | 638 (70.89%) | 81 (87.10%) |
| Direct 0.07 | — | — | — | 641 (71.22%) | 81 (87.10%) |

### Successes by command 25

| Condition | PushT / 1,800 | Demo / 900 | Controller / 900 | Cube / 900 | Extra Cube / 93 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Plain CEM | 1218 | 673 | 545 | 647 | 79 |
| Matched | 1210 | 688 | 522 | 761 | 83 |
| Masked | 1187 | 681 | 506 | 757 | 82 |
| Permuted | 1148 | 640 | 508 | 608 | 76 |
| Copy only | 1213 | 692 | 521 | 762 | 84 |
| Randomized scores | 1196 | 658 | 538 | 632 | 77 |
| Direct 0.25 | 1174 | 703 | 471 | 630 | 81 |
| Direct 0.07 | — | — | — | 633 | 81 |

### Earlier PushT intervention by command 50

| Earlier PushT intervention | pp | Adjusted 98.33% | Descriptive 95% | Wins/losses | 6101 | 6102 | 6103 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Matched − Masked | +1.50 | [-0.56, 3.56] | [-0.17, 3.17] | 109/82 | +4.67 | -1.00 | +0.83 |
| Matched − Permuted | +4.00 | [1.44, 6.61] | [1.89, 6.11] | 161/89 | +6.17 | +3.83 | +2.00 |
| Matched − Copy only | +1.11 | [-0.94, 3.22] | [-0.61, 2.83] | 102/82 | +4.17 | -0.83 | 0.00 |
| Matched − Plain CEM | +2.00 | — | [0.00, 4.00] | 135/99 | +4.00 | +1.67 | +0.33 |
| Masked − Permuted | +2.50 | — | [0.50, 4.56] | 150/105 | +1.50 | +4.83 | +1.17 |
| Copy only − Direct 0.25 | +2.94 | — | [0.94, 4.94] | 134/81 | +1.50 | +5.33 | +2.00 |

The first three rows form the planned family. Only the Matched versus Permuted interval excludes zero after adjustment. The intervals for the other two cover zero and extend beyond the observed two-point gain over plain search. There was no equivalence margin. All 45 net wins for Masked over Permuted came from demonstration goals. The three equal controller counts of 676 hide disagreement on 201 trials.

Seed 6101 was used for weight selection on separate development starts. Matched minus Plain was +4.00 pp for this seed and +1.00 [−1.17, 3.17] over the other two. For 6102 and 6103 alone, Matched minus Masked averaged −0.08 pp and Matched minus Copy only averaged −0.42 pp. Excluding seed 6101 leaves a +2.92 pp Matched minus Permuted difference with a 98.33% interval of [−0.08, 5.92]. These exploratory restrictions change both network and planning randomness. They do not identify a tuning effect.

### Cube starts initially outside the goal

| Condition | Original 169 starts | Extra 14 starts |
| --- | ---: | ---: |
| Plain CEM | 261/507 (51.48%) | 28/42 (66.67%) |
| Matched | 380/507 (74.95%) | 32/42 (76.19%) |
| Masked | 379/507 (74.75%) | 31/42 (73.81%) |
| Permuted | 234/507 (46.15%) | 25/42 (59.52%) |
| Copy only | 382/507 (75.35%) | 33/42 (78.57%) |
| Randomized scores | 244/507 (48.13%) | 27/42 (64.29%) |
| Direct 0.25 | 245/507 (48.32%) | 30/42 (71.43%) |
| Direct 0.07 | 248/507 (48.92%) | 30/42 (71.43%) |

On original Cube, Masked minus Permuted was +16.44 pp [12.89, 20.11]. Copy only minus plain was +13.44 [10.11, 16.89] over all 300 original starts and +5.38 [−2.15, 15.05] on the additional 31. The 131 originally satisfied starts contributed 393 trials per condition. Permuted reached the goal again in 390 of them.

## Earlier randomized penalties on PushT and the original Cube cohorts

This exploratory follow-up adds 2,793 executions. Every round first computes the penalties for mismatched commands. A second, independent permutation then reassigns those 300 scalar values uniformly among the plans, allowing chance fixed points. This preserves the distribution in that candidate pool. Subsequent pools can differ. The opening mismatched penalties were checked against the earlier Permuted run. The older fixed-pool diagnostic reassigns matched scores without rerunning the planner.

| Randomized − Permuted | 25 pp | 95% CI | 50 pp | 95% CI | Wins/losses at 50 |
| --- | ---: | ---: | ---: | ---: | ---: |
| PushT both | +2.67 | [0.67, 4.72] | +1.72 | [-0.28, 3.72] | 129/98 |
| PushT demo | +2.00 | [-0.67, 4.67] | +1.33 | [-0.78, 3.44] | 50/38 |
| PushT controller | +3.33 | [0.22, 6.44] | +2.11 | [-1.11, 5.33] | 79/60 |
| Original Cube | +2.67 | [0.00, 5.44] | +1.33 | [-1.44, 4.11] | 71/59 |
| Extra Cube | +1.08 | [-4.30, 7.53] | +1.08 | [-4.30, 7.53] | 7/6 |

At 25 commands the estimated difference is +2.67 pp for both PushT and original Cube. The descriptive interval for Cube reaches zero. At the specified 50-command endpoint, each interval for these earlier samples includes zero. The extra cost of incorrect pairing remains uncertain on those samples. Similar totals do not establish equivalence. On original Cube the advantages over random scoring were +15.22 pp [11.67, 18.89] for Matched and +15.44 pp [12.00, 19.00] for Copy only. Both comparisons change how scores are computed and assigned. They do not decompose the loss under permutation.

## Separate tuning of Direct on the earlier Cube cohorts

A nine-weight sweep on 50 development starts used seed 6101. Zero reuses plain CEM. The smallest weight among the tied maxima was selected before the 993 evaluation trials.

| Weight | 0 | 0.005 | 0.04 | 0.07 | 0.1 | 0.25 | 0.5 | 1 | 2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Hits / 50 | 34 | 37 | 36 | 38 | 37 | 38 | 35 | 38 | 33 |

| Cube | Trials | Copy only | Tuned Direct | Copy only − Direct pp | 95% CI | Wins/losses |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original Cube | 900 | 775 | 641 | +14.89 | [11.44, 18.56] | 143/9 |
| Original Cube, unmet | 507 | 382 | 248 | +26.43 | [20.71, 32.35] | 143/9 |
| Extra Cube | 93 | 84 | 81 | +3.23 | [-2.15, 10.75] | 4/1 |
| Extra Cube, unmet | 42 | 33 | 30 | +7.14 | [-4.76, 23.81] | 4/1 |

The selected weight was 0.07. It gained three net successes over 0.25 on original Cube. The two Direct weights both solved 81 of 93 additional trials, but lost different trials to the copy-only denoiser. The original 0.25 contrast was +3.23 [0.00, 9.68]. The separately selected 0.07 contrast is +3.23 [−2.15, 10.75]. Both cohorts were examined before the sweep. The denoiser retains 0.25 from the matched network. Direct on PushT was evaluated at 0.25 only.

## Visual DINO-WM

The earlier screen reused 50 initial PushT starts and seed 6101. Matched and plain each solved 76 of 100 trials. The DINO-WM intervention used the remaining 86 starts, disjoint from both previous sets of 300, with two goals, three seeds and five methods. These 2,580 trials are pooled within start for inference. We used the visual checkpoint with zeroed proprioception and kept the full patch cost. Only the verifier uses the 192-dimensional projection. Its weight remained 0.07. All 3,283 decisions passed the native-cost check on the opening pool.

| DINO-WM | Demo / 258 | Controller / 258 | Both by 25 / 516 | Both by 50 / 516 | By 50 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Matched | 188 | 218 | 378 | 406 | 78.68% |
| Masked | 191 | 214 | 376 | 405 | 78.49% |
| Permuted | 188 | 215 | 373 | 403 | 78.10% |
| Copy only | 190 | 212 | 372 | 402 | 77.91% |
| Plain CEM | 192 | 219 | 378 | 411 | 79.65% |

| Matched minus | pp | Adjusted 98.33% | Descriptive 95% | Wins/losses | 6101 | 6102 | 6103 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Masked | +0.19 | [-1.74, 2.13] | [-1.36, 1.74] | 10/9 | +1.16 | 0.00 | -0.58 |
| Permuted | +0.58 | [-0.97, 2.13] | [-0.58, 1.94] | 10/7 | +3.49 | +0.58 | -2.33 |
| Copy only | +0.78 | [-0.97, 2.71] | [-0.78, 2.33] | 12/8 | +3.49 | -0.58 | -0.58 |
| Plain CEM | -0.97 | — | [-2.13, 0.19] | 8/13 | +1.16 | 0.00 | -4.07 |

The three adjusted intervals all include zero. Masked minus Permuted was +0.39 pp [−1.36, 2.13] descriptively. The matched verifier had no clear advantage over plain CEM. These starts and features differ from the LeWorldModel intervention. The difference between studies cannot be attributed to architecture alone.

### Validation and selection in the matched condition

We compared the reconstruction error with the recorded action and with a reassigned action on the same corrupted transition. Ties count as errors. Each noise level uses the same 100,000 validation transitions. Entries give the number of times the recorded action had lower error. The last column averages the three fractions.

| Seed | 0.25 | 1.0 | 4.0 | Action identification |
| --- | ---: | ---: | ---: | ---: |
| 6101 | 96,183 | 97,766 | 97,409 | 97.12% |
| 6102 | 95,869 | 97,778 | 97,442 | 97.03% |
| 6103 | 95,892 | 97,755 | 97,442 | 97.03% |

For each of 516 first decisions and 138 second decisions we examined four saved rounds. Within each pool of 300 candidates, we compared the 30 chosen using the matched penalty with the 30 preferred by goal cost alone.

| CEM round | Decisions | Sets changed | Total plans displaced | Mean displaced / 30 |
| --- | ---: | ---: | ---: | ---: |
| 1 | 654 | 547 | 1,108 | 1.69 |
| 10 | 654 | 589 | 1,480 | 2.26 |
| 20 | 654 | 634 | 1,893 | 2.89 |
| 30 | 654 | 641 | 2,341 | 3.58 |

The penalty changed at least one selection in 2,411 of the 2,616 sampled rounds. These are comparisons within a round of the matched search. Separate plain runs can visit different pools. The final binary outcomes of Matched differed from Masked, Permuted, Copy only and Plain in 19, 17, 20 and 21 trials respectively.

## Compute and provenance

The [scripted goals and state reconstruction study](followups/goal-state/RESULTS.md#compute) used 30.34 GPU-hours and the [three additional Cube runs](followups/cube-comparisons/compute.csv) used 7.38. These add 37.72 GPU-hours to the earlier campaigns.

The reported campaigns used **about 450 GPU-hours** through 29 December. The total through 27 December was about 438 hours, including 46.94 for the first transfer tests and 29.07 for Cube-Diagonal and PushT weight selection. The final Antigoal and StackT runs added 42,452 GPU-seconds (11.7922 GPU-hours) across 72 RTX A5000 allocations. The CPU-only collection job is excluded.

The 26 December studies added **18,000 evaluation trials**. PushT used 300 starts × 2 goals × 3 seeds × 5 conditions. Cube used 300 starts × 3 seeds × 10 new conditions. The 8,100 historical Cube rows in the joint analysis are excluded from this total. Development pilots added 20 PushT and 26 Cube trials.

The additional GPU allocations totaled **48.88 GPU-hours**. The ledger counts each allocation once, including training and pilots. The 8 CPU-only allocations are excluded.

| GPU jobs on 26 December | Allocations | GPU seconds | GPU-hours |
| --- | ---: | ---: | ---: |
| ic-pilot | 4 | 350 | 0.097 |
| ic-test | 180 | 92,663 | 25.740 |
| iv-fit | 12 | 8,941 | 2.484 |
| iv-pilot | 2 | 179 | 0.050 |
| iv-smoke | 4 | 72 | 0.020 |
| iv-test | 180 | 73,746 | 20.485 |
| Total | 382 | 175,951 | 48.875 |

Through 26 December the approximate cost was **362 GPU-hours**. The initial comparison, original action intervention and Direct experiment used approximately 116.9, 31.0 and 6.6 GPU-hours respectively. The subsequent three checks and the four-input Cube experiment brought the total to about 313 before the 26 December runs. These figures exclude world model pretraining, earlier verifier fitting and historical candidate executions.

The earlier four-input Cube experiment used **39.07 GPU-hours** on Prometheus. The ledger sums allocation seconds once per GPU job, excluding CPU-only jobs. The 234 test jobs include 36 jobs that registered already computed results. The 198 remaining jobs each ran 50 trials. The 32 grid jobs ran 1,600 development trials.

| Stage | GPU allocations | Seconds |
| --- | ---: | ---: |
| vf-fit | 12 | 8,745 |
| vf-frames | 18 | 2,881 |
| vf-grid | 32 | 17,229 |
| vf-pilot | 2 | 205 |
| vf-test | 234 | 111,532 |
| vt-fcsmoke | 4 | 66 |
| Total | 302 | 140,658 |

The previous three follow-ups added 6,366 evaluation trials. Their allocation totals also include training, 400 development trials and 19 technical checks. The table excludes the new Cube experiment.

| Study | New evaluation trials | Allocated GPU-hours including training and checks |
| --- | ---: | ---: |
| Tuned Direct | 993 | 3.34 |
| Randomized scores | 2,793 | 7.60 |
| Visual DINO-WM | 2,580 | 108.58 |
| Total | 6,366 | 119.52 |

First-decision timings below describe the original Cube runs on RTX A5000 GPUs. Each row covers 900 decisions, excluding simulator execution. Individual trials can require a second decision.

| First solve on Cube | Weight | Median seconds | Q1 | Q3 |
| --- | ---: | ---: | ---: | ---: |
| Plain CEM | 0.0 | 3.843 | 3.747 | 4.050 |
| ACID | 0.5 | 4.105 | 3.967 | 4.357 |
| Round trip | 0.25 | 4.085 | 3.878 | 4.257 |
| Forward | 0.1 | 3.853 | 3.777 | 3.967 |
| Noise prediction | 0.1 | 4.052 | 3.928 | 4.262 |
| Action RMS | 0.25 | 4.110 | 3.822 | 4.280 |
| Matched | 0.25 | 6.102 | 5.844 | 6.269 |
| Shuffled training | 0.25 | 6.004 | 5.786 | 6.250 |
| Masked | 0.25 | 6.041 | 5.872 | 6.302 |
| Permuted | 0.25 | 5.877 | 5.797 | 6.124 |
| Copy only | 0.25 | 6.053 | 5.845 | 6.270 |
| Direct 0.25 | 0.25 | 4.010 | 3.813 | 4.457 |

On the original Cube sample, Forward solved 754 of 900 trials and Matched solved 773. Their first-decision medians were 3.853 s and 6.102 s. Ratios use unrounded medians. Copy only took 1.57 times as long as Plain on this measure.

The results above summarize paired outcome tables, development records and timing logs. The original screen used bootstrap seed 20261224, the first LeWorldModel intervention 20261225 and the next studies 20261226. The Cube-Diagonal and PushT tuning checks used 20261227. The final Antigoal and StackT analysis used 20261228. Run `python verify.py` from the directory containing this file to check the estimates from the archived data.
