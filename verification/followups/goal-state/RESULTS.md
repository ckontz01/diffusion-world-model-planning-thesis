# Scripted Cube goals and state reconstruction

The two analyses use 25,200 trial records across seeds 6101–6103. All differences are in percentage points of success within 50 commands.

## Primary contrasts

| Contrast | Starts | Estimate and 97.5% interval |
|---|---:|---:|
| Change in copy-only gain, scripted minus recorded Cube | 300 | -16.22 [-21.78, -10.67] |
| Tuned copy-only minus tuned state VAE, recorded Cube | 300 | +5.78 [+2.78, +8.89] |

## Cube controller goals

Each recorded target was more than 4 cm from reset. We kept each scripted target more than 4 cm from that same reset. Distances are straight-line displacements at command 24, shown as median [minimum, maximum] in cm.

| Subset | Starts | Entered push phase | Displacements within 5 cm | Recorded | Scripted |
|---|---:|---:|---:|---:|---:|
| screened | 300 | 296 | 166 | 18.78 [4.04, 43.49] | 12.94 [4.10, 32.24] |
| included | 300 | 296 | 166 | 18.78 [4.04, 43.49] | 12.94 [4.10, 32.24] |
| excluded | 0 | 0 | 0 | — | — |

The phase flag records controller behavior. Releasing a held cube can also move it. Goal images, displacement and grasp can all differ between the two goals.

All four verifiers use weight 0.25. F denotes recorded goals and P24 denotes scripted goals. For each subset we compare the same starts on both sides.

| Subset | Goal | Plain | State only | Commands only | Copy only | Both |
|---|---|---:|---:|---:|---:|---:|
| eligible | F | 473/900 | 476/900 | 723/900 | 714/900 | 718/900 |
| eligible | P24 | 549/900 | 463/900 | 693/900 | 644/900 | 703/900 |
| within5 | F | 309/498 | 336/498 | 425/498 | 416/498 | 423/498 |
| within5 | P24 | 316/498 | 282/498 | 375/498 | 351/498 | 374/498 |
| pushed | F | 466/888 | 466/888 | 711/888 | 702/888 | 707/888 |
| pushed | P24 | 542/888 | 454/888 | 686/888 | 637/888 | 694/888 |
| no_push | F | 7/12 | 10/12 | 12/12 | 12/12 | 11/12 |
| no_push | P24 | 7/12 | 9/12 | 7/12 | 7/12 | 9/12 |

Copy gain compares copy-only with plain CEM. Reduction subtracts the command gain with the copy from the command gain without it. P24−F subtracts the recorded contrast from the scripted contrast. The full-sample P24−F copy gain has a 97.5% interval. All other entries below use 95% descriptive intervals. The within5, pushed and no_push subsets are exploratory.

| Subset | Goal | Copy gain | Commands with copy | Commands without copy | Reduction |
|---|---|---:|---:|---:|---:|
| eligible | F | +26.78 [+22.67, +30.89] | +0.44 [-1.33, +2.22] | +27.44 [+22.89, +32.11] | +27.00 [+22.33, +31.78] |
| eligible | P24 | +10.56 [+7.56, +13.67] | +6.56 [+4.11, +9.11] | +25.56 [+21.67, +29.56] | +19.00 [+14.89, +23.22] |
| eligible | P24-F | -16.22 [-21.78, -10.67] | +6.11 [+3.11, +9.11] | -1.89 [-8.11, +4.22] | -8.00 [-14.56, -1.56] |
| within5 | F | +21.49 [+16.47, +26.51] | +1.41 [-0.80, +3.61] | +17.87 [+12.45, +23.49] | +16.47 [+11.04, +22.09] |
| within5 | P24 | +7.03 [+3.82, +10.24] | +4.62 [+1.81, +7.63] | +18.67 [+14.26, +23.29] | +14.06 [+8.84, +19.48] |
| within5 | P24-F | -14.46 [-20.68, -8.43] | +3.21 [-0.40, +6.83] | +0.80 [-6.43, +7.83] | -2.41 [-10.24, +5.22] |
| pushed | F | +26.58 [+22.41, +30.74] | +0.56 [-1.24, +2.36] | +27.59 [+22.97, +32.21] | +27.03 [+22.30, +31.76] |
| pushed | P24 | +10.70 [+7.66, +13.74] | +6.42 [+3.94, +9.01] | +26.13 [+22.18, +30.07] | +19.71 [+15.54, +23.87] |
| pushed | P24-F | -15.88 [-20.83, -10.92] | +5.86 [+2.82, +8.90] | -1.46 [-7.66, +4.73] | -7.32 [-13.85, -0.90] |
| no_push | F | +41.67 [+33.33, +58.33] | -8.33 [-25.00, +0.00] | +16.67 [+0.00, +33.33] | +25.00 [+0.00, +50.00] |
| no_push | P24 | +0.00 [-25.00, +25.00] | +16.67 [+0.00, +33.33] | -16.67 [-50.00, +16.67] | -33.33 [-75.00, +0.00] |
| no_push | P24-F | -41.67 [-58.33, -33.33] | +25.00 [+0.00, +50.00] | -33.33 [-75.00, +0.00] | -58.33 [-108.33, -16.67] |

## State reconstruction

The VAE reconstructs individual predicted states. Copy-only scores changes between states. Weights were selected separately. Zero uses the plain result. The fixed-weight rows use 0.25 for each verifier. F+M16 averages both PushT goals within each start.

| Task | Goal | Weights | Copy λ | VAE λ | Plain | Copy only | State VAE | Copy − VAE | Copy − plain | VAE − plain |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Cube | F | tuned | 0.25 | 0.1 | 473/900 | 714/900 | 662/900 | +5.78 [+2.78, +8.89] | +26.78 [+22.67, +30.89] | +21.00 [+17.78, +24.22] |
| Cube | F | fixed | 0.25 | 0.25 | 473/900 | 714/900 | 694/900 | +2.22 [-0.11, +4.56] | +26.78 [+22.67, +30.89] | +24.56 [+20.78, +28.44] |
| PushT | F+M16 | tuned | 0.1 | 0.5 | 1451/1800 | 1488/1800 | 1435/1800 | +2.94 [+0.50, +5.39] | +2.06 [+0.22, +3.89] | -0.89 [-3.33, +1.56] |
| PushT | F | tuned | 0.1 | 0.5 | 773/900 | 815/900 | 792/900 | +2.56 [-0.11, +5.22] | +4.67 [+2.44, +6.89] | +2.11 [-1.00, +5.22] |
| PushT | M16 | tuned | 0.1 | 0.5 | 678/900 | 673/900 | 643/900 | +3.33 [-0.44, +7.22] | -0.56 [-3.44, +2.22] | -3.89 [-7.56, -0.22] |
| PushT | F+M16 | fixed | 0.25 | 0.25 | 1451/1800 | 1468/1800 | 1515/1800 | -2.61 [-4.72, -0.50] | +0.94 [-1.28, +3.11] | +3.56 [+1.44, +5.72] |
| PushT | F | fixed | 0.25 | 0.25 | 773/900 | 821/900 | 815/900 | +0.67 [-1.78, +3.11] | +5.33 [+2.56, +8.11] | +4.67 [+2.00, +7.44] |
| PushT | M16 | fixed | 0.25 | 0.25 | 678/900 | 647/900 | 700/900 | -5.89 [-9.44, -2.33] | -3.44 [-6.89, +0.00] | +2.44 [-0.89, +5.78] |

The tuned Cube copy-minus-VAE contrast uses a 97.5% interval. All other entries use 95%. The two primary intervals adjust for two planned contrasts. Each bootstrap resamples whole starts in sorted index order, retaining every seed, arm and paired goal. We use 50,000 draws, PCG64 seed 20261230 and linear percentile interpolation. Intervals condition on the fitted models and selected weights.

The [plan](PLAN.md) was private when the experiments ran. The earlier outcomes were known.

## Paired outcomes and sensitivity to height

For the three fits (6101, 6102, 6103), the scripted-minus-recorded changes in the copy-only gain were -15.67, -16.33, -16.67 points. On recorded Cube the tuned copy-only verifier solved 82 trials the tuned VAE missed and missed 30 the VAE solved. Its leads by fit were +8.00, +4.00, +5.33 points.

We chose the height split after seeing the results. The screen measures the change in the cube center. Horizontal displacement exceeded 4 cm on 295 starts. All intervals in this table are descriptive 95% intervals.

| Scripted target height | Starts | Contrast | Estimate and interval |
|---|---:|---|---:|
| drop > 4 cm | 168 | copy over plain, recorded | +9.52 [+6.55, +12.70] |
| drop > 4 cm | 168 | copy over plain, scripted | +9.72 [+6.15, +13.49] |
| drop > 4 cm | 168 | change in gain | +0.20 [-4.56, +4.96] |
| drop > 4 cm | 168 | commands given copy, scripted | +3.37 [+0.79, +5.95] |
| within 4 cm | 132 | copy over plain, recorded | +48.74 [+41.92, +55.56] |
| within 4 cm | 132 | copy over plain, scripted | +11.62 [+6.82, +16.67] |
| within 4 cm | 132 | change in gain | -37.12 [-44.95, -29.04] |
| within 4 cm | 132 | commands given copy, scripted | +10.61 [+6.06, +15.15] |

## Weight selection

Each row uses the same development starts at every weight. PushT combines both goals. We kept the lowest weight tied for the most successes.

| Task | Method | Trials per weight | 0 | 0.005 | 0.04 | 0.07 | 0.1 | 0.25 | 0.5 | 1 | 2 | Selected |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| cube | copy | 50 | 34 | 39 | 43 | 44 | 46 | 47 | 47 | 44 | 41 | 0.25 |
| cube | vae | 50 | 34 | 36 | 43 | 44 | 45 | 44 | 44 | 42 | 41 | 0.1 |
| pusht | copy | 100 | 79 | 80 | 80 | 80 | 83 | 79 | 79 | 59 | 37 | 0.1 |
| pusht | vae | 100 | 79 | 78 | 77 | 79 | 80 | 82 | 83 | 50 | 23 | 0.5 |

## Compute

| Stage | GPU seconds | GPU hours |
|---|---:|---:|
| Pilots and retries | 316 | 0.09 |
| Scripted goals, rendering and tests | 57,342 | 15.93 |
| VAE development | 9,196 | 2.55 |
| VAE test | 40,085 | 11.13 |
| VAE training | 2,288 | 0.64 |
| Total | 109,227 | 30.34 |

The total covers these follow-ups only, including the pilots and failed GPU starts. Peak tensor allocations were 1.28 GiB during VAE training and 0.47 GiB during evaluation. Timing depends on shared cluster load.

| Task | VAE weight | Tuned | Trials | Median first solve (s) |
|---|---:|---|---:|---:|
| cube | 0.1 | yes | 900 | 4.84 |
| cube | 0.25 | no | 900 | 4.70 |
| push | 0.25 | no | 1800 | 4.61 |
| push | 0.5 | yes | 1800 | 4.64 |
