# Diffusion proposals for world-model planning

**Christoforos Kontzias · University of Cyprus**

## How Goals and Planners Shape World Model Rankings

[Download the analysis ZIP](https://github.com/ckontz01/diffusion-world-model-planning-thesis/releases/download/v1.7.0-p1r1-20261220/world-model-rankings-v1.7.0.zip) · [Study guide](https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/v1.7.0-p1r1-20261220/docs/p1r1/analysis-supplement) · [Trial records](https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/v1.7.0-p1r1-20261220/docs/p1r1/analysis-supplement/followup/data) · [Paired estimates](https://github.com/ckontz01/diffusion-world-model-planning-thesis/blob/v1.7.0-p1r1-20261220/docs/p1r1/analysis-supplement/followup/estimates.csv) · [Earlier comparisons](https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/v1.7.0-p1r1-20261220/docs/p1r1/analysis-supplement/rankings)

Which world model should a planner use when its goals change? On PushT and Reacher, the answer depends in part on how the planner searches. We compare three search procedures at 9,000 evaluations per decision, changing the goal at each of 400 paired starts per task.

The PushT result below uses the visual DINO-WM checkpoint of Oberweger et al. Under the cross-entropy method (CEM), Le-WM led on demonstrations and DINO-WM led on controller goals in two cohorts. With shared diffusion proposals, DINO-WM led on both goal sets in the second cohort.

[![PushT model gaps for visual DINO-WM minus Le-WM. The goal shift was 17.50 and 19.08 points with CEM. On the second cohort it was 3.67 with continued sampling and 5.25 with refinement.](docs/p1r1/figures/pusht-rankings.svg)](https://github.com/ckontz01/diffusion-world-model-planning-thesis/blob/v1.7.0-p1r1-20261220/docs/p1r1/analysis-supplement/rankings/results/paired-comparisons.csv)

With the [DINO-WM checkpoint released by Zhou et al.](https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/v1.7.0-p1r1-20261220/docs/p1r1/analysis-supplement/followup#pusht), CEM favored DINO-WM on both goal sets. Removing just the pusher term from the plan score restored the reversal. The model still received the pusher's position and velocity.

On [Reacher](https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/v1.7.0-p1r1-20261220/docs/p1r1/analysis-supplement/followup#reacher), changing the planner altered the goal shift by about ten percentage points. The winner on held-torque goals remained uncertain. In a separate [Le-WM planner comparison](https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/v1.7.0-p1r1-20261220/docs/p1r1/analysis-supplement/rankings), continued sampling and refinement traded places on the first PushT cohort. That planner reversal did not replicate.

### Reproduce the results

Extract the [standalone ZIP](https://github.com/ckontz01/diffusion-world-model-planning-thesis/releases/download/v1.7.0-p1r1-20261220/world-model-rankings-v1.7.0.zip). From the folder containing `verify.py`, use a fresh 64-bit Python 3.10 virtual environment and run the following commands.

```sh
python -m pip install -r requirements.txt
python verify.py
```

The [versioned analysis](https://github.com/ckontz01/diffusion-world-model-planning-thesis/releases/tag/v1.7.0-p1r1-20261220) recomputes estimates, intervals, replay statistics and compute totals on a CPU from recorded trials. To use a Git checkout, select `v1.7.0-p1r1-20261220` and run the commands from `docs/p1r1/analysis-supplement`. Simulator runs and training require separate code, datasets and weights.

### Thesis code and earlier studies

This repository studies how a learned policy proposes action sequences and a frozen world model ranks them. The original experiments compare diffusion, Gaussian and mixture proposals on PushT, Reacher and Cube. The [branch index](#branches) links the individual studies. The [previous analysis tag](https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/v1.5.1-p1r1-20261214/docs/p1r1/analysis-supplement) remains available.

The original software and documentation are available under the [MIT License](LICENSE). See the [third-party notices](THIRD_PARTY_NOTICES.md) and [asset register](https://github.com/ckontz01/diffusion-world-model-planning-thesis/blob/v1.6.0-p1r1-20261217/docs/p1r1/analysis-supplement/original/ASSETS.md) for source versions, hashes and upstream terms.

## P1R1 studies (October–December 2026)

Code is in [`p1r1/`](p1r1/). Protocols and outcomes are in [`docs/p1r1/`](docs/p1r1/). The core October studies and E6 retraining hypotheses followed dated, versioned protocols (E6 design and Amendments 1–3 committed Oct 25–31 at `798c1a6`, `ba9531e`, `aea43c0`, and `f592865`). The December 2026 matched-budget K=300, corrected/shifted PRISM, realized-terminal-latent replay, and common-action-bound experiments are follow-up studies for which prospective registration is not claimed. Reanalyses of existing records are identified as post-hoc. Every study uses clean initialization: each episode starts in a fresh environment set directly to the recorded physical state.

| Study | Question | Episodes | Result |
|---|---|---:|---|
| [P1R1 confirmation](docs/p1r1/P1R1-PROTOCOL.md) | Which part of a learned proposer matters, on 400 new held-out starts per task | 43,200 | Learned proposals ranked once beat iterative CEM by 8 to 15 points while evaluating 30 times fewer candidates. Ranking a few samples adds 2 to 5 points. A Gaussian sampled at temperature 0.25 does at least as well as diffusion (diffusion minus Gaussian −1.1 points, 95% CI [−2.3, 0.0]). |
| [P1R1-REFINE](docs/p1r1/P1R1-REFINE-PROTOCOL.md) | Does CEM refinement of a learned first population help, as in SAGE | 14,400 | No. Refinement changes success by −1.4 to +0.7 points while halving the world model's predicted cost, and takes 3.9 s per decision instead of 0.18 s. |
| Per-instance check | Do the three trained instances agree | – | Every primary contrast has the same sign in each trained instance. |
| [P1R1-OOD](docs/p1r1/P1R1-OOD-PROTOCOL.md) | PushT goals reached by a different controller | 14,400 | Every planner loses 28 to 45 points. Diffusion only ties CEM, ranking adds 10.3 points, and diffusion beats the sharpened Gaussian by 5.6. |
| [P1R1-RENDER](docs/p1r1/P1R1-RENDER-PROTOCOL.md) | Does the source of the goal image explain part of the unfamiliar-goal change | 4,800 | Rendered goals on the familiar starts cost 0.6 to 5.3 points, at most a fifth of the unfamiliar-goal loss, and leave the contrasts at their familiar values (diffusion minus CEM +11.1, ranking +6.2, diffusion minus tuned Gaussian −1.1). The changed conclusions come from the goals, not from the goal image. |
| [P1R1-OOD-REACHER](docs/p1r1/P1R1-OOD-REACHER-PROTOCOL.md) | Do the PushT changes appear on Reacher goals reached by a random controller | 14,400 | No. These goals are easier for every method (+6 to +16 points), and the contrasts stay near their familiar values; only the tuned Gaussian's 4.3-point lead over diffusion disappears, with every learned proposer at 89 to 99%. Whether familiar-goal benchmarks mislead depends on the task. |
| [P1R1-GOALPROP](docs/p1r1/P1R1-GOALPROP-PROTOCOL.md) | Which property of the unfamiliar PushT goals changes the conclusions: who produced the goal, its distance, or the start | 13,200 | Who produced the goal. Goals that the unfamiliar cohort's random controller reaches from the familiar starts, at the same distance, reproduce all four changes (diffusion minus CEM −16.7, ranking +14.3, diffusion minus tuned Gaussian +11.4, sharpening −11.0, all significant after Holm). Distance changes nothing significantly, and random starts weaken the changes. |
| [P1R1-OUTLINE](docs/p1r1/P1R1-OUTLINE-PROTOCOL.md) | Do the confirmation results change when the PushT renders draw the target outline where the training frames show it | 15,000 | Every arm's PushT success rises by 2.7 to 7.4 points, and none of the four equal-task readings changes. On PushT the learned proposers at K=300 come within a point of each other (diffusion minus Gaussian +0.7, minus mixture +0.3), ranking adds 3.1 points instead of 5.1, and diffusion still leads CEM by 8.9. A rerun with the original renderer reproduced all 600 control episodes exactly. |
| [P1R1-OUTLINE-OOD](docs/p1r1/P1R1-OUTLINE-OOD-PROTOCOL.md) | Do the unfamiliar-goal changes hold when every image is rendered like the training frames | 8,700 | Yes, and they grow. All four primary readings are unchanged, and every shift from familiar goals keeps its sign and gets larger: diffusion minus CEM −11.2 (was −8.4), ranking +9.8 (was +5.3), diffusion minus tuned Gaussian +10.4 (was +4.7), sharpening −6.4 (was −5.8). Every arm still loses 22 to 44 points on unfamiliar goals. A rerun with the original renderer reproduced all 300 control episodes exactly. |
| [P1R1-OUTLINE-GOALPROP](docs/p1r1/P1R1-OUTLINE-GOALPROP-PROTOCOL.md) | Does the goal-property decomposition hold with the corrected renderer | 18,250 | Yes for motion and distance. The motion step again changes all four contrasts significantly in the same directions (−15.8, +20.9, +12.8, −11.0), and the distance step none. At the start step, ranking instead of sharpening now moves back significantly, so 10 of the 12 readings match. With the corrected renderer the goal-image source no longer matters (within 1.1 points). |
| [P1R1-GOALPROP-PUSH](docs/p1r1/P1R1-GOALPROP-PUSH-PROTOCOL.md) | Do purposeful but undemonstrated pushes change the conclusions too, or only random ones | 6,000 | Purposeful ones do too. A scripted pusher that pushes the T toward random places, at matched distance, changes all four contrasts the same way as the random controller (diffusion minus CEM −12.5, ranking +20.3, diffusion minus tuned Gaussian +13.7, sharpening −9.7, all significant after Holm), and no contrast differs significantly between the two controllers. What the demonstrations lack, not randomness, carries the changes. |
| [P1R1-OUTLINE-D3](docs/p1r1/P1R1-OUTLINE-D3-PROTOCOL.md) | How much of the main cohort's clean-initialization PushT drop comes from the target outline | 2,400 | Most of it. Drawing the outline where the dataset does recovers 4.1 of diffusion's 6.2 points (66%) and 4.1 of the Gaussian's 4.9 (83%). Diffusion stays 2.1 points below the native evaluator (95% CI [−3.4, −0.8]); the Gaussian's remaining 0.8 points are within noise. |
| [P1R1-E2](docs/p1r1/P1R1-E2-PROTOCOL.md) (planned extension E2) | Does diffusion guidance act like a temperature | 14,400 | No; the decision fixed in advance is "not supported". Sharpening the Gaussian helps on familiar goals (+3.5 points) and hurts on goals from the random controller (−10.8), but weakening diffusion's guidance from 1.5 to 0.5 costs it 13.0 points on those goals and 1.3 (not significant) on familiar ones. The guidance weight used in every other study, 1.5, is the best of the three on both. |
| [P1R1-E1](docs/p1r1/P1R1-E1-PROTOCOL.md) (planned extension E1) | Do the PushT goal-property changes appear with DINO-WM as the frozen world model | 12,000 | Yes; the decision fixed in advance is "supported". From familiar goals to goals that the random controller reaches from the same starts, all four contrasts move the same way as with LeWorldModel and further: diffusion minus CEM −36.7 points (LeWorldModel −15.8), ranking +24.7 (+20.9), diffusion minus tuned Gaussian +16.4 (+12.8), sharpening −19.2 (−11.0), all significant after Holm. With DINO-WM, CEM is the one planner that does better on these goals (79.7% to 86.6%). The changes are not specific to LeWorldModel. |
| [P1R1-E3A](docs/p1r1/P1R1-E3A-PROTOCOL.md) (planned extension E3, part a) | Do goals from an undemonstrated controller change the Cube conclusions too | 12,000 | Yes; the decision fixed in advance is "supported". A scripted pusher that never grasps the cube gives goals at matched distance (k = 20 actions). From the familiar goals to its goals, diffusion's lead over CEM falls from +31.9 to −7.2 points (change −39.1) and ranking 300 samples instead of one adds 11.7 points instead of none, both significant. Every learned proposer loses 51 to 66 points and CEM 15.6, so on these goals CEM is ahead of every learned proposer (52.5% against 33.7 to 48.4%). |
| [P1R1-E3B](docs/p1r1/P1R1-E3B-PROTOCOL.md) (planned extension E3, part b) | Do the confirmation readings of H1 to H4 hold with five trained instances per proposer | 12,000 | Yes; the decision fixed in advance is "supported". With two more trained instances and intervals over instances as well as starts, diffusion still leads the unit-temperature Gaussian (+2.8), the mixture (+2.2) and its own single sample (+2.5), all superior, and the contrast with the tuned Gaussian stays inconclusive (−1.1). |
| [P1R1-E4](docs/p1r1/P1R1-E4-PROTOCOL.md) (planned extension E4) | Does PRISM's prior-guided MPPI beat the tuned Gaussian ranked once | 9,600 | No; the decision fixed in advance is "supported" (it does not). On PushT and Cube, where its prior head is valid, PRISM's planner trails the tuned Gaussian by 4.8 points (95% CI [−6.5, −3.3]) and takes about twelve times longer per decision. Its prior adds 37.3 points over the same MPPI without it. |
| [P1R1-CONTROLS](docs/p1r1/P1R1-CONTROLS-PROTOCOL.md) | Three controls on earlier readings | 15,600 | (C1) Fitting the action scaler on training episodes only moves no coefficient by more than 0.25% of its scale, so no rerun. (C2) Calibrated like the Gaussian on development data (4 components, temperature 0.5, component means among the candidates), the mixture gains 2.5 points and diffusion's lead over it becomes -0.4 (95% CI [-1.5, 0.8]), practically equivalent. (C3) Cube goals showing the familiar goal's arm with the pusher's cube are harder still for learned proposals (diffusion 16.4% against 45.3%) while CEM barely moves, so the arm the pusher leaves in the goal image does not explain the Cube change; only ranking's value falls back (-7.4). |
| [P1R1-E8](docs/p1r1/P1R1-E8-PROTOCOL.md) (planned extension E8) | Do the Cube pusher results change when MuJoCo's solver state is cleared at reset (`mj_resetData`) | 12,000 | No; all 12,000 episodes match P1R1-E3A identically (diffusion minus CEM −39.1 points, ranking +11.7). |
| [P1R1-E6D](docs/p1r1/P1R1-E6D-PROTOCOL.md) (E6 amendment 2) | On PushT-F and PushT-P20 first decisions, do banks hold a useful candidate and does Le-WM pick one | 7,200 banks | Random-bank hit rate drops 43.5 to 50.2 points from F to P20 (diffusion 84.8% to 41.3%, tuned Gaussian 84.2% to 37.1%, untuned Gaussian 74.5% to 24.3%). Oracle availability stays at 86.3%, 68.9% and 91.3% on P20, while missed headroom A−S doubles to 18.3–35.2 points. |
| [P1R1-E7](docs/p1r1/P1R1-E7-PROTOCOL.md) (planned extension E7) | Does executing the best final-round or best-of-any-round candidate fix CEM refinement | 52,800 | No; on familiar PushT every execution rule drops success by 1.7 to 4.0 points while halving predicted cost. On unfamiliar PushT-U refinement raises the sharpened Gaussian by +8.5 to +9.8 points and diffusion by +1.5 to +1.8. |
| [P1R1-E10](docs/p1r1/P1R1-E10-PROTOCOL.md) (extension E10) | Do the PushT and Cube reversals hold on external AnyGoal test sets (StackT, Antigoal, CubeDiagonal) | 17,880 | On StackT and Antigoal diffusion minus CEM falls −11.3 and −10.7 points and ranking rises +16.4 and +13.3; on CubeDiagonal neither changes significantly (learned proposers stay at 98.3–99.2% vs. CEM 68.7%). |
| [P1R1-E11](docs/p1r1/P1R1-E11-PROTOCOL.md) (extension E11) | How do untuned GMM, calibrated GMM and diffusion at guidance 1.0 behave across all 12 cells | 40,728 | Pooled across the six unfamiliar PushT sets (shared-start bootstrap), diffusion leads untuned GMM by +5.87 [+4.57, +7.17] and calibrated GMM by +8.84 [+7.50, +10.19], GMM calibration costs −2.97 [−4.20, −1.75], and guidance 1.5 vs. 1.0 is practically equivalent within ±2 points (+0.77, 90% CI [−0.12, +1.65]). |
| Matched random K=300 (Dec 2026) | How do K=300 learned proposals compare against unlearned K=300 CEM first rounds on corrected PushT | 9,576 | Unlearned K=300 achieves 49.3% on PushT-F (dataset), 47.7% on PushT-F (rendered) and 35.4% [33.7, 37.0] pooled across the six unfamiliar PushT sets; learned diffusion beats it by +24.1 [+22.4, +25.8] points at the same 300-evaluation budget, while 9,000-eval CEM adds +29.5. |
| Corrected/shifted E4 PRISM (Dec 2026) | How does PRISM prior-guided MPPI (3,840 evals) behave on corrected PushT-F and shifted M16/P20 | 19,200 | On corrected PushT-F plus Cube, PRISM trails tuned Gaussian by −3.46 [−4.88, −2.04] while its prior adds +37.71 over priorless MPPI. On M16 and P20 its prior gain drops from +27.5 to +14.2 and +19.6 (Holm p ≤ 0.00086), while PRISM reverses above tuned Gaussian (+17.4, +15.3) and diffusion (+4.0, +0.9) yet below CEM (−3.8, −3.6). |
| [P1R1-E6](docs/p1r1/STAGE2-HYPOTHESES.md) (Dec 2026, amendments 1 & 3 + common-bound control) | Does adding undemonstrated controller windows (vs. equal-size P3 demos) restore shifted-goal PushT-P20 performance | 38,400 eps + 14,400 banks | Primary shift-recovery and retention rules supported (normalization and 0.1st–99.9th action-clipping bounds refitted per mixture): adding 179,748 controller-rollout windows shrinks the F→P20 diffusion−CEM shift by +3.17 [+0.42, +6.00] (p = 0.011; P20 diffusion 79.9%→82.8%, K=1 +5.42) with familiar retention −0.25 (90% CI [−1.42, +0.92]), vs. −0.33 for equal-size extra demos (F→P20 interaction +3.50 [+0.67, +6.33], p = 0.015; P20-alone +2.17 [−0.25, +4.58]). A follow-up 19,200-episode common-action-bound control (evaluating both mixtures under original P1 clipping bounds while keeping each model's trained normalization) yields identical shift recovery (+3.17 [+0.33, +6.00]) and interaction (+3.50 [+0.67, +6.33], p = 0.017; P20 diffusion 82.7%). Amendment 3 partly supported: diffusion gains +9.67 [+5.83, +13.50] more than unit-temperature Gaussian (Holm p < 1e−4; +8.00 [+4.33, +11.67] under common bounds), while tuned Gaussian gains +6.75 (D = −3.83 [−7.67, +0.08] inconclusive under refitted bounds; −4.00 [−7.83, −0.17] reversed under common bounds, though diffusion retains higher final P20 success). Retrained banks show diffusion's R (41.3%→46.6%) and A (86.3%→92.7%) rise while untuned Gaussian's A hits 95.3% as R dilutes to 20.7% (headroom A−S expands to 44.6). |
| E6D full 25-step terminal replay (Dec 2026, follow-up) | Separating anytime vs. step-25 terminal success, block-only sensitivity, and predictor error vs. encoder/L2 mismatch | 7,200 banks | Bitwise-exact across all 7,200 banks (0.0 max cost diff). Realized terminal latent cost tracks 4D terminal distance (ρ = 0.76–0.86), recovers 73.1–94.9% (range of point estimates) of observed missed selection headroom across evaluated PushT first-decision banks under the same frozen encoder and L2 objective (on P20 terminal: diffusion 54.9%→73.9%, untuned Gaussian 47.8%→82.7%, overtaking diffusion), and makes the fixed-eligible K=4→300 change positive in every cell and endpoint. |
| Post-hoc sensitivity reanalyses (Dec 2026) | Shared-start E11 pooling, actual bank random baseline & fixed-eligible K scaling, paired DINO-WM vs. Le-WM interaction, crossed instance sensitivity, corrected geometry/coverage, E7 CIs, Cube t=0 subsetting, GPU latencies | – | Stored in `docs/p1r1/p1r1-outcomes/reanalysis-*.json` (`p1r1/analyze_reanalyses.py`). |

The outcome files are in [`docs/p1r1/p1r1-outcomes/`](docs/p1r1/p1r1-outcomes/), and [`docs/p1r1/STAGE2-HYPOTHESES.md`](docs/p1r1/STAGE2-HYPOTHESES.md) fixes the predictions and decision rules of the planned extensions; the real-robot test (E5) is left to future work. The large episode records, model checkpoints and logs stay on the cluster and on the external backup; their locations are recorded in the protocols.

Some protocols cite commit hashes from an earlier version of this history; [`COMMIT-REMAP.tsv`](docs/p1r1/COMMIT-REMAP.tsv) maps each to its current commit.

## Branches

`main` holds the commits of every branch. Each branch is kept as it was when its study ended, so its tree shows exactly the code and records that study used. To rerun a study, check out its branch or the commit named in its protocol, not `main`. The branches form three lines.

**1. The main experiment chain (August to October 2026).** Each branch starts from the one before it, so the last branch contains all earlier work.

| Branch | Ended | Study and outcome |
|---|---|---|
| [`e12-stage-b-result`][b-e12] | 22 Aug | E12: Stage B stopped at its validity check. |
| [`e13-prism-dp-comparison`][b-e13] | 22 Aug | E13: diffusion against a reconstructed PRISM diffusion policy, 93.53% against 92.97% at 300 candidates. |
| [`e14-sage-long-horizon`][b-e14] | 23 Aug | E14: long-horizon comparison with SAGE, stopped at its Gate-B validity check. |
| [`post-e14-boundary-diagnostic`][b-post-e14] | 25 Aug | Diagnosis of the E14 stop. |
| [`e15-boundary-aware-long-horizon`][b-e15] | 25 Aug | E15: boundary-aware long-horizon planner, stopped at Gate B. |
| [`e16-continuation-aware-direct-vad`][b-e16] | 27 Aug | E16: continuation-aware diffusion, stopped after its diagnostic. |
| [`e17-transition-state-adapter-preflight`][b-e17] | 27 Aug | E17: preflight of the state adapter for continuation planning. |
| [`e18-exploratory-continuation-planner`][b-e18] | 28 Aug | E18: exploratory continuation planner. |
| [`e19-official-sage-reproduction`][b-e19] | 29 Aug | E19: reproduction of SAGE's published table with its released code; not reproduced within tolerance. |
| [`e19-official-sage-discrepancy-diagnostic`][b-e19-diag] | 30 Aug | E19 discrepancy diagnostic, stopped as invalid. |
| [`e19-d2-method-aware-discrepancy-reanalysis`][b-e19-d2] | 30 Aug | E19-D2 reanalysis of the discrepancy; no unique cause found. |
| [`e19-l1-exposed-artifact-localization`][b-e19-l1] | 5 Sep | E19-L1 localization on fixed candidate banks. |
| [`e19-r1-reset-fixed-action-replay`][b-e19-r1] | 5 Sep | R1: PushT reset replay with fixed actions. |
| [`e19-r2-restoration-localization`][b-e19-r2] | 5 Sep | R2: located the PushT reset contact carry-over. |
| [`e19-r3-fresh-state-initializer`][b-e19-r3] | 5 Sep | R3: fresh PushT initialization, the basis of every later clean run. |
| [`e18-fresh-driver-integration`][b-e18-fresh] | 5 Sep | E18 planner integrated with fresh initialization. |
| [`e18-confirmation-design-feasibility`][b-e18-design] | 6 Sep | Design and feasibility analysis for a PushT confirmation. |
| [`e18-expanded-capacity-audit`][b-e18-capacity] | 6 Sep | Capacity audit: 382 conditional episodes and nine SAGE test candidates. |
| [`independent-pusht-benchmark`][b-independent] | 7 Sep | Independent PushT benchmark (1,600 references, 57,600 runs): continuation diffusion 16.3%, greedy diffusion 14.1%, SAGE 21.0%. |
| [`bottleneck-diagnostics-20260913`][b-bottleneck] | 14 Sep | Bottleneck diagnostics of the continuation planner. |
| [`single-anchor-ranking-preparation-20260914`][b-single-anchor] | 14 Sep | Single-anchor ranking: immediate selection improved the first-chunk margin but not success (−3.1 points). |
| [`candidate-value-learning-preparation-20260914`][b-cvl1] | 15 Sep | CVL-1: learned candidate values did not improve selection (−3.06 points against continuation). |
| [`candidate-value-breadth-precision-preparation-20260915`][b-cvl-bp1] | 18 Sep | CVL-BP1: breadth and precision of learned candidate values; none of the six ensembles beat continuation. |
| [`candidate-value-score-information-preparation-20260918`][b-si1] | 18 Sep | SI1: saved scores do not improve held-out selection. |
| [`local-goal-proposer-preparation-20260918`][b-lgp1] | 19 Sep | LGP1: local-goal diffusion 13.5% against GMM 14.6% inside the same planner. |
| [`local-goal-search-budget-preparation-20260919`][b-lgp-rb1] | 20 Sep | LGP-RB1: refinement budgets of 1, 5 and 30 scored populations. |
| [`local-goal-source-replication-preparation-20260920`][b-lgp-rb2] | 22 Sep | LGP-RB2: the diffusion lead did not replicate on 512 development sources. |
| [`docs/local-goal-line-closure-20260922`][b-lgp-close] | 22 Sep | Closure of the local-goal line. |
| [`action-verification-testbed-preparation-20260922`][b-av0] | 22 Sep | AV0: action-verification testbed with calibrated acceptance thresholds. |
| [`action-verification-paired-improvement-addendum-20260922`][b-av0-add] | 22 Sep | AV0 addendum: the paired-improvement rule deployed the same actions as the existing rule in all 18 cases. |
| [`active-counterfactual-verification-preparation-20260923`][b-acv] | 29 Sep | ACV0 pilot (32 sources) and ACVM1 replication (512 sources, 8,192 episodes): no clear advantage for active feedback (+0.52 points, interval [−0.59, +1.63]); early replanning had the highest success, 26.6%. |
| [`dtv-efficiency-recovery-20260930`][b-dtv] | 3 Oct | DTV-EFF1: denoising error as a CEM score, +3.47 points over plain CEM and −2.74 against the ACID reconstruction. |
| [`p1r1-20261020`][b-p1r1] | – | The P1R1 studies (the first section of this README). |

**2. World-model diagnostics (October 2026).** These start from `dtv-efficiency-recovery-20260930`, beside the P1R1 branch.

| Branch | Ended | Study and outcome |
|---|---|---|
| [`world-model-diagnostic-preparation-20261004`][b-wm-rc1] | 17 Oct | WM-DIAG RC1: on saved candidate banks, choosing by real outcome instead of predicted cost would raise Reacher success by about 20 points with both Le-WM and DINO-WM; PushT shows no clear gain. |
| [`world-model-diagnostic-diag1-saved-20261017`][b-wm-diag1] | 17 Oct | WM-DIAG1: splits the prediction error into a part shared by all candidates and a candidate-specific part; removing the candidate-specific part helps most (Reacher with DINO-WM, +17 points). |
| [`world-model-diagnostic-diag2-time-20261017`][b-wm-diag2] | 17 Oct | WM-DIAG2: scoring candidates by their minimum predicted cost over time instead of at the end changed success by −12.5 to +3.1 points; it did not beat the endpoint cost. |

**3. Controlled-initialization campaign (19 October 2026).** This branch starts from the commit `main` pointed to before 21 October, the E12 changelog of 20 August.

| Branch | Ended | Study and outcome |
|---|---|---|
| [`controlled-init-20261019`][b-ci] | 19 Oct | A planned re-evaluation of the main cohort (1,200 sources, 7,200 episodes) with controlled initialization and the reconstructed native preprocessing. The CPU stage rebuilt the action, proprioception and state normalization from the datasets. Three PushT technical tests, one per trained instance, passed their acceptance checks on the cluster, and the Reacher test failed twice. The campaign itself never launched: the next day the P1R1 studies replaced it with the clean initialization of DTV-EFF1. |

## How the planner works

The short-horizon method generates 300 complete, 25-action sequences from noise, conditioned on Le-WM's representations of the current observation and goal. Le-WM predicts where each sequence leads, and the planner chooses the one with the lowest predicted goal cost. There is one candidate-selection stage, not an iterative cross-entropy method (CEM) search. The world model still has to roll out each sequence.

The longer-horizon version adds a second action sequence before making that choice. It generates 64 possible first chunks, each 15 actions long, and predicts the state after each one. A learned state adapter supplies the ordinary state-vector inputs needed to generate eight continuations from each predicted state. When the remaining goal offset allows a second chunk, the planner scores each first chunk by the mean cost of its two best continuations. At the last local stage of a planning cycle, it uses the first chunk's immediate goal cost instead. It executes the selected first chunk and replans.

The code calls the proposer **VAD**, for variable-duration action diffusion. This continuation planner was first tested in **E18 (the exploratory continuation study)**. It uses diffusion to propose actions, not to add a feasibility penalty to CEM. The [planner implementation][planner] and [E18 protocol][e18-protocol] give the details.

## Longer-horizon results: independent PushT benchmark (September 2026)

The study compared six methods on **1,600 independent reference trajectories**, with two goal offsets and three seed blocks: **57,600 individual evaluation runs**. Results were analyzed with repeated horizons and seeds grouped within each reference episode, rather than counted as independent samples.

**H75 and H150** mean that the goal comes from the reference state after 75 or 150 actions. They do not mean that reaching the goal necessarily requires that many actions. Each evaluated planner had a budget of at most twice that offset.

| Method | H75 success | H150 success | Overall success |
|---|---:|---:|---:|
| VAD continuation | 21.19% | 11.42% | 16.30% |
| Greedy VAD-300 | 20.54% | 7.65% | 14.09% |
| Gaussian continuation | 17.44% | 9.29% | 13.36% |
| Greedy VAD-576 | 21.44% | 8.81% | 15.12% |
| GMM continuation | 19.38% | 11.23% | 15.30% |
| Released full SAGE | 26.48% | 15.60% | 21.04% |

The greedy controls rank 300 or 576 first chunks without looking at a second chunk. The Gaussian and Gaussian mixture model (GMM) controls use the continuation structure with different learned proposal distributions. Overall success gives equal weight to both horizons and the three seed blocks.

VAD continuation improved on greedy VAD-300 by **2.21 percentage points** and Gaussian continuation by **2.94 points**. Both comparisons passed their prespecified superiority tests. It trailed SAGE by **4.74 points**. That comparison crossed the predeclared adverse-signal stopping boundary, so the study ended at its first planned analysis rather than continuing to 3,200 or 6,000 episodes. There were no recorded planner failures.

The median timed solver call was **129.7 ms for VAD continuation** and **963.9 ms for SAGE**, a ratio of about **7.43**. This is solver time, not full end-to-end latency. It is a speed–success trade-off, not evidence that diffusion matches SAGE's success rate.

The evaluation data are new trajectories from a fixed block-near random controller, with future states used as reachable goals. All 6,000 collected references passed validation, including 12,000 goal-specific action replays; only the first 1,600 entered the comparison. This is a different population from the earlier expert-data evaluations, so their absolute success rates should not be compared directly. References 1,600 to 1,999 of the same collection later served as the unfamiliar-goal cohort of the P1R1 studies.

Read the [full result][latest], [protocol][protocol], or [data card][data-card]. The [result archive][results] contains the exact summary, all 57,600 outcome rows, the episode tensor and the independent verification. The first-look bounds use the registered allowance for repeated analyses and three primary comparisons; they are not ordinary post-hoc 95% intervals.

## Earlier experiments

The project started with a different idea: use diffusion denoising error to judge whether imagined transitions were feasible. Those scores did not give reliable planning gains, which led to action proposal generation instead. Later studies tested action bounds, goal conditioning, continuation scoring, and simulator initialization. Several approaches failed their planned checks; those reports remain part of the repository.

The labels are the ones used in the original files. E labels identify studies rather than software releases; not every number has a standalone experiment behind it.

**How to read the record.** P1–P4 and D1–D5 name data partitions or study-specific evaluation sets. They are not interchangeable. “Development” means the data could inform later design choices; “confirmation” refers to that study's reserved evaluation under its own protocol. “Not run” is different from a negative result. The engineering checks below test implementations, not planning success.

Each entry links to its evidence. Some early outcomes are recorded in the implementation log or the next protocol rather than a separate result report. Earlier success rates use different task populations and, in some cases, different simulator initialization, so they should not be ranked against the latest table.

### 1. The original hierarchical-planning work

These studies used hierarchical Le-WM planning. B0 is the baseline planner; B1 uses an empirical macro bank. M1 measures a macro inverse-cycle residual, M2 uses diffusion denoising error, and M3 predicts temporal separation as a reachability signal. This M2 scorer is not the later diffusion action proposer.

| Study | What was tested and what happened |
|---|---|
| **Hi-LeWM baseline pilot** | The released PushT 25-step setup ran successfully: B0 reached 42/50 successes and B1 43/50 in the clean pilot. This was an operational check, not an exact reproduction of the published three-seed results. [Report][baseline-pilot]. |
| **B1 repeatability and macro-bank check** | Repeated B1 GPU evaluations ranged from 84% to 88%, although the empirical macro bank itself was byte-identical. The report did not establish the exact cause of the remaining variation. [Report][baseline-pilot]. |
| **PushT P2 baseline/difficulty check** | Compared B0 and B1 on the longer, 75-step development queries before selecting the main hierarchical evaluation setting. This was a difficulty/setup check, not the later locked P4 result. [Implementation log, A-022–A-026][early-amendments]. |
| **M1, M2 and M3 development** | Trained the macro-cycle, denoising-error and temporal scorers, with matched nulls and an autoencoder control for M2. Model settings, calibration and planning weights were selected on P2 before the PushT P3 audit. [Frozen selections][p3-lock]. |
| **PushT P3 scorer audit** | All three scorers exceeded the required pooled AUROC threshold, but none passed the separate improvement-over-own-null interval test. No learned scorer advanced to P4. [Implementation log, A-043][early-amendments]. |
| **PushT P4 baseline comparison** | On 40 locked queries, B0 succeeded on 8 and B1 on 14. The 15-point difference had an interval of −2.5 to +32.5 points. M1/M2/M3 were not evaluated; this was not a diffusion result. [Implementation log, A-044][early-amendments]. |
| **Cube second-environment gate** | The hierarchical B0/B1 gate did not support using Cube as the second environment, so the program moved to TwoRoom. This was an environment-selection study, not the later flat-planning Cube experiments. [Implementation log, A-026 and A-040–A-041][early-amendments]. |
| **TwoRoom backbone and scorer preparation** | Converted the released base model, trained the hierarchical component, and built the M1/M2/M3 training and evaluation pipeline. These were preparation and validity checks, not confirmation of a scorer's planning benefit. [Implementation log, A-045–A-074][early-amendments]. |
| **TwoRoom P2 closed-loop development** | Completed the corrected development grid after invalidating an earlier cached-initial-state error. M3 was promising, but the later calibration audit showed that M2's contribution was constant and could not change the planner. [Implementation log, A-088–A-093 and A-099][early-amendments]. |
| **PushT execution-lineage and reset audit** | Rechecked the stored P2/P3 executions and a separate reset probe. No tested initial-label flips were found. The report explicitly did not rule out later trajectory effects; it is not proof against the restoration issue subsequently found in R1/R2. [Implementation log, A-094][early-amendments]. |
| **M2 source-conditioning diagnostic** | M2 used the correct source on genuine transitions, but that did not establish better failure ranking for imagined candidates. [Implementation log, A-095][early-amendments]. |
| **M2 real-frame reachability diagnostic** | On genuine source/target frames, M2's discrimination exceeded its null, autoencoder and incorrect-source controls. This positive offline finding did not establish better CEM choices or closed-loop control. [Implementation log, A-096][early-amendments]. |
| **PushT within-query ranking audit** | The high pooled discrimination scores mostly reflected differences between queries. There was little evidence that M2 reliably ordered candidates within the same query, which is what the planner needs. [Implementation log, A-097][early-amendments]. |
| **TwoRoom within-query ranking audit** | The same limitation appeared for M2 on TwoRoom. M3 had a positive within-query ranking result, still on development data. [Implementation log, A-098][early-amendments]. |
| **M2 calibration/intervention audit** | TwoRoom's fitted M2 calibration slopes were zero, making its cost identical across candidates. The completed weight grid therefore did not test an active diffusion intervention. PushT's M2 contribution was nonconstant. [Implementation log, A-099][early-amendments]. |
| **M2 width/noise-grid reanalysis** | Revisited the already evaluated width and noise settings. No fixed combination gave robust within-query ranking in both environments; the post-hoc maxima were not new confirmation. [Implementation log, A-100][early-amendments]. |
| **M2v2** | Replaced the old scorer with a multinoise conditional-versus-unconditional score and rank calibration. It did change planning, but failed the rule requiring useful results in both environments: selected PushT success was 2/12, tied with B0, while TwoRoom improved to 8/12 from 6/12. [Result][m2v2]. |

### 2. Transition verification and the first ACID comparisons

This phase moved to flat Le-WM planning on PushT, Reacher and Cube. Diffusion initially scored transitions proposed by CEM rather than generating the action candidates itself. ACID numbers here refer to the repository's published-equation reconstruction.

| Study | What was tested and what happened |
|---|---|
| **R0 — ACID reconstruction check** | The reconstruction recovered a positive ACID-over-CEM direction on all three tasks. Passing those direction checks was not exact numerical replication of the published results. [D1 report, section 3][d1]. |
| **D1 / v1 — diffusion transition verifier** | The primary diffusion score did not meet the comparison or action-conditioning requirements. Its aggregate closed-loop success was 3.24 points below reconstructed ACID; a favorable low-weight sensitivity could not replace the primary result. [Result][d1]. |
| **E0 — scalar density-contrast rescoring** | Reused the D1 banks to compare conditional and action-ablated diffusion scores without retraining. The next protocol records the completed result artifact and hash, but no separate E0 result table is available in the linked reports; no numerical E0 verdict is asserted here. [Specification][score-rescue]; [completion record][v2-pilot-protocol]. |
| **E1 — prediction-level guidance** | Recomputed denoising scores with guidance and additional noise draws. Averaging eight draws improved rank association, but the selected true-action score still did not beat its shuffled control. [Recorded findings][v2-pilot-protocol]. |
| **v2 — residual-diffusion pilot** | Trained on heavily corrupted transition residuals with action conditioning and a contrastive loss. Ranking improved over v1, but the primary raw-score advancement rule failed. This was a new model, not just E1 rescoring. [Result][v2-result]. |
| **E2 — action-evidence score** | Tested a conditional-versus-unconditional error contrast using the v2 model. It separated true from shuffled conditioning, but did not pass the full ranking/selection requirements. [Result][v2-result]. |
| **v3 Stage A — multiseed D2 candidate audit** | Residual diffusion beat reconstructed ACID on candidate-error ranking, but failed the required margin against the deterministic forward verifier. The planned v3 Stage B was not run. [Result][v3-result]. |
| **E3 — exposed-D2 closed-loop action evidence** | A separately specified exploratory study tested independently optimized planners. The action-evidence arm reached 79.78%, versus 84.89% for reconstructed ACID and 80.67% for its shuffled control; its promotion rule failed. [Result][e3]. |
| **E4 — inverse-action diffusion evidence** | Moved diffusion into inverse-action space. The models used successor information on real transitions, but the primary calibrated CIDER-tail score failed the candidate-audit rule. The E4 closed-loop stage was not run. [Specification][e4]; [failure recorded in E5][e5]. |
| **E5 — counterfactual-successor evidence** | Compared matching and mismatched successor conditions using the same model and noise. Neither the standalone score nor its forward-verifier combination advanced. [Specification][e5]; [outcome recorded in E6][e6]. |
| **E6 — late-CEM quantile veto** | Used residual diffusion to reject a fixed fraction of candidates late in CEM rather than add a continuously weighted cost. The primary setting failed its advancement rule. [Specification][e6]; [follow-up][e6d]. |
| **E6D — all-iteration matched controls** | Applied the veto throughout CEM and added the corresponding controls. True residual diffusion reached 85.33%, below the shuffled control's 88.67% and continuous reconstructed ACID's 88.00%. This ended the scalar-verifier branch. [Result][e6d]. |

The E labels in this section are the original study names; they are unrelated to the planned extensions E1 and E2 of the P1R1 studies.

### 3. Generating actions instead of scoring CEM transitions

| Study | What was tested and what happened |
|---|---|
| **E7 / E7P — first diffusion proposals** | E7 was the proposal-design draft; E7P was the executed P1 selection study. The epsilon-prediction model contained goal information, but sampling from terminal noise was unstable and worse than the conditional Gaussian on every task. It stopped before D2. [Draft][e7-draft]; [result][e7p]. |
| **E8A — Gaussian-anchored diffusion refinement** | Started from a learned Gaussian action proposal and refined it with moderate-noise diffusion. All nine offline advancement checks passed. This was development evidence for a hybrid, not pure diffusion from noise. [Result][e8a]. |
| **E8D — refinement in closed loop** | Learned proposals helped, but true diffusion refinement did not isolate an advantage over both Gaussian and shuffled controls. The frozen diffusion-specific rule failed; no fresh confirmation followed under E8D. [Result][e8d]. |
| **E9 — duplicate study abandoned** | The proposed action-evidence rerun duplicated E3's setup. It was cancelled before a valid evaluation and has no scientific result of its own. |
| **E10V — pure velocity-diffusion proposals** | Replaced epsilon prediction with velocity prediction. One of the 20 declared configurations passed the P1 checks: five denoiser evaluations and guidance 1.5. The selected model beat the Gaussian, shuffled, unconditional and old-epsilon controls under the registered rule. [Result][e10v]. |
| **E10M — multiseed proposal replication** | Kept E10V's selected configuration fixed and tested three model seeds on another P1 evaluation set. All three passed the proposal-quality checks. This justified a separate held-out closed-loop study, not a success-rate claim by itself. [Result][e10m]. |
| **E11 — held-out short-horizon confirmation** | On PushT, Reacher and Cube, diffusion reached **93.39%**, Gaussian **90.64%**, and reconstructed ACID **83.31%**. Diffusion minus Gaussian was **+2.75 points**, with a 95% paired start-cluster interval of **[+1.64, +3.89]**. Most of the larger ACID gap was already present with learned Gaussian proposals; it should not all be attributed to diffusion. [Result][e11]. |
| **E12 Stage A — native PRISM sanity check** | Ran the released PRISM and vanilla-MPPI artifacts on PushT and Cube. The results were close to the released sanity figures, but used different bundles from E11 and were not a matched diffusion comparison. [Result][e12]. |
| **E12 Stage B — matched PRISM component validity** | All nine PRISM-DP reconstruction models passed. Both Gaussian PriorHead variants failed the required validation improvement on every Reacher seed. E12 stopped before its planned efficiency and closed-loop stages; it did not create or consume its D4 holdout. [Result][e12]. |
| **E13 — held-out PRISM-DP comparison** | The narrower study compared the valid PRISM-DP reconstruction with diffusion. At 300 candidates, success was **93.53% versus 92.97%**; the difference was **+0.56 points**, with a 95% interval of **[−0.47, +1.58]**, which did not establish superiority. Diffusion met the specified three-point margin with lower measured resource use. A separate Gaussian comparison failed its Reacher proposal-boundary check. [Result][e13]. |

E11 and E13 retain their original evaluation interfaces. E11's diffusion–Gaussian separation came mainly from PushT and Reacher; Cube was nearly saturated. E13's task effects were mixed: diffusion was lower than PRISM-DP on PushT, higher on Reacher, and tied on Cube. Its 16-candidate comparison was secondary, not a replacement for the 300-candidate primary result.

### 4. Longer goals and continuation planning

| Study | What was tested and what happened |
|---|---|
| **E14 — variable-duration action diffusion (VAD)** | Extended proposals to local durations of 15, 20 and 25 actions and farther goals on PushT/Cube. Offline comparisons with Gaussian and conditioning nulls were positive, but Cube proposals exceeded the registered boundary limit. No closed-loop comparison followed under E14. [Result][e14]. |
| **E14 — coupled subgoal/action diffusion (CVD)** | Jointly generated a local latent subgoal and action sequence. Action coverage and internal consistency improved, but the selected true-local cost was worse than Gaussian and boundary checks also failed. The SAGE reconstruction was trained as part of E14, but not evaluated in closed loop. [Result][e14]. |
| **Post-E14 boundary diagnostic** | Replayed the proposal banks and separated legal expert saturation from raw proposal overshoot. The problem was not mainly Le-WM selecting extreme candidates; it motivated a shared smooth bounded-action representation. [Result][post-e14]. |
| **E15 data preflight** | Built an episode-disjoint development split and checked the common bounded-action transform before model training. The data/representation checks passed; this was not a planning experiment. [Result][e15-data]. |
| **E15 — boundary-aware long-horizon proposals** | Legal-action, diversity and GMM validity checks passed. VAD still failed the required PushT selected-local-cost direction and the unconditional-control comparison. It stopped before the closed-loop SAGE comparison or D5 confirmation. [Result][e15]. |
| **E16 Stage A — exact-bank and ranking diagnostic** | Reproduced E15's banks exactly and found better local options that greedy far-goal ranking missed. A fixed mixture of ordinary and zero-guidance samples worsened selected local cost. The oracle reranking result showed room for improvement, not a working continuation planner. [Result][e16]. |
| **E16 — latent-to-state adapter** | A decoder from a single Le-WM latent passed on PushT but failed on Cube. The planned continuation stages B/C were not run. [Result][e16]. |
| **E17 — action-conditioned state adapter** | Added current state, the proposed action chunk and predicted terminal latent. PushT passed; Cube failed the worst-coordinate error limit despite better overall errors. E17 produced no planner-success result. [Result][e17]. |
| **E18 — exploratory continuation planner** | A separate development study deliberately kept E17's unchanged adapter, including its Cube failure. On 12 starts per task, continuation reached **72.92%** versus **66.67%** for greedy VAD-300. Both development rules passed, but intervals versus greedy-300 and Gaussian still included zero. [Result][e18]. |

E18's clearest exploratory signal was PushT H150: 44.44% for continuation versus 25.00% for both greedy VAD-300 and Gaussian continuation. Cube was ceiling-heavy. The later large independent PushT study above is the new evaluation, not a relabelling of this pilot.

### 5. SAGE reproduction and evaluation-interface checks

| Study | What was tested and what happened |
|---|---|
| **E19 — official SAGE release reproduction** | Completed 180 cells and 9,000 episodes with documented compatibility corrections. Only 29/60 published means met the release's ±2-point tolerance; full SAGE met it in 7/12 rows. The official evaluation episodes also overlapped E18 training. This was not an E18-versus-SAGE comparison. [Result][e19]. |
| **E19 initial discrepancy diagnostic** | The sentinel executions completed, but the analyzer's internal-validity check failed. That diagnostic was recorded as invalid, not as evidence that SAGE's computations were wrong. [Result][e19-diagnostic]. |
| **E19-D2 — method-aware reanalysis** | Corrected an impossible history-latent requirement for base CEM and reused the saved artifacts. It found exact-hash repeat differences and JPEG-encoding sensitivity; tested Le-WM runtime and Cube-cache checks passed. These were diagnostic flags, not two proven causes of the gap to the published table. [Result][e19-d2]. |
| **E19-L1 — field-level localization** | All five tested first planning calls and eight saved CEM-bank replays matched. Later differences first appeared in environment inputs; only 1/250 paired outcomes changed. JPEG/lossless conversion replaced averages of 0.92 and 1.48 of 30 elites, without identifying the authors' encoding. [Result][e19-l1]. |
| **E19-R1 — reset and fixed-action checks** | Twenty valid short traces exposed some PushT block-pose differences before action delivery, while delivered actions matched. Where historical CEM actions were unavailable, saved candidates were labelled diagnostic stimuli, not historical-plan replays. [Result][e19-r1]. |
| **E19-R2 — restoration localization** | Requested PushT fields were exact before the setter's physics step; that step introduced reset-dependent contact-correction motion. Fixed seeds repeated their own shifted states rather than fixing restoration. A separate warning audit identified incorrect signed-velocity bounds. [Result][e19-r2]. |
| **E19-R3 — fresh-state initialization** | The opt-in initializer passed 48 exposed-state scenarios and ten checkpoint-backed arm setup checks. It initializes fresh physics without a hidden simulation step. Missing dynamics have explicit defaults; no full historical state or planner-performance improvement was claimed. [Result][e19-r3]. |
| **Fresh E18 driver integration** | The five unchanged arms completed 50 exposed-record initializations, 128 actual planning calls and 1,363 delivered actions. Relevant normalization, action decoding, replanning and episode lifecycle passed. This closed the scoped PushT integration check, not an efficacy comparison. [Result][fresh-integration]. |

R2 also records two limits of the preceding diagnostics: R1's Cube path added global seeding absent from the official entry point, and the extra contact probe reproduced the displacement mechanism rather than exact historical R1 values.

### 6. Study design and the independent benchmark

| Study | What was tested and what happened |
|---|---|
| **Existing-data design and feasibility study** | The permitted metadata/exposure inventory left 82 provisional episodes. Power calculations did not support calling that an adequately powered five-point confirmation. No confirmation manifest or run was produced from that proposal. [Package][feasibility]. |
| **Expanded metadata-only capacity audit** | Broader permitted membership checks found 382 potential episodes under the recorded exclusions, including only nine in SAGE's test split. These were conditional capacity counts, not automatically released test data or performance results. [Audit][capacity]. |
| **Independent collector and common-driver pilots** | A separate 24-reference collection pilot tested the fixed block-near controller. Real E18/SAGE integration pilots, a separately labelled clipped-SAGE pilot and driver/preprocessing checks preceded the final comparison. [Protocol][protocol]. |
| **Full independent-data validation** | Collected 6,000 new references from 15,839 attempts without selecting by either compared planner. All 12,000 goal-specific reference-action replays passed. H75/H150 are temporal offsets, not shortest-path claims. [Data card][data-card]. |
| **Independent PushT comparison** | Evaluated the first 1,600 references: 57,600 runs. Continuation diffusion passed the registered superiority comparisons with greedy-300 and Gaussian, but trailed full SAGE and triggered the predeclared adverse-signal stop. The remaining stages were not run. [Full result][latest]. |

**Plans that did not become completed experiments.** These include the blocked stages named above, the proposed corrected **E20** SAGE reproduction, **D5** long-horizon confirmation, and a **PLDM** cross-backbone extension. The existing-data 82-episode fallback was not launched. The independent PushT study is not renamed E20, and unused stages or proposed controls are not counted as results.

### 7. After the independent benchmark (September and October 2026)

Each of these studies has its protocol, code and final report in its own folder under [`docs/`](docs/) and [`analysis/`](analysis/); the [branch index](#branches) gives the outcome of each.

| Study | Final report |
|---|---|
| Bottleneck diagnostics of the continuation planner | [Trajectory reduction](docs/bottleneck/TRAJECTORY-RESULT-20260914.md), [pilot](docs/bottleneck/PILOT-RESULT-20260914.md), [extension](docs/bottleneck/EXTENSION-RESULT-20260914.md) |
| Single-anchor ranking | [Result](docs/single-anchor-ranking-20260914/RESULT-20260914.md) |
| CVL-1 learned candidate values, with its learning diagnosis and objective × capacity comparison | [Result](docs/candidate-value-learning-20260914/RESULT-20260915.md), [diagnosis](docs/cvl1-learning-diagnosis-20260915-v1/REPORT.md), [comparison](docs/cvl1-objective-capacity-20260915-v1/REPORT.md) |
| CVL-BP1 breadth and precision | [Final report](docs/candidate-value-breadth-precision-20260915/FINAL-REPORT.md) |
| SI1 saved-score information | [Final report](docs/candidate-value-score-information-20260918/FINAL-REPORT.md) |
| LGP1 local-goal proposals | [Final report](docs/local-goal-proposals-20260918/FINAL-REPORT.md) |
| LGP-RB1 refinement budgets | [Final report](docs/local-goal-search-budget-20260919/FINAL-REPORT.md) |
| LGP-RB2 source replication, and the closure of the local-goal line | [Final report](docs/local-goal-source-replication-publication-20260920/completion-v6/FINAL-REPORT.md), [closure](docs/local-goal-line-closure-20260922/RESULTS-AND-DISCUSSION.md) |
| AV0 action-verification testbed and its addendum | [Testbed](docs/action-verification-testbed-20260922/ARTIFICIAL-RESULTS.md), [addendum](docs/action-verification-paired-improvement-addendum-20260922/RESULTS.md) |
| ACV0 active counterfactual verification and the ACVM1 replication | [ACV0](docs/active-counterfactual-verification-publication-20260923/completion-r6/RESULTS-20260924.md), [ACVM1](docs/active-counterfactual-mechanism-replication-publication-20260924/completion-r3/RESULTS-20260929.md) |
| DTV-EFF1 denoising error as a CEM score | [Results](docs/dtv-efficiency-publication-20260930/completion-r1/RESULTS-20260930.md), [success and cost](docs/dtv-success-cost-publication-20261001/completion-r4-20261003/RESULTS.md) |
| WM-DIAG RC1, DIAG1 and DIAG2 | [RC1](docs/world-model-diagnostic-20261004/ANALYSIS.md), [DIAG1](docs/world-model-diagnostic-diag1-saved-v1-20261017/RESULTS.md), [DIAG2](docs/world-model-diagnostic-diag2-time-v1-20261017/RESULTS.md) |

## Baselines and evaluation details

**The ACID and PRISM-DP comparison arms are reconstructions.** Their numbers should not be presented as results from the authors' official implementations. E12 Stage A separately ran official PRISM artifacts as a sanity check; those were not matched diffusion-versus-PRISM results. The experiment reports document the implementation choices and remaining fidelity limitations.

**The independent benchmark's SAGE arm uses the released code and checkpoints under a common evaluation protocol.** It is separate from **E19, the reproduction of SAGE's published table**. E19 did not reproduce the complete released table within its tolerance, and the episodes of SAGE's published evaluation overlapped the diffusion models' training episodes. The [E19 report][e19] records that outcome; the new benchmark does not resolve the historical reproduction discrepancy.

The benchmark preserves SAGE's native handling of finite actions outside its declared action bounds. Those excursions are counted in the result archive; SAGE was not silently clipped or treated as failed for producing them. SAGE uses one released trained model with three evaluation-seed blocks, while the diffusion methods use their three fixed training checkpoints. The results do not establish how either method would behave across arbitrary retraining runs.

During the reproduction work, a PushT state setter was found to advance physics after assigning the requested state, sometimes carrying reset-dependent contact corrections into the starting pose. **R3 (the fresh-state initializer)** removes that hidden initialization step by constructing fresh physics before assigning the start. Missing block dynamics use documented defaults, not a claim of recovering the full historical simulator state. The independent study and every later clean run use this [initialization interface][initializer]; earlier results retain their original setup.

## Finding the code

Most scripts of the studies before October 2026 live in `cluster/prometheus/`. The directory grew around individual experiments and still uses their original filenames so recorded commands and source hashes remain meaningful.

| What to inspect | Entry point |
|---|---|
| P1R1 episodes (every arm, clean initialization) | [`p1r1/runtime.py`](p1r1/runtime.py) and [`p1r1/worker.py`](p1r1/worker.py) |
| P1R1 analyses | [`p1r1/analyze.py`](p1r1/analyze.py) and the other `p1r1/analyze_*.py` scripts, one per study |
| Clean PushT initialization | [`pusht_fresh_initialization.py`](cluster/prometheus/pusht_fresh_initialization.py), and [`p1r1/outline.py`](p1r1/outline.py) for renders with the target outline where the dataset frames show it |
| DINO-WM as the frozen world model (planned extension E1) | [`p1r1/dino.py`](p1r1/dino.py), with [`e1_cache.py`](p1r1/e1_cache.py) and [`e1_train.py`](p1r1/e1_train.py) for its latent caches and proposers |
| Continuation planning and action selection | [`gdp_cem_e18_closed_loop.py`][planner] |
| Independent reference-trajectory collection | [`independent_pusht_collect.py`][collector] |
| Checkpoint loading and model-specific interfaces | [`independent_pusht_runtime.py`][runtime] |
| Common six-method evaluation | [`independent_pusht_evaluate.py`][evaluator] |
| Statistics and result checks | [`analyze_independent_pusht.py`][analyzer] and [`verify_independent_pusht_analysis.py`][verifier] |

## Running and checking the experiments

This is a research repository, not a packaged library. `main` has every study's files, but each study ran from its own branch or frozen commit, so check that out to rerun it. For the P1R1 studies:

```bash
git clone --branch p1r1-20261020 https://github.com/ckontz01/diffusion-world-model-planning-thesis.git
```

The full evaluations use pinned Python environments and Apptainer containers on the CYENS Prometheus cluster. The scripts contain cluster-specific paths; cloning the repository alone does not supply the checkpoints, dependencies, or datasets. The [run wrapper][runner] and [checkpoint manifest][pins] record the setup of the independent benchmark, and [`p1r1/slurm/`](p1r1/slurm/) holds the job scripts of the P1R1 studies. The older [workstation setup](REPRODUCIBILITY-SETUP.md) is retained as historical documentation.

Reading the results does not require cluster access. The independent benchmark's outcome table and analysis files are in its [result archive][results], and the P1R1 outcome files are in [`docs/p1r1/p1r1-outcomes/`](docs/p1r1/p1r1-outcomes/). Large trajectories, model weights, latent caches and container images are kept outside Git; their locations and hashes are recorded in the experiment documents.

[b-e12]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/e12-stage-b-result
[b-e13]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/e13-prism-dp-comparison
[b-e14]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/e14-sage-long-horizon
[b-post-e14]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/post-e14-boundary-diagnostic
[b-e15]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/e15-boundary-aware-long-horizon
[b-e16]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/e16-continuation-aware-direct-vad
[b-e17]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/e17-transition-state-adapter-preflight
[b-e18]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/e18-exploratory-continuation-planner
[b-e19]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/e19-official-sage-reproduction
[b-e19-diag]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/e19-official-sage-discrepancy-diagnostic
[b-e19-d2]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/e19-d2-method-aware-discrepancy-reanalysis
[b-e19-l1]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/e19-l1-exposed-artifact-localization
[b-e19-r1]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/e19-r1-reset-fixed-action-replay
[b-e19-r2]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/e19-r2-restoration-localization
[b-e19-r3]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/e19-r3-fresh-state-initializer
[b-e18-fresh]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/e18-fresh-driver-integration
[b-e18-design]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/e18-confirmation-design-feasibility
[b-e18-capacity]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/e18-expanded-capacity-audit
[b-independent]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/independent-pusht-benchmark
[b-bottleneck]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/bottleneck-diagnostics-20260913
[b-single-anchor]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/single-anchor-ranking-preparation-20260914
[b-cvl1]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/candidate-value-learning-preparation-20260914
[b-cvl-bp1]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/candidate-value-breadth-precision-preparation-20260915
[b-si1]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/candidate-value-score-information-preparation-20260918
[b-lgp1]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/local-goal-proposer-preparation-20260918
[b-lgp-rb1]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/local-goal-search-budget-preparation-20260919
[b-lgp-rb2]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/local-goal-source-replication-preparation-20260920
[b-lgp-close]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/docs/local-goal-line-closure-20260922
[b-av0]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/action-verification-testbed-preparation-20260922
[b-av0-add]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/action-verification-paired-improvement-addendum-20260922
[b-dtv]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/dtv-efficiency-recovery-20260930
[b-p1r1]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/p1r1-20261020
[b-wm-rc1]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/world-model-diagnostic-preparation-20261004
[b-wm-diag1]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/world-model-diagnostic-diag1-saved-20261017
[b-wm-diag2]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/world-model-diagnostic-diag2-time-20261017
[b-acv]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/active-counterfactual-verification-preparation-20260923
[b-ci]: https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/controlled-init-20261019
[latest]: cluster/prometheus/INDEPENDENT-PUSHT-RESULT-2026-09-07.md
[protocol]: cluster/prometheus/INDEPENDENT-PUSHT-PROTOCOL.md
[data-card]: cluster/prometheus/INDEPENDENT-PUSHT-DATA-CARD.md
[results]: cluster/prometheus/independent-pusht-evidence/look-0
[e11]: cluster/prometheus/ACID-ALTERNATIVE-E11-PURE-VELOCITY-UNTOUCHED-D3-RESULT-2026-08-18.md
[e13]: cluster/prometheus/ACID-ALTERNATIVE-E13-VELOCITY-VS-PRISM-DP-UNTOUCHED-D4-RESULT-2026-08-22.md
[e18]: cluster/prometheus/ACID-ALTERNATIVE-E18-EXPLORATORY-CONTINUATION-PLANNER-RESULT-2026-08-28.md
[e18-protocol]: cluster/prometheus/ACID-ALTERNATIVE-E18-EXPLORATORY-CONTINUATION-PLANNER-PROTOCOL-2026-08-27.md
[e19]: cluster/prometheus/ACID-ALTERNATIVE-E19-OFFICIAL-SAGE-NATIVE-REPRODUCTION-RESULT-2026-08-29.md
[initializer]: cluster/prometheus/PUSHT-FRESH-INITIALIZATION-INTERFACE.md
[planner]: cluster/prometheus/gdp_cem_e18_closed_loop.py
[collector]: cluster/prometheus/independent_pusht_collect.py
[runtime]: cluster/prometheus/independent_pusht_runtime.py
[evaluator]: cluster/prometheus/independent_pusht_evaluate.py
[analyzer]: cluster/prometheus/analyze_independent_pusht.py
[verifier]: cluster/prometheus/verify_independent_pusht_analysis.py
[runner]: cluster/prometheus/run_independent_pusht.sh
[pins]: cluster/prometheus/INDEPENDENT-PINNED-INPUTS.json
[baseline-pilot]: cluster/prometheus/BASELINE-PILOT-STATUS-2026-08-08.md
[early-amendments]: cluster/prometheus/PROTOCOL-IMPLEMENTATION-AMENDMENTS-2026-08-08.md
[p3-lock]: cluster/prometheus/P3-PRE-EXECUTION-LOCK-2026-08-09.md
[m2v2]: cluster/prometheus/M2V2-P2-FEASIBILITY-RESULT-2026-08-12.md
[d1]: cluster/prometheus/ACID-ALTERNATIVE-D1-RESULT-2026-08-15.md
[score-rescue]: cluster/prometheus/ACID-ALTERNATIVE-V2-DIFFUSION-RESCUE-PROTOCOL-2026-08-15.md
[v2-pilot-protocol]: cluster/prometheus/ACID-ALTERNATIVE-V2-RESIDUAL-DIFFUSION-PILOT-PROTOCOL-2026-08-16.md
[v2-result]: cluster/prometheus/ACID-ALTERNATIVE-V2-RESIDUAL-DIFFUSION-PILOT-RESULT-2026-08-16.md
[v3-result]: cluster/prometheus/ACID-ALTERNATIVE-V3-MULTISEED-D2-STAGE-A-RESULT-2026-08-16.md
[e3]: cluster/prometheus/ACID-ALTERNATIVE-E3-EXPLORATORY-D2-CLOSED-LOOP-RESULT-2026-08-16.md
[e4]: cluster/prometheus/ACID-ALTERNATIVE-E4-DIFFUSION-INVERSE-DEVELOPMENT-PROTOCOL-2026-08-16.md
[e5]: cluster/prometheus/ACID-ALTERNATIVE-E5-COUNTERFACTUAL-DIFFUSION-DEVELOPMENT-2026-08-16.md
[e6]: cluster/prometheus/ACID-ALTERNATIVE-E6-QUANTILE-CONSTRAINED-CEM-PROTOCOL-2026-08-16.md
[e6d]: cluster/prometheus/ACID-ALTERNATIVE-E6D-ALL-ITERATIONS-MATCHED-CONTROLS-RESULT-2026-08-17.md
[e7-draft]: cluster/prometheus/ACID-ALTERNATIVE-E7-GOAL-CONDITIONED-DIFFUSION-PROPOSAL-DRAFT-2026-08-17.md
[e7p]: cluster/prometheus/ACID-ALTERNATIVE-E7P-PROPOSAL-SELECTION-RESULT-2026-08-17.md
[e8a]: cluster/prometheus/ACID-ALTERNATIVE-E8A-GAUSSIAN-ANCHORED-DIFFUSION-REFINEMENT-RESULT-2026-08-17.md
[e8d]: cluster/prometheus/ACID-ALTERNATIVE-E8D-GADR-D2-RESULT-2026-08-17.md
[e10v]: cluster/prometheus/ACID-ALTERNATIVE-E10V-PURE-VELOCITY-DIFFUSION-P1-RESULT-2026-08-17.md
[e10m]: cluster/prometheus/ACID-ALTERNATIVE-E10M-MULTISEED-PURE-VELOCITY-P1-RESULT-2026-08-17.md
[e12]: cluster/prometheus/ACID-ALTERNATIVE-E12-STAGE-B-VALIDITY-RESULT-2026-08-22.md
[e14]: cluster/prometheus/ACID-ALTERNATIVE-E14-LONG-HORIZON-SAGE-GATE-B-RESULT-2026-08-23.md
[post-e14]: cluster/prometheus/POST-E14-BOUNDARY-DIAGNOSTIC-RESULT-2026-08-25.md
[e15-data]: cluster/prometheus/E15-BOUNDARY-AWARE-DATA-PREFLIGHT-RESULT-2026-08-25.md
[e15]: cluster/prometheus/ACID-ALTERNATIVE-E15-BOUNDARY-AWARE-LONG-HORIZON-GATE-B-RESULT-2026-08-25.md
[e16]: cluster/prometheus/ACID-ALTERNATIVE-E16-CONTINUATION-DIAGNOSTIC-RESULT-2026-08-27.md
[e17]: cluster/prometheus/ACID-ALTERNATIVE-E17-TRANSITION-STATE-ADAPTER-PREFLIGHT-RESULT-2026-08-27.md
[e19-diagnostic]: cluster/prometheus/ACID-ALTERNATIVE-E19-OFFICIAL-SAGE-DISCREPANCY-DIAGNOSTIC-RESULT-2026-08-30.md
[e19-d2]: cluster/prometheus/ACID-ALTERNATIVE-E19-D2-METHOD-AWARE-DISCREPANCY-REANALYSIS-RESULT-2026-08-30.md
[e19-l1]: cluster/prometheus/E19-L1-EXPOSED-ARTIFACT-LOCALIZATION-RESULT-2026-09-05.md
[e19-r1]: cluster/prometheus/E19-R1-RESET-FIXED-STIMULUS-RESULT-2026-09-05.md
[e19-r2]: cluster/prometheus/E19-R2-LOCALIZATION-RESULT-2026-09-05.md
[e19-r3]: cluster/prometheus/E19-R3-INITIALIZATION-RESULT-2026-09-05.md
[fresh-integration]: cluster/prometheus/E18-FRESH-DRIVER-INTEGRATION-RESULT-2026-09-05.md
[feasibility]: cluster/prometheus/E18-DESIGN-FEASIBILITY-PACKAGE-2026-09-05.md
[capacity]: cluster/prometheus/E18-EXPANDED-CAPACITY-AUDIT-RESULT-2026-09-06.md
