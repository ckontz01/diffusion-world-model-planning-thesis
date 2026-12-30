# How Goals and Planners Shape World Model Rankings

**Christoforos Kontzias · University of Cyprus · Analysis supplement v1.8.0**

[Figure 5 and reset checks](geometry/README.md) · [Hit counts](followup/counts.csv) · [Paired estimates](followup/estimates.csv) · [Trial records](followup/data/trials.csv) · [Methods](followup/README.md) · [Earlier studies](rankings/README.md)

On PushT, which model wins depends in part on what the planner rewards. With the PushT weights released by Zhou et al., DINO-WM led Le-WM on both goal sets under CEM. When CEM ranked sequences by the visual prediction alone, Le-WM led on demonstration goals and DINO-WM still led on controller goals. The model continued to receive the pusher’s position and velocity.

The broader question is how much a change of goals moves the success gap between the models. The table shows how much **more** that gap moved under CEM than under each search using shared diffusion proposals, in percentage points. All three planners scored 9,000 candidate sequences per decision.

| Comparison at action 50 | CEM minus D9k | CEM minus D+CEM |
| --- | ---: | ---: |
| PushT, Zhou et al. DINO-WM versus released Le-WM | +9.08 [3.33, 14.83] | +6.08 [0.50, 11.67] |
| PushT, Oberweger et al. DINO-WM versus the mean of two Le-WM fits trained without the evaluation episodes | +17.46 [11.04, 23.88] | +16.79 [10.83, 22.79] |
| Reacher, DINO-WM versus Le-WM | +9.92 [2.83, 17.08] | +10.33 [3.00, 17.67] |

Each row uses 400 paired starts. The 97.5% paired intervals quantify uncertainty over starts for each of two planned contrasts per row. The Reacher analysis followed an earlier comparison on 200 of these starts. [Results for each half](followup/README.md#reacher) show how the estimates vary across the two sets.

## Which PushT starts account for the change in ranking?

We grouped 800 starts by the initial distance from the block to its demonstration target. We kept each start in the same group when we switched to the random-controller goal. With standard CEM, the change in success rates favored visual DINO-WM over Le-WM by 30.61 percentage points in the 379 starts below 20 pixels, compared with 7.21 points in the other 421 starts. This post hoc comparison concerns the visual checkpoint from Oberweger et al. The table above reports separate comparisons.

Version 1.8.0 adds the [paired analysis](geometry/README.md), [Figure 5 data](geometry/figure5.csv), [planner comparisons and reset checks](geometry/results.txt) and an independent check on the change in relative error reduction. All use existing outcomes. The compute totals are unchanged.

## Reproduce the analysis

Open the folder containing this file. Create a fresh 64-bit Python 3.10 virtual environment and activate it. The isolated checks need NumPy installed inside that environment. Keep Python assertions enabled.

~~~sh
python -m pip install -r requirements.txt
python verify.py
~~~

After installation, all checks run offline on a CPU. The full command verifies the archive hashes, analyzes the recorded outcomes, checks model comparisons and decision replays, and reconciles the compute ledgers. It finishes with `All analysis, table and compute checks passed.`

| To check | Command |
| --- | --- |
| Figure 5, planner contrasts, reset counts and relative error reduction | `python verify.py --geometry-only` |
| The 36,000 follow-up trials and their controls | `python verify.py --followup-only` |
| The v1.6.0 comparisons and supporting controls | `python verify.py --rankings-only` |
| Counts for the earlier PushT comparisons, using only the standard library | `python rankings/overview.py` |
| Save regenerated follow-up counts, estimates and compute totals in a new directory | `python followup/verify.py --output reproduced` |
| Save the earlier model comparisons and replay tables in a new directory | `python rankings/verify.py --output earlier` |

## Find a result

- [Two-task comparisons](followup/README.md) include the score ablation, alternate DINO-WM configuration, episode-excluded Le-WM fits, single-draw control and equal-budget Reacher study.
- [Paired model comparisons](rankings/README.md) cover the two PushT cohorts, SMWM, proposal sharing, the rate-matched control, additional goal sets, training exposure, replay and the earlier Reacher test. See the [data dictionary](rankings/data/README.md) for variable definitions.
- [Earlier studies](original/README.md) include PRISM, proposal diagnostics and training checks. The equal-budget studies cover [Le-WM on PushT](original/budget/README.md), [DINO-WM on PushT](dino/README.md) and [Le-WM on Cube](cube/README.md). Their guides and table numbers refer to those studies.
- [Earlier compute](rankings/compute/summary.csv) and [follow-up compute](followup/compute.csv) sum to 8,828,531 GPU-seconds, or **2,452.37 GPU-hours**. The first row of the earlier ledger already includes the [historical subtotal](compute.csv).

## Scope and attribution

This package reproduces the analyses from saved measurements. Collecting new trials or retraining models requires separate simulators, source datasets, model weights and execution code. The archive excludes those assets, raw images and full action traces. Some historical diagnostics are available only in aggregate.

The [MIT license](LICENSE) covers the project’s original software and documentation. See the [checkpoint sources](rankings/METHODS.md#checkpoint-sources), [additional model details](followup/README.md#pusht), [asset register](original/ASSETS.md), [file provenance](original/asset-sources.csv), [third-party notices](original/THIRD_PARTY_NOTICES.md) and [runtime inventory](original/runtime-licenses.csv) for upstream work and terms. When citing these results, please identify the version of the supplement used.
