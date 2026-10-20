# WM-DIAG2-TIME — complete fixed saved-data discovery

All128 task/backbone evaluations,64 physical source parents shared across backbones (32/task), all four settings. Candidates and two draws are not independent parents. MIN is the sole proposed rule; all five fixed-time controls are retained without selecting a best horizon. All cohorts are exposed discovery; PushT is a contrast, not held-out transfer.

Primary: MIN minus same-arithmetic endpoint25 (F25). Historical P0 remains authoritative and separate. New descriptive paired intervals: seed2026101702,10000 shared task-source resamples; no confirmatory/multiplicity/architecture/independent-training-seed claim. Every selected identity keeps its complete25-action chunk and unchanged native stopping/tail to50 actions.

## pusht / dinowm_noprop

Original P0 76.562% interval [0.609375, 0.90625]; O0 73.438% interval [0.578125, 0.875]; original O0-P0 {"ci95_percentile": [-0.125, 0.0625], "gains": 1, "losses": 2, "mean": -0.03125, "parent_effects": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, -1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -1.0, 0.0], "ties": 29}. Original estimates/intervals copied, not rerun.
Endpoint bridge: 0 changed choices; max absolute native cost difference 2.38418579e-07; F25-P0 +0.000 pp; historical/CPU endpoint minimum-tie parents 0/0.

| Rule/reference | Success | vs F25; G/L/T | vs P0; G/L/T | Agree P0 / O0 / native | Prefix / tail / failed draws |
|---|---:|---|---|---|---|
| F5 | 48.438% | -28.125 pp; 0/10/22 | -28.125 pp; 0/10/22 | 3.125% / 0.000% / 0.000% | 14 / 17 / 33 |
| F10 | 42.188% | -34.375 pp; 0/12/20 | -34.375 pp; 0/12/20 | 9.375% / 15.625% / 0.000% | 20 / 7 / 37 |
| F15 | 53.125% | -23.438 pp; 1/10/21 | -23.438 pp; 1/10/21 | 15.625% / 0.000% / 3.125% | 26 / 8 / 30 |
| F20 | 71.875% | -4.688 pp; 2/4/26 | -4.688 pp; 2/4/26 | 18.750% / 6.250% / 6.250% | 32 / 14 / 18 |
| F25 | 76.562% | +0.000 pp; 0/0/32 | +0.000 pp; 0/0/32 | 100.000% / 18.750% / 6.250% | 32 / 17 / 15 |
| MIN | 64.062% | -12.500 pp; 1/5/26 | -12.500 pp; 1/5/26 | 56.250% / 6.250% / 6.250% | 28 / 13 / 23 |
| P0 | 76.562% | +0.000 pp; 0/0/32 | +0.000 pp; 0/0/32 | 100.000% / 18.750% / 6.250% | 32 / 17 / 15 |
| O0 | 73.438% | -3.125 pp; 1/2/29 | -3.125 pp; 1/2/29 | 18.750% / 100.000% / 3.125% | 44 / 3 / 17 |
| native | 67.188% | -9.375 pp; 1/5/26 | -9.375 pp; 1/5/26 | 6.250% / 3.125% / 100.000% | 36 / 7 / 21 |

| New comparison | Difference [descriptive95% paired interval] | Parent gains/losses/ties |
|---|---|---|
| MIN-F10 | +21.875 pp [+1.562 pp, +42.188 pp] | 11/3/18 |
| MIN-F15 | +10.938 pp [-7.812 pp, +29.688 pp] | 7/3/22 |
| MIN-F20 | -7.812 pp [-23.438 pp, +7.812 pp] | 4/5/23 |
| MIN-F25 (primary) | -12.500 pp [-26.562 pp, -1.562 pp] | 1/5/26 |
| MIN-F5 | +15.625 pp [+0.000 pp, +31.250 pp] | 7/2/23 |
| MIN-P0 | -12.500 pp [-26.562 pp, -1.562 pp] | 1/5/26 |

Attaining-time distributions count earliest sampled trajectory minima for the selected complete candidate, not success/hit clocks. Actual success can fall between samples.

| Rule/reference | Earliest candidate-MIN time counts5/10/15/20/25 | Success strictly before25 draws | Oracle terminal absorbed parents | Oracle absorbed at candidate-MIN time parents |
|---|---|---:|---:|---:|
| F5 | 14 / 4 / 4 / 3 / 7 | 12 | 6 | 5 |
| F10 | 9 / 6 / 6 / 5 / 6 | 20 | 10 | 7 |
| F15 | 8 / 4 / 10 / 3 / 7 | 26 | 13 | 9 |
| F20 | 7 / 2 / 3 / 8 / 12 | 32 | 16 | 7 |
| F25 | 5 / 2 / 2 / 2 / 21 | 30 | 15 | 13 |
| MIN | 9 / 3 / 3 / 1 / 16 | 28 | 14 | 13 |
| P0 | 5 / 2 / 2 / 2 / 21 | 30 | 15 | 13 |
| O0 | 8 / 3 / 1 / 5 / 15 | 30 | 15 | 12 |
| native | 5 / 2 / 1 / 5 / 19 | 26 | 13 | 12 |

Recorded MIN transitions from each baseline (draw descriptions, not independent sample size or causal effects):

- F25 → MIN: `{"failure -> failure": 14, "failure -> tail_success": 1, "prefix_success -> failure": 5, "prefix_success -> prefix_success": 26, "prefix_success -> tail_success": 1, "tail_success -> failure": 4, "tail_success -> prefix_success": 2, "tail_success -> tail_success": 11}`.
- P0 → MIN: `{"failure -> failure": 14, "failure -> tail_success": 1, "prefix_success -> failure": 5, "prefix_success -> prefix_success": 26, "prefix_success -> tail_success": 1, "tail_success -> failure": 4, "tail_success -> prefix_success": 2, "tail_success -> tail_success": 11}`.

## pusht / lewm

Original P0 50.000% interval [0.328125, 0.671875]; O0 59.375% interval [0.4375, 0.75]; original O0-P0 {"ci95_percentile": [-0.03125, 0.234375], "gains": 6, "losses": 2, "mean": 0.09375, "parent_effects": [-0.5, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, -1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.5, 0.0, 0.0, 0.5, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.5, 0.0], "ties": 24}. Original estimates/intervals copied, not rerun.
Endpoint bridge: 0 changed choices; max absolute native cost difference 3.05175781e-05; F25-P0 +0.000 pp; historical/CPU endpoint minimum-tie parents 0/0.

| Rule/reference | Success | vs F25; G/L/T | vs P0; G/L/T | Agree P0 / O0 / native | Prefix / tail / failed draws |
|---|---:|---|---|---|---|
| F5 | 46.875% | -3.125 pp; 4/4/24 | -3.125 pp; 4/4/24 | 6.250% / 6.250% / 0.000% | 20 / 10 / 34 |
| F10 | 48.438% | -1.562 pp; 4/4/24 | -1.562 pp; 4/4/24 | 6.250% / 18.750% / 0.000% | 24 / 7 / 33 |
| F15 | 43.750% | -6.250 pp; 2/4/26 | -6.250 pp; 2/4/26 | 9.375% / 15.625% / 0.000% | 22 / 6 / 36 |
| F20 | 50.000% | +0.000 pp; 2/2/28 | +0.000 pp; 2/2/28 | 21.875% / 12.500% / 0.000% | 24 / 8 / 32 |
| F25 | 50.000% | +0.000 pp; 0/0/32 | +0.000 pp; 0/0/32 | 100.000% / 3.125% / 21.875% | 22 / 10 / 32 |
| MIN | 50.000% | +0.000 pp; 0/0/32 | +0.000 pp; 0/0/32 | 93.750% / 6.250% / 21.875% | 22 / 10 / 32 |
| P0 | 50.000% | +0.000 pp; 0/0/32 | +0.000 pp; 0/0/32 | 100.000% / 3.125% / 21.875% | 22 / 10 / 32 |
| O0 | 59.375% | +9.375 pp; 6/2/24 | +9.375 pp; 6/2/24 | 3.125% / 100.000% / 0.000% | 34 / 4 / 26 |
| native | 48.438% | -1.562 pp; 2/2/28 | -1.562 pp; 2/2/28 | 21.875% / 0.000% / 100.000% | 18 / 13 / 33 |

| New comparison | Difference [descriptive95% paired interval] | Parent gains/losses/ties |
|---|---|---|
| MIN-F10 | +1.562 pp [-12.500 pp, +17.188 pp] | 4/4/24 |
| MIN-F15 | +6.250 pp [-6.250 pp, +20.312 pp] | 4/2/26 |
| MIN-F20 | +0.000 pp [-9.375 pp, +9.375 pp] | 2/2/28 |
| MIN-F25 (primary) | +0.000 pp [+0.000 pp, +0.000 pp] | 0/0/32 |
| MIN-F5 | +3.125 pp [-12.500 pp, +18.750 pp] | 4/4/24 |
| MIN-P0 | +0.000 pp [+0.000 pp, +0.000 pp] | 0/0/32 |

Attaining-time distributions count earliest sampled trajectory minima for the selected complete candidate, not success/hit clocks. Actual success can fall between samples.

| Rule/reference | Earliest candidate-MIN time counts5/10/15/20/25 | Success strictly before25 draws | Oracle terminal absorbed parents | Oracle absorbed at candidate-MIN time parents |
|---|---|---:|---:|---:|
| F5 | 8 / 1 / 1 / 6 / 16 | 18 | 9 | 5 |
| F10 | 4 / 4 / 4 / 5 / 15 | 24 | 12 | 6 |
| F15 | 4 / 1 / 5 / 3 / 19 | 22 | 11 | 7 |
| F20 | 3 / 0 / 2 / 3 / 24 | 24 | 12 | 7 |
| F25 | 1 / 0 / 0 / 1 / 30 | 18 | 9 | 8 |
| MIN | 2 / 0 / 0 / 1 / 29 | 18 | 9 | 8 |
| P0 | 1 / 0 / 0 / 1 / 30 | 18 | 9 | 8 |
| O0 | 1 / 2 / 0 / 5 / 24 | 30 | 15 | 12 |
| native | 1 / 0 / 0 / 0 / 31 | 16 | 8 | 7 |

Recorded MIN transitions from each baseline (draw descriptions, not independent sample size or causal effects):

- F25 → MIN: `{"failure -> failure": 32, "prefix_success -> prefix_success": 22, "tail_success -> tail_success": 10}`.
- P0 → MIN: `{"failure -> failure": 32, "prefix_success -> prefix_success": 22, "tail_success -> tail_success": 10}`.

## reacher / dinowm_noprop

Original P0 73.438% interval [0.609375, 0.859375]; O0 95.312% interval [0.875, 1.0]; original O0-P0 {"ci95_percentile": [0.109375, 0.34375], "gains": 10, "losses": 0, "mean": 0.21875, "parent_effects": [0.0, 0.5, 1.0, 0.0, 0.5, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.5, 0.0, 0.0, 0.0, 0.0, 0.5, 1.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.5, 0.5], "ties": 22}. Original estimates/intervals copied, not rerun.
Endpoint bridge: 0 changed choices; max absolute native cost difference 4.76837158e-07; F25-P0 +0.000 pp; historical/CPU endpoint minimum-tie parents 0/0.

| Rule/reference | Success | vs F25; G/L/T | vs P0; G/L/T | Agree P0 / O0 / native | Prefix / tail / failed draws |
|---|---:|---|---|---|---|
| F5 | 64.062% | -9.375 pp; 7/11/14 | -9.375 pp; 7/11/14 | 0.000% / 3.125% / 0.000% | 22 / 19 / 23 |
| F10 | 70.312% | -3.125 pp; 7/8/17 | -3.125 pp; 7/8/17 | 6.250% / 15.625% / 0.000% | 22 / 23 / 19 |
| F15 | 73.438% | +0.000 pp; 7/8/17 | +0.000 pp; 7/8/17 | 3.125% / 9.375% / 3.125% | 26 / 21 / 17 |
| F20 | 75.000% | +1.562 pp; 7/6/19 | +1.562 pp; 7/6/19 | 3.125% / 3.125% / 9.375% | 28 / 20 / 16 |
| F25 | 73.438% | +0.000 pp; 0/0/32 | +0.000 pp; 0/0/32 | 100.000% / 12.500% / 0.000% | 26 / 21 / 17 |
| MIN | 76.562% | +3.125 pp; 2/1/29 | +3.125 pp; 2/1/29 | 84.375% / 12.500% / 0.000% | 30 / 19 / 15 |
| P0 | 73.438% | +0.000 pp; 0/0/32 | +0.000 pp; 0/0/32 | 100.000% / 12.500% / 0.000% | 26 / 21 / 17 |
| O0 | 95.312% | +21.875 pp; 10/0/22 | +21.875 pp; 10/0/22 | 12.500% / 100.000% / 3.125% | 50 / 11 / 3 |
| native | 78.125% | +4.688 pp; 7/5/20 | +4.688 pp; 7/5/20 | 0.000% / 3.125% / 100.000% | 26 / 24 / 14 |

| New comparison | Difference [descriptive95% paired interval] | Parent gains/losses/ties |
|---|---|---|
| MIN-F10 | +6.250 pp [-10.938 pp, +23.438 pp] | 8/6/18 |
| MIN-F15 | +3.125 pp [-15.625 pp, +21.875 pp] | 8/6/18 |
| MIN-F20 | +1.562 pp [-14.062 pp, +15.625 pp] | 6/5/21 |
| MIN-F25 (primary) | +3.125 pp [-3.125 pp, +10.938 pp] | 2/1/29 |
| MIN-F5 | +12.500 pp [-6.250 pp, +29.688 pp] | 10/5/17 |
| MIN-P0 | +3.125 pp [-3.125 pp, +10.938 pp] | 2/1/29 |

Attaining-time distributions count earliest sampled trajectory minima for the selected complete candidate, not success/hit clocks. Actual success can fall between samples.

| Rule/reference | Earliest candidate-MIN time counts5/10/15/20/25 | Success strictly before25 draws | Oracle terminal absorbed parents | Oracle absorbed at candidate-MIN time parents |
|---|---|---:|---:|---:|
| F5 | 14 / 1 / 3 / 2 / 12 | 18 | 9 | 7 |
| F10 | 4 / 6 / 5 / 5 / 12 | 20 | 10 | 4 |
| F15 | 2 / 1 / 10 / 5 / 14 | 22 | 11 | 7 |
| F20 | 2 / 0 / 0 / 11 / 19 | 26 | 13 | 10 |
| F25 | 0 / 0 / 0 / 0 / 32 | 22 | 11 | 11 |
| MIN | 4 / 1 / 0 / 0 / 27 | 26 | 13 | 12 |
| P0 | 0 / 0 / 0 / 0 / 32 | 22 | 11 | 11 |
| O0 | 2 / 1 / 3 / 4 / 22 | 38 | 19 | 14 |
| native | 0 / 0 / 0 / 0 / 32 | 18 | 9 | 9 |

Recorded MIN transitions from each baseline (draw descriptions, not independent sample size or causal effects):

- F25 → MIN: `{"failure -> failure": 14, "failure -> prefix_success": 3, "prefix_success -> prefix_success": 26, "tail_success -> failure": 1, "tail_success -> prefix_success": 1, "tail_success -> tail_success": 19}`.
- P0 → MIN: `{"failure -> failure": 14, "failure -> prefix_success": 3, "prefix_success -> prefix_success": 26, "tail_success -> failure": 1, "tail_success -> prefix_success": 1, "tail_success -> tail_success": 19}`.

## reacher / lewm

Original P0 71.875% interval [0.578125, 0.84375]; O0 92.188% interval [0.828125, 1.0]; original O0-P0 {"ci95_percentile": [0.078125, 0.34375], "gains": 10, "losses": 1, "mean": 0.203125, "parent_effects": [0.0, 0.0, 1.0, 0.0, 0.0, 1.0, 0.5, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.5, 0.0, 0.0, 0.0, 0.0, 0.0, -0.5, 0.0, 0.0, 1.0, 0.5, 0.5, 0.5, 0.5, 1.0], "ties": 21}. Original estimates/intervals copied, not rerun.
Endpoint bridge: 0 changed choices; max absolute native cost difference 6.10351562e-05; F25-P0 +0.000 pp; historical/CPU endpoint minimum-tie parents 0/0.

| Rule/reference | Success | vs F25; G/L/T | vs P0; G/L/T | Agree P0 / O0 / native | Prefix / tail / failed draws |
|---|---:|---|---|---|---|
| F5 | 65.625% | -6.250 pp; 6/8/18 | -6.250 pp; 6/8/18 | 9.375% / 9.375% / 0.000% | 26 / 16 / 22 |
| F10 | 64.062% | -7.812 pp; 3/7/22 | -7.812 pp; 3/7/22 | 6.250% / 3.125% / 0.000% | 22 / 19 / 23 |
| F15 | 68.750% | -3.125 pp; 3/4/25 | -3.125 pp; 3/4/25 | 6.250% / 6.250% / 0.000% | 22 / 22 / 20 |
| F20 | 59.375% | -12.500 pp; 4/8/20 | -12.500 pp; 4/8/20 | 3.125% / 9.375% / 6.250% | 20 / 18 / 26 |
| F25 | 71.875% | +0.000 pp; 0/0/32 | +0.000 pp; 0/0/32 | 100.000% / 18.750% / 0.000% | 26 / 20 / 18 |
| MIN | 71.875% | +0.000 pp; 0/0/32 | +0.000 pp; 0/0/32 | 87.500% / 18.750% / 0.000% | 30 / 16 / 18 |
| P0 | 71.875% | +0.000 pp; 0/0/32 | +0.000 pp; 0/0/32 | 100.000% / 18.750% / 0.000% | 26 / 20 / 18 |
| O0 | 92.188% | +20.312 pp; 10/1/21 | +20.312 pp; 10/1/21 | 18.750% / 100.000% / 3.125% | 54 / 5 / 5 |
| native | 70.312% | -1.562 pp; 5/5/22 | -1.562 pp; 5/5/22 | 0.000% / 3.125% / 100.000% | 18 / 27 / 19 |

| New comparison | Difference [descriptive95% paired interval] | Parent gains/losses/ties |
|---|---|---|
| MIN-F10 | +7.812 pp [-4.688 pp, +20.312 pp] | 7/3/22 |
| MIN-F15 | +3.125 pp [-6.250 pp, +12.500 pp] | 4/3/25 |
| MIN-F20 | +12.500 pp [-1.562 pp, +28.125 pp] | 8/4/20 |
| MIN-F25 (primary) | +0.000 pp [+0.000 pp, +0.000 pp] | 0/0/32 |
| MIN-F5 | +6.250 pp [-10.938 pp, +23.438 pp] | 8/6/18 |
| MIN-P0 | +0.000 pp [+0.000 pp, +0.000 pp] | 0/0/32 |

Attaining-time distributions count earliest sampled trajectory minima for the selected complete candidate, not success/hit clocks. Actual success can fall between samples.

| Rule/reference | Earliest candidate-MIN time counts5/10/15/20/25 | Success strictly before25 draws | Oracle terminal absorbed parents | Oracle absorbed at candidate-MIN time parents |
|---|---|---:|---:|---:|
| F5 | 9 / 5 / 5 / 5 / 8 | 24 | 12 | 8 |
| F10 | 2 / 10 / 6 / 3 / 11 | 22 | 11 | 8 |
| F15 | 3 / 1 / 13 / 4 / 11 | 18 | 9 | 6 |
| F20 | 2 / 1 / 1 / 10 / 18 | 16 | 8 | 4 |
| F25 | 2 / 0 / 0 / 1 / 29 | 26 | 13 | 12 |
| MIN | 3 / 1 / 1 / 1 / 26 | 30 | 15 | 11 |
| P0 | 2 / 0 / 0 / 1 / 29 | 26 | 13 | 12 |
| O0 | 3 / 0 / 1 / 2 / 26 | 46 | 23 | 20 |
| native | 1 / 0 / 0 / 0 / 31 | 14 | 7 | 6 |

Recorded MIN transitions from each baseline (draw descriptions, not independent sample size or causal effects):

- F25 → MIN: `{"failure -> failure": 18, "prefix_success -> prefix_success": 26, "tail_success -> prefix_success": 4, "tail_success -> tail_success": 16}`.
- P0 → MIN: `{"failure -> failure": 18, "prefix_success -> prefix_success": 26, "tail_success -> prefix_success": 4, "tail_success -> tail_success": 16}`.

## Every parent — no exclusions

Each selected candidate retains its full accepted25-action chunk and original50-action outcome. All candidate/time costs, exact ties, source/representation identities, outcome clocks and bridge residuals are preserved in DERIVED-RESULTS.json. “MIN time” is the earliest minimum of the selected candidate’s predicted curve, not a physical stopping instruction.

### pusht / lewm / parent0 (WM-DIAG0-A2-v1:pusht:root-000)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `ef3891216941f610eaa89ba077d55175e22f5a0af51d16cb764be92cad759ef3`; accepted seal `02a967cc1f360554ddfb27826f16a33f5abf4adeb342f26730825960cc6bee20`. F25/P0 indices 1/1; max cost bridge residual 7.62939453e-06.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 6 / `93039ca17e9b2206579b4c7b2e9c7eb8508de80b5f4b02deb5eef39bc70aa0dc` | 273.49664 / 189.65382 / 152.0007 / 46.929756 / 19.320831 | 25 | [1, 0]; 0.5 | tail_success @50 (50); failure @None (50) | False / False |
| F10 | 2 / `a656563d711d95352484cd247ae1c9053530b445b7f262de9307037f22ea855d` | 277.34253 / 185.45044 / 139.14104 / 43.038589 / 19.122808 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 2 / `a656563d711d95352484cd247ae1c9053530b445b7f262de9307037f22ea855d` | 277.34253 / 185.45044 / 139.14104 / 43.038589 / 19.122808 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 2 / `a656563d711d95352484cd247ae1c9053530b445b7f262de9307037f22ea855d` | 277.34253 / 185.45044 / 139.14104 / 43.038589 / 19.122808 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `4aeac1053a334c0fe92d60fbfaf92b5d32293a4fd6cc5349bf9869f563b8d108` | 274.72467 / 190.51065 / 169.16479 / 52.359829 / 19.061562 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @29 (29) | False / False |
| MIN | 1 / `4aeac1053a334c0fe92d60fbfaf92b5d32293a4fd6cc5349bf9869f563b8d108` | 274.72467 / 190.51065 / 169.16479 / 52.359829 / 19.061562 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @29 (29) | False / False |
| P0 | 1 / `4aeac1053a334c0fe92d60fbfaf92b5d32293a4fd6cc5349bf9869f563b8d108` | 274.72467 / 190.51065 / 169.16479 / 52.359829 / 19.061562 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @29 (29) | False / False |
| O0 | 2 / `a656563d711d95352484cd247ae1c9053530b445b7f262de9307037f22ea855d` | 277.34253 / 185.45044 / 139.14104 / 43.038589 / 19.122808 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| native | 0 / `aec7ea40e1b283fed40117da7e22a0d893cc00eb46455954126e24459de9eece` | 276.14136 / 191.71494 / 156.93851 / 47.359932 / 19.244865 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @35 (35) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / lewm / parent1 (WM-DIAG0-A2-v1:pusht:root-001)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `a1aa5c2785cf03951da9abe934acc38ef0cbec76f04e3540e3b4718be9663937`; accepted seal `384dff6f50ebef509058c637c1d03e6166013724c514c4569484fd9478a4b108`. F25/P0 indices 0/0; max cost bridge residual 4.76837158e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 13 / `4d7ed36ede2184bf60446652d4359dadb6798eb160b86d736e3a6e4efcf1e5c8` | 20.580677 / 9.0484095 / 9.0546141 / 8.45261 / 9.2651291 | 20 | [1, 1]; 1.0 | tail_success @46 (46); tail_success @36 (36) | False / False |
| F10 | 6 / `6e32d1ac720a644c874deb10be44d34af8e5b2e250c87e3adb15c55ea189c840` | 24.486717 / 7.8238354 / 6.6677313 / 5.6838789 / 4.4643087 | 25 | [1, 1]; 1.0 | tail_success @47 (47); tail_success @44 (44) | False / False |
| F15 | 6 / `6e32d1ac720a644c874deb10be44d34af8e5b2e250c87e3adb15c55ea189c840` | 24.486717 / 7.8238354 / 6.6677313 / 5.6838789 / 4.4643087 | 25 | [1, 1]; 1.0 | tail_success @47 (47); tail_success @44 (44) | False / False |
| F20 | 6 / `6e32d1ac720a644c874deb10be44d34af8e5b2e250c87e3adb15c55ea189c840` | 24.486717 / 7.8238354 / 6.6677313 / 5.6838789 / 4.4643087 | 25 | [1, 1]; 1.0 | tail_success @47 (47); tail_success @44 (44) | False / False |
| F25 | 0 / `1eaebdaaec183b3f9daa024ecc59f4b48ae6f691c4a60098ece9057496d819bd` | 24.665115 / 8.4008932 / 7.1633511 / 6.0805469 / 4.435761 | 25 | [1, 0]; 0.5 | tail_success @43 (43); failure @None (50) | False / False |
| MIN | 0 / `1eaebdaaec183b3f9daa024ecc59f4b48ae6f691c4a60098ece9057496d819bd` | 24.665115 / 8.4008932 / 7.1633511 / 6.0805469 / 4.435761 | 25 | [1, 0]; 0.5 | tail_success @43 (43); failure @None (50) | False / False |
| P0 | 0 / `1eaebdaaec183b3f9daa024ecc59f4b48ae6f691c4a60098ece9057496d819bd` | 24.665115 / 8.4008932 / 7.1633511 / 6.0805469 / 4.435761 | 25 | [1, 0]; 0.5 | tail_success @43 (43); failure @None (50) | False / False |
| O0 | 12 / `66d25954bfa810ca16a0556857bf9ca867893fd2c8037423e5c172bfd74f6127` | 28.52055 / 14.408857 / 8.979517 / 6.8251996 / 7.4196711 | 20 | [1, 0]; 0.5 | tail_success @27 (27); failure @None (50) | False / False |
| native | 0 / `1eaebdaaec183b3f9daa024ecc59f4b48ae6f691c4a60098ece9057496d819bd` | 24.665115 / 8.4008932 / 7.1633511 / 6.0805469 / 4.435761 | 25 | [1, 0]; 0.5 | tail_success @43 (43); failure @None (50) | False / False |

Historical minimum ties [0]; F25 minimum ties [0]; MIN candidate ties [0]; MIN selected candidate time ties [25].

### pusht / lewm / parent2 (WM-DIAG0-A2-v1:pusht:root-002)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `7e35579dbc3390fd438c61dd041066c96115209a86b5d9906b56ca2ea35d9128`; accepted seal `7f6e4930620c8c112ed7bdceb593710670b9d756b7b3eb5aa4aaedb8fbc055a1`. F25/P0 indices 1/1; max cost bridge residual 1.90734863e-06.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 10 / `2a5b4d8bb96bb82e2d655316fbdce8c289ae6f908f939a6d0bc3ba6fe525b740` | 49.960442 / 40.833 / 41.602108 / 22.272676 / 13.57776 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 14 / `1c8561fea66e31cdfe68521dcaeeebc5929deaff4748099bb7f8858e3daad3d1` | 62.407478 / 31.006559 / 22.865498 / 32.244015 / 55.154953 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 14 / `1c8561fea66e31cdfe68521dcaeeebc5929deaff4748099bb7f8858e3daad3d1` | 62.407478 / 31.006559 / 22.865498 / 32.244015 / 55.154953 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 1 / `19a8df7eae372daa83a56d1f10728c8c6b3266eee20f7ef9dc562e92bdcbbcd4` | 61.710808 / 40.446022 / 38.064156 / 15.391448 / 7.1360416 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `19a8df7eae372daa83a56d1f10728c8c6b3266eee20f7ef9dc562e92bdcbbcd4` | 61.710808 / 40.446022 / 38.064156 / 15.391448 / 7.1360416 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 1 / `19a8df7eae372daa83a56d1f10728c8c6b3266eee20f7ef9dc562e92bdcbbcd4` | 61.710808 / 40.446022 / 38.064156 / 15.391448 / 7.1360416 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `19a8df7eae372daa83a56d1f10728c8c6b3266eee20f7ef9dc562e92bdcbbcd4` | 61.710808 / 40.446022 / 38.064156 / 15.391448 / 7.1360416 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 5 / `d61b7f40a218f353cd8dd40d1e7926775b84baf4556779d86a9119cade785a0b` | 53.651634 / 42.160378 / 42.989811 / 15.433533 / 7.2917118 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| native | 0 / `0471a00b79c5fddbcc2cea42f2a6d3dc6212ee88529209135b884e117a8de681` | 55.10363 / 44.225624 / 40.707893 / 18.319641 / 7.2358389 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / lewm / parent3 (WM-DIAG0-A2-v1:pusht:root-003)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `229830e3cb13dfdc839aeda26bbd1dfd6cd0dd72a63eaa159f6db8837c9f5102`; accepted seal `ee274caf17ccdfb8bd48e210ed2d574e25d8220974f5c615cf33a1b9d6d888ac`. F25/P0 indices 1/1; max cost bridge residual 9.53674316e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 14 / `dccbcc9f746f36dc8a4f0236d64086f3d36263d8ac1b28c6ad054a855cb50a02` | 8.0072451 / 12.768367 / 16.845558 / 14.475821 / 34.981285 | 5 | [1, 1]; 1.0 | prefix_success @12 (12); prefix_success @12 (12) | True / False |
| F10 | 10 / `3dacba20b2006350412b421c11841bea336b35e6fee73efde032fe5e16c9d472` | 9.861145 / 10.208244 / 12.527633 / 13.368786 / 10.406504 | 5 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / False |
| F15 | 9 / `ae70ad22458771c3588440a98dec1185b89583f07323e17a3256ba038bd7816a` | 14.765881 / 12.107688 / 12.266044 / 10.029222 / 9.0896797 | 25 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @45 (45) | False / False |
| F20 | 9 / `ae70ad22458771c3588440a98dec1185b89583f07323e17a3256ba038bd7816a` | 14.765881 / 12.107688 / 12.266044 / 10.029222 / 9.0896797 | 25 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @45 (45) | False / False |
| F25 | 1 / `79420201d24b893e6e55dbcd917f05dbe2983d31182b08129cf46412d93ceb11` | 11.476981 / 13.785732 / 18.857941 / 13.031994 / 7.7171845 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| MIN | 1 / `79420201d24b893e6e55dbcd917f05dbe2983d31182b08129cf46412d93ceb11` | 11.476981 / 13.785732 / 18.857941 / 13.031994 / 7.7171845 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| P0 | 1 / `79420201d24b893e6e55dbcd917f05dbe2983d31182b08129cf46412d93ceb11` | 11.476981 / 13.785732 / 18.857941 / 13.031994 / 7.7171845 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| O0 | 4 / `f9e17f484166b9776265becb95e721bedf1c2832b6a8e4081473d0b6b37f06d1` | 11.876808 / 12.381627 / 18.158079 / 16.367807 / 7.782701 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| native | 0 / `6fc5d1228399b8cbd442700900c83abf28874a93a45fa105fff451d43605a82b` | 12.043343 / 12.689054 / 16.778296 / 15.12684 / 7.7976007 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / lewm / parent4 (WM-DIAG0-A2-v1:pusht:root-004)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `b314e45de061671cb3d0d51db2fe77d75d7c6df80febfad28ee5153082f1d0bd`; accepted seal `64269e16530265bab285c1151acd50b54ba28f76152ff3287e356ced1f1dcff8`. F25/P0 indices 0/0; max cost bridge residual 9.53674316e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 13 / `184525583d5cba95985d16ddc3caeb649f390a45c5035645bad0dfc828fb3797` | 15.936471 / 38.170681 / 84.155441 / 118.13678 / 91.258469 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 11 / `f18024d33517c7db10dd49fe1cc4e3cf9a5a6c2707ab1f4d351beca10fd90e00` | 91.934212 / 18.82597 / 25.157116 / 26.84013 / 39.22406 | 10 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / False |
| F15 | 11 / `f18024d33517c7db10dd49fe1cc4e3cf9a5a6c2707ab1f4d351beca10fd90e00` | 91.934212 / 18.82597 / 25.157116 / 26.84013 / 39.22406 | 10 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / False |
| F20 | 3 / `0218aef7c65d586be2b1e93fca15bbc45da004abcc90e65ebcb172b78c3082ad` | 73.947372 / 65.236465 / 58.027061 / 21.414053 / 15.898554 | 25 | [1, 1]; 1.0 | tail_success @28 (28); tail_success @27 (27) | False / False |
| F25 | 0 / `44529acb5375fca35bace8cebd6d6baccdceaf253487b28f1ac6b6507f800aa5` | 88.060608 / 80.82901 / 74.975815 / 31.539518 / 15.765663 | 25 | [1, 1]; 1.0 | tail_success @28 (28); tail_success @27 (27) | False / False |
| MIN | 0 / `44529acb5375fca35bace8cebd6d6baccdceaf253487b28f1ac6b6507f800aa5` | 88.060608 / 80.82901 / 74.975815 / 31.539518 / 15.765663 | 25 | [1, 1]; 1.0 | tail_success @28 (28); tail_success @27 (27) | False / False |
| P0 | 0 / `44529acb5375fca35bace8cebd6d6baccdceaf253487b28f1ac6b6507f800aa5` | 88.060608 / 80.82901 / 74.975815 / 31.539518 / 15.765663 | 25 | [1, 1]; 1.0 | tail_success @28 (28); tail_success @27 (27) | False / False |
| O0 | 11 / `f18024d33517c7db10dd49fe1cc4e3cf9a5a6c2707ab1f4d351beca10fd90e00` | 91.934212 / 18.82597 / 25.157116 / 26.84013 / 39.22406 | 10 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / False |
| native | 0 / `44529acb5375fca35bace8cebd6d6baccdceaf253487b28f1ac6b6507f800aa5` | 88.060608 / 80.82901 / 74.975815 / 31.539518 / 15.765663 | 25 | [1, 1]; 1.0 | tail_success @28 (28); tail_success @27 (27) | False / False |

Historical minimum ties [0]; F25 minimum ties [0]; MIN candidate ties [0]; MIN selected candidate time ties [25].

### pusht / lewm / parent5 (WM-DIAG0-A2-v1:pusht:root-005)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `cbad940d675663b7e3f12912d299c38a652c6387db3c33e910dc5a201167df3d`; accepted seal `250e5bf56f1bc22f7bbde0e8d5763bf4650c98fa6ee61a8320339c30f50990bf`. F25/P0 indices 1/1; max cost bridge residual 7.62939453e-06.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 14 / `34644d14140832d0e26cb1d3a1237384b5853c595ef219e3b199f2e893390e10` | 35.650269 / 25.665073 / 26.321871 / 26.572662 / 18.991055 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 5 / `f8685b2d936372d1c203885d6f4b0c8b0d03b3987f6b9c0524f427056973898c` | 38.0355 / 15.180372 / 13.178198 / 11.922755 / 7.6246367 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 5 / `f8685b2d936372d1c203885d6f4b0c8b0d03b3987f6b9c0524f427056973898c` | 38.0355 / 15.180372 / 13.178198 / 11.922755 / 7.6246367 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 5 / `f8685b2d936372d1c203885d6f4b0c8b0d03b3987f6b9c0524f427056973898c` | 38.0355 / 15.180372 / 13.178198 / 11.922755 / 7.6246367 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `c25e061ff8887d7830ab551c07165281ff405bfdbf3b9b20d09d7d4efd707109` | 37.387997 / 15.582821 / 14.669948 / 12.446153 / 7.601162 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 1 / `c25e061ff8887d7830ab551c07165281ff405bfdbf3b9b20d09d7d4efd707109` | 37.387997 / 15.582821 / 14.669948 / 12.446153 / 7.601162 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `c25e061ff8887d7830ab551c07165281ff405bfdbf3b9b20d09d7d4efd707109` | 37.387997 / 15.582821 / 14.669948 / 12.446153 / 7.601162 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 9 / `73fc2deddfaf381371fd971b514b857667f7724d358982295405d8adaff5ded8` | 39.584167 / 19.209785 / 17.735888 / 14.760437 / 7.9425159 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| native | 0 / `ab049b768dd256a2fdd3f82bf6c0ead052e2ecf55152126e8652c785c31cec8a` | 38.69632 / 16.292969 / 14.72718 / 12.027994 / 7.6045923 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / lewm / parent6 (WM-DIAG0-A2-v1:pusht:root-006)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `90ea55d0948950ecf9b97ac4154b227acd6d597d27a9301719cfe6113c73445f`; accepted seal `fe2581451fdcadf6719d5644a557adeaad696db73c0fae8355084943aeda5e23`. F25/P0 indices 1/1; max cost bridge residual 1.90734863e-06.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 12 / `dd954d01a68c7cdf1fd2bc343d5c1fae1ba94f5b25f0573a11cf24cf68a7d1b6` | 36.399849 / 54.527374 / 55.25486 / 18.715391 / 13.448524 | 25 | [1, 1]; 1.0 | tail_success @46 (46); tail_success @31 (31) | False / False |
| F10 | 14 / `3f6fc972d63043bf9f5fbff0c79af814757bc328974d6441b8969e8cce8779a4` | 40.446362 / 20.700386 / 17.27512 / 12.713449 / 34.997803 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 14 / `3f6fc972d63043bf9f5fbff0c79af814757bc328974d6441b8969e8cce8779a4` | 40.446362 / 20.700386 / 17.27512 / 12.713449 / 34.997803 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 6 / `abb7e8d68afad374a106d1ec20324e6a126fdcb1d05d2d5828838fd2c9e9ff65` | 37.302391 / 45.079346 / 49.685181 / 10.727528 / 5.2497377 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| F25 | 1 / `251e5f0750aa4a148a30799c994a48079fe2cabc5669eafd55160a5d5a3378f9` | 37.322231 / 47.062241 / 51.361355 / 11.324583 / 5.2114744 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| MIN | 1 / `251e5f0750aa4a148a30799c994a48079fe2cabc5669eafd55160a5d5a3378f9` | 37.322231 / 47.062241 / 51.361355 / 11.324583 / 5.2114744 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| P0 | 1 / `251e5f0750aa4a148a30799c994a48079fe2cabc5669eafd55160a5d5a3378f9` | 37.322231 / 47.062241 / 51.361355 / 11.324583 / 5.2114744 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| O0 | 8 / `8d5daa99e2756619e61f014df3085d82580414b5d82815bf00fa3a0bb71011df` | 42.627121 / 56.453552 / 59.983322 / 11.589026 / 5.2528496 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| native | 0 / `11d70a909d4a47e7f2d7f60e990ae2e87968b4ac803e6174eccda2a8fecab2ef` | 38.584293 / 49.473129 / 55.500355 / 11.900078 / 5.2227468 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / lewm / parent7 (WM-DIAG0-A2-v1:pusht:root-007)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `97e8c042a40e170abbce6c74bc471899b45e867de703845b0a45b25d5db63f83`; accepted seal `df8efef721fc5c84479df7bf28830dcc80a841dfe55e93bd4dc5295c59c2c0c0`. F25/P0 indices 1/1; max cost bridge residual 3.05175781e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 14 / `5fafd5ff879e3a8d300a49855d4704e0f6aad2806e8fa2fd6cb90641e39dd1d0` | 149.99991 / 122.40909 / 123.31532 / 113.36047 / 125.1986 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 13 / `a93bdf0c3287cf0bbf8734ee177233402161dd168251d5697b82af19b1c8aab0` | 179.29303 / 114.51083 / 84.978828 / 66.470894 / 80.363663 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 8 / `e9327d4d749ae910dd0db03c7a46397842fa97542ab41b76e8f29ca9cfbd786e` | 181.28702 / 139.71019 / 73.894989 / 40.024845 / 14.365566 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 9 / `f0cad9e0d5712fed3d89e9b276a3413d72e736176120ff2209e5ff846fc08d51` | 192.93114 / 149.04788 / 79.231697 / 39.984634 / 19.29335 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `efffe5b2834d01c4fcc5791b8c4f94daaa106a52abb579dafa3f81f28e23f554` | 187.72528 / 154.58452 / 81.954628 / 50.624184 / 14.166918 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 1 / `efffe5b2834d01c4fcc5791b8c4f94daaa106a52abb579dafa3f81f28e23f554` | 187.72528 / 154.58452 / 81.954628 / 50.624184 / 14.166918 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `efffe5b2834d01c4fcc5791b8c4f94daaa106a52abb579dafa3f81f28e23f554` | 187.72528 / 154.58452 / 81.954628 / 50.624184 / 14.166918 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 2 / `7e9b688f22db08246cdb34e58b7c34934aee14810ce545687c99c6c10ee22069` | 180.672 / 149.47363 / 79.306931 / 43.911247 / 14.186421 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| native | 0 / `287db5e32304f08610563167c88e76b526cc86a5ba079ae308e9e4db00000155` | 184.25829 / 148.41309 / 76.938972 / 43.676495 / 14.178387 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / lewm / parent8 (WM-DIAG0-A2-v1:pusht:root-008)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `28a0a990e504170b4fb1ce994a4da7efe22da784b0620b5bb59585467bbdb07d`; accepted seal `35d1e850933a8775eb8a643cf509f86cc63e2cd7a647893be6b0d4c391333062`. F25/P0 indices 1/1; max cost bridge residual 4.76837158e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 1 / `b7cab97b3e24ee08044b6a96082453b8e11ee0c3f3b8f2ab852379ec507038a1` | 114.1104 / 47.930935 / 10.235491 / 5.8489628 / 3.2241917 | 25 | [1, 1]; 1.0 | prefix_success @17 (17); prefix_success @17 (17) | True / True |
| F10 | 1 / `b7cab97b3e24ee08044b6a96082453b8e11ee0c3f3b8f2ab852379ec507038a1` | 114.1104 / 47.930935 / 10.235491 / 5.8489628 / 3.2241917 | 25 | [1, 1]; 1.0 | prefix_success @17 (17); prefix_success @17 (17) | True / True |
| F15 | 1 / `b7cab97b3e24ee08044b6a96082453b8e11ee0c3f3b8f2ab852379ec507038a1` | 114.1104 / 47.930935 / 10.235491 / 5.8489628 / 3.2241917 | 25 | [1, 1]; 1.0 | prefix_success @17 (17); prefix_success @17 (17) | True / True |
| F20 | 1 / `b7cab97b3e24ee08044b6a96082453b8e11ee0c3f3b8f2ab852379ec507038a1` | 114.1104 / 47.930935 / 10.235491 / 5.8489628 / 3.2241917 | 25 | [1, 1]; 1.0 | prefix_success @17 (17); prefix_success @17 (17) | True / True |
| F25 | 1 / `b7cab97b3e24ee08044b6a96082453b8e11ee0c3f3b8f2ab852379ec507038a1` | 114.1104 / 47.930935 / 10.235491 / 5.8489628 / 3.2241917 | 25 | [1, 1]; 1.0 | prefix_success @17 (17); prefix_success @17 (17) | True / True |
| MIN | 1 / `b7cab97b3e24ee08044b6a96082453b8e11ee0c3f3b8f2ab852379ec507038a1` | 114.1104 / 47.930935 / 10.235491 / 5.8489628 / 3.2241917 | 25 | [1, 1]; 1.0 | prefix_success @17 (17); prefix_success @17 (17) | True / True |
| P0 | 1 / `b7cab97b3e24ee08044b6a96082453b8e11ee0c3f3b8f2ab852379ec507038a1` | 114.1104 / 47.930935 / 10.235491 / 5.8489628 / 3.2241917 | 25 | [1, 1]; 1.0 | prefix_success @17 (17); prefix_success @17 (17) | True / True |
| O0 | 5 / `5ffbed6c798e437f509680f6130fd7c5302810dcce66633a98f614db3d17be64` | 120.65589 / 56.414577 / 11.142921 / 6.3337173 / 3.2628293 | 25 | [1, 1]; 1.0 | prefix_success @17 (17); prefix_success @17 (17) | True / True |
| native | 0 / `b6696683885454fede494e5b1335e77fd2587341b9d8686cc039a666a09dd263` | 119.80685 / 53.961159 / 10.727315 / 6.1412663 / 3.2421889 | 25 | [1, 1]; 1.0 | prefix_success @17 (17); prefix_success @17 (17) | True / True |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / lewm / parent9 (WM-DIAG0-A2-v1:pusht:root-009)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `ad7d433ba817e2f0d0c56c28a6978b88f55e4d81e3f59b1bf27aa768a22e2c64`; accepted seal `4e9646e8621e9c0d2bfb2d15365e8288d261a47d286cfbd407156d7000bb4d30`. F25/P0 indices 1/1; max cost bridge residual 1.52587891e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 14 / `1b10d10d448418389d8c9e6d083f12b443864f0f08d0302e342b6e4b49a913ad` | 35.752129 / 24.069164 / 25.306641 / 18.221596 / 21.242065 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 3 / `8588522b3314930ca455535d66495b0a5fc20886c2dda0fc8a660da1e0909b6e` | 40.160057 / 19.628601 / 14.315506 / 7.9353151 / 3.6029067 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 3 / `8588522b3314930ca455535d66495b0a5fc20886c2dda0fc8a660da1e0909b6e` | 40.160057 / 19.628601 / 14.315506 / 7.9353151 / 3.6029067 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 3 / `8588522b3314930ca455535d66495b0a5fc20886c2dda0fc8a660da1e0909b6e` | 40.160057 / 19.628601 / 14.315506 / 7.9353151 / 3.6029067 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `39d3b71961b63095d587dd1d1d6df70e4b26c4b6b671e0174194359d1aaea645` | 44.182121 / 27.326462 / 23.556778 / 8.019475 / 3.5824442 | 25 | [1, 1]; 1.0 | tail_success @49 (49); tail_success @49 (49) | False / False |
| MIN | 1 / `39d3b71961b63095d587dd1d1d6df70e4b26c4b6b671e0174194359d1aaea645` | 44.182121 / 27.326462 / 23.556778 / 8.019475 / 3.5824442 | 25 | [1, 1]; 1.0 | tail_success @49 (49); tail_success @49 (49) | False / False |
| P0 | 1 / `39d3b71961b63095d587dd1d1d6df70e4b26c4b6b671e0174194359d1aaea645` | 44.182121 / 27.326462 / 23.556778 / 8.019475 / 3.5824442 | 25 | [1, 1]; 1.0 | tail_success @49 (49); tail_success @49 (49) | False / False |
| O0 | 11 / `339e51fc26f80ec7eaf6e545f45247323ca8ddc978d60fc368490bb007737842` | 42.157616 / 22.315166 / 21.105947 / 12.582972 / 7.4032969 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| native | 0 / `e9929006553769051a256b6d94cd673d1a6daca729007c96fcc1e8fd174f85d1` | 39.792797 / 27.81694 / 22.967361 / 10.204568 / 3.5961883 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / lewm / parent10 (WM-DIAG0-A2-v1:pusht:root-010)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `404f609dee183630eb1946f0d5cc2d9383250c8bf9c98872d1694ec6387fa4a6`; accepted seal `89ad4ffb30a717a66fb88a9ba6136cd6ca45cdfaba8d8b857af588b2ea6f83c7`. F25/P0 indices 0/0; max cost bridge residual 1.90734863e-06.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 12 / `7a864decc0e4b4c0fd146b6988ef48dd0fa424b37678028f1e9a6493c04e7bb3` | 31.516483 / 30.203686 / 42.876766 / 49.774082 / 40.594208 | 10 | [1, 1]; 1.0 | prefix_success @3 (3); prefix_success @3 (3) | True / True |
| F10 | 12 / `7a864decc0e4b4c0fd146b6988ef48dd0fa424b37678028f1e9a6493c04e7bb3` | 31.516483 / 30.203686 / 42.876766 / 49.774082 / 40.594208 | 10 | [1, 1]; 1.0 | prefix_success @3 (3); prefix_success @3 (3) | True / True |
| F15 | 6 / `d177bb2c09f2f949c26eecdf3770840ade473c88805cb2c8b83015685e8c8b2b` | 44.675499 / 32.703041 / 23.691845 / 25.27582 / 21.808975 | 25 | [1, 1]; 1.0 | prefix_success @3 (3); prefix_success @3 (3) | True / True |
| F20 | 6 / `d177bb2c09f2f949c26eecdf3770840ade473c88805cb2c8b83015685e8c8b2b` | 44.675499 / 32.703041 / 23.691845 / 25.27582 / 21.808975 | 25 | [1, 1]; 1.0 | prefix_success @3 (3); prefix_success @3 (3) | True / True |
| F25 | 0 / `ee3d9bfb39a75c01b6c9476b67dcece941bb8280da3f1e64db196403ea88807b` | 44.070412 / 33.571297 / 23.984161 / 26.65382 / 21.631708 | 25 | [1, 1]; 1.0 | prefix_success @3 (3); prefix_success @3 (3) | True / True |
| MIN | 0 / `ee3d9bfb39a75c01b6c9476b67dcece941bb8280da3f1e64db196403ea88807b` | 44.070412 / 33.571297 / 23.984161 / 26.65382 / 21.631708 | 25 | [1, 1]; 1.0 | prefix_success @3 (3); prefix_success @3 (3) | True / True |
| P0 | 0 / `ee3d9bfb39a75c01b6c9476b67dcece941bb8280da3f1e64db196403ea88807b` | 44.070412 / 33.571297 / 23.984161 / 26.65382 / 21.631708 | 25 | [1, 1]; 1.0 | prefix_success @3 (3); prefix_success @3 (3) | True / True |
| O0 | 13 / `10cd7b8427dfc363cfc1ce95d765433d5a893eab32f6b6c0c9a2495fc4c293cc` | 44.224388 / 42.508259 / 43.883675 / 35.176079 / 54.190025 | 20 | [1, 1]; 1.0 | prefix_success @5 (5); prefix_success @5 (5) | True / True |
| native | 0 / `ee3d9bfb39a75c01b6c9476b67dcece941bb8280da3f1e64db196403ea88807b` | 44.070412 / 33.571297 / 23.984161 / 26.65382 / 21.631708 | 25 | [1, 1]; 1.0 | prefix_success @3 (3); prefix_success @3 (3) | True / True |

Historical minimum ties [0]; F25 minimum ties [0]; MIN candidate ties [0]; MIN selected candidate time ties [25].

### pusht / lewm / parent11 (WM-DIAG0-A2-v1:pusht:root-011)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `8c01b6e7a4d3950e23e5e93c6031138521743fabde6e8b02b234f801dff00d8b`; accepted seal `fc57fb6d5a06e86d9762509220b0124153417bb23f7690711c589447758aaaca`. F25/P0 indices 1/1; max cost bridge residual 3.81469727e-06.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 1 / `48c9a45d7ee88f848a1452c40d644b1832d63c0fa07f640ca87f07be7c52f6ca` | 203.61522 / 205.45294 / 144.12082 / 64.212799 / 8.199091 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| F10 | 11 / `290c45d54a7633824340c968288a812e1e4400a83e33bfd63a982954a7e74e30` | 211.51186 / 165.10071 / 117.8752 / 29.240269 / 21.508081 | 25 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / True |
| F15 | 10 / `1e85bb148045ebbea62ce31ac61095cc6ea13a2abb1de9e4fa709e94b733b78b` | 257.93204 / 212.80154 / 78.929443 / 49.097038 / 15.862642 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| F20 | 7 / `6e4d819780f2ed52d48237ed0899645e9d3915d3bf37952793e9077cb13c4514` | 216.6593 / 214.26987 / 131.14268 / 23.753641 / 8.5883932 | 25 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / True |
| F25 | 1 / `48c9a45d7ee88f848a1452c40d644b1832d63c0fa07f640ca87f07be7c52f6ca` | 203.61522 / 205.45294 / 144.12082 / 64.212799 / 8.199091 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| MIN | 1 / `48c9a45d7ee88f848a1452c40d644b1832d63c0fa07f640ca87f07be7c52f6ca` | 203.61522 / 205.45294 / 144.12082 / 64.212799 / 8.199091 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| P0 | 1 / `48c9a45d7ee88f848a1452c40d644b1832d63c0fa07f640ca87f07be7c52f6ca` | 203.61522 / 205.45294 / 144.12082 / 64.212799 / 8.199091 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| O0 | 11 / `290c45d54a7633824340c968288a812e1e4400a83e33bfd63a982954a7e74e30` | 211.51186 / 165.10071 / 117.8752 / 29.240269 / 21.508081 | 25 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / True |
| native | 0 / `2a2f4f4abaa1c516a7bef73f5cd14b29b4ae717864eb5b2a782a658c5d60ef60` | 219.61876 / 210.43808 / 126.51984 / 30.908031 / 8.5602303 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / lewm / parent12 (WM-DIAG0-A2-v1:pusht:root-012)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `a2f3bb93a6c7ae3f70ee9d5218af1d52a9f13e08d71ad3bfa8cf2c6db7bcee9a`; accepted seal `04850a89607c20d1a4a9fa9b5b9968ac57474d14a73f0baefe26dcf75aa23470`. F25/P0 indices 1/1; max cost bridge residual 3.81469727e-06.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 13 / `e6047250a2d832dc1986569384ac749225ace821ba7eb32512701d8d29cb03a2` | 4.7076588 / 10.813574 / 13.731255 / 11.221697 / 15.984727 | 5 | [1, 1]; 1.0 | prefix_success @1 (1); prefix_success @1 (1) | True / True |
| F10 | 11 / `9caadbb92287e925d05efacf751d581920b07b94ae85eb98839fafa589faf60a` | 8.6918278 / 6.1159534 / 13.75598 / 12.012251 / 10.057281 | 10 | [1, 1]; 1.0 | prefix_success @1 (1); prefix_success @1 (1) | True / True |
| F15 | 10 / `7755f755ae74c9ad71f4e5605c1de7e9cef442a667d817a1c9b15c95558da0eb` | 7.9900012 / 15.48782 / 10.951426 / 8.7115231 / 8.544117 | 5 | [1, 1]; 1.0 | prefix_success @3 (3); prefix_success @3 (3) | True / True |
| F20 | 7 / `962d09ac30d0a99deec734bf59af4f5c709a2dc69ef106f5cbe07d132958ae36` | 10.922756 / 26.431631 / 21.064947 / 6.437077 / 6.1797953 | 25 | [1, 1]; 1.0 | prefix_success @1 (1); prefix_success @1 (1) | True / True |
| F25 | 1 / `1b4b8b78034ed3bc00135ecddd68536a40a589a3d3bf81a61a2c88c9fa63e5ea` | 8.7906628 / 24.628761 / 20.0774 / 8.4302397 / 6.1121674 | 25 | [1, 1]; 1.0 | prefix_success @1 (1); prefix_success @1 (1) | True / True |
| MIN | 13 / `e6047250a2d832dc1986569384ac749225ace821ba7eb32512701d8d29cb03a2` | 4.7076588 / 10.813574 / 13.731255 / 11.221697 / 15.984727 | 5 | [1, 1]; 1.0 | prefix_success @1 (1); prefix_success @1 (1) | True / True |
| P0 | 1 / `1b4b8b78034ed3bc00135ecddd68536a40a589a3d3bf81a61a2c88c9fa63e5ea` | 8.7906628 / 24.628761 / 20.0774 / 8.4302397 / 6.1121674 | 25 | [1, 1]; 1.0 | prefix_success @1 (1); prefix_success @1 (1) | True / True |
| O0 | 13 / `e6047250a2d832dc1986569384ac749225ace821ba7eb32512701d8d29cb03a2` | 4.7076588 / 10.813574 / 13.731255 / 11.221697 / 15.984727 | 5 | [1, 1]; 1.0 | prefix_success @1 (1); prefix_success @1 (1) | True / True |
| native | 0 / `029c0bbcb76698bacfbe5a2b96106cc230fbd9441f5ce067f71504d2b979bea4` | 9.3112392 / 22.845037 / 19.22217 / 7.347106 / 6.1256351 | 25 | [1, 1]; 1.0 | prefix_success @1 (1); prefix_success @1 (1) | True / True |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [13]; MIN selected candidate time ties [5].

### pusht / lewm / parent13 (WM-DIAG0-A2-v1:pusht:root-013)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `6335ad64ea4e26c68928527ce5601b2edb5a277538f8a5cc0873c35c80b881c9`; accepted seal `7730fd497c26bf5f14ae94e9e832dca4ae24b298a1d07013f9506bd1c7e499b4`. F25/P0 indices 0/0; max cost bridge residual 3.05175781e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 12 / `0f1716264a878a7acf4b18433388186367589b59fea1f1517ec9552a96a7f74e` | 241.66473 / 170.44446 / 54.766594 / 103.72137 / 138.99927 | 15 | [1, 1]; 1.0 | tail_success @27 (27); tail_success @50 (50) | False / False |
| F10 | 12 / `0f1716264a878a7acf4b18433388186367589b59fea1f1517ec9552a96a7f74e` | 241.66473 / 170.44446 / 54.766594 / 103.72137 / 138.99927 | 15 | [1, 1]; 1.0 | tail_success @27 (27); tail_success @50 (50) | False / False |
| F15 | 12 / `0f1716264a878a7acf4b18433388186367589b59fea1f1517ec9552a96a7f74e` | 241.66473 / 170.44446 / 54.766594 / 103.72137 / 138.99927 | 15 | [1, 1]; 1.0 | tail_success @27 (27); tail_success @50 (50) | False / False |
| F20 | 4 / `9ce80415d59913871f1ca0ee9ba940da7bf627b3f99043cd0e6d1acc132476e9` | 260.17633 / 208.54977 / 113.87988 / 27.342949 / 19.70726 | 25 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / True |
| F25 | 0 / `69059b1eb489ccac2a6ec2430a8cb4ebcf729a2a367b1083a8ed7b3ed0fe28bf` | 268.59021 / 221.2383 / 128.50232 / 32.35453 / 18.954826 | 25 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / True |
| MIN | 0 / `69059b1eb489ccac2a6ec2430a8cb4ebcf729a2a367b1083a8ed7b3ed0fe28bf` | 268.59021 / 221.2383 / 128.50232 / 32.35453 / 18.954826 | 25 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / True |
| P0 | 0 / `69059b1eb489ccac2a6ec2430a8cb4ebcf729a2a367b1083a8ed7b3ed0fe28bf` | 268.59021 / 221.2383 / 128.50232 / 32.35453 / 18.954826 | 25 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / True |
| O0 | 5 / `877ab5f801f02f8416a606472434ae68130f2ab27187102796c95d31fde39be2` | 266.61243 / 206.06808 / 128.67598 / 34.867172 / 19.814571 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| native | 0 / `69059b1eb489ccac2a6ec2430a8cb4ebcf729a2a367b1083a8ed7b3ed0fe28bf` | 268.59021 / 221.2383 / 128.50232 / 32.35453 / 18.954826 | 25 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / True |

Historical minimum ties [0]; F25 minimum ties [0]; MIN candidate ties [0]; MIN selected candidate time ties [25].

### pusht / lewm / parent14 (WM-DIAG0-A2-v1:pusht:root-014)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `9e10176e8b36301702365f9248c4cefd16e1798bbbed722b41a0f17507bed7d3`; accepted seal `3ea17adba9a4a119900695786e6e3157529bf1f5be7f5ddacfe9febb5ffc5664`. F25/P0 indices 0/0; max cost bridge residual 4.76837158e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 11 / `e3f1a443c31ad208bf40733490e123270eccc335aba7445568b9f0a93d515156` | 209.69429 / 120.20333 / 44.2066 / 16.626228 / 13.42557 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 12 / `1b0f6c34a741d60d35a25236c9aa380bf9e101593816184ab42fd626aefa3a69` | 217.06146 / 108.15266 / 33.919582 / 25.457829 / 23.475471 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 12 / `1b0f6c34a741d60d35a25236c9aa380bf9e101593816184ab42fd626aefa3a69` | 217.06146 / 108.15266 / 33.919582 / 25.457829 / 23.475471 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 6 / `bee25aaf1054eceb5fec10977d6f7771e25b57340e6d430a166462333437e8b4` | 224.21933 / 154.73508 / 54.356972 / 12.274727 / 6.7723284 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 0 / `d002d9fbdbc111ad5d2e3b43bc8e98edbdba6089bd6ec8185b86cac31088b04a` | 226.54794 / 162.70151 / 60.519508 / 12.570402 / 6.6745982 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 0 / `d002d9fbdbc111ad5d2e3b43bc8e98edbdba6089bd6ec8185b86cac31088b04a` | 226.54794 / 162.70151 / 60.519508 / 12.570402 / 6.6745982 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 0 / `d002d9fbdbc111ad5d2e3b43bc8e98edbdba6089bd6ec8185b86cac31088b04a` | 226.54794 / 162.70151 / 60.519508 / 12.570402 / 6.6745982 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 6 / `bee25aaf1054eceb5fec10977d6f7771e25b57340e6d430a166462333437e8b4` | 224.21933 / 154.73508 / 54.356972 / 12.274727 / 6.7723284 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| native | 0 / `d002d9fbdbc111ad5d2e3b43bc8e98edbdba6089bd6ec8185b86cac31088b04a` | 226.54794 / 162.70151 / 60.519508 / 12.570402 / 6.6745982 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [0]; F25 minimum ties [0]; MIN candidate ties [0]; MIN selected candidate time ties [25].

### pusht / lewm / parent15 (WM-DIAG0-A2-v1:pusht:root-015)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `7f1f3d08887ecad26b3ff3517ce8c4656a8f23c92f0a9c87f5ef9073d0b98b9e`; accepted seal `a68fa6b0d81fe86f8d7104f918b2ce3e39ec89bce23a42b7f2408f8330977b12`. F25/P0 indices 0/0; max cost bridge residual 4.76837158e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 10 / `028266db9678b0d84b4c45723458260728f2ae99ccf26e1b5cea84f1cffba6e4` | 37.658142 / 47.952042 / 30.034752 / 6.8652601 / 6.110271 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 14 / `274ad396eae41e7cd4f0c6a46daba13578dd3486415ab51b5c8531e0ae596c1b` | 39.082958 / 37.980392 / 30.99292 / 17.655165 / 16.139305 | 25 | [1, 0]; 0.5 | tail_success @32 (32); failure @None (50) | False / False |
| F15 | 10 / `028266db9678b0d84b4c45723458260728f2ae99ccf26e1b5cea84f1cffba6e4` | 37.658142 / 47.952042 / 30.034752 / 6.8652601 / 6.110271 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 10 / `028266db9678b0d84b4c45723458260728f2ae99ccf26e1b5cea84f1cffba6e4` | 37.658142 / 47.952042 / 30.034752 / 6.8652601 / 6.110271 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 0 / `4649bd91e1f3be7b768c6e4155346aa074b0d02d38be4ed710f807f6c5a90e33` | 38.602196 / 47.053406 / 34.707909 / 11.763933 / 5.079257 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 0 / `4649bd91e1f3be7b768c6e4155346aa074b0d02d38be4ed710f807f6c5a90e33` | 38.602196 / 47.053406 / 34.707909 / 11.763933 / 5.079257 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 0 / `4649bd91e1f3be7b768c6e4155346aa074b0d02d38be4ed710f807f6c5a90e33` | 38.602196 / 47.053406 / 34.707909 / 11.763933 / 5.079257 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 14 / `274ad396eae41e7cd4f0c6a46daba13578dd3486415ab51b5c8531e0ae596c1b` | 39.082958 / 37.980392 / 30.99292 / 17.655165 / 16.139305 | 25 | [1, 0]; 0.5 | tail_success @32 (32); failure @None (50) | False / False |
| native | 0 / `4649bd91e1f3be7b768c6e4155346aa074b0d02d38be4ed710f807f6c5a90e33` | 38.602196 / 47.053406 / 34.707909 / 11.763933 / 5.079257 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [0]; F25 minimum ties [0]; MIN candidate ties [0]; MIN selected candidate time ties [25].

### pusht / lewm / parent16 (WM-DIAG0-A2-v1:pusht:root-016)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `c74559aac8288c690c71cc0feabbefbce73454cb34fb1e2c2bd449c90a1eaf7b`; accepted seal `5b2acd66a0398748266f5056909d3445be60a3b74b9252fd8bc18a2d63079d69`. F25/P0 indices 1/1; max cost bridge residual 7.62939453e-06.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 13 / `8f2dd32b92a837d1e78c63b4f0ffbed6ef7e0aee92a0c993d2d763df9ca367ac` | 8.2853251 / 16.850195 / 19.492802 / 23.006485 / 12.143295 | 5 | [1, 1]; 1.0 | prefix_success @4 (4); prefix_success @4 (4) | True / True |
| F10 | 12 / `3ce584d9a20e4043d6ad94f06b53941c01e9681365d8e32474c110e91149e1bb` | 12.717239 / 7.5466251 / 7.104507 / 7.6666412 / 9.5525723 | 15 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / False |
| F15 | 12 / `3ce584d9a20e4043d6ad94f06b53941c01e9681365d8e32474c110e91149e1bb` | 12.717239 / 7.5466251 / 7.104507 / 7.6666412 / 9.5525723 | 15 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / False |
| F20 | 12 / `3ce584d9a20e4043d6ad94f06b53941c01e9681365d8e32474c110e91149e1bb` | 12.717239 / 7.5466251 / 7.104507 / 7.6666412 / 9.5525723 | 15 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / False |
| F25 | 1 / `793eb56856979e610eb4a73bc055ac509f344cf8056ad09c45b0d3325e07c1ca` | 13.825326 / 13.988472 / 16.401073 / 13.002058 / 5.7415056 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| MIN | 1 / `793eb56856979e610eb4a73bc055ac509f344cf8056ad09c45b0d3325e07c1ca` | 13.825326 / 13.988472 / 16.401073 / 13.002058 / 5.7415056 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| P0 | 1 / `793eb56856979e610eb4a73bc055ac509f344cf8056ad09c45b0d3325e07c1ca` | 13.825326 / 13.988472 / 16.401073 / 13.002058 / 5.7415056 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| O0 | 3 / `92d06509021ed48182e921136e2c47364cfc48369756615de0b9d0c2624a94ad` | 14.450126 / 13.491331 / 17.868252 / 14.532346 / 5.7936172 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| native | 0 / `4a9b67285dd5a640f39329f02ce81ea4f3159adda90210107402fa543c7f9fec` | 13.246937 / 13.648451 / 17.862915 / 14.852039 / 5.7835426 | 25 | [1, 1]; 1.0 | tail_success @46 (46); tail_success @26 (26) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / lewm / parent17 (WM-DIAG0-A2-v1:pusht:root-017)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `0bfbbb08785c3c1d9e9a856935f1f30f1416a7e9cfbe9de60ad39b4fbbaedea6`; accepted seal `545a66cbfd883809a5d619b746aaf917f103245484ad4708507aabb44ae1fa69`. F25/P0 indices 1/1; max cost bridge residual 1.52587891e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 12 / `40cae6071c5ac52a0f266bfc138d585a6c12f59da10dd1a409f2d9ac7cb2cab0` | 283.21893 / 268.47778 / 265.88394 / 255.50574 / 157.84338 | 25 | [1, 1]; 1.0 | tail_success @48 (48); tail_success @44 (44) | False / False |
| F10 | 5 / `3bda9eec68d4733d4b020f22a9cd0dea05d2b77f55c309395599090344b40c92` | 297.96466 / 265.00726 / 250.5018 / 199.62964 / 23.830437 | 25 | [1, 1]; 1.0 | tail_success @49 (49); tail_success @49 (49) | False / False |
| F15 | 1 / `a9ca2a9984e60a0f0ac361ad4de739dbcc48987f9181cf3054360cacfd5c125b` | 298.79788 / 271.79669 / 245.20683 / 197.58711 / 22.93203 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 4 / `39cde36ae1fff2857a6ef5a0494de070a03045509d9371c501161763b2731845` | 301.49881 / 275.8779 / 253.08496 / 189.89731 / 23.765396 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `a9ca2a9984e60a0f0ac361ad4de739dbcc48987f9181cf3054360cacfd5c125b` | 298.79788 / 271.79669 / 245.20683 / 197.58711 / 22.93203 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 1 / `a9ca2a9984e60a0f0ac361ad4de739dbcc48987f9181cf3054360cacfd5c125b` | 298.79788 / 271.79669 / 245.20683 / 197.58711 / 22.93203 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `a9ca2a9984e60a0f0ac361ad4de739dbcc48987f9181cf3054360cacfd5c125b` | 298.79788 / 271.79669 / 245.20683 / 197.58711 / 22.93203 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 4 / `39cde36ae1fff2857a6ef5a0494de070a03045509d9371c501161763b2731845` | 301.49881 / 275.8779 / 253.08496 / 189.89731 / 23.765396 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| native | 0 / `48f03c731a82e5eb77f9b5e7159ffa301fc3fc4cbcef54f06a6c586780307284` | 300.4104 / 273.53326 / 250.85706 / 195.10928 / 23.65704 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @49 (49) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / lewm / parent18 (WM-DIAG0-A2-v1:pusht:root-018)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `54699d2425e452df185760d0d8a5cc327cecb229b645db709b40adecd149eb95`; accepted seal `44355c9f04863cb6ead15a2142e31370e887ad28f5175401a35c6337dc12ecb9`. F25/P0 indices 1/1; max cost bridge residual 4.76837158e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 2 / `776eea97d40cf056bf8e9bd383578fc64a30f95914296c2719e170d958194e6e` | 6.9959536 / 8.5293579 / 10.648767 / 11.594973 / 5.3551712 | 25 | [1, 0]; 0.5 | tail_success @48 (48); failure @None (50) | False / False |
| F10 | 12 / `5e5b3c537c063424a5e9d8832bc88b7d0b21965e3daa936241cc7d5128459b17` | 9.0032253 / 7.9433851 / 9.8249168 / 10.602081 / 8.4672594 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 11 / `ae206d1288c7cbe8eab7508ff1146cf5d87ff9d4219c0b66f74d89525615570b` | 8.2799711 / 9.4094753 / 7.1649618 / 8.0569096 / 7.255374 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 11 / `ae206d1288c7cbe8eab7508ff1146cf5d87ff9d4219c0b66f74d89525615570b` | 8.2799711 / 9.4094753 / 7.1649618 / 8.0569096 / 7.255374 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `fc6efe49107f0172eaaab95356a4884f9d2e26574ad88243bf608a79f10335fb` | 7.8372536 / 8.1139021 / 10.024807 / 12.984465 / 5.3394313 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 1 / `fc6efe49107f0172eaaab95356a4884f9d2e26574ad88243bf608a79f10335fb` | 7.8372536 / 8.1139021 / 10.024807 / 12.984465 / 5.3394313 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `fc6efe49107f0172eaaab95356a4884f9d2e26574ad88243bf608a79f10335fb` | 7.8372536 / 8.1139021 / 10.024807 / 12.984465 / 5.3394313 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 8 / `b22abe7f7378d3d876a9364719b544811f9ce791b8507eefd99f1c35a6dd9876` | 7.5196352 / 9.4809895 / 13.179016 / 14.672787 / 5.3946676 | 25 | [1, 0]; 0.5 | tail_success @50 (50); failure @None (50) | False / False |
| native | 0 / `5b879e48aa5272c3c90abb91ce09faece13973e6d7e7e0bade06088bf1e0a745` | 7.7870569 / 8.2386913 / 10.223833 / 12.285158 / 5.3580065 | 25 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @44 (44) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / lewm / parent19 (WM-DIAG0-A2-v1:pusht:root-019)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `59c08c0dedb62cb6a09ee3715024ada0c70b6cf07411c82196911b84a196cbb2`; accepted seal `b4ef61903c6b6795a5343d7060ff3b7658f4187ee9a921d5c492275b1863fb40`. F25/P0 indices 1/1; max cost bridge residual 3.81469727e-06.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 11 / `1bd6b571aa80786a73c1d15c152308ba1abcbc8c6e076de33d16e2b6d6516f4c` | 42.690739 / 36.4422 / 27.896133 / 19.198956 / 11.975937 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 4 / `27c7f4ef7a1fc0a7e3acd541f02f3208e09882cd88799cd3c9cd791ada1efa2e` | 44.941826 / 36.24881 / 20.689533 / 12.841324 / 7.5012507 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 2 / `73f4d4f4645e99a1d62f6ccc2ed079918959a27c23bdacb03732137d9ca11438` | 46.833176 / 37.121288 / 20.570885 / 13.052197 / 7.4806957 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 1 / `015818bed3bbdabdb14fcd87c88480af5786cbdfad7357657e01d8467fa6d25e` | 45.814636 / 36.656548 / 21.944918 / 12.361118 / 7.4456987 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `015818bed3bbdabdb14fcd87c88480af5786cbdfad7357657e01d8467fa6d25e` | 45.814636 / 36.656548 / 21.944918 / 12.361118 / 7.4456987 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 1 / `015818bed3bbdabdb14fcd87c88480af5786cbdfad7357657e01d8467fa6d25e` | 45.814636 / 36.656548 / 21.944918 / 12.361118 / 7.4456987 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `015818bed3bbdabdb14fcd87c88480af5786cbdfad7357657e01d8467fa6d25e` | 45.814636 / 36.656548 / 21.944918 / 12.361118 / 7.4456987 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 11 / `1bd6b571aa80786a73c1d15c152308ba1abcbc8c6e076de33d16e2b6d6516f4c` | 42.690739 / 36.4422 / 27.896133 / 19.198956 / 11.975937 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| native | 0 / `14f44a73a736d70608862f9f8eed5136867fdb32e74bcc94f4dabd4566c51dcd` | 46.52174 / 37.619606 / 21.659092 / 13.03573 / 7.4547238 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / lewm / parent20 (WM-DIAG0-A2-v1:pusht:root-020)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `f618a4af897922a7196836e5e9064c57c95302b658cdd9e2f6e239b0cb91b4a7`; accepted seal `7205700dd8d41ea28f98a07f5a3706ab075fd1c8aeac92ecf0b87a585c1ea747`. F25/P0 indices 0/0; max cost bridge residual 1.90734863e-06.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 10 / `51d734db6a5a49c796a04c572e70444262b0a39d95a6574dc5d6cd38ad55fd24` | 39.303894 / 35.804234 / 28.792974 / 20.179962 / 15.348916 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 12 / `ab83e6b68fcc3386264e2ceb7475c4b8b7c19ee025738c30a4ce9630ebee83d3` | 39.42923 / 30.879528 / 23.480164 / 20.738014 / 19.123213 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 12 / `ab83e6b68fcc3386264e2ceb7475c4b8b7c19ee025738c30a4ce9630ebee83d3` | 39.42923 / 30.879528 / 23.480164 / 20.738014 / 19.123213 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 5 / `8fcb7c59ef9f23afcafed65fb0a76b1882eb52880e3555fd44fc3a1ebf5bbfe6` | 40.884552 / 36.907364 / 28.711094 / 18.101677 / 14.256239 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 0 / `64a461175a109770d6e31db825c1343bccae45c66e79fe3b48c07626bc33f1be` | 41.068508 / 36.898479 / 29.026573 / 18.756779 / 14.240932 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 0 / `64a461175a109770d6e31db825c1343bccae45c66e79fe3b48c07626bc33f1be` | 41.068508 / 36.898479 / 29.026573 / 18.756779 / 14.240932 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 0 / `64a461175a109770d6e31db825c1343bccae45c66e79fe3b48c07626bc33f1be` | 41.068508 / 36.898479 / 29.026573 / 18.756779 / 14.240932 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 4 / `7c200e38e9574c8ce4c90a5774841af34d9f7517232ca71c19edf5501d08784e` | 41.291721 / 37.634338 / 29.966516 / 19.344147 / 14.253582 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| native | 0 / `64a461175a109770d6e31db825c1343bccae45c66e79fe3b48c07626bc33f1be` | 41.068508 / 36.898479 / 29.026573 / 18.756779 / 14.240932 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [0]; F25 minimum ties [0]; MIN candidate ties [0]; MIN selected candidate time ties [25].

### pusht / lewm / parent21 (WM-DIAG0-A2-v1:pusht:root-021)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `ddee2491568bb49b2f671265adb6066052d1e1cfa332e0ae6c7958f41c2bb156`; accepted seal `a083651adf4aa1458606c922e0389b1bc6c1b754231850b17fcb050ec829967b`. F25/P0 indices 1/1; max cost bridge residual 1.90734863e-06.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 14 / `5d7f975b3cc6e1c36f8d8edae3c4af46b8c74ab202c9f625421dc3f6a67d0595` | 249.06926 / 202.8765 / 138.73784 / 126.7794 / 160.45865 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 12 / `7c953dcec04f2fd64c1c8fa949807c2372c4b7e962b2860cd58d386ca612ae69` | 258.28635 / 192.12796 / 122.63172 / 46.229477 / 45.755737 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 12 / `7c953dcec04f2fd64c1c8fa949807c2372c4b7e962b2860cd58d386ca612ae69` | 258.28635 / 192.12796 / 122.63172 / 46.229477 / 45.755737 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 1 / `757b5858deb53834b6fd688eec55b8e82f02f5250563aced2dec505f34e88e5d` | 284.78223 / 286.59244 / 211.04736 / 28.07011 / 12.672832 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `757b5858deb53834b6fd688eec55b8e82f02f5250563aced2dec505f34e88e5d` | 284.78223 / 286.59244 / 211.04736 / 28.07011 / 12.672832 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 1 / `757b5858deb53834b6fd688eec55b8e82f02f5250563aced2dec505f34e88e5d` | 284.78223 / 286.59244 / 211.04736 / 28.07011 / 12.672832 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `757b5858deb53834b6fd688eec55b8e82f02f5250563aced2dec505f34e88e5d` | 284.78223 / 286.59244 / 211.04736 / 28.07011 / 12.672832 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 4 / `ac3ca401da2aba9a7752a1d9c752944d1d2297196cb15c5f2eae5d80d435f969` | 286.36371 / 275.35788 / 211.95334 / 28.998981 / 12.694864 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| native | 0 / `23a7f458da437e02a1efcb7d8b5d400fc877590489e8d7cc6b9512fb0b298309` | 285.37579 / 279.18066 / 217.93417 / 35.047977 / 12.721855 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / lewm / parent22 (WM-DIAG0-A2-v1:pusht:root-022)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `b0f058f270ddc7cef39159212a12c660eb4c62db6e143c72d3a81b11d2cd014d`; accepted seal `6dc0a58b038dc0feed8e9bc7928c7804f5f84b765dac50871d6b903cb914e6c5`. F25/P0 indices 1/1; max cost bridge residual 7.62939453e-06.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 15 / `c4c38c2f02a20bd266769b59bfcdcf8be604c52a5a6de215db6b13830698e209` | 19.693184 / 63.615372 / 202.414 / 222.26779 / 247.4072 | 5 | [1, 1]; 1.0 | prefix_success @6 (6); prefix_success @6 (6) | True / False |
| F10 | 13 / `1373f6f37047cfb6047cd512b949a33044930d74acf7a79e0207137602521d5b` | 21.123707 / 23.307722 / 43.598743 / 40.570251 / 54.274666 | 5 | [1, 1]; 1.0 | prefix_success @17 (17); prefix_success @17 (17) | True / False |
| F15 | 13 / `1373f6f37047cfb6047cd512b949a33044930d74acf7a79e0207137602521d5b` | 21.123707 / 23.307722 / 43.598743 / 40.570251 / 54.274666 | 5 | [1, 1]; 1.0 | prefix_success @17 (17); prefix_success @17 (17) | True / False |
| F20 | 13 / `1373f6f37047cfb6047cd512b949a33044930d74acf7a79e0207137602521d5b` | 21.123707 / 23.307722 / 43.598743 / 40.570251 / 54.274666 | 5 | [1, 1]; 1.0 | prefix_success @17 (17); prefix_success @17 (17) | True / False |
| F25 | 1 / `e09ac424c869acbeda9bc90e948a4abc95a765fa00dd49dcfd28b792f01dd760` | 72.313828 / 132.05026 / 144.66547 / 91.095398 / 12.410115 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 1 / `e09ac424c869acbeda9bc90e948a4abc95a765fa00dd49dcfd28b792f01dd760` | 72.313828 / 132.05026 / 144.66547 / 91.095398 / 12.410115 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `e09ac424c869acbeda9bc90e948a4abc95a765fa00dd49dcfd28b792f01dd760` | 72.313828 / 132.05026 / 144.66547 / 91.095398 / 12.410115 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 6 / `339851b68dee8268011a5b56285e7f157325819ed7fc636e4055e076f282ed59` | 72.832329 / 136.19881 / 146.46405 / 84.916855 / 12.585464 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| native | 0 / `f8ae683f529fce6e2bd1661606c0c498298b38f5370a72c507aa0c09fcc0fb86` | 80.338577 / 141.04437 / 152.452 / 84.942131 / 12.432508 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / lewm / parent23 (WM-DIAG0-A2-v1:pusht:root-023)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `5e1dfe0f7557e0c55d0971f4ccb4b596343dd2140a8823e81bdfcad8a8d08829`; accepted seal `b977151becfa7d01b2958acb2466ee15bc1fc5996d69d0b9b96df89eb249f5b3`. F25/P0 indices 1/1; max cost bridge residual 3.05175781e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 14 / `20625e22952989b3c0706ce17ace04ca090e851a9fb3785a500664d875ec8a61` | 145.6579 / 69.039459 / 53.565186 / 44.506508 / 40.808048 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 13 / `fb0b52b4b9c77c9a8663ae6e94751e56ad3f4e27392e19a2095f1897c46936ad` | 148.59579 / 66.894852 / 52.603523 / 32.84568 / 25.561234 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 13 / `fb0b52b4b9c77c9a8663ae6e94751e56ad3f4e27392e19a2095f1897c46936ad` | 148.59579 / 66.894852 / 52.603523 / 32.84568 / 25.561234 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 10 / `db459df40fb9f8a89c49ff05070f0be1b3f3acc1baac38853c86ead943a4e239` | 171.9184 / 83.64241 / 101.15637 / 28.783558 / 12.311667 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `c3bace9fa870b18154350e6c337eceeff5718313705c231fed84db8b9cd7ad00` | 178.62283 / 84.430161 / 112.4986 / 36.656097 / 10.529514 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 1 / `c3bace9fa870b18154350e6c337eceeff5718313705c231fed84db8b9cd7ad00` | 178.62283 / 84.430161 / 112.4986 / 36.656097 / 10.529514 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `c3bace9fa870b18154350e6c337eceeff5718313705c231fed84db8b9cd7ad00` | 178.62283 / 84.430161 / 112.4986 / 36.656097 / 10.529514 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 13 / `fb0b52b4b9c77c9a8663ae6e94751e56ad3f4e27392e19a2095f1897c46936ad` | 148.59579 / 66.894852 / 52.603523 / 32.84568 / 25.561234 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| native | 0 / `45eb772185225409acdc00469d5bddaceefbfb5f92a0d4d9c133f772b5a8d6ee` | 174.82101 / 82.860748 / 110.254 / 36.27063 / 10.535231 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / lewm / parent24 (WM-DIAG0-A2-v1:pusht:root-024)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `a8d41906da3976dc6fca3bae336c50c563a3f720929ba0708542a98e8aab4362`; accepted seal `df69bcd8779b9217c4acecc4159c77183cd21a6a67c941ef97412a1a930ed5af`. F25/P0 indices 1/1; max cost bridge residual 1.90734863e-06.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 15 / `319bfcd83a29ab26da531dbaeffc3eb60eb19a44ca7288f70a1d5171ecc8e60b` | 17.871799 / 22.926949 / 45.521851 / 160.28873 / 220.0134 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 7 / `7829c88f94a339b9dbea991c1c32bb7e91fa40d5228564af93922f3950ef497f` | 24.429916 / 22.04044 / 16.695993 / 39.101517 / 12.323238 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| F15 | 4 / `7df20e3525aaac26b005fb4193fed3c2b574a8590d92ffce78f4608e80cad16a` | 24.805935 / 22.151106 / 16.261713 / 39.165886 / 12.306714 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| F20 | 12 / `6d09c53eccd894ff17f9ad2081fd19805d2ab0071e762c4fd4c81ccf682af390` | 30.411823 / 30.241495 / 26.532291 / 17.786877 / 22.740721 | 20 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / False |
| F25 | 1 / `5e2f5d0302d9d54791f63ae6263c8d77ae6ed41c2b6fd7499316ad7e59fd415a` | 26.22076 / 24.303223 / 17.253729 / 40.769627 / 12.168777 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| MIN | 1 / `5e2f5d0302d9d54791f63ae6263c8d77ae6ed41c2b6fd7499316ad7e59fd415a` | 26.22076 / 24.303223 / 17.253729 / 40.769627 / 12.168777 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| P0 | 1 / `5e2f5d0302d9d54791f63ae6263c8d77ae6ed41c2b6fd7499316ad7e59fd415a` | 26.22076 / 24.303223 / 17.253729 / 40.769627 / 12.168777 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| O0 | 13 / `bdb7612ff3915af0bee8aa77e763c2c1882049c31a3d1d67b4d7168c77a4a0d7` | 25.764978 / 29.234726 / 28.349451 / 22.322119 / 28.254843 | 20 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / False |
| native | 0 / `9886076b7931daac3bde93deec367f86c8f48c8b9735c6a5129164749af8473c` | 25.18412 / 22.684601 / 16.402887 / 39.106804 / 12.241348 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / lewm / parent25 (WM-DIAG0-A2-v1:pusht:root-025)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `0cf16389e845e5673cf3ad856d282652339a865c54f1c46cca51d61018991c8b`; accepted seal `1fe34d7743d6d9a886ed02e0ccf54e86534098878f4a67e47c989aba5b84aa00`. F25/P0 indices 1/1; max cost bridge residual 7.62939453e-06.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 11 / `a42d72eebd43a9148d50a048d8a1ac42e0bc174d9f3d7ac2b83dbc760dc2a531` | 59.725464 / 39.037064 / 9.0469685 / 5.4173717 / 7.0903358 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 1 / `7e99417217da1c4b2093d49c31ea552d648200ee0e09602829a45a26fa40289e` | 64.932816 / 31.008316 / 8.1108265 / 4.3984761 / 4.5507545 | 20 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |
| F15 | 1 / `7e99417217da1c4b2093d49c31ea552d648200ee0e09602829a45a26fa40289e` | 64.932816 / 31.008316 / 8.1108265 / 4.3984761 / 4.5507545 | 20 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |
| F20 | 1 / `7e99417217da1c4b2093d49c31ea552d648200ee0e09602829a45a26fa40289e` | 64.932816 / 31.008316 / 8.1108265 / 4.3984761 / 4.5507545 | 20 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |
| F25 | 1 / `7e99417217da1c4b2093d49c31ea552d648200ee0e09602829a45a26fa40289e` | 64.932816 / 31.008316 / 8.1108265 / 4.3984761 / 4.5507545 | 20 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |
| MIN | 1 / `7e99417217da1c4b2093d49c31ea552d648200ee0e09602829a45a26fa40289e` | 64.932816 / 31.008316 / 8.1108265 / 4.3984761 / 4.5507545 | 20 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |
| P0 | 1 / `7e99417217da1c4b2093d49c31ea552d648200ee0e09602829a45a26fa40289e` | 64.932816 / 31.008316 / 8.1108265 / 4.3984761 / 4.5507545 | 20 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |
| O0 | 1 / `7e99417217da1c4b2093d49c31ea552d648200ee0e09602829a45a26fa40289e` | 64.932816 / 31.008316 / 8.1108265 / 4.3984761 / 4.5507545 | 20 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |
| native | 0 / `cd0ba453c263e21a62e833280e814848bdf8b82c8bcd6788a3b2be734770cc9f` | 65.954788 / 34.924549 / 9.561636 / 4.9059701 / 4.5853963 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [20].

### pusht / lewm / parent26 (WM-DIAG0-A2-v1:pusht:root-026)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `658511c3eda6bee1eb23cd780cec1d46e6a1945721e7f3f096df7ed4a3561887`; accepted seal `7cbfe171bab1ac6559166e77028e71b3e3472247d4cc62e7e95d3df20420ed0a`. F25/P0 indices 1/1; max cost bridge residual 3.05175781e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 12 / `7cdfabf25f403cbc9fdd016db71d5ac7e217fc1617aad409a55cc6892354497d` | 187.85849 / 196.15593 / 196.85919 / 35.020279 / 57.554688 | 20 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / False |
| F10 | 12 / `7cdfabf25f403cbc9fdd016db71d5ac7e217fc1617aad409a55cc6892354497d` | 187.85849 / 196.15593 / 196.85919 / 35.020279 / 57.554688 | 20 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / False |
| F15 | 13 / `9ef41a62470624a7ce08432826e3fc764f13b76b6238707558a49747f3f2f6fc` | 210.48715 / 213.26453 / 161.6937 / 72.566505 / 93.663857 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 12 / `7cdfabf25f403cbc9fdd016db71d5ac7e217fc1617aad409a55cc6892354497d` | 187.85849 / 196.15593 / 196.85919 / 35.020279 / 57.554688 | 20 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / False |
| F25 | 1 / `bbf928254d845f3580a3321430faecc8f121152f97fba59761d13f5500f03af9` | 209.88255 / 230.65868 / 210.72183 / 86.316063 / 10.536617 | 25 | [1, 1]; 1.0 | tail_success @44 (44); tail_success @46 (46) | False / False |
| MIN | 1 / `bbf928254d845f3580a3321430faecc8f121152f97fba59761d13f5500f03af9` | 209.88255 / 230.65868 / 210.72183 / 86.316063 / 10.536617 | 25 | [1, 1]; 1.0 | tail_success @44 (44); tail_success @46 (46) | False / False |
| P0 | 1 / `bbf928254d845f3580a3321430faecc8f121152f97fba59761d13f5500f03af9` | 209.88255 / 230.65868 / 210.72183 / 86.316063 / 10.536617 | 25 | [1, 1]; 1.0 | tail_success @44 (44); tail_success @46 (46) | False / False |
| O0 | 7 / `995c7d087aa21908febd5d5eee321b6f2e1a8f1b24e430f355cf1fe3ef243aaa` | 228.05118 / 237.25504 / 219.64166 / 83.870949 / 10.935937 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| native | 0 / `5e87df66fd8bd26cff81531d8eab9bb55db2e44de46cef1a9a2cb6cd662d916c` | 209.74432 / 222.09264 / 204.54715 / 76.500763 / 10.8592 | 25 | [1, 1]; 1.0 | tail_success @45 (45); tail_success @46 (46) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / lewm / parent27 (WM-DIAG0-A2-v1:pusht:root-027)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `ce652a8a82ac35fa9eedb3f74a1883a14e20bcc5133e0f626176c14d12dd460e`; accepted seal `64531296f167329329226251568fdf34420ebe3664b8dc2f50485b0761dc7c0b`. F25/P0 indices 1/1; max cost bridge residual 3.81469727e-06.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 11 / `083360b43da9c7331368668274d8b15406fa44095f7473e7da862c57a6bf7eff` | 144.67332 / 51.364288 / 22.031124 / 20.241364 / 16.04113 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 11 / `083360b43da9c7331368668274d8b15406fa44095f7473e7da862c57a6bf7eff` | 144.67332 / 51.364288 / 22.031124 / 20.241364 / 16.04113 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 4 / `cb101191004c90244fa6010507afe57990439fea5b9b91bfcf0fa2dba8b649ca` | 163.19598 / 64.414093 / 15.553667 / 8.5066853 / 6.6642528 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 1 / `679a07047e701f8d4acaf2718d1e3ba0c0e1c4f8227b3c8dd81954ee0d438670` | 159.37254 / 67.975235 / 16.477604 / 7.9327049 / 6.4091153 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `679a07047e701f8d4acaf2718d1e3ba0c0e1c4f8227b3c8dd81954ee0d438670` | 159.37254 / 67.975235 / 16.477604 / 7.9327049 / 6.4091153 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 1 / `679a07047e701f8d4acaf2718d1e3ba0c0e1c4f8227b3c8dd81954ee0d438670` | 159.37254 / 67.975235 / 16.477604 / 7.9327049 / 6.4091153 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `679a07047e701f8d4acaf2718d1e3ba0c0e1c4f8227b3c8dd81954ee0d438670` | 159.37254 / 67.975235 / 16.477604 / 7.9327049 / 6.4091153 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 13 / `8d268dca1d9d29ac05eb76aa52af3fb7010211a898dc243360f35c77c4c904ae` | 213.33275 / 87.32074 / 30.247898 / 27.972828 / 34.990776 | 20 | [1, 1]; 1.0 | prefix_success @18 (18); prefix_success @18 (18) | True / True |
| native | 0 / `14aca1023f96f1210ac54d95486dea3961e9c72fc678501ff390006fe32c5943` | 164.12964 / 68.383286 / 15.90023 / 8.6145 / 6.5955019 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / lewm / parent28 (WM-DIAG0-A2-v1:pusht:root-028)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `fe5c75414d70b2c6a2c8482c63d95f1e79992f8da20dd10bd358c0ef4a1fe9a9`; accepted seal `1138f24fb380a0bf254feeed18dba2df6bcdcc691ddf816a2f241178a0966a19`. F25/P0 indices 1/1; max cost bridge residual 1.90734863e-06.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 3 / `0cea7fabe837f2090c5b061965515b3ccbc61db0f0dfd30be0523856bb25a243` | 3.4933982 / 7.367085 / 14.893744 / 14.575095 / 7.1054955 | 5 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / False |
| F10 | 2 / `b373a237ec5add8a0efc1c6720759e44569dc08bdc363c99be47d9bf6f563fbe` | 3.5190506 / 7.3224373 / 8.3304729 / 11.030743 / 7.082305 | 5 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / False |
| F15 | 2 / `b373a237ec5add8a0efc1c6720759e44569dc08bdc363c99be47d9bf6f563fbe` | 3.5190506 / 7.3224373 / 8.3304729 / 11.030743 / 7.082305 | 5 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / False |
| F20 | 12 / `7e12dda700909d27898fb3047b7549dfa9885ec6185e518e6d2c0d1f3ac02109` | 5.885756 / 11.604637 / 11.237194 / 10.73947 / 15.208368 | 5 | [1, 1]; 1.0 | prefix_success @20 (20); prefix_success @20 (20) | True / False |
| F25 | 1 / `2aa860807860b2672178792a35dd54105fa89aad37d68a1e357a8aac7e9cc9ee` | 4.1059885 / 8.7563133 / 10.309533 / 12.159329 / 7.0795174 | 5 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / False |
| MIN | 3 / `0cea7fabe837f2090c5b061965515b3ccbc61db0f0dfd30be0523856bb25a243` | 3.4933982 / 7.367085 / 14.893744 / 14.575095 / 7.1054955 | 5 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / False |
| P0 | 1 / `2aa860807860b2672178792a35dd54105fa89aad37d68a1e357a8aac7e9cc9ee` | 4.1059885 / 8.7563133 / 10.309533 / 12.159329 / 7.0795174 | 5 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / False |
| O0 | 11 / `0a3e2b8e465c4e8dda43794beed219db6199d0a416e5f1c493e2a2fffa9b965b` | 11.922611 / 11.604048 / 16.234636 / 13.764969 / 12.129975 | 10 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / False |
| native | 0 / `d9a2b756a3ba582ef93e0503f328eedbf44dff2cde7e637090fe1a386e41790a` | 3.8838835 / 8.6236887 / 10.323229 / 11.265489 / 7.1030941 | 5 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [3]; MIN selected candidate time ties [5].

### pusht / lewm / parent29 (WM-DIAG0-A2-v1:pusht:root-029)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `3fc331b6d1762bc829c6af87bfba8e5cf308acbcb717c94a473fe88b19807cff`; accepted seal `270f3132f60311a32fda7f0a3c18ee123cf6a0b0e8187a21edc8ba574ecb44a0`. F25/P0 indices 1/1; max cost bridge residual 1.90734863e-06.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 11 / `7d48648386ce16f9f14f5eb133156d9ac037f322f7573618f543050ae1d9c983` | 141.65491 / 122.83656 / 69.62571 / 31.074009 / 21.096638 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 13 / `90776310a0d240e14de29f847386b4cb290bc0f5ba182c5e6b3b8d332b72acfc` | 143.25409 / 83.960068 / 36.961624 / 43.750729 / 48.610054 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 13 / `90776310a0d240e14de29f847386b4cb290bc0f5ba182c5e6b3b8d332b72acfc` | 143.25409 / 83.960068 / 36.961624 / 43.750729 / 48.610054 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 11 / `7d48648386ce16f9f14f5eb133156d9ac037f322f7573618f543050ae1d9c983` | 141.65491 / 122.83656 / 69.62571 / 31.074009 / 21.096638 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `5bf5cbf71b3ee9e42f080487c6e77397bca977b63b92ecc01cc4ad1fa54455fd` | 156.39998 / 127.72226 / 91.454742 / 35.949116 / 9.7304382 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 1 / `5bf5cbf71b3ee9e42f080487c6e77397bca977b63b92ecc01cc4ad1fa54455fd` | 156.39998 / 127.72226 / 91.454742 / 35.949116 / 9.7304382 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `5bf5cbf71b3ee9e42f080487c6e77397bca977b63b92ecc01cc4ad1fa54455fd` | 156.39998 / 127.72226 / 91.454742 / 35.949116 / 9.7304382 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 10 / `cc85dd5e8820f1f450430bec4b6ff14106f9166aa9666b4b4d839a959b916ccf` | 153.13562 / 119.07755 / 93.251129 / 42.031792 / 15.960621 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| native | 0 / `86254d4bd8ad776207bd7f7f8ec15d1e04049957397bb05226bc165a80a351a4` | 155.80133 / 125.85442 / 89.230911 / 37.50737 / 9.7417984 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / lewm / parent30 (WM-DIAG0-A2-v1:pusht:root-030)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `dbf67d4d203157425761d2b88ce0efddf3987051e1939656aa05fd16928315cd`; accepted seal `77e98d7c81ced72eb5be07df89b7d7f1a38e267d75afd108bc51bfb82c390734`. F25/P0 indices 1/1; max cost bridge residual 3.05175781e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 14 / `e97c88514cb3dfa8fcdd6f00eed193b6bb931fe1e48d4044615f35be63cdb0dd` | 18.284103 / 24.124376 / 29.23558 / 37.668499 / 46.745693 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 14 / `e97c88514cb3dfa8fcdd6f00eed193b6bb931fe1e48d4044615f35be63cdb0dd` | 18.284103 / 24.124376 / 29.23558 / 37.668499 / 46.745693 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 14 / `e97c88514cb3dfa8fcdd6f00eed193b6bb931fe1e48d4044615f35be63cdb0dd` | 18.284103 / 24.124376 / 29.23558 / 37.668499 / 46.745693 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 14 / `e97c88514cb3dfa8fcdd6f00eed193b6bb931fe1e48d4044615f35be63cdb0dd` | 18.284103 / 24.124376 / 29.23558 / 37.668499 / 46.745693 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `ce722b19aa3906819ef2b5f57fb7de7df096d617428da50223b35f794d5cc9e5` | 89.359375 / 119.31784 / 118.47478 / 69.374313 / 5.0329304 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 1 / `ce722b19aa3906819ef2b5f57fb7de7df096d617428da50223b35f794d5cc9e5` | 89.359375 / 119.31784 / 118.47478 / 69.374313 / 5.0329304 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `ce722b19aa3906819ef2b5f57fb7de7df096d617428da50223b35f794d5cc9e5` | 89.359375 / 119.31784 / 118.47478 / 69.374313 / 5.0329304 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 13 / `ee2f3cbf7a9bc1aa57efec25e05c3eab21fbef8f9f973c0cedc3c55f00b8ab51` | 74.125038 / 119.55437 / 129.56506 / 88.415001 / 27.944618 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @50 (50) | False / False |
| native | 0 / `0acdfba9c28f2d960f248c5ddd9d750879c2c75aa8a47f577f77c9e5cde9227f` | 89.083694 / 121.42051 / 121.69701 / 70.846832 / 5.0883322 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / lewm / parent31 (WM-DIAG0-A2-v1:pusht:root-031)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `52c1a8639b9ad8aea8f694c904e91c707e975bda79cea9ec827751559b90b183`; accepted seal `cc5cb24903653872e5c799a78783a359b99bd0f5b1588124a95849776991cf2d`. F25/P0 indices 1/1; max cost bridge residual 1.52587891e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 3 / `3c02bbbaca1f44695f4b1fc3a26241413e642169c034e44c9eed22a1216966d1` | 86.482552 / 64.053223 / 50.94371 / 27.190544 / 15.245668 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| F10 | 14 / `ad7e617c1b62270cc74f9294db544c9c8def20308d11f746c39419333e785e2e` | 101.52892 / 57.438522 / 51.277718 / 33.330772 / 63.225288 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 9 / `5927e66a2a7cf0a68c872cec76c8509db40cc395066489c2d5e86fbaf0432c25` | 105.39021 / 60.821426 / 50.652481 / 26.510372 / 18.815022 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| F20 | 1 / `ddab319edf0cce35aac0b70ab71dd5f66546ddcb738391c29a6522d3883721d3` | 97.537979 / 71.042633 / 51.004627 / 23.041977 / 14.897425 | 25 | [1, 1]; 1.0 | tail_success @32 (32); tail_success @26 (26) | False / False |
| F25 | 1 / `ddab319edf0cce35aac0b70ab71dd5f66546ddcb738391c29a6522d3883721d3` | 97.537979 / 71.042633 / 51.004627 / 23.041977 / 14.897425 | 25 | [1, 1]; 1.0 | tail_success @32 (32); tail_success @26 (26) | False / False |
| MIN | 1 / `ddab319edf0cce35aac0b70ab71dd5f66546ddcb738391c29a6522d3883721d3` | 97.537979 / 71.042633 / 51.004627 / 23.041977 / 14.897425 | 25 | [1, 1]; 1.0 | tail_success @32 (32); tail_success @26 (26) | False / False |
| P0 | 1 / `ddab319edf0cce35aac0b70ab71dd5f66546ddcb738391c29a6522d3883721d3` | 97.537979 / 71.042633 / 51.004627 / 23.041977 / 14.897425 | 25 | [1, 1]; 1.0 | tail_success @32 (32); tail_success @26 (26) | False / False |
| O0 | 9 / `5927e66a2a7cf0a68c872cec76c8509db40cc395066489c2d5e86fbaf0432c25` | 105.39021 / 60.821426 / 50.652481 / 26.510372 / 18.815022 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| native | 0 / `be9bf33a30ddfd0477ac3093e347c482b31cc0f044504b6798b6a53da36ed770` | 98.047012 / 72.629105 / 57.082851 / 27.824165 / 15.249146 | 25 | [1, 1]; 1.0 | tail_success @48 (48); tail_success @45 (45) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / dinowm_noprop / parent0 (WM-DIAG0-A2-v1:pusht:root-000)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `d1a5c3494e3e76079237400cf6b0e4c93adedb04e1e2e6ab639fb8b6d369f530`; accepted seal `85684771836724e0c0f8fa1b178d508a850af961f28c7c55fec0bdc8d371fb65`. F25/P0 indices 1/1; max cost bridge residual 2.38418579e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 13 / `6e15787c239367563174ef6ea58546eacae3d907fa242189abdebf32c3d2c3ec` | 1.8535104 / 1.7877578 / 1.5815806 / 1.1431057 / 1.2948741 | 20 | [1, 1]; 1.0 | tail_success @47 (47); tail_success @49 (49) | False / False |
| F10 | 14 / `c382e103c1e979aff00b5403b7d484c920269aa52feb8994841701d62b8d05b3` | 1.8993928 / 1.5700094 / 1.3574681 / 1.5263779 / 1.5530287 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 14 / `c382e103c1e979aff00b5403b7d484c920269aa52feb8994841701d62b8d05b3` | 1.8993928 / 1.5700094 / 1.3574681 / 1.5263779 / 1.5530287 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 2 / `69fe2b84a8ee840211bd2d143454d5f61aa1e0047fac0b7fe588a339435cbb41` | 1.9017297 / 1.8169118 / 1.5650395 / 1.0373005 / 0.84262019 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| F25 | 1 / `5107fc30eecf223c9a783fc34d93a57a6cb13d5d1b96f2ecd56f129610a11eb3` | 1.8786696 / 1.8174772 / 1.5605047 / 1.0502515 / 0.84131134 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| MIN | 1 / `5107fc30eecf223c9a783fc34d93a57a6cb13d5d1b96f2ecd56f129610a11eb3` | 1.8786696 / 1.8174772 / 1.5605047 / 1.0502515 / 0.84131134 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| P0 | 1 / `5107fc30eecf223c9a783fc34d93a57a6cb13d5d1b96f2ecd56f129610a11eb3` | 1.8786696 / 1.8174772 / 1.5605047 / 1.0502515 / 0.84131134 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| O0 | 9 / `7b4869748da4616c457f879fa8bd901bec53cdcdcb4e195dd7f78a280b146bf8` | 1.8804483 / 1.8091058 / 1.5496235 / 1.0728776 / 0.91288942 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| native | 0 / `d216317018f9d8633f48d6d2a0be32721b93f91b09eaf5240565f73eaf276340` | 1.8774482 / 1.8160793 / 1.5640337 / 1.0573212 / 0.84329075 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / dinowm_noprop / parent1 (WM-DIAG0-A2-v1:pusht:root-001)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `d5d72c1fadee52b73324ff7b892136fed3d73b2579e6f895c87fbd0f236f58a0`; accepted seal `9a0020b6f72be2e524fb7d874a57e2181f4cdc6efb1f35596cc476b9473ef294`. F25/P0 indices 1/1; max cost bridge residual 5.96046448e-08.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 9 / `7c47981e5815f9b5f0c276f5311971a533f5b9eeab682c3bc34fa386f3fb72ee` | 0.54127491 / 0.52472603 / 0.48277998 / 0.42055404 / 0.43860191 | 20 | [1, 1]; 1.0 | prefix_success @20 (20); prefix_success @20 (20) | True / False |
| F10 | 10 / `2dfe22a318ad09b51a79c4cb9b75baefa6f0ab82ab46dc06d46b177c5557c28d` | 0.54816234 / 0.46644297 / 0.49921209 / 0.44658101 / 0.46649185 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 8 / `54d5236e01c0b964ed7beab494156d1f3486c2e9d482471cde4851a3f732bbdc` | 0.54779494 / 0.50721294 / 0.47319731 / 0.43485382 / 0.41364118 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| F20 | 9 / `7c47981e5815f9b5f0c276f5311971a533f5b9eeab682c3bc34fa386f3fb72ee` | 0.54127491 / 0.52472603 / 0.48277998 / 0.42055404 / 0.43860191 | 20 | [1, 1]; 1.0 | prefix_success @20 (20); prefix_success @20 (20) | True / False |
| F25 | 1 / `c7f08f14478015c7547810a673b5978cf7ef95e12f27c2c050016d34290529cf` | 0.54901451 / 0.50811589 / 0.52565908 / 0.44270194 / 0.41215709 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| MIN | 1 / `c7f08f14478015c7547810a673b5978cf7ef95e12f27c2c050016d34290529cf` | 0.54901451 / 0.50811589 / 0.52565908 / 0.44270194 / 0.41215709 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| P0 | 1 / `c7f08f14478015c7547810a673b5978cf7ef95e12f27c2c050016d34290529cf` | 0.54901451 / 0.50811589 / 0.52565908 / 0.44270194 / 0.41215709 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| O0 | 1 / `c7f08f14478015c7547810a673b5978cf7ef95e12f27c2c050016d34290529cf` | 0.54901451 / 0.50811589 / 0.52565908 / 0.44270194 / 0.41215709 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| native | 0 / `0fc5153ccfa7c01180423d21385c4f18af6175101e866e944fbafabab32efa82` | 0.54542702 / 0.51979405 / 0.49871758 / 0.43363556 / 0.41298324 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / dinowm_noprop / parent2 (WM-DIAG0-A2-v1:pusht:root-002)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `54d0f297a58e539ec34065307473d24162e9b6096b756cf06608c04c319b17f6`; accepted seal `36266fbe43f23eb4d4970eca7bf2c3eb396a02ebcb54ead93894708fbe2c720e`. F25/P0 indices 1/1; max cost bridge residual 1.1920929e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 10 / `4a6839d8021c8bc2830a94ec58f2881fbca40a0c2aa3142ee23222892dd09ce0` | 0.71253508 / 0.68173862 / 0.78827238 / 0.75612909 / 0.79840511 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 2 / `8fd52a0e9fddaee4faf799445642e0a8a458e571113d60bf832d6bb715dabed5` | 0.76623416 / 0.63821757 / 0.81480032 / 0.76408404 / 0.70450026 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 4 / `a0159dcf45d874d7fecc35356829358f0921764eedf9a30351f8857aeca34a45` | 0.81734496 / 0.66683817 / 0.7361123 / 0.77012289 / 0.70612353 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 8 / `8c23283dfb600aa235ac36b62f64bb31bf97433c1772e7019e88decee2c89491` | 0.7852239 / 0.64925361 / 0.77959585 / 0.75500906 / 0.70966238 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `ad92658fe3fb4f502d9ef2409db6a9836c958b688848849fddd2568499f17594` | 0.77448654 / 0.64056033 / 0.80062658 / 0.77902669 / 0.70439142 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 2 / `8fd52a0e9fddaee4faf799445642e0a8a458e571113d60bf832d6bb715dabed5` | 0.76623416 / 0.63821757 / 0.81480032 / 0.76408404 / 0.70450026 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `ad92658fe3fb4f502d9ef2409db6a9836c958b688848849fddd2568499f17594` | 0.77448654 / 0.64056033 / 0.80062658 / 0.77902669 / 0.70439142 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 1 / `ad92658fe3fb4f502d9ef2409db6a9836c958b688848849fddd2568499f17594` | 0.77448654 / 0.64056033 / 0.80062658 / 0.77902669 / 0.70439142 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| native | 0 / `3f62272fb9e9db9a36df2addc0066fb08521382e514dc21f377bf1c0fec6b4ae` | 0.7939322 / 0.64313918 / 0.78606886 / 0.76531696 / 0.71888173 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [2]; MIN selected candidate time ties [10].

### pusht / dinowm_noprop / parent3 (WM-DIAG0-A2-v1:pusht:root-003)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `b2a83c1e38c126aa8c6a1a220c264fc6985dd934da4266987fd5c2cdbf4177cf`; accepted seal `a246f8a103ee75b66905979c4dbd4d4ab57cec4e239c3a65e390b05ff3cb488b`. F25/P0 indices 1/1; max cost bridge residual 1.1920929e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 14 / `3e2cf611133e7976c98e65d1adbedec7323179515d7730eebae9a3fdbd3bcc66` | 0.2588768 / 0.4330014 / 0.46614397 / 0.49024397 / 0.50609189 | 5 | [1, 1]; 1.0 | tail_success @27 (27); tail_success @28 (28) | False / False |
| F10 | 13 / `e5380f4869fcafd95a8723a3213cffbc58c04764b916faa7106e013dc73babda` | 0.31099465 / 0.40238133 / 0.46888748 / 0.42483932 / 0.47080785 | 5 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / False |
| F15 | 10 / `6f4fdd15cdf459e3bf49c80261c3df6a33bde0f460374ece5a618249493dca82` | 0.38299179 / 0.49380079 / 0.42755213 / 0.50294763 / 0.4129045 | 5 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / False |
| F20 | 13 / `e5380f4869fcafd95a8723a3213cffbc58c04764b916faa7106e013dc73babda` | 0.31099465 / 0.40238133 / 0.46888748 / 0.42483932 / 0.47080785 | 5 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / False |
| F25 | 1 / `574eeb35ff1e78f4f43078edcb1f1fe8442c2b07d7599bf90ef544da3a11ed77` | 0.55038702 / 0.58966714 / 0.5295825 / 0.46811789 / 0.34460253 | 25 | [1, 1]; 1.0 | tail_success @47 (47); tail_success @49 (49) | False / False |
| MIN | 14 / `3e2cf611133e7976c98e65d1adbedec7323179515d7730eebae9a3fdbd3bcc66` | 0.2588768 / 0.4330014 / 0.46614397 / 0.49024397 / 0.50609189 | 5 | [1, 1]; 1.0 | tail_success @27 (27); tail_success @28 (28) | False / False |
| P0 | 1 / `574eeb35ff1e78f4f43078edcb1f1fe8442c2b07d7599bf90ef544da3a11ed77` | 0.55038702 / 0.58966714 / 0.5295825 / 0.46811789 / 0.34460253 | 25 | [1, 1]; 1.0 | tail_success @47 (47); tail_success @49 (49) | False / False |
| O0 | 13 / `e5380f4869fcafd95a8723a3213cffbc58c04764b916faa7106e013dc73babda` | 0.31099465 / 0.40238133 / 0.46888748 / 0.42483932 / 0.47080785 | 5 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / False |
| native | 0 / `8d5a3acee53312598a05ecfa3800280b09c5a4366b64ac910da8b6072eb253a1` | 0.44817451 / 0.57861054 / 0.5379346 / 0.46320945 / 0.38022786 | 25 | [1, 0]; 0.5 | tail_success @47 (47); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [14]; MIN selected candidate time ties [5].

### pusht / dinowm_noprop / parent4 (WM-DIAG0-A2-v1:pusht:root-004)

MIN-F25 -100.000 pp; MIN-P0 -100.000 pp; F25-P0 +0.000 pp. Source `948749939d46174c13be80bfd4e2ed6a286b84c0c971040feec24358aa29ce59`; accepted seal `5194681e3776efbd363482704da982b235807142080a19025ad3fb9f5fe9b24a`. F25/P0 indices 1/1; max cost bridge residual 2.38418579e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 15 / `0dd27f3a9bea55d7059adef68e3711b7fdbd2c792fc04e6fb5c0d2b65254a157` | 0.3475464 / 0.80109859 / 1.2184265 / 1.778596 / 2.1680706 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 14 / `b9fb7c5128812c13169cd342c731f30377b44a8d123a223c9a304e8c7163e1fd` | 0.49023089 / 0.51804417 / 0.51138526 / 0.5015834 / 0.7710728 | 5 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / False |
| F15 | 14 / `b9fb7c5128812c13169cd342c731f30377b44a8d123a223c9a304e8c7163e1fd` | 0.49023089 / 0.51804417 / 0.51138526 / 0.5015834 / 0.7710728 | 5 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / False |
| F20 | 14 / `b9fb7c5128812c13169cd342c731f30377b44a8d123a223c9a304e8c7163e1fd` | 0.49023089 / 0.51804417 / 0.51138526 / 0.5015834 / 0.7710728 | 5 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / False |
| F25 | 1 / `160a482266b0ac40b66aeefeccde8158702a4116010cb9563b250892acde0c78` | 0.50640142 / 0.60107762 / 0.58040518 / 0.56038213 / 0.4518261 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| MIN | 15 / `0dd27f3a9bea55d7059adef68e3711b7fdbd2c792fc04e6fb5c0d2b65254a157` | 0.3475464 / 0.80109859 / 1.2184265 / 1.778596 / 2.1680706 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `160a482266b0ac40b66aeefeccde8158702a4116010cb9563b250892acde0c78` | 0.50640142 / 0.60107762 / 0.58040518 / 0.56038213 / 0.4518261 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| O0 | 1 / `160a482266b0ac40b66aeefeccde8158702a4116010cb9563b250892acde0c78` | 0.50640142 / 0.60107762 / 0.58040518 / 0.56038213 / 0.4518261 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| native | 0 / `44a0215827989f59e5182d68522948751ff5a3f5d2c7b39356ecb41a708f2f9e` | 0.53534943 / 0.58973724 / 0.55888844 / 0.55404371 / 0.46283519 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [15]; MIN selected candidate time ties [5].

### pusht / dinowm_noprop / parent5 (WM-DIAG0-A2-v1:pusht:root-005)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `535042f40203b10edf2b204ca62d26de19e3d7bda2babf136f1a473565415ae4`; accepted seal `5cd2c64672bfbbd95da9dfee99260b888a85119163fb3c131b6ad5540da68ff7`. F25/P0 indices 1/1; max cost bridge residual 1.1920929e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 12 / `75a628371ddb371137ae079651304987b5e77de9cd233f5cc1d78f8b52c11e40` | 0.6100868 / 0.72330135 / 0.80273682 / 0.95993251 / 1.0617001 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 7 / `aa656c2aef61125a4dac21c01c446e8ca42c0e7c8c55db1c624097539ccc9535` | 0.62359488 / 0.67788839 / 0.82328856 / 0.90330815 / 0.92771339 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 1 / `5e33dc0e86acc850d98e9cf49aef81bee52b452d7634b4aa3afba140d9322986` | 0.62479639 / 0.68661052 / 0.75393188 / 0.89410877 / 0.92265373 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 1 / `5e33dc0e86acc850d98e9cf49aef81bee52b452d7634b4aa3afba140d9322986` | 0.62479639 / 0.68661052 / 0.75393188 / 0.89410877 / 0.92265373 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `5e33dc0e86acc850d98e9cf49aef81bee52b452d7634b4aa3afba140d9322986` | 0.62479639 / 0.68661052 / 0.75393188 / 0.89410877 / 0.92265373 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 12 / `75a628371ddb371137ae079651304987b5e77de9cd233f5cc1d78f8b52c11e40` | 0.6100868 / 0.72330135 / 0.80273682 / 0.95993251 / 1.0617001 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `5e33dc0e86acc850d98e9cf49aef81bee52b452d7634b4aa3afba140d9322986` | 0.62479639 / 0.68661052 / 0.75393188 / 0.89410877 / 0.92265373 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 11 / `719e205365e6b27fbc20300cb7dd2525eec5572a9d43507068a2d21f3d31d300` | 0.64124918 / 0.77795345 / 0.90227807 / 0.99827141 / 1.0303527 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| native | 0 / `6daf41e899d111d665849503e64038bcfe5be737b6992861aa7cfdeab0a06a1c` | 0.6344471 / 0.71670598 / 0.81683815 / 0.89783877 / 0.92552018 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [12]; MIN selected candidate time ties [5].

### pusht / dinowm_noprop / parent6 (WM-DIAG0-A2-v1:pusht:root-006)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `bda1cf4c0ea2b4c6e914095d51ceec295df053380549867bfbc66905f883f7b0`; accepted seal `410fafcd339e3023e2fb611b62ce3c500e7753bf42d98f5287d2c75498203283`. F25/P0 indices 1/1; max cost bridge residual 1.1920929e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 9 / `864c85cdeb0c23367ab4ef344b238c1ca7674038524c3331b5beeb6bed5df087` | 0.46401775 / 0.48216164 / 0.51409912 / 0.55412441 / 0.56604767 | 5 | [1, 1]; 1.0 | prefix_success @4 (4); prefix_success @4 (4) | True / True |
| F10 | 1 / `c419cc4e86047e4b75ae4c944f7825e1833dbd86919f09c2d23d438f491380b5` | 0.47210211 / 0.48191261 / 0.50308686 / 0.52539903 / 0.52671212 | 5 | [1, 1]; 1.0 | prefix_success @4 (4); prefix_success @4 (4) | True / True |
| F15 | 1 / `c419cc4e86047e4b75ae4c944f7825e1833dbd86919f09c2d23d438f491380b5` | 0.47210211 / 0.48191261 / 0.50308686 / 0.52539903 / 0.52671212 | 5 | [1, 1]; 1.0 | prefix_success @4 (4); prefix_success @4 (4) | True / True |
| F20 | 2 / `dc34208f1d4dc46e0a3ad791d373e2bf5ede7158265a1e2e14d0b6cc6850d8f7` | 0.48368871 / 0.48799244 / 0.51128644 / 0.52258593 / 0.53055632 | 5 | [1, 1]; 1.0 | prefix_success @12 (12); prefix_success @12 (12) | True / False |
| F25 | 1 / `c419cc4e86047e4b75ae4c944f7825e1833dbd86919f09c2d23d438f491380b5` | 0.47210211 / 0.48191261 / 0.50308686 / 0.52539903 / 0.52671212 | 5 | [1, 1]; 1.0 | prefix_success @4 (4); prefix_success @4 (4) | True / True |
| MIN | 9 / `864c85cdeb0c23367ab4ef344b238c1ca7674038524c3331b5beeb6bed5df087` | 0.46401775 / 0.48216164 / 0.51409912 / 0.55412441 / 0.56604767 | 5 | [1, 1]; 1.0 | prefix_success @4 (4); prefix_success @4 (4) | True / True |
| P0 | 1 / `c419cc4e86047e4b75ae4c944f7825e1833dbd86919f09c2d23d438f491380b5` | 0.47210211 / 0.48191261 / 0.50308686 / 0.52539903 / 0.52671212 | 5 | [1, 1]; 1.0 | prefix_success @4 (4); prefix_success @4 (4) | True / True |
| O0 | 12 / `ead7db9e9faeb1e243dbf3045465a42932b08ec8c1a169101c9a76cb5b7fcfe8` | 0.47811148 / 0.54621714 / 0.57130176 / 0.60523415 / 0.667418 | 5 | [1, 1]; 1.0 | prefix_success @4 (4); prefix_success @4 (4) | True / True |
| native | 0 / `80df3bc6b3589376f14c99a68b82144b2a7cf2f118ff4ed279a186ca2ef00000` | 0.4783361 / 0.48701933 / 0.51531535 / 0.53278267 / 0.52995771 | 5 | [1, 1]; 1.0 | prefix_success @4 (4); prefix_success @4 (4) | True / True |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [9]; MIN selected candidate time ties [5].

### pusht / dinowm_noprop / parent7 (WM-DIAG0-A2-v1:pusht:root-007)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `7699419198b50b76a2259ee4ed40a53718a9588ae1e88bef47eeb2ddc7f31d1e`; accepted seal `8f8f7b44220ee2fecf499f29cf504031467c9e25794d02b6491efca60aea0243`. F25/P0 indices 1/1; max cost bridge residual 1.1920929e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 6 / `63bac5de81214a968d2aac609257e312eedc3c20f2596b3186078adecd9fdbe3` | 1.1633675 / 1.140063 / 0.87351573 / 0.67577797 / 0.57759243 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| F10 | 12 / `601f30b62700cc8bce942a016414d8100b0e8cd0886303d8d5c4a24635e5f9ff` | 1.1667631 / 1.0842845 / 0.9525435 / 0.6934346 / 0.78720677 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 10 / `0d758fae171022b77649df0808000ed620f90e9b7e13f09162a70e38fa299d4b` | 1.1775984 / 1.1165711 / 0.75711524 / 0.68091518 / 0.6570273 | 25 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @50 (50) | False / False |
| F20 | 1 / `7e22f6af7e146c9971b5f33be23b8435a201ebf784083c8620e3c0083fd8de42` | 1.1861817 / 1.1438799 / 0.89799988 / 0.6592797 / 0.5720135 | 25 | [1, 1]; 1.0 | tail_success @26 (26); tail_success @27 (27) | False / False |
| F25 | 1 / `7e22f6af7e146c9971b5f33be23b8435a201ebf784083c8620e3c0083fd8de42` | 1.1861817 / 1.1438799 / 0.89799988 / 0.6592797 / 0.5720135 | 25 | [1, 1]; 1.0 | tail_success @26 (26); tail_success @27 (27) | False / False |
| MIN | 1 / `7e22f6af7e146c9971b5f33be23b8435a201ebf784083c8620e3c0083fd8de42` | 1.1861817 / 1.1438799 / 0.89799988 / 0.6592797 / 0.5720135 | 25 | [1, 1]; 1.0 | tail_success @26 (26); tail_success @27 (27) | False / False |
| P0 | 1 / `7e22f6af7e146c9971b5f33be23b8435a201ebf784083c8620e3c0083fd8de42` | 1.1861817 / 1.1438799 / 0.89799988 / 0.6592797 / 0.5720135 | 25 | [1, 1]; 1.0 | tail_success @26 (26); tail_success @27 (27) | False / False |
| O0 | 9 / `ac55fa6f7ede978bb21c6dafdcbcf584dd6d3d060f6ef8db2e52cc98b16a085f` | 1.190879 / 1.1819785 / 0.93485081 / 0.72928315 / 0.62074792 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| native | 0 / `b67860c6c8c21f5dc5bda4f37bc2a3083915a634efffdba547f5225d4d3cb121` | 1.186507 / 1.1512017 / 0.92442542 / 0.68293262 / 0.58049083 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / dinowm_noprop / parent8 (WM-DIAG0-A2-v1:pusht:root-008)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `54bf04553219871f33d7e5aeb5c91bcc7347bf9fe5a48cdcfef102b831332f9c`; accepted seal `6e45c43a910e81d300c5f97590b8621f286f4c6b4ede8589fb021498cbbe4c61`. F25/P0 indices 1/1; max cost bridge residual 2.38418579e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 12 / `9cc9a0b2323b3c60b579fec106dc8c6d5b6924096ca3e1163336c09c93103090` | 2.115447 / 1.9186507 / 1.5514306 / 1.177213 / 1.160755 | 25 | [1, 0]; 0.5 | tail_success @48 (48); failure @None (50) | False / False |
| F10 | 12 / `9cc9a0b2323b3c60b579fec106dc8c6d5b6924096ca3e1163336c09c93103090` | 2.115447 / 1.9186507 / 1.5514306 / 1.177213 / 1.160755 | 25 | [1, 0]; 0.5 | tail_success @48 (48); failure @None (50) | False / False |
| F15 | 12 / `9cc9a0b2323b3c60b579fec106dc8c6d5b6924096ca3e1163336c09c93103090` | 2.115447 / 1.9186507 / 1.5514306 / 1.177213 / 1.160755 | 25 | [1, 0]; 0.5 | tail_success @48 (48); failure @None (50) | False / False |
| F20 | 12 / `9cc9a0b2323b3c60b579fec106dc8c6d5b6924096ca3e1163336c09c93103090` | 2.115447 / 1.9186507 / 1.5514306 / 1.177213 / 1.160755 | 25 | [1, 0]; 0.5 | tail_success @48 (48); failure @None (50) | False / False |
| F25 | 1 / `3842c4ee2693d3ab568e363714a4834a476ff7c52760eac05955ff7874930df7` | 2.3398263 / 2.3063858 / 1.8310318 / 1.3540344 / 0.8695733 | 25 | [1, 1]; 1.0 | tail_success @48 (48); tail_success @48 (48) | False / False |
| MIN | 1 / `3842c4ee2693d3ab568e363714a4834a476ff7c52760eac05955ff7874930df7` | 2.3398263 / 2.3063858 / 1.8310318 / 1.3540344 / 0.8695733 | 25 | [1, 1]; 1.0 | tail_success @48 (48); tail_success @48 (48) | False / False |
| P0 | 1 / `3842c4ee2693d3ab568e363714a4834a476ff7c52760eac05955ff7874930df7` | 2.3398263 / 2.3063858 / 1.8310318 / 1.3540344 / 0.8695733 | 25 | [1, 1]; 1.0 | tail_success @48 (48); tail_success @48 (48) | False / False |
| O0 | 3 / `bf36ae5f75387ba80e862e3cc6fdd5e59ad73620c287721da744c01a1f539e43` | 2.2500827 / 2.2801094 / 1.884918 / 1.3839701 / 0.87087256 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| native | 0 / `58facf3988f684414e51454050ce043848f655b73dc37b24caaa4c9fa46539e6` | 2.2849357 / 2.2394693 / 1.8337855 / 1.3111362 / 0.87976664 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / dinowm_noprop / parent9 (WM-DIAG0-A2-v1:pusht:root-009)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `3fc3f6384f333ab5c535ee94248324315da7cd07d2faab908fd35557da3f66bf`; accepted seal `1f2b27592b35accb140b0f2bb5e9207f8d5792f921f6dfc0d36d6c25ffe44362`. F25/P0 indices 0/0; max cost bridge residual 2.38418579e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 14 / `2d8eda37a55399420715dc930bbdbc4b9d3f0eef710d5a8f3fb4e784660aa7bb` | 0.68733156 / 0.86877954 / 0.86758631 / 0.92126632 / 0.99015445 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 6 / `520c6ade76dd461400e12967e441df026361754ae199b32d6577b9cfaab1571e` | 0.7403903 / 0.50545323 / 0.56331319 / 0.57354373 / 0.57200152 | 10 | [1, 1]; 1.0 | prefix_success @9 (9); prefix_success @9 (9) | True / True |
| F15 | 5 / `234cd6c291d5dc2a4539b7fb986e91bc1d9ef5e38efe5fa7a28fde3c3ff82973` | 0.72545165 / 0.51757139 / 0.56177169 / 0.56191128 / 0.57133663 | 10 | [1, 1]; 1.0 | prefix_success @9 (9); prefix_success @9 (9) | True / True |
| F20 | 5 / `234cd6c291d5dc2a4539b7fb986e91bc1d9ef5e38efe5fa7a28fde3c3ff82973` | 0.72545165 / 0.51757139 / 0.56177169 / 0.56191128 / 0.57133663 | 10 | [1, 1]; 1.0 | prefix_success @9 (9); prefix_success @9 (9) | True / True |
| F25 | 0 / `ba801cfddb50d0a0a3e5d52f88728d2c442b4347d17f0e107b6588b565321d86` | 0.73981851 / 0.53249365 / 0.56714261 / 0.56564742 / 0.5688892 | 10 | [1, 1]; 1.0 | prefix_success @9 (9); prefix_success @9 (9) | True / True |
| MIN | 6 / `520c6ade76dd461400e12967e441df026361754ae199b32d6577b9cfaab1571e` | 0.7403903 / 0.50545323 / 0.56331319 / 0.57354373 / 0.57200152 | 10 | [1, 1]; 1.0 | prefix_success @9 (9); prefix_success @9 (9) | True / True |
| P0 | 0 / `ba801cfddb50d0a0a3e5d52f88728d2c442b4347d17f0e107b6588b565321d86` | 0.73981851 / 0.53249365 / 0.56714261 / 0.56564742 / 0.5688892 | 10 | [1, 1]; 1.0 | prefix_success @9 (9); prefix_success @9 (9) | True / True |
| O0 | 9 / `edcc9833d62532f58c4fbf4d2a1d231db39449f8937a37ead612da4b6d33e894` | 0.74632543 / 0.54389328 / 0.5848186 / 0.58213276 / 0.60168082 | 10 | [1, 1]; 1.0 | prefix_success @9 (9); prefix_success @9 (9) | True / True |
| native | 0 / `ba801cfddb50d0a0a3e5d52f88728d2c442b4347d17f0e107b6588b565321d86` | 0.73981851 / 0.53249365 / 0.56714261 / 0.56564742 / 0.5688892 | 10 | [1, 1]; 1.0 | prefix_success @9 (9); prefix_success @9 (9) | True / True |

Historical minimum ties [0]; F25 minimum ties [0]; MIN candidate ties [6]; MIN selected candidate time ties [10].

### pusht / dinowm_noprop / parent10 (WM-DIAG0-A2-v1:pusht:root-010)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `f1782760f3c050760c98657979ecbb4462605d5e9ca86c28993178e2ddf746d4`; accepted seal `cfb41ed1de4877e470dd6fc96e67c2556a76d9e601d315d23a1f54e317694022`. F25/P0 indices 1/1; max cost bridge residual 1.1920929e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 15 / `e3e2c61bb0a81c5fe11317773e06498e05340a0dc0a693cf789b6a2eee5a4031` | 0.64910275 / 0.68632728 / 1.429262 / 1.4269055 / 1.4467689 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 11 / `dd538699676f9fa6d110a6498bcc5f5dfce56df23759528d4ba58bbb904182c8` | 0.66971999 / 0.59603786 / 0.52159065 / 0.47529191 / 0.53738409 | 20 | [1, 1]; 1.0 | prefix_success @10 (10); prefix_success @10 (10) | True / True |
| F15 | 9 / `9030da1dec84eb5a3bea1df9d763faf1ba552ba83f1dee4f0d345f6d1ffab809` | 0.69308233 / 0.69945604 / 0.473802 / 0.48489654 / 0.48059294 | 15 | [1, 1]; 1.0 | prefix_success @7 (7); prefix_success @7 (7) | True / True |
| F20 | 6 / `2b1829a2d1774f58cd302960377450d3aa1118899035a5252c745320ad85bbf8` | 0.72884232 / 0.75368422 / 0.54834408 / 0.46268666 / 0.44312987 | 25 | [1, 1]; 1.0 | prefix_success @8 (8); prefix_success @8 (8) | True / True |
| F25 | 1 / `335c10b867ed9b8892bf673a152520e30919d4e76b3d2031811067eab23cfd35` | 0.71656245 / 0.73192638 / 0.5304696 / 0.50256342 / 0.44112146 | 25 | [1, 1]; 1.0 | prefix_success @9 (9); prefix_success @9 (9) | True / True |
| MIN | 1 / `335c10b867ed9b8892bf673a152520e30919d4e76b3d2031811067eab23cfd35` | 0.71656245 / 0.73192638 / 0.5304696 / 0.50256342 / 0.44112146 | 25 | [1, 1]; 1.0 | prefix_success @9 (9); prefix_success @9 (9) | True / True |
| P0 | 1 / `335c10b867ed9b8892bf673a152520e30919d4e76b3d2031811067eab23cfd35` | 0.71656245 / 0.73192638 / 0.5304696 / 0.50256342 / 0.44112146 | 25 | [1, 1]; 1.0 | prefix_success @9 (9); prefix_success @9 (9) | True / True |
| O0 | 11 / `dd538699676f9fa6d110a6498bcc5f5dfce56df23759528d4ba58bbb904182c8` | 0.66971999 / 0.59603786 / 0.52159065 / 0.47529191 / 0.53738409 | 20 | [1, 1]; 1.0 | prefix_success @10 (10); prefix_success @10 (10) | True / True |
| native | 0 / `bc74242d97bc360724a84786ada5a9aacfc4476abdfad91cb566ce02d4cccedf` | 0.71388364 / 0.73623818 / 0.52466381 / 0.50035059 / 0.44212398 | 25 | [1, 1]; 1.0 | prefix_success @6 (6); prefix_success @6 (6) | True / True |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / dinowm_noprop / parent11 (WM-DIAG0-A2-v1:pusht:root-011)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `93e2c4fa59957e684682d5cddf6daba9fd645d49b595d0e7d81acc43e06573d3`; accepted seal `49311262160304c69fd13dde534722f9831f0c4fedf97acff346f3b5b63135eb`. F25/P0 indices 1/1; max cost bridge residual 1.1920929e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 15 / `b0edc71c2241a95d04938ce009240017e4b2fd542a6cba151ef25214c036fdaf` | 0.96197134 / 0.89554548 / 1.0097462 / 1.5079019 / 1.9059436 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 15 / `b0edc71c2241a95d04938ce009240017e4b2fd542a6cba151ef25214c036fdaf` | 0.96197134 / 0.89554548 / 1.0097462 / 1.5079019 / 1.9059436 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 14 / `50119393557ea3bc8f5374e3d83bfbab855776c88d0e2b772f14d69b5a71edc9` | 1.0678508 / 0.9624418 / 0.90891552 / 1.0223082 / 1.1845394 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 7 / `45c9a0d9c068eba601e4075a1e6170f674214a2149039577100b50f869a5f12a` | 1.0123616 / 1.0140543 / 1.0143135 / 0.92437923 / 0.64807266 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| F25 | 1 / `3b92549762ffa1966985088c15d2a9efbac8c9e56ee3a0643e6a57f106595c99` | 1.0092424 / 0.98054183 / 1.000793 / 0.94410568 / 0.64250576 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| MIN | 1 / `3b92549762ffa1966985088c15d2a9efbac8c9e56ee3a0643e6a57f106595c99` | 1.0092424 / 0.98054183 / 1.000793 / 0.94410568 / 0.64250576 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| P0 | 1 / `3b92549762ffa1966985088c15d2a9efbac8c9e56ee3a0643e6a57f106595c99` | 1.0092424 / 0.98054183 / 1.000793 / 0.94410568 / 0.64250576 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| O0 | 2 / `78c118e6d600c7888f0f875ea41e96946626f211bde0ea713dc58a2ec1107c2f` | 1.0655273 / 1.0286058 / 1.0134373 / 1.0036497 / 0.647012 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| native | 0 / `45907c8f5fabc6160023aaf1c06c142afa4ff7da6aaa1afec466d191a4db7486` | 1.0130836 / 1.0125484 / 1.0175307 / 1.0489415 / 0.64738786 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / dinowm_noprop / parent12 (WM-DIAG0-A2-v1:pusht:root-012)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `c7c95ad959ac93077274408571f81600641eb482073ff2b6f75799425c4d0a3f`; accepted seal `bfb115f6035ec5d82ce54bc0c5a0a60fa0d63fa141fcda050e06583f20fe5a91`. F25/P0 indices 1/1; max cost bridge residual 1.1920929e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 12 / `2d543541f20bafc26b014a61c10fe3068fd2d611158bb7bfdec4d46a9a778324` | 0.21499869 / 0.3651399 / 0.38838032 / 0.38953242 / 0.44376913 | 5 | [1, 1]; 1.0 | prefix_success @2 (2); prefix_success @2 (2) | True / True |
| F10 | 13 / `ce5f9ac6dae6976b9e81e00c3a6515dc751f761a214ddcb0bef444a49a7a85fa` | 0.30006471 / 0.364308 / 0.40440193 / 0.50487769 / 0.47009748 | 5 | [1, 1]; 1.0 | tail_success @49 (49); tail_success @49 (49) | False / False |
| F15 | 12 / `2d543541f20bafc26b014a61c10fe3068fd2d611158bb7bfdec4d46a9a778324` | 0.21499869 / 0.3651399 / 0.38838032 / 0.38953242 / 0.44376913 | 5 | [1, 1]; 1.0 | prefix_success @2 (2); prefix_success @2 (2) | True / True |
| F20 | 6 / `7899160ce8b07bf18b0ac84eb8e04cbbfa0220f0afb6e6a4681bc4c3f565f065` | 0.33762088 / 0.39480075 / 0.39600843 / 0.36057857 / 0.38323113 | 5 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / False |
| F25 | 1 / `4cc6dc764f1a5af7b506802548fa5d61e588dc5020e483a976738d4cbf85529f` | 0.35887936 / 0.41227335 / 0.43572968 / 0.42776379 / 0.3796514 | 5 | [1, 1]; 1.0 | tail_success @49 (49); tail_success @49 (49) | False / False |
| MIN | 12 / `2d543541f20bafc26b014a61c10fe3068fd2d611158bb7bfdec4d46a9a778324` | 0.21499869 / 0.3651399 / 0.38838032 / 0.38953242 / 0.44376913 | 5 | [1, 1]; 1.0 | prefix_success @2 (2); prefix_success @2 (2) | True / True |
| P0 | 1 / `4cc6dc764f1a5af7b506802548fa5d61e588dc5020e483a976738d4cbf85529f` | 0.35887936 / 0.41227335 / 0.43572968 / 0.42776379 / 0.3796514 | 5 | [1, 1]; 1.0 | tail_success @49 (49); tail_success @49 (49) | False / False |
| O0 | 9 / `aab3b2befe4e8ffb63669ff87d3402530d829b9d01bf191d07722efc76a57477` | 0.35171488 / 0.40862164 / 0.43021172 / 0.43383172 / 0.39878613 | 5 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| native | 0 / `a5f844519c5ed9fd6d0f5530f562ce3cd84880e37a7ee0fd6ed39fe72725f684` | 0.34935695 / 0.40478426 / 0.42137733 / 0.37699312 / 0.38331795 | 5 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [12]; MIN selected candidate time ties [5].

### pusht / dinowm_noprop / parent13 (WM-DIAG0-A2-v1:pusht:root-013)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `8ee5403bec122a6037a795c51813b437d5844333e0731872970fd32f02226f92`; accepted seal `2d50646ee4b4f0266968c33111855094280e3fc247772ac66afffe735f4e619c`. F25/P0 indices 1/1; max cost bridge residual 2.38418579e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 10 / `870637210d3f61628fa345344a6d358cb8f1765f0bcd0de8a03bfdaf38536e32` | 0.98568714 / 1.1204011 / 0.92671442 / 0.55520725 / 0.47128037 | 25 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @47 (47) | False / False |
| F10 | 11 / `9b5880186c554628ff3fa6c44bfa91206798af3a98fa191154ed27aeb590bc41` | 1.105347 / 0.62246132 / 0.67173856 / 0.72202528 / 0.5300132 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 9 / `5ea8dbde414f300daa69271b5237fa37b64b7e23a82c8cebcfd66259f6fd3269` | 1.0457941 / 1.034351 / 0.63894796 / 0.59091967 / 0.4241381 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| F20 | 13 / `899d252d54c7e8c912e8cf4c6d5989b51642ede5a229dc7566a64e1063965732` | 1.1585505 / 1.0267897 / 0.66007257 / 0.48814625 / 0.73588598 | 20 | [1, 1]; 1.0 | tail_success @47 (47); tail_success @49 (49) | False / False |
| F25 | 1 / `9404d565fbfe4a1be73427cc2b522184e41cf98828b140803fe095adcbebcd99` | 1.007396 / 0.99223131 / 0.64994854 / 0.4995251 / 0.37475869 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| MIN | 1 / `9404d565fbfe4a1be73427cc2b522184e41cf98828b140803fe095adcbebcd99` | 1.007396 / 0.99223131 / 0.64994854 / 0.4995251 / 0.37475869 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| P0 | 1 / `9404d565fbfe4a1be73427cc2b522184e41cf98828b140803fe095adcbebcd99` | 1.007396 / 0.99223131 / 0.64994854 / 0.4995251 / 0.37475869 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| O0 | 1 / `9404d565fbfe4a1be73427cc2b522184e41cf98828b140803fe095adcbebcd99` | 1.007396 / 0.99223131 / 0.64994854 / 0.4995251 / 0.37475869 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| native | 0 / `57d6a8dff36eeec7916086c010eb878abe8253b017f9c1adfa168c4e91a657fe` | 1.0420647 / 1.0341108 / 0.65651971 / 0.52898008 / 0.37765542 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / dinowm_noprop / parent14 (WM-DIAG0-A2-v1:pusht:root-014)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `07f0b26727689cbba077041dfc815eb41cf6f03e86b7da595eb8950939067d5b`; accepted seal `e93e7a1f364b3232437a7e6f579b85690059f9d92fcfd43be740bf6658997b57`. F25/P0 indices 1/1; max cost bridge residual 2.38418579e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 12 / `400e8554c6d3cc0c91a52e50f5d55f4754a55799e959298ae76780b9d5f49a82` | 2.5879092 / 2.6081688 / 2.4911416 / 1.7202425 / 1.7352365 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 8 / `f20ee7577ce76785eb4fba9ffc2d06d11adb6870569da4d0b3934032d61891c0` | 2.6390839 / 2.4580662 / 1.9953392 / 1.6181067 / 1.2323488 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 10 / `2b18da7b5a79b152d2cacd53cd86feae659368301d5d5a03dce4ef5980d00d7e` | 2.7424815 / 2.5022466 / 1.8311121 / 1.5104316 / 1.3841524 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 10 / `2b18da7b5a79b152d2cacd53cd86feae659368301d5d5a03dce4ef5980d00d7e` | 2.7424815 / 2.5022466 / 1.8311121 / 1.5104316 / 1.3841524 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `ce60a8b822ed0ee927cd8ce2a0ef94cb90d2783ee708815e8087f8c61a74475d` | 2.6266551 / 2.4995871 / 2.2826605 / 1.578776 / 1.218074 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 1 / `ce60a8b822ed0ee927cd8ce2a0ef94cb90d2783ee708815e8087f8c61a74475d` | 2.6266551 / 2.4995871 / 2.2826605 / 1.578776 / 1.218074 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `ce60a8b822ed0ee927cd8ce2a0ef94cb90d2783ee708815e8087f8c61a74475d` | 2.6266551 / 2.4995871 / 2.2826605 / 1.578776 / 1.218074 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 9 / `b37886c885e3f7f7de879b259bcbf0a7e1d4cfe050f244795d589790ffe18a06` | 2.6149757 / 2.4937606 / 2.066498 / 1.6000087 / 1.2983009 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| native | 0 / `5f7926d930d694eb7e76af70227ae7ef1b04c7a845c8f9f753fff9dadda3fbad` | 2.614922 / 2.5055397 / 2.0210819 / 1.6388421 / 1.2297931 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / dinowm_noprop / parent15 (WM-DIAG0-A2-v1:pusht:root-015)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `681672d6d14efd266c9e9f0068972f38f94b37a7345dd9d71c82653d7c6ac1a9`; accepted seal `7e22225c8b23958a06ec2f0ba18464fb1d1fb0d952f0646464205cbfb825ea0a`. F25/P0 indices 1/1; max cost bridge residual 1.1920929e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 12 / `74fb77e29c65ce85bf6668601f88a3c5ef3e6fe589210f8a2628c7b8cdb68a35` | 0.68373764 / 0.69985759 / 0.60912824 / 0.68622082 / 0.69168198 | 15 | [1, 1]; 1.0 | tail_success @27 (27); tail_success @26 (26) | False / False |
| F10 | 12 / `74fb77e29c65ce85bf6668601f88a3c5ef3e6fe589210f8a2628c7b8cdb68a35` | 0.68373764 / 0.69985759 / 0.60912824 / 0.68622082 / 0.69168198 | 15 | [1, 1]; 1.0 | tail_success @27 (27); tail_success @26 (26) | False / False |
| F15 | 1 / `1b10e96b267820ba4cb88ebbb842e9a59dec98c2b603d364e56fa9d56b0b4502` | 0.81804484 / 0.77356684 / 0.47159612 / 0.49502802 / 0.5268867 | 15 | [1, 1]; 1.0 | prefix_success @15 (15); prefix_success @15 (15) | True / False |
| F20 | 7 / `61e60e010e983a881ac551806dbdc5d702216f737687b6777e32f87964e3a66f` | 0.82153744 / 0.76463324 / 0.48464105 / 0.49280402 / 0.53205812 | 15 | [1, 1]; 1.0 | prefix_success @15 (15); prefix_success @15 (15) | True / False |
| F25 | 1 / `1b10e96b267820ba4cb88ebbb842e9a59dec98c2b603d364e56fa9d56b0b4502` | 0.81804484 / 0.77356684 / 0.47159612 / 0.49502802 / 0.5268867 | 15 | [1, 1]; 1.0 | prefix_success @15 (15); prefix_success @15 (15) | True / False |
| MIN | 1 / `1b10e96b267820ba4cb88ebbb842e9a59dec98c2b603d364e56fa9d56b0b4502` | 0.81804484 / 0.77356684 / 0.47159612 / 0.49502802 / 0.5268867 | 15 | [1, 1]; 1.0 | prefix_success @15 (15); prefix_success @15 (15) | True / False |
| P0 | 1 / `1b10e96b267820ba4cb88ebbb842e9a59dec98c2b603d364e56fa9d56b0b4502` | 0.81804484 / 0.77356684 / 0.47159612 / 0.49502802 / 0.5268867 | 15 | [1, 1]; 1.0 | prefix_success @15 (15); prefix_success @15 (15) | True / False |
| O0 | 8 / `0d8bd4cd59a5bec848208dcbe0b20e29d09a1fe218fae87af5e2e6b6af61ebf9` | 0.8138634 / 0.76455379 / 0.5182882 / 0.5159142 / 0.53244895 | 20 | [1, 1]; 1.0 | prefix_success @15 (15); prefix_success @15 (15) | True / True |
| native | 0 / `4d184fd328dbdaaae1d881bacc69f58b7516a299e45f4c9130298cd7a2368f28` | 0.82127237 / 0.75032997 / 0.49898961 / 0.49708831 / 0.53342742 | 20 | [1, 1]; 1.0 | prefix_success @15 (15); prefix_success @15 (15) | True / True |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [15].

### pusht / dinowm_noprop / parent16 (WM-DIAG0-A2-v1:pusht:root-016)

MIN-F25 -100.000 pp; MIN-P0 -100.000 pp; F25-P0 +0.000 pp. Source `76fb90cccfc1d0005d511898eb6f2b794cd65b2bfdee0124250b46557ab718a2`; accepted seal `325939ea3e0ae19d53e6bbdcb99349316dab878caccaae8dfea02c2ac9d23c43`. F25/P0 indices 0/0; max cost bridge residual 5.96046448e-08.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 14 / `9fcffe1e5214f865522c0361db6adada914d4e638589bfd9dbe24c51f4e5761a` | 0.4093928 / 0.62731606 / 0.61372656 / 0.63041139 / 0.69197094 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 4 / `0623f48fe75ee5036009aa71a440656bb6bf865f7217705e79d1e3bc5f9571b4` | 0.50719351 / 0.4307676 / 0.44851312 / 0.42592895 / 0.43619707 | 20 | [1, 1]; 1.0 | prefix_success @18 (18); prefix_success @18 (18) | True / True |
| F15 | 4 / `0623f48fe75ee5036009aa71a440656bb6bf865f7217705e79d1e3bc5f9571b4` | 0.50719351 / 0.4307676 / 0.44851312 / 0.42592895 / 0.43619707 | 20 | [1, 1]; 1.0 | prefix_success @18 (18); prefix_success @18 (18) | True / True |
| F20 | 0 / `ba8b21af9cac4d16ded22dddea37f9687ba8e54de46c8d3c499c4f76dc22a3b5` | 0.49849707 / 0.43642139 / 0.45008337 / 0.42554271 / 0.43439654 | 20 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |
| F25 | 0 / `ba8b21af9cac4d16ded22dddea37f9687ba8e54de46c8d3c499c4f76dc22a3b5` | 0.49849707 / 0.43642139 / 0.45008337 / 0.42554271 / 0.43439654 | 20 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |
| MIN | 14 / `9fcffe1e5214f865522c0361db6adada914d4e638589bfd9dbe24c51f4e5761a` | 0.4093928 / 0.62731606 / 0.61372656 / 0.63041139 / 0.69197094 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 0 / `ba8b21af9cac4d16ded22dddea37f9687ba8e54de46c8d3c499c4f76dc22a3b5` | 0.49849707 / 0.43642139 / 0.45008337 / 0.42554271 / 0.43439654 | 20 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |
| O0 | 8 / `6d8f207e4ade6c0b80c281d8eacd8d2b9bb3c7aada38802eab42cb953ac6506f` | 0.52988553 / 0.44586477 / 0.45194411 / 0.43049347 / 0.43829662 | 20 | [1, 1]; 1.0 | prefix_success @18 (18); prefix_success @18 (18) | True / True |
| native | 0 / `ba8b21af9cac4d16ded22dddea37f9687ba8e54de46c8d3c499c4f76dc22a3b5` | 0.49849707 / 0.43642139 / 0.45008337 / 0.42554271 / 0.43439654 | 20 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |

Historical minimum ties [0]; F25 minimum ties [0]; MIN candidate ties [14]; MIN selected candidate time ties [5].

### pusht / dinowm_noprop / parent17 (WM-DIAG0-A2-v1:pusht:root-017)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `12343cc5452c96e487860e89456e760d38ed4e0c3b916886af7920783b3e4eaf`; accepted seal `13cdbebf0c41aee5c6ceee9834d8ebd9d6600aa56ead9aebbd9254cdc2ddec40`. F25/P0 indices 1/1; max cost bridge residual 2.38418579e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 15 / `abef900008699c51f96836bc544dbf380099806cf91d59e52ba83fad7d008337` | 0.94039494 / 1.0820911 / 1.7727288 / 1.9054168 / 1.9504324 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 14 / `fd1c676b62df5a78bf34eb01be2f61391ea8fc489936ccd3e03cc566cfe9e929` | 0.95066977 / 0.89381939 / 0.91875827 / 0.98147064 / 1.0956678 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 14 / `fd1c676b62df5a78bf34eb01be2f61391ea8fc489936ccd3e03cc566cfe9e929` | 0.95066977 / 0.89381939 / 0.91875827 / 0.98147064 / 1.0956678 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 5 / `aa36fba8a8af469acca29de1fd657fd0ff06cba5f117f3404cff8c79b9079097` | 1.0420301 / 0.99665189 / 0.9620496 / 0.92869723 / 0.92517751 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `7112520c812899414d14b1a11d59e0cf17a47490940bf2623cc05fce038ab69b` | 1.0434211 / 1.0403186 / 0.99888933 / 0.93526202 / 0.92284453 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 14 / `fd1c676b62df5a78bf34eb01be2f61391ea8fc489936ccd3e03cc566cfe9e929` | 0.95066977 / 0.89381939 / 0.91875827 / 0.98147064 / 1.0956678 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `7112520c812899414d14b1a11d59e0cf17a47490940bf2623cc05fce038ab69b` | 1.0434211 / 1.0403186 / 0.99888933 / 0.93526202 / 0.92284453 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 3 / `e0301e6250150468662877d71aa70002f6e45eeecbfc393c20134992b1d70c6e` | 0.98578691 / 0.95883697 / 0.96311688 / 0.97581536 / 0.92477435 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| native | 0 / `c3e66db0167fe366a54007e77aff0b4edfb156e905c461e392c2278a3da8c076` | 1.0389929 / 1.0502208 / 1.0100914 / 0.93723893 / 0.94457769 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [14]; MIN selected candidate time ties [10].

### pusht / dinowm_noprop / parent18 (WM-DIAG0-A2-v1:pusht:root-018)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `48d6d738d0fa1b767e266b1ff1efa62307334876a28152e3bb2cce63708e4285`; accepted seal `f6d47e60f4b13a1c66e05b79d1d10aab8bfd49fc64266019f6d576efa5bc6522`. F25/P0 indices 1/1; max cost bridge residual 1.1920929e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 1 / `f6bba5c5ae3ea8d24c57980866e809e65f503d72318f22898884cbe6db447c2c` | 0.44691011 / 0.53544182 / 0.58191144 / 0.63270962 / 0.61715239 | 5 | [1, 1]; 1.0 | tail_success @35 (35); tail_success @35 (35) | False / False |
| F10 | 12 / `777a65fabf421e97ab96a4a6cfeca9db26accc2d44bd2091aefbc5fa6420f9d6` | 0.4486151 / 0.49503613 / 0.59119958 / 0.66896158 / 0.73323679 | 5 | [1, 1]; 1.0 | prefix_success @8 (8); prefix_success @8 (8) | True / False |
| F15 | 1 / `f6bba5c5ae3ea8d24c57980866e809e65f503d72318f22898884cbe6db447c2c` | 0.44691011 / 0.53544182 / 0.58191144 / 0.63270962 / 0.61715239 | 5 | [1, 1]; 1.0 | tail_success @35 (35); tail_success @35 (35) | False / False |
| F20 | 7 / `bc05006e851f6a093f1884109500a54bf3bd8ab5dd605cbc37ad2e35e20ed24a` | 0.45406306 / 0.54151279 / 0.62484676 / 0.63222861 / 0.62087834 | 5 | [1, 0]; 0.5 | tail_success @34 (34); failure @None (50) | False / False |
| F25 | 1 / `f6bba5c5ae3ea8d24c57980866e809e65f503d72318f22898884cbe6db447c2c` | 0.44691011 / 0.53544182 / 0.58191144 / 0.63270962 / 0.61715239 | 5 | [1, 1]; 1.0 | tail_success @35 (35); tail_success @35 (35) | False / False |
| MIN | 1 / `f6bba5c5ae3ea8d24c57980866e809e65f503d72318f22898884cbe6db447c2c` | 0.44691011 / 0.53544182 / 0.58191144 / 0.63270962 / 0.61715239 | 5 | [1, 1]; 1.0 | tail_success @35 (35); tail_success @35 (35) | False / False |
| P0 | 1 / `f6bba5c5ae3ea8d24c57980866e809e65f503d72318f22898884cbe6db447c2c` | 0.44691011 / 0.53544182 / 0.58191144 / 0.63270962 / 0.61715239 | 5 | [1, 1]; 1.0 | tail_success @35 (35); tail_success @35 (35) | False / False |
| O0 | 12 / `777a65fabf421e97ab96a4a6cfeca9db26accc2d44bd2091aefbc5fa6420f9d6` | 0.4486151 / 0.49503613 / 0.59119958 / 0.66896158 / 0.73323679 | 5 | [1, 1]; 1.0 | prefix_success @8 (8); prefix_success @8 (8) | True / False |
| native | 0 / `ea8c535ce6f871dd39267ada18b8cdc194c28d801cf883b286b8c7947f1f9256` | 0.45090833 / 0.55344981 / 0.61978447 / 0.64095968 / 0.61860484 | 5 | [1, 1]; 1.0 | tail_success @34 (34); tail_success @35 (35) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [5].

### pusht / dinowm_noprop / parent19 (WM-DIAG0-A2-v1:pusht:root-019)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `f28141742dedf35397176c48fb02e7d740bff7714cfa99fb5bc63bc9495e14f3`; accepted seal `49fbee44246c9ac7401d5a647cea15d9e0f29584c958890c86044e5bdcc47e6b`. F25/P0 indices 1/1; max cost bridge residual 1.1920929e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 4 / `7bdb526654727b09b1327184bd96869fc14240dc6bde0741989a13030daa87ec` | 0.99804616 / 0.97808081 / 1.0221586 / 1.058326 / 0.84739804 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 6 / `fdfa40fea0c09ffd4d12113a588e2acf8ce886c9f440c99e2c9ca10831d70b87` | 1.0831839 / 0.92385805 / 1.0019356 / 1.0423285 / 0.84847432 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 6 / `fdfa40fea0c09ffd4d12113a588e2acf8ce886c9f440c99e2c9ca10831d70b87` | 1.0831839 / 0.92385805 / 1.0019356 / 1.0423285 / 0.84847432 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 8 / `e92703e68e38753de78027783c8f3ad8fcefd9f0d38f47154f274b64d7602d1b` | 1.0217434 / 0.96124852 / 1.0381948 / 1.0351336 / 0.85131431 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `03040b9e42396ef1917be147f7cde7d7e073167347dd960b97967f844fcdfc44` | 1.1221359 / 0.95134354 / 1.008364 / 1.0596815 / 0.83992326 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 1 / `03040b9e42396ef1917be147f7cde7d7e073167347dd960b97967f844fcdfc44` | 1.1221359 / 0.95134354 / 1.008364 / 1.0596815 / 0.83992326 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `03040b9e42396ef1917be147f7cde7d7e073167347dd960b97967f844fcdfc44` | 1.1221359 / 0.95134354 / 1.008364 / 1.0596815 / 0.83992326 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 14 / `4791d293b1cbe4b934d3e8372b7a59dda8b9896842f2d6ced8d01e41e5c92bbd` | 1.1587672 / 1.247208 / 1.3764849 / 1.4072475 / 1.6162928 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| native | 0 / `08b396f12f4a7b31c74810cb57241a0a08d660d3c3b4f77027920455706d94fd` | 1.0590981 / 0.93634129 / 1.0074986 / 1.0454402 / 0.85104513 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / dinowm_noprop / parent20 (WM-DIAG0-A2-v1:pusht:root-020)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `6279b05490a6d94f423beeea39bba9905a43a3ade3ed2618b80887a98477ab3e`; accepted seal `eb407b0e6e7b4422419d77dc673eef2f5a323e015b99bdeb90dda814d8ef31ed`. F25/P0 indices 1/1; max cost bridge residual 2.38418579e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 12 / `86a9e405b8e161591dfd611aa38f9536eddcbd43ed3816049e658d125f0f3bf4` | 0.57349128 / 0.55489182 / 0.53722054 / 0.63892567 / 0.64020514 | 15 | [1, 1]; 1.0 | tail_success @48 (48); tail_success @46 (46) | False / False |
| F10 | 1 / `ade82f791a635731b31e2fe40780b3564b822f3d884e9ba6128f36072f7d04c1` | 0.58424169 / 0.51183659 / 0.53087473 / 0.49161524 / 0.49146327 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| F15 | 1 / `ade82f791a635731b31e2fe40780b3564b822f3d884e9ba6128f36072f7d04c1` | 0.58424169 / 0.51183659 / 0.53087473 / 0.49161524 / 0.49146327 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| F20 | 1 / `ade82f791a635731b31e2fe40780b3564b822f3d884e9ba6128f36072f7d04c1` | 0.58424169 / 0.51183659 / 0.53087473 / 0.49161524 / 0.49146327 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| F25 | 1 / `ade82f791a635731b31e2fe40780b3564b822f3d884e9ba6128f36072f7d04c1` | 0.58424169 / 0.51183659 / 0.53087473 / 0.49161524 / 0.49146327 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| MIN | 1 / `ade82f791a635731b31e2fe40780b3564b822f3d884e9ba6128f36072f7d04c1` | 0.58424169 / 0.51183659 / 0.53087473 / 0.49161524 / 0.49146327 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| P0 | 1 / `ade82f791a635731b31e2fe40780b3564b822f3d884e9ba6128f36072f7d04c1` | 0.58424169 / 0.51183659 / 0.53087473 / 0.49161524 / 0.49146327 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| O0 | 11 / `b99577feb1db46890be38875cb5ddbd9083c42a2503542e03f71a1a295aa4672` | 0.61697423 / 0.5689078 / 0.60543561 / 0.65316248 / 0.5874694 | 10 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| native | 0 / `fabc9c6c2e2b88094dbf83705bdf47d60bd9743be046e00ad1f7219c41a5cd2e` | 0.59779507 / 0.51240438 / 0.53336376 / 0.53140455 / 0.49378338 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / dinowm_noprop / parent21 (WM-DIAG0-A2-v1:pusht:root-021)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `d78833b175edac0dee752b16163952bf138095068660208ec310050e93a25871`; accepted seal `2c4a04c31816d8554fff7567f687c0ac7fc2d0b5351e806d6c60db253bcca050`. F25/P0 indices 1/1; max cost bridge residual 2.38418579e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 9 / `b86fe593202748e052e13b6fad710da3a5d3dad5469d9efbb1e1c629dfbb4efc` | 1.3010021 / 1.3623316 / 1.3550248 / 1.3109249 / 1.223842 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 14 / `ca6eee87fc7adb112366f38a6723c862dcdf4c266affc4fb330fc76d7b2fc08c` | 1.3122053 / 1.3400892 / 1.2054776 / 1.2299752 / 1.4361537 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 14 / `ca6eee87fc7adb112366f38a6723c862dcdf4c266affc4fb330fc76d7b2fc08c` | 1.3122053 / 1.3400892 / 1.2054776 / 1.2299752 / 1.4361537 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 7 / `a9dba6e40bfd1394c8da5a918660c5da24ae6ea8a67d1c0113819a2bbdde37cf` | 1.3138402 / 1.3789667 / 1.3525666 / 1.2163404 / 1.1829717 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `21bccbe4530240bd57ba6ee084fd06b1542d7379fb085f8998db19f6c06b6af6` | 1.310919 / 1.3906573 / 1.3531899 / 1.2732645 / 1.181668 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 1 / `21bccbe4530240bd57ba6ee084fd06b1542d7379fb085f8998db19f6c06b6af6` | 1.310919 / 1.3906573 / 1.3531899 / 1.2732645 / 1.181668 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `21bccbe4530240bd57ba6ee084fd06b1542d7379fb085f8998db19f6c06b6af6` | 1.310919 / 1.3906573 / 1.3531899 / 1.2732645 / 1.181668 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 8 / `0f08ee977a6e42876cfd13eb2e48ed39d7bc90bf65e70d0734f1384f3e4028df` | 1.3070022 / 1.3799298 / 1.3357151 / 1.2507507 / 1.1840794 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| native | 0 / `b609e8e6fd0ded1b1b666551a1e0d24f366893754b8357f1c92ef5ad467d906c` | 1.3198817 / 1.3865552 / 1.3828089 / 1.3038139 / 1.2076133 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / dinowm_noprop / parent22 (WM-DIAG0-A2-v1:pusht:root-022)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `ab63ccff0d32a8b0ba11e320982681e10940b306ee3ca290a32a5dc0ed55fd36`; accepted seal `a63e9641e2c76b7e15de4f7170800401380b9a3a2709355eae8e971a9371ad14`. F25/P0 indices 1/1; max cost bridge residual 5.96046448e-08.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 10 / `bf0cab8ea144995bcb00503049acd632199160f7c48cd140ff862424e629e1c0` | 0.46617547 / 0.56714046 / 0.60283905 / 0.595559 / 0.51184404 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 10 / `bf0cab8ea144995bcb00503049acd632199160f7c48cd140ff862424e629e1c0` | 0.46617547 / 0.56714046 / 0.60283905 / 0.595559 / 0.51184404 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 13 / `3d409e9ac5f72bf98b69cccd640aa8b944d39f3b649fb14c05552f4d62edb208` | 0.52713871 / 0.58533311 / 0.55378419 / 0.52281499 / 0.63287681 | 20 | [1, 1]; 1.0 | tail_success @27 (27); tail_success @26 (26) | False / False |
| F20 | 13 / `3d409e9ac5f72bf98b69cccd640aa8b944d39f3b649fb14c05552f4d62edb208` | 0.52713871 / 0.58533311 / 0.55378419 / 0.52281499 / 0.63287681 | 20 | [1, 1]; 1.0 | tail_success @27 (27); tail_success @26 (26) | False / False |
| F25 | 1 / `7c6bde5b844fcfac650398dd829a4362bfe8c99c2de1118b654e2f1153818d19` | 0.57020509 / 0.60937077 / 0.6555301 / 0.60828435 / 0.45347345 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 1 / `7c6bde5b844fcfac650398dd829a4362bfe8c99c2de1118b654e2f1153818d19` | 0.57020509 / 0.60937077 / 0.6555301 / 0.60828435 / 0.45347345 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `7c6bde5b844fcfac650398dd829a4362bfe8c99c2de1118b654e2f1153818d19` | 0.57020509 / 0.60937077 / 0.6555301 / 0.60828435 / 0.45347345 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 15 / `611019066f9b86c2f5a51cd4b783211933b218356ab76684128b6dd56cc27116` | 0.55230039 / 0.84072852 / 1.1194388 / 1.3432162 / 1.4483942 | 5 | [1, 1]; 1.0 | prefix_success @5 (5); prefix_success @5 (5) | True / False |
| native | 0 / `ca8e2768beec8b4ec06367a931f9661a403bd5637f41e639423fd465251c1308` | 0.58232582 / 0.61347282 / 0.64688891 / 0.61480433 / 0.45592099 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / dinowm_noprop / parent23 (WM-DIAG0-A2-v1:pusht:root-023)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `5d306bc38e0417e90f143a8b4aa2213fc115a3dd084ac4a74ee3ac35699eacc3`; accepted seal `e30bdccf3220c8957b6e138e6ea65195f1dcaa50068530656f60067fd0e3f67d`. F25/P0 indices 1/1; max cost bridge residual 2.38418579e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 13 / `f7f8a7615a395be03ae76f6789cea7b43ad13839c2f740c0e580e093ea9ed451` | 1.0109251 / 1.0382172 / 0.9463886 / 1.1098669 / 1.200156 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 13 / `f7f8a7615a395be03ae76f6789cea7b43ad13839c2f740c0e580e093ea9ed451` | 1.0109251 / 1.0382172 / 0.9463886 / 1.1098669 / 1.200156 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 13 / `f7f8a7615a395be03ae76f6789cea7b43ad13839c2f740c0e580e093ea9ed451` | 1.0109251 / 1.0382172 / 0.9463886 / 1.1098669 / 1.200156 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 1 / `f60647e4c9b69e12ef22bfb21fd346fa082e523a22a9fa111b66d0ea0276c4a5` | 1.4848809 / 1.7173495 / 1.2767911 / 0.86582381 / 0.85724217 | 25 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |
| F25 | 1 / `f60647e4c9b69e12ef22bfb21fd346fa082e523a22a9fa111b66d0ea0276c4a5` | 1.4848809 / 1.7173495 / 1.2767911 / 0.86582381 / 0.85724217 | 25 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |
| MIN | 1 / `f60647e4c9b69e12ef22bfb21fd346fa082e523a22a9fa111b66d0ea0276c4a5` | 1.4848809 / 1.7173495 / 1.2767911 / 0.86582381 / 0.85724217 | 25 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |
| P0 | 1 / `f60647e4c9b69e12ef22bfb21fd346fa082e523a22a9fa111b66d0ea0276c4a5` | 1.4848809 / 1.7173495 / 1.2767911 / 0.86582381 / 0.85724217 | 25 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |
| O0 | 10 / `540365c5c51268d53ddd695ae8d7faa74922bc44409465d2b504f268e5fc39c0` | 1.129186 / 1.2055298 / 1.1125664 / 0.9896664 / 1.0138782 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| native | 0 / `639f916885cd479bd1014e40dd6879eb676749d6fdddd07f2a157797fb6d4315` | 1.1299943 / 1.2053088 / 1.0538912 / 0.87434554 / 0.89386785 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / dinowm_noprop / parent24 (WM-DIAG0-A2-v1:pusht:root-024)

MIN-F25 -100.000 pp; MIN-P0 -100.000 pp; F25-P0 +0.000 pp. Source `6cc3f80cf25294875a1d7888785fe8c0e7be07a6e881818b415fb2c0ab25a058`; accepted seal `3244fdbd802753a867c05f5b32e8c4338d2922df4afe3add5ec2090708db5d02`. F25/P0 indices 1/1; max cost bridge residual 1.1920929e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 11 / `334afa9d67782d510ffbff5e3bb8b140fbd2871c63aa4fedb1af93e12ec58e77` | 0.34148747 / 0.45598385 / 0.41524804 / 0.36377341 / 0.39273244 | 5 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @48 (48) | False / False |
| F10 | 15 / `31b49616c0a82bb9eeee2559e743a4e9ddacfe449414ba148ff90a1d83a4c073` | 0.36290741 / 0.3114379 / 0.29068145 / 0.40178293 / 1.2231987 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 15 / `31b49616c0a82bb9eeee2559e743a4e9ddacfe449414ba148ff90a1d83a4c073` | 0.36290741 / 0.3114379 / 0.29068145 / 0.40178293 / 1.2231987 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 13 / `58b4b18b2a130c96ef3fdf61d8d8bb0ba26415ffe9d878d6efefdde7a7f66074` | 0.38570574 / 0.46191236 / 0.40853989 / 0.34532759 / 0.44201002 | 20 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / False |
| F25 | 1 / `82204be2b37271a4bc95757436513f574bf6e90c0ca03d5a1c3701ea97e276a6` | 0.38550597 / 0.4624134 / 0.4494701 / 0.35588029 / 0.32835224 | 25 | [1, 1]; 1.0 | tail_success @47 (47); tail_success @48 (48) | False / False |
| MIN | 15 / `31b49616c0a82bb9eeee2559e743a4e9ddacfe449414ba148ff90a1d83a4c073` | 0.36290741 / 0.3114379 / 0.29068145 / 0.40178293 / 1.2231987 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `82204be2b37271a4bc95757436513f574bf6e90c0ca03d5a1c3701ea97e276a6` | 0.38550597 / 0.4624134 / 0.4494701 / 0.35588029 / 0.32835224 | 25 | [1, 1]; 1.0 | tail_success @47 (47); tail_success @48 (48) | False / False |
| O0 | 0 / `6ec9388f07bd054be9d71b48d094be7f5c31d9ceb578e01e1961c7c73b813e3b` | 0.38645512 / 0.4603399 / 0.44967002 / 0.36179763 / 0.33243471 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| native | 0 / `6ec9388f07bd054be9d71b48d094be7f5c31d9ceb578e01e1961c7c73b813e3b` | 0.38645512 / 0.4603399 / 0.44967002 / 0.36179763 / 0.33243471 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [15]; MIN selected candidate time ties [15].

### pusht / dinowm_noprop / parent25 (WM-DIAG0-A2-v1:pusht:root-025)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `b3a354f177aec535ad0cd5ed3669f35956c541f870521df9afb4395047121941`; accepted seal `d8e18234bef4e690b170b985e4ccae77e1a50a05a677742f322b18862b036cb5`. F25/P0 indices 1/1; max cost bridge residual 1.1920929e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 4 / `0b34e15cd29ac91ee51dc9ee621b21834c9f49fa928b6ae2caa5f88e181ffd80` | 0.56572109 / 0.58066773 / 0.5936873 / 0.53572828 / 0.50074506 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| F10 | 6 / `4074fae0b2ba09420e03ab875124f974abcfe1a87acdb7a7648723dd70a2e535` | 0.5680964 / 0.56424433 / 0.59360695 / 0.5341754 / 0.50161064 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| F15 | 9 / `a2f7195a9433b4fa7c94a8965e45d508bb64f116aafa8edda1ffc2544d3a34c2` | 0.56784987 / 0.58659142 / 0.5133431 / 0.52882999 / 0.54349411 | 15 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / False |
| F20 | 9 / `a2f7195a9433b4fa7c94a8965e45d508bb64f116aafa8edda1ffc2544d3a34c2` | 0.56784987 / 0.58659142 / 0.5133431 / 0.52882999 / 0.54349411 | 15 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / False |
| F25 | 1 / `6152ded58353d57b00654a221a532a2b8322e8067ed96a63cd322974c5c95792` | 0.57953089 / 0.57619375 / 0.60020888 / 0.54069215 / 0.49826604 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| MIN | 1 / `6152ded58353d57b00654a221a532a2b8322e8067ed96a63cd322974c5c95792` | 0.57953089 / 0.57619375 / 0.60020888 / 0.54069215 / 0.49826604 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| P0 | 1 / `6152ded58353d57b00654a221a532a2b8322e8067ed96a63cd322974c5c95792` | 0.57953089 / 0.57619375 / 0.60020888 / 0.54069215 / 0.49826604 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| O0 | 2 / `ef928827848dbf4740d6c1a88ede6f59595f35185bc4204bcd8bc61c1020cd3a` | 0.57250053 / 0.57618356 / 0.59412402 / 0.54246432 / 0.50005764 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| native | 0 / `c1ed7354db6d5734c936ffe2d82b34d973df04236538551e7a99214dc0f02bd2` | 0.56925261 / 0.57686454 / 0.59982353 / 0.54314423 / 0.4998031 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / dinowm_noprop / parent26 (WM-DIAG0-A2-v1:pusht:root-026)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `23d1ea2c0648c2c99e90c2908e15996afa8a65763afc6b87d12a7f83badc2d60`; accepted seal `581bb1deb4e6efac3dd8418fceed1695100a2b73f9b16072129630873c535174`. F25/P0 indices 1/1; max cost bridge residual 2.38418579e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 8 / `1e26021a6aebcbb67d732d7c4460960b9bfc5509ec410bf425b04792bbef95b4` | 1.2594862 / 1.1965203 / 1.1228307 / 1.035376 / 0.70258671 | 25 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @50 (50) | False / False |
| F10 | 11 / `e5320aca645f780a571713eb5b2817ac684b2cc4af9342c95c2b80d9cae7e109` | 1.2946032 / 1.0624988 / 0.91903186 / 0.79151028 / 0.9124344 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 11 / `e5320aca645f780a571713eb5b2817ac684b2cc4af9342c95c2b80d9cae7e109` | 1.2946032 / 1.0624988 / 0.91903186 / 0.79151028 / 0.9124344 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 11 / `e5320aca645f780a571713eb5b2817ac684b2cc4af9342c95c2b80d9cae7e109` | 1.2946032 / 1.0624988 / 0.91903186 / 0.79151028 / 0.9124344 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `d1e24264523e5637b581d4d0ab4f87c6ad1689024ecad834e30f48c7e12a79ae` | 1.4151089 / 1.2730886 / 1.1680936 / 0.99495047 / 0.69130254 | 25 | [1, 1]; 1.0 | tail_success @49 (49); tail_success @26 (26) | False / False |
| MIN | 1 / `d1e24264523e5637b581d4d0ab4f87c6ad1689024ecad834e30f48c7e12a79ae` | 1.4151089 / 1.2730886 / 1.1680936 / 0.99495047 / 0.69130254 | 25 | [1, 1]; 1.0 | tail_success @49 (49); tail_success @26 (26) | False / False |
| P0 | 1 / `d1e24264523e5637b581d4d0ab4f87c6ad1689024ecad834e30f48c7e12a79ae` | 1.4151089 / 1.2730886 / 1.1680936 / 0.99495047 / 0.69130254 | 25 | [1, 1]; 1.0 | tail_success @49 (49); tail_success @26 (26) | False / False |
| O0 | 6 / `3ac994c71831a4bf82d4dfba8799f8e353f38fd969a711f90433dd8fc49910d1` | 1.4242437 / 1.2798296 / 1.1008428 / 0.91555381 / 0.70115048 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| native | 0 / `9bd430dabd39e7fb43203521d8ae8cc870cacaf8a98e921ed1c812313fd63642` | 1.3034223 / 1.1811594 / 1.0575879 / 0.90363514 / 0.71751869 | 25 | [1, 0]; 0.5 | tail_success @50 (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / dinowm_noprop / parent27 (WM-DIAG0-A2-v1:pusht:root-027)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `57c174b634b96b57bd5b834d8587d347eae3ea452b505b196ff0fc2b3f32ffb8`; accepted seal `2c85382da97ea8c0b2d9ce1bffb7c035b2623740add21633177ff17a598e12ee`. F25/P0 indices 1/1; max cost bridge residual 1.1920929e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 14 / `7e88d51d64ca8b922dc4ffc4f1c0d3b6ba56f73e23805908a9280b3df9862a1e` | 1.5297934 / 1.3964992 / 1.4795941 / 1.4555465 / 1.5410342 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 14 / `7e88d51d64ca8b922dc4ffc4f1c0d3b6ba56f73e23805908a9280b3df9862a1e` | 1.5297934 / 1.3964992 / 1.4795941 / 1.4555465 / 1.5410342 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 14 / `7e88d51d64ca8b922dc4ffc4f1c0d3b6ba56f73e23805908a9280b3df9862a1e` | 1.5297934 / 1.3964992 / 1.4795941 / 1.4555465 / 1.5410342 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 2 / `71b4b9919eeb0b82fb1bdfd888771c035382373169ee71eb304ea9a560c9aa1f` | 1.7185881 / 1.5934998 / 1.5202215 / 1.4535607 / 0.90491366 | 25 | [1, 1]; 1.0 | tail_success @27 (27); tail_success @26 (26) | False / False |
| F25 | 1 / `cdd42bc29d58b01eace009f123b4cf23dd60ed1a6f9a46df9c4e8af957974414` | 1.6552511 / 1.6968895 / 1.5695604 / 1.5545329 / 0.89763522 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| MIN | 1 / `cdd42bc29d58b01eace009f123b4cf23dd60ed1a6f9a46df9c4e8af957974414` | 1.6552511 / 1.6968895 / 1.5695604 / 1.5545329 / 0.89763522 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| P0 | 1 / `cdd42bc29d58b01eace009f123b4cf23dd60ed1a6f9a46df9c4e8af957974414` | 1.6552511 / 1.6968895 / 1.5695604 / 1.5545329 / 0.89763522 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| O0 | 7 / `ca0f0046909d5f6a1662de544159606656895e83b8c61e9713dacfc25dde7aca` | 1.6747152 / 1.6674337 / 1.612175 / 1.5457364 / 0.91139722 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| native | 0 / `5647417e60695525357e7b6f3b3d74a3e59ddda7cba1e484a4b59c227c1d9f18` | 1.7112671 / 1.7123979 / 1.740608 / 1.5809323 / 0.92807859 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### pusht / dinowm_noprop / parent28 (WM-DIAG0-A2-v1:pusht:root-028)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `de3ba4db5e45cebc542aed121e7c65fd6afba7abc0e503d1889d285d44977778`; accepted seal `a1e7d0f0a6974c50f248fa0ae4e791cc5ab58be173fafdcc285ac8f415736c35`. F25/P0 indices 1/1; max cost bridge residual 5.96046448e-08.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 15 / `d7d3a210f78b75684003adec2952ff360a11fdbb41250e7cd91624bfbff0b96a` | 0.1485755 / 0.2809366 / 0.39103538 / 0.99240017 / 1.5721152 | 5 | [1, 1]; 1.0 | prefix_success @1 (1); prefix_success @1 (1) | True / True |
| F10 | 15 / `d7d3a210f78b75684003adec2952ff360a11fdbb41250e7cd91624bfbff0b96a` | 0.1485755 / 0.2809366 / 0.39103538 / 0.99240017 / 1.5721152 | 5 | [1, 1]; 1.0 | prefix_success @1 (1); prefix_success @1 (1) | True / True |
| F15 | 14 / `59b4ba7e8ad83691583ae26bfed044bc5af5f3671bb89c57218b390a11bfc445` | 0.20881003 / 0.31346682 / 0.32401511 / 0.40569296 / 0.46012291 | 5 | [1, 1]; 1.0 | prefix_success @1 (1); prefix_success @1 (1) | True / True |
| F20 | 10 / `4037835f63db2b2a71030ead65003c51c0d721b8b45f790c565207fc649db36d` | 0.34534299 / 0.38323918 / 0.41867694 / 0.32371715 / 0.32617378 | 20 | [1, 1]; 1.0 | prefix_success @20 (20); prefix_success @20 (20) | True / False |
| F25 | 1 / `8a1383ab400f5917be80574af597953fd02fc4e6c2fad2d6721bb3ec1218358b` | 0.33654493 / 0.41831669 / 0.42338264 / 0.43428057 / 0.29508701 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| MIN | 15 / `d7d3a210f78b75684003adec2952ff360a11fdbb41250e7cd91624bfbff0b96a` | 0.1485755 / 0.2809366 / 0.39103538 / 0.99240017 / 1.5721152 | 5 | [1, 1]; 1.0 | prefix_success @1 (1); prefix_success @1 (1) | True / True |
| P0 | 1 / `8a1383ab400f5917be80574af597953fd02fc4e6c2fad2d6721bb3ec1218358b` | 0.33654493 / 0.41831669 / 0.42338264 / 0.43428057 / 0.29508701 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| O0 | 1 / `8a1383ab400f5917be80574af597953fd02fc4e6c2fad2d6721bb3ec1218358b` | 0.33654493 / 0.41831669 / 0.42338264 / 0.43428057 / 0.29508701 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| native | 0 / `7c2ab4eb38cc6162eeb36df1a420e7315d3037e0ae738a0b18c7944da9f04d62` | 0.3356525 / 0.43777978 / 0.43441179 / 0.41699123 / 0.29717734 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [15]; MIN selected candidate time ties [5].

### pusht / dinowm_noprop / parent29 (WM-DIAG0-A2-v1:pusht:root-029)

MIN-F25 +50.000 pp; MIN-P0 +50.000 pp; F25-P0 +0.000 pp. Source `2c26572eb66d81044153612f6f65f1d19418bfd48b2b61dcdafd81142e003337`; accepted seal `ddc968c9e40ba010426d611abef97f4ee50986c72528fa588421eb219330da99`. F25/P0 indices 1/1; max cost bridge residual 2.38418579e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 15 / `10a8155f34b26727cf7fba95a8cfdba770986b3396c195bee1ef5ca18cd14a53` | 0.79106778 / 0.75803316 / 0.895365 / 1.227439 / 1.8122349 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 15 / `10a8155f34b26727cf7fba95a8cfdba770986b3396c195bee1ef5ca18cd14a53` | 0.79106778 / 0.75803316 / 0.895365 / 1.227439 / 1.8122349 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 13 / `f5df31fcdd03b7964205069fdbfee63ad3d11e4cef656aae1e4c7d5dda153678` | 0.82756096 / 0.83814943 / 0.68278438 / 0.82697701 / 0.87754363 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 0 / `3e51a24641434525f965b6a9ffb0a57ad0252755f26785cfb404ccbef134f86c` | 0.84439653 / 0.83077842 / 0.82014143 / 0.52460814 / 0.5528155 | 20 | [1, 1]; 1.0 | tail_success @49 (49); tail_success @50 (50) | False / False |
| F25 | 1 / `165951c7c43c8c6a000d0d3f8c8e28849d72be97e4aeffe5fe024fde6d3c901b` | 0.84081829 / 0.83402109 / 0.83153838 / 0.52755547 / 0.55202746 | 20 | [1, 0]; 0.5 | tail_success @49 (49); failure @None (50) | False / False |
| MIN | 0 / `3e51a24641434525f965b6a9ffb0a57ad0252755f26785cfb404ccbef134f86c` | 0.84439653 / 0.83077842 / 0.82014143 / 0.52460814 / 0.5528155 | 20 | [1, 1]; 1.0 | tail_success @49 (49); tail_success @50 (50) | False / False |
| P0 | 1 / `165951c7c43c8c6a000d0d3f8c8e28849d72be97e4aeffe5fe024fde6d3c901b` | 0.84081829 / 0.83402109 / 0.83153838 / 0.52755547 / 0.55202746 | 20 | [1, 0]; 0.5 | tail_success @49 (49); failure @None (50) | False / False |
| O0 | 7 / `3ad61e411f3e711d2716e0bae4954b24e46d35e463c47806ac96b8ccaa5b1572` | 0.84109718 / 0.83190256 / 0.82548583 / 0.52952719 / 0.55444902 | 20 | [1, 0]; 0.5 | tail_success @49 (49); failure @None (50) | False / False |
| native | 0 / `3e51a24641434525f965b6a9ffb0a57ad0252755f26785cfb404ccbef134f86c` | 0.84439653 / 0.83077842 / 0.82014143 / 0.52460814 / 0.5528155 | 20 | [1, 1]; 1.0 | tail_success @49 (49); tail_success @50 (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [0]; MIN selected candidate time ties [20].

### pusht / dinowm_noprop / parent30 (WM-DIAG0-A2-v1:pusht:root-030)

MIN-F25 -50.000 pp; MIN-P0 -50.000 pp; F25-P0 +0.000 pp. Source `f8697cc45565d4a4718fe204412efab20e25a46eb0dbf6cf81d699993f8d1651`; accepted seal `4489eb7fd0a8da57092b0349cc842efa8fec0e1dc09aad4cd2a47b9388f878b5`. F25/P0 indices 1/1; max cost bridge residual 2.38418579e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 9 / `96dc60afce574265fde0d9fb28a84e189bd0e02e7c8836435755902bebbf6351` | 1.85511 / 2.0414107 / 1.0598105 / 1.1011751 / 1.1645406 | 15 | [1, 1]; 1.0 | prefix_success @13 (13); prefix_success @13 (13) | True / True |
| F10 | 5 / `29898c5edcd6b542b7d07e8e169e9255d8112eb7bdac95e24361d13cd3736bf8` | 1.9653486 / 1.9296188 / 0.96157515 / 1.0202913 / 1.0344037 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 0 / `6888ad0ac16f482dccf9045a71cd1089e1ed7b1b9da0b6197841ea610ab02d1d` | 1.9886888 / 1.9363949 / 0.96083742 / 1.026055 / 1.0517139 | 15 | [0, 1]; 0.5 | failure @None (50); tail_success @31 (31) | False / False |
| F20 | 3 / `601d03bdb841a10aa71b960ab54260be76ac624050487e426ade317cc174494b` | 1.9923823 / 1.9494077 / 0.97776473 / 0.98105502 / 1.0336701 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `ec3355958c4d8ecfd97d5a1d0f38b5460e65d4903a9ab52ff928426de9c171ab` | 1.9774091 / 1.9595799 / 0.98455095 / 1.0309979 / 1.0257896 | 15 | [1, 1]; 1.0 | prefix_success @15 (15); prefix_success @15 (15) | True / False |
| MIN | 0 / `6888ad0ac16f482dccf9045a71cd1089e1ed7b1b9da0b6197841ea610ab02d1d` | 1.9886888 / 1.9363949 / 0.96083742 / 1.026055 / 1.0517139 | 15 | [0, 1]; 0.5 | failure @None (50); tail_success @31 (31) | False / False |
| P0 | 1 / `ec3355958c4d8ecfd97d5a1d0f38b5460e65d4903a9ab52ff928426de9c171ab` | 1.9774091 / 1.9595799 / 0.98455095 / 1.0309979 / 1.0257896 | 15 | [1, 1]; 1.0 | prefix_success @15 (15); prefix_success @15 (15) | True / False |
| O0 | 5 / `29898c5edcd6b542b7d07e8e169e9255d8112eb7bdac95e24361d13cd3736bf8` | 1.9653486 / 1.9296188 / 0.96157515 / 1.0202913 / 1.0344037 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| native | 0 / `6888ad0ac16f482dccf9045a71cd1089e1ed7b1b9da0b6197841ea610ab02d1d` | 1.9886888 / 1.9363949 / 0.96083742 / 1.026055 / 1.0517139 | 15 | [0, 1]; 0.5 | failure @None (50); tail_success @31 (31) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [0]; MIN selected candidate time ties [15].

### pusht / dinowm_noprop / parent31 (WM-DIAG0-A2-v1:pusht:root-031)

MIN-F25 -100.000 pp; MIN-P0 -100.000 pp; F25-P0 +0.000 pp. Source `4fe71c501bef610a297625bec890d8e0d3e63fb78e8f4b82cfcf2cc94a8fcb67`; accepted seal `fd6891879b02daf69ee54e6ec95ab45e58184aeb56647e37ce1a5dd47baa0459`. F25/P0 indices 1/1; max cost bridge residual 2.38418579e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 13 / `7e1b2bfb4d396011e4545a9ecbaea57887fc8ade91ea3f849783d52fd0524cac` | 0.6807707 / 0.80506027 / 0.96981883 / 0.92835259 / 0.92269558 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 1 / `a5a19a84c0cda91622d4f27f794e6bb92cc1799d7cb691798f5c3cd0761f4dbb` | 0.74466133 / 0.75493711 / 0.93072635 / 0.84244961 / 0.80572134 | 5 | [1, 1]; 1.0 | tail_success @48 (48); tail_success @48 (48) | False / False |
| F15 | 8 / `5d19f8dec9d424e3607ddec9cf31d8797dfbd6d72bd7a3f9c951ef125ee1d5bd` | 0.71903789 / 0.79226702 / 0.844486 / 0.85605091 / 0.80858427 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 1 / `a5a19a84c0cda91622d4f27f794e6bb92cc1799d7cb691798f5c3cd0761f4dbb` | 0.74466133 / 0.75493711 / 0.93072635 / 0.84244961 / 0.80572134 | 5 | [1, 1]; 1.0 | tail_success @48 (48); tail_success @48 (48) | False / False |
| F25 | 1 / `a5a19a84c0cda91622d4f27f794e6bb92cc1799d7cb691798f5c3cd0761f4dbb` | 0.74466133 / 0.75493711 / 0.93072635 / 0.84244961 / 0.80572134 | 5 | [1, 1]; 1.0 | tail_success @48 (48); tail_success @48 (48) | False / False |
| MIN | 13 / `7e1b2bfb4d396011e4545a9ecbaea57887fc8ade91ea3f849783d52fd0524cac` | 0.6807707 / 0.80506027 / 0.96981883 / 0.92835259 / 0.92269558 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `a5a19a84c0cda91622d4f27f794e6bb92cc1799d7cb691798f5c3cd0761f4dbb` | 0.74466133 / 0.75493711 / 0.93072635 / 0.84244961 / 0.80572134 | 5 | [1, 1]; 1.0 | tail_success @48 (48); tail_success @48 (48) | False / False |
| O0 | 1 / `a5a19a84c0cda91622d4f27f794e6bb92cc1799d7cb691798f5c3cd0761f4dbb` | 0.74466133 / 0.75493711 / 0.93072635 / 0.84244961 / 0.80572134 | 5 | [1, 1]; 1.0 | tail_success @48 (48); tail_success @48 (48) | False / False |
| native | 0 / `69eca17eddb6009777d817f594045f202a3eba28e8bf25150eed39984b5c5a12` | 0.71649319 / 0.79325825 / 0.87338006 / 0.85885882 / 0.80805689 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [13]; MIN selected candidate time ties [5].

### reacher / lewm / parent0 (WM-DIAG0-A2-v1:reacher:root-000)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `b6dfbc79ca15f08b13720f9545d3933d2b6e3b5441dcae025cd7646a8345a198`; accepted seal `91a92fa2b8172353cb766c31169028ab1079611113120a4c5a3f4c168e3ccbc9`. F25/P0 indices 1/1; max cost bridge residual 3.05175781e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 2 / `be51dfabf614023bc809397579ad54f4c5c4239b66e59046a9c3b206daf366f0` | 237.05965 / 146.45807 / 73.859169 / 59.329098 / 19.779198 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| F10 | 12 / `da9452d392320d0dab42e9d43736166519f6384aaa9641947a7a22ef513b316e` | 271.70667 / 140.49681 / 48.746964 / 39.027519 / 151.59361 | 20 | [1, 1]; 1.0 | prefix_success @16 (16); prefix_success @16 (16) | True / True |
| F15 | 12 / `da9452d392320d0dab42e9d43736166519f6384aaa9641947a7a22ef513b316e` | 271.70667 / 140.49681 / 48.746964 / 39.027519 / 151.59361 | 20 | [1, 1]; 1.0 | prefix_success @16 (16); prefix_success @16 (16) | True / True |
| F20 | 12 / `da9452d392320d0dab42e9d43736166519f6384aaa9641947a7a22ef513b316e` | 271.70667 / 140.49681 / 48.746964 / 39.027519 / 151.59361 | 20 | [1, 1]; 1.0 | prefix_success @16 (16); prefix_success @16 (16) | True / True |
| F25 | 1 / `7b2ce0f8fde3c8625d2b01ff50d7b86a81fd53597728f6476b84358066ca6c37` | 278.97125 / 241.43301 / 140.73221 / 79.754242 / 19.756336 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| MIN | 1 / `7b2ce0f8fde3c8625d2b01ff50d7b86a81fd53597728f6476b84358066ca6c37` | 278.97125 / 241.43301 / 140.73221 / 79.754242 / 19.756336 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| P0 | 1 / `7b2ce0f8fde3c8625d2b01ff50d7b86a81fd53597728f6476b84358066ca6c37` | 278.97125 / 241.43301 / 140.73221 / 79.754242 / 19.756336 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| O0 | 1 / `7b2ce0f8fde3c8625d2b01ff50d7b86a81fd53597728f6476b84358066ca6c37` | 278.97125 / 241.43301 / 140.73221 / 79.754242 / 19.756336 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| native | 0 / `510ca52ddfe2332971524997ae7a6aad23507d1010745a8ad605cbf5bdc5322a` | 274.79828 / 211.02567 / 137.50827 / 66.231186 / 19.889467 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / lewm / parent1 (WM-DIAG0-A2-v1:reacher:root-001)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `3cf99ba3c3083377482dc5de3dd54f3802236c57f16bd2d0cf22494783578310`; accepted seal `2dfbab768d515b05c0739534c26ae59f2bb6f31e751589dbbca7765f51fd2ed0`. F25/P0 indices 1/1; max cost bridge residual 3.05175781e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 15 / `bff35ed4774d20994f89ba204e091295e9a7d3acbd6cb175b98bfb71dd316165` | 127.21853 / 39.682556 / 62.101601 / 430.64258 / 494.49542 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 9 / `5a1dcad0d8223e32a8e4610cae90637e4042f0b8a89ac247330fe61f42b25dca` | 172.66199 / 23.440723 / 112.88646 / 30.545189 / 50.204487 | 10 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / False |
| F15 | 10 / `8035897183c73362580b324eec43e2b551b9c6c30e37ed67452cfa04b8859bc3` | 141.98395 / 89.105179 / 28.684917 / 103.05904 / 83.890175 | 15 | [1, 1]; 1.0 | tail_success @29 (29); tail_success @28 (28) | False / False |
| F20 | 9 / `5a1dcad0d8223e32a8e4610cae90637e4042f0b8a89ac247330fe61f42b25dca` | 172.66199 / 23.440723 / 112.88646 / 30.545189 / 50.204487 | 10 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / False |
| F25 | 1 / `be871f41d42c536e1a6583ce3e3d560e06fdc949d139a3ac1a251129eff7bd8d` | 173.59238 / 180.21703 / 99.862411 / 63.587349 / 26.863392 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| MIN | 9 / `5a1dcad0d8223e32a8e4610cae90637e4042f0b8a89ac247330fe61f42b25dca` | 172.66199 / 23.440723 / 112.88646 / 30.545189 / 50.204487 | 10 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / False |
| P0 | 1 / `be871f41d42c536e1a6583ce3e3d560e06fdc949d139a3ac1a251129eff7bd8d` | 173.59238 / 180.21703 / 99.862411 / 63.587349 / 26.863392 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| O0 | 4 / `94a57dbc422e75810392ddca4bdea9847f14d9f1a6282d9caa9acc27df32f55d` | 182.71188 / 137.95407 / 109.4362 / 50.083721 / 27.022554 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| native | 0 / `0ac645066186982580a24693aadd8b6701b6da163db46483f013f590585ca5ac` | 178.03157 / 100.37237 / 51.803505 / 62.648758 / 27.290558 | 25 | [1, 1]; 1.0 | tail_success @48 (48); tail_success @27 (27) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [9]; MIN selected candidate time ties [10].

### reacher / lewm / parent2 (WM-DIAG0-A2-v1:reacher:root-002)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `de5001f421c5df998221b1b2c33b51857bb57d33c7fe4919a96f4714b8d801a4`; accepted seal `69cbd672dd980900b729b9079b4a1fcd50f867e8ff41f5ce5ac24ae28b8bdf42`. F25/P0 indices 1/1; max cost bridge residual 6.10351562e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 15 / `8b76680a372d3654035fa7309848fbcab4ac9597d9172a5e5d542629525daf82` | 124.40237 / 243.86656 / 396.08069 / 474.36221 / 535.80048 | 5 | [1, 1]; 1.0 | tail_success @49 (49); tail_success @47 (47) | False / False |
| F10 | 2 / `b8b03d18bd54ed6cd4ec5b06879ddcc7910d5d31e3edb9c41d879afad674907e` | 241.02185 / 112.81047 / 82.423828 / 30.34325 / 17.080231 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 2 / `b8b03d18bd54ed6cd4ec5b06879ddcc7910d5d31e3edb9c41d879afad674907e` | 241.02185 / 112.81047 / 82.423828 / 30.34325 / 17.080231 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 1 / `440fd1af75fbb66c1c3685828af43cda147f1cef140a6e646b5ff097060ab6e3` | 374.89178 / 354.11496 / 215.53761 / 16.844631 / 16.984678 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `440fd1af75fbb66c1c3685828af43cda147f1cef140a6e646b5ff097060ab6e3` | 374.89178 / 354.11496 / 215.53761 / 16.844631 / 16.984678 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 1 / `440fd1af75fbb66c1c3685828af43cda147f1cef140a6e646b5ff097060ab6e3` | 374.89178 / 354.11496 / 215.53761 / 16.844631 / 16.984678 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `440fd1af75fbb66c1c3685828af43cda147f1cef140a6e646b5ff097060ab6e3` | 374.89178 / 354.11496 / 215.53761 / 16.844631 / 16.984678 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 12 / `0d7b1e40ae86e14ec2117f3f5b26520a69c36fe296a4b93053ee7452e74bb9b0` | 358.21002 / 272.70844 / 233.1019 / 192.51468 / 186.36737 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| native | 0 / `6e3eea56f23e0ac1799df7b6759a8c7bf151d816daa08ec54eaa95a927ea8fa5` | 396.68643 / 384.59546 / 299.30484 / 35.559895 / 17.297173 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @30 (30) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [20].

### reacher / lewm / parent3 (WM-DIAG0-A2-v1:reacher:root-003)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `a9af9a3738bbddfddeb8e3cf6eede0b6423a8e92a3d1aa6f6f7fc105556f2a3b`; accepted seal `7a49fd9675300a1caa7b6a04ba5058a451a92b7b4fff112e57cf1636efa854cb`. F25/P0 indices 1/1; max cost bridge residual 3.05175781e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 10 / `4f805e156985971253395277a9d83c2f7b11e52d0b6e298f3cebf074e38e246a` | 105.54004 / 115.07275 / 67.900734 / 18.770401 / 66.837387 | 20 | [1, 1]; 1.0 | prefix_success @17 (17); prefix_success @17 (17) | True / True |
| F10 | 11 / `e2f7f94f297c48063d1d1961fca20b6475d0bb3ff09c2616781a7a90422a2468` | 207.71562 / 87.126427 / 20.872299 / 21.654333 / 110.27711 | 15 | [1, 1]; 1.0 | prefix_success @13 (13); prefix_success @13 (13) | True / True |
| F15 | 11 / `e2f7f94f297c48063d1d1961fca20b6475d0bb3ff09c2616781a7a90422a2468` | 207.71562 / 87.126427 / 20.872299 / 21.654333 / 110.27711 | 15 | [1, 1]; 1.0 | prefix_success @13 (13); prefix_success @13 (13) | True / True |
| F20 | 8 / `1fb5bb713f0e72cc270f77f7f54b09075bfd535670fb4ed141d255e5209aeeb9` | 190.94615 / 138.95531 / 80.352524 / 15.714731 / 11.958046 | 25 | [1, 1]; 1.0 | prefix_success @18 (18); prefix_success @18 (18) | True / True |
| F25 | 1 / `a7a91466cc7e1f82f8bec5e976ba8f6584fe73bd150db7608396435885d70674` | 152.17046 / 135.3054 / 83.640121 / 39.210461 / 11.790648 | 25 | [1, 1]; 1.0 | tail_success @29 (29); tail_success @28 (28) | False / False |
| MIN | 1 / `a7a91466cc7e1f82f8bec5e976ba8f6584fe73bd150db7608396435885d70674` | 152.17046 / 135.3054 / 83.640121 / 39.210461 / 11.790648 | 25 | [1, 1]; 1.0 | tail_success @29 (29); tail_success @28 (28) | False / False |
| P0 | 1 / `a7a91466cc7e1f82f8bec5e976ba8f6584fe73bd150db7608396435885d70674` | 152.17046 / 135.3054 / 83.640121 / 39.210461 / 11.790648 | 25 | [1, 1]; 1.0 | tail_success @29 (29); tail_success @28 (28) | False / False |
| O0 | 8 / `1fb5bb713f0e72cc270f77f7f54b09075bfd535670fb4ed141d255e5209aeeb9` | 190.94615 / 138.95531 / 80.352524 / 15.714731 / 11.958046 | 25 | [1, 1]; 1.0 | prefix_success @18 (18); prefix_success @18 (18) | True / True |
| native | 0 / `ad1f65ad51838d63e346293c5c658c840c3edf42be3dfab8092aea6839032004` | 145.30618 / 112.97779 / 80.30365 / 17.915329 / 11.869888 | 25 | [1, 1]; 1.0 | tail_success @30 (30); tail_success @30 (30) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / lewm / parent4 (WM-DIAG0-A2-v1:reacher:root-004)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `5c352bac29d9f5911bd1bbe227871d357fdea401fdd3a503273a18051bef347e`; accepted seal `09ae668a7870e1c883dde3823dd76f7f623f244065d5bd3d1f8d09452ab13a58`. F25/P0 indices 1/1; max cost bridge residual 7.62939453e-06.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 14 / `abb8ca51cedeb82cd0783a78299ead5ba2052ccf42f2db1009cbac1cce5739bd` | 189.45409 / 281.43057 / 240.73965 / 209.2088 / 301.20056 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 15 / `1842be61862c20bc8ce034266673e225dc02fbca3bf4a0353f2f6ba58833ae6a` | 228.7912 / 23.345406 / 145.03079 / 421.81131 / 518.76611 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 15 / `1842be61862c20bc8ce034266673e225dc02fbca3bf4a0353f2f6ba58833ae6a` | 228.7912 / 23.345406 / 145.03079 / 421.81131 / 518.76611 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 11 / `7d963cbe45bb4a24dcca413779d5f7222d0e4a3c5e2892b1ce7d76a01c3a6743` | 354.5849 / 125.69479 / 167.65387 / 31.418674 / 69.201736 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `6dd4bb89cd4c28fb69d8f31c9c58367ecba532df519749b5bf618437b92abf3b` | 273.71597 / 142.3497 / 243.24139 / 212.16273 / 17.555588 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 1 / `6dd4bb89cd4c28fb69d8f31c9c58367ecba532df519749b5bf618437b92abf3b` | 273.71597 / 142.3497 / 243.24139 / 212.16273 / 17.555588 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `6dd4bb89cd4c28fb69d8f31c9c58367ecba532df519749b5bf618437b92abf3b` | 273.71597 / 142.3497 / 243.24139 / 212.16273 / 17.555588 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 12 / `d855e6bf33f4ecaf2485e9b12596edbc6211842cbb19fb790e04a853acb20929` | 265.68231 / 216.3681 / 202.4225 / 125.78784 / 112.66328 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| native | 0 / `4c8f23e1b14ab4bab981e55e0ac1554bee25d2b25a718d55502e68656498dc6b` | 300.72305 / 218.48657 / 221.82985 / 195.57204 / 18.03274 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / lewm / parent5 (WM-DIAG0-A2-v1:reacher:root-005)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `21c130798e2a9d0fdc5cb128905843c935eee44d68a77966914793cd772acf6e`; accepted seal `7419578cc42a26acbf1108a84e9717e848aa9bebcebd41ea54bdb0ba2b9acba1`. F25/P0 indices 1/1; max cost bridge residual 3.05175781e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 15 / `7d475b2d3c9441d02c51c6d7fe2f47e747096ebdbd052fec05016a9d2b74fddf` | 191.92761 / 234.89322 / 143.63052 / 349.30524 / 462.38409 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 15 / `7d475b2d3c9441d02c51c6d7fe2f47e747096ebdbd052fec05016a9d2b74fddf` | 191.92761 / 234.89322 / 143.63052 / 349.30524 / 462.38409 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 1 / `801da4baa9e07d1d73b1da5e1f7772e0e3f570b7705d786ab072168a4b37bbac` | 400.52539 / 349.41742 / 57.454895 / 75.463776 / 20.907551 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 9 / `32a82e8b03912e931e199b413e52b7224a63e42e3c59d9f6c4de44038684f427` | 333.71292 / 258.73175 / 187.69641 / 71.033028 / 47.390053 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `801da4baa9e07d1d73b1da5e1f7772e0e3f570b7705d786ab072168a4b37bbac` | 400.52539 / 349.41742 / 57.454895 / 75.463776 / 20.907551 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 1 / `801da4baa9e07d1d73b1da5e1f7772e0e3f570b7705d786ab072168a4b37bbac` | 400.52539 / 349.41742 / 57.454895 / 75.463776 / 20.907551 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `801da4baa9e07d1d73b1da5e1f7772e0e3f570b7705d786ab072168a4b37bbac` | 400.52539 / 349.41742 / 57.454895 / 75.463776 / 20.907551 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 3 / `18e0cbe58321f84b41f9008f57086c3a307c41327fd18e963f8cf057a15a68fa` | 349.99658 / 307.6839 / 213.83968 / 95.664024 / 20.965168 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| native | 0 / `2b35eaea2e833b2b76994f6c4669eebe64c2497818a8ad43e6ab098813d0b523` | 355.34613 / 336.22809 / 146.36407 / 106.51031 / 21.712872 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / lewm / parent6 (WM-DIAG0-A2-v1:reacher:root-006)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `723b1d45ca4a02b99b63e6b111f101cc131a38b5bc0e9d6f1b8a5cb97a06a06d`; accepted seal `fad3cd01c8d13aaefe80382631f171d35d76b1b8105339d77eedfc19265b449a`. F25/P0 indices 1/1; max cost bridge residual 6.10351562e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 13 / `dadd74a5307da01e3a6a7cb3654b07973fae6eabc5518cde6d767d4f7226e3ad` | 39.044441 / 22.289425 / 87.308258 / 286.05475 / 256.26691 | 10 | [1, 1]; 1.0 | tail_success @43 (43); tail_success @50 (50) | False / False |
| F10 | 13 / `dadd74a5307da01e3a6a7cb3654b07973fae6eabc5518cde6d767d4f7226e3ad` | 39.044441 / 22.289425 / 87.308258 / 286.05475 / 256.26691 | 10 | [1, 1]; 1.0 | tail_success @43 (43); tail_success @50 (50) | False / False |
| F15 | 5 / `aa8eb5e1149d05eb79704e6ede1bf556d290ac1b47f3de06239d09c5bcc0dc94` | 156.76456 / 33.454842 / 22.740818 / 42.362057 / 13.314228 | 25 | [1, 1]; 1.0 | tail_success @28 (28); tail_success @45 (45) | False / False |
| F20 | 9 / `58d143a729da52b6604458cb11fde791fbf25dca9bad91d609b9d4fe815e211f` | 225.28653 / 129.76947 / 34.252739 / 14.199129 / 42.290237 | 20 | [1, 1]; 1.0 | tail_success @48 (48); tail_success @47 (47) | False / False |
| F25 | 1 / `bdd3e61565bdf7d403a40cbd418093b6e4aabe1b6bf9573cbeceeb417c539dbf` | 92.863182 / 124.87092 / 94.02211 / 155.19223 / 13.116123 | 25 | [1, 0]; 0.5 | tail_success @37 (37); failure @None (50) | False / False |
| MIN | 1 / `bdd3e61565bdf7d403a40cbd418093b6e4aabe1b6bf9573cbeceeb417c539dbf` | 92.863182 / 124.87092 / 94.02211 / 155.19223 / 13.116123 | 25 | [1, 0]; 0.5 | tail_success @37 (37); failure @None (50) | False / False |
| P0 | 1 / `bdd3e61565bdf7d403a40cbd418093b6e4aabe1b6bf9573cbeceeb417c539dbf` | 92.863182 / 124.87092 / 94.02211 / 155.19223 / 13.116123 | 25 | [1, 0]; 0.5 | tail_success @37 (37); failure @None (50) | False / False |
| O0 | 3 / `2b71a8505599b0dcdd70ea34604cc4c3864eebd9e5a99695290fa855e6faed8b` | 155.43629 / 22.55122 / 86.166656 / 126.83496 / 13.186216 | 25 | [1, 1]; 1.0 | prefix_success @12 (12); prefix_success @12 (12) | True / True |
| native | 0 / `8d5f262ba3c82f562a0c1f769c3671063029b284447db75f582d95deffcf475a` | 160.60146 / 55.298172 / 39.7826 / 69.699425 / 13.696509 | 25 | [1, 0]; 0.5 | tail_success @30 (30); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / lewm / parent7 (WM-DIAG0-A2-v1:reacher:root-007)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `6a6b38fccf114311b98b21b24629749e9c1e78f48102bad7958fbaa6b76fd075`; accepted seal `ae24260cc14c29a9a0fdaf5c1d1ebe3235d7717e1cad48db8fd3b37d2741ae88`. F25/P0 indices 1/1; max cost bridge residual 6.10351562e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 11 / `d908c0819bf4a0c12e2541d47b7a5673cc09cc247dd6135b25a06e38590c8eab` | 15.854074 / 129.78003 / 355.72632 / 314.8147 / 140.34659 | 5 | [1, 1]; 1.0 | prefix_success @5 (5); prefix_success @5 (5) | True / False |
| F10 | 10 / `c2360a49318f5ab2b6c86348383c5ec3a92d61023392f44a4474d4fe271ff5b1` | 19.711735 / 47.69043 / 110.95497 / 33.765633 / 90.853432 | 5 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / False |
| F15 | 12 / `c87b75aeae4e853a8f473d8462978988b4a3291430dcb4857c68845fb156826e` | 29.591831 / 56.806427 / 50.685196 / 158.40652 / 199.30179 | 5 | [1, 1]; 1.0 | prefix_success @6 (6); prefix_success @6 (6) | True / False |
| F20 | 10 / `c2360a49318f5ab2b6c86348383c5ec3a92d61023392f44a4474d4fe271ff5b1` | 19.711735 / 47.69043 / 110.95497 / 33.765633 / 90.853432 | 5 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / False |
| F25 | 1 / `735a45a0978b1078761ba1de9b9025efd10aec263a694a411a7e05b0239f08f2` | 21.600231 / 177.55344 / 120.09512 / 63.977249 / 22.280338 | 5 | [1, 1]; 1.0 | tail_success @26 (26); tail_success @48 (48) | False / False |
| MIN | 11 / `d908c0819bf4a0c12e2541d47b7a5673cc09cc247dd6135b25a06e38590c8eab` | 15.854074 / 129.78003 / 355.72632 / 314.8147 / 140.34659 | 5 | [1, 1]; 1.0 | prefix_success @5 (5); prefix_success @5 (5) | True / False |
| P0 | 1 / `735a45a0978b1078761ba1de9b9025efd10aec263a694a411a7e05b0239f08f2` | 21.600231 / 177.55344 / 120.09512 / 63.977249 / 22.280338 | 5 | [1, 1]; 1.0 | tail_success @26 (26); tail_success @48 (48) | False / False |
| O0 | 3 / `7486c4aba122484f9f6d336466d8a3029c70cb202c4d72d9a88efbdbab120c9e` | 18.396032 / 119.86348 / 255.4595 / 181.06256 / 22.438757 | 5 | [1, 1]; 1.0 | prefix_success @5 (5); prefix_success @5 (5) | True / False |
| native | 0 / `755b38faf7ab47c4668bd6fa959070748696824bef8a3bc5d5418ee90a9c5ad3` | 20.509789 / 114.63197 / 218.49763 / 97.161667 / 22.792828 | 5 | [1, 1]; 1.0 | prefix_success @5 (5); prefix_success @5 (5) | True / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [11]; MIN selected candidate time ties [5].

### reacher / lewm / parent8 (WM-DIAG0-A2-v1:reacher:root-008)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `8d944f312bfaf400e88776c356de4eead5b6b13cecc644adbf65a2f3bd26f6bb`; accepted seal `93e20c0fbe51e002509cfd9388f4216dc9966052cca8f231b13b195710e696c5`. F25/P0 indices 1/1; max cost bridge residual 3.05175781e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 10 / `d244cfffd34e47d5dbccf7b99694fbaa155a250807b00a2de2918510c0103bf4` | 251.97621 / 248.25514 / 51.569344 / 210.56161 / 73.917641 | 15 | [1, 1]; 1.0 | prefix_success @15 (15); prefix_success @15 (15) | True / False |
| F10 | 9 / `9e3fda69a3fd6b73949fdcc729cfffca221425a178058fe912514ce45ea5ccde` | 279.75961 / 205.56787 / 91.203232 / 223.8017 / 53.246563 | 25 | [1, 1]; 1.0 | tail_success @28 (28); tail_success @48 (48) | False / False |
| F15 | 10 / `d244cfffd34e47d5dbccf7b99694fbaa155a250807b00a2de2918510c0103bf4` | 251.97621 / 248.25514 / 51.569344 / 210.56161 / 73.917641 | 15 | [1, 1]; 1.0 | prefix_success @15 (15); prefix_success @15 (15) | True / False |
| F20 | 11 / `18e442afd0213fda0b160e41c3a3bd846e839a09334a8bc4b41d4835d435c43f` | 278.29474 / 278.14771 / 178.72552 / 120.07299 / 105.50945 | 25 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @48 (48) | False / False |
| F25 | 1 / `aedc746a53c05c96c45c9a74374a4f12075a959e65c421b94598764f93ce4afc` | 324.43243 / 299.99402 / 90.546829 / 168.27863 / 37.003281 | 25 | [1, 1]; 1.0 | prefix_success @17 (17); prefix_success @17 (17) | True / True |
| MIN | 1 / `aedc746a53c05c96c45c9a74374a4f12075a959e65c421b94598764f93ce4afc` | 324.43243 / 299.99402 / 90.546829 / 168.27863 / 37.003281 | 25 | [1, 1]; 1.0 | prefix_success @17 (17); prefix_success @17 (17) | True / True |
| P0 | 1 / `aedc746a53c05c96c45c9a74374a4f12075a959e65c421b94598764f93ce4afc` | 324.43243 / 299.99402 / 90.546829 / 168.27863 / 37.003281 | 25 | [1, 1]; 1.0 | prefix_success @17 (17); prefix_success @17 (17) | True / True |
| O0 | 3 / `ae4f4717d12681c63f38ea5aa39cc7e9506d3fd77df8accb16f147ba378b5aa5` | 302.8584 / 254.062 / 63.86731 / 170.37399 / 37.486988 | 25 | [1, 1]; 1.0 | prefix_success @16 (16); prefix_success @16 (16) | True / True |
| native | 0 / `5d82c89a244f3ed8131fd2af6f144c3b3a25966ece6a879a97f5a0def39d69b7` | 297.21704 / 241.65665 / 59.28196 / 172.1373 / 37.435989 | 25 | [1, 1]; 1.0 | prefix_success @15 (15); prefix_success @15 (15) | True / True |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / lewm / parent9 (WM-DIAG0-A2-v1:reacher:root-009)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `c9796d9bdda0f716d01b8fa17bab2fc1b4b97c25726501f2f7aceec4f080c0b1`; accepted seal `638108bc0b96d1a9be89b02751814ad2b6a017a7e2968cfb20c9b954b5ca0183`. F25/P0 indices 1/1; max cost bridge residual 2.28881836e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 14 / `1783ad66f3ffa8393b9aa7cfa0cd8a03e4ba71486d0dc4114efbf572bc35cbf2` | 325.50058 / 349.0123 / 363.89142 / 245.36383 / 338.18027 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 15 / `992d06ab3f0990df76429ed2822dba7344ce36a7749ffca6b9533fbdbaf7050f` | 354.37878 / 338.259 / 468.95657 / 447.32532 / 470.99182 | 10 | [1, 1]; 1.0 | tail_success @48 (48); tail_success @47 (47) | False / False |
| F15 | 7 / `6f810a7e1d4182b9535dcb3be2c1bfe02d258427212725da057a15708e0cd3ee` | 343.49786 / 354.66302 / 283.77002 / 110.53616 / 25.862782 | 25 | [1, 1]; 1.0 | tail_success @44 (44); tail_success @49 (49) | False / False |
| F20 | 9 / `41afe023e247636a8c35c8d9840e94077c94525630b55c24e9cd957a5bc48a79` | 356.7392 / 354.46982 / 332.43024 / 49.191147 / 48.730911 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `6815f3ab6bc5eb537a223ffbb1382657993d038be8059e4e7352c4b419408595` | 348.78839 / 359.30743 / 343.52692 / 152.75989 / 24.315746 | 25 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / True |
| MIN | 1 / `6815f3ab6bc5eb537a223ffbb1382657993d038be8059e4e7352c4b419408595` | 348.78839 / 359.30743 / 343.52692 / 152.75989 / 24.315746 | 25 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / True |
| P0 | 1 / `6815f3ab6bc5eb537a223ffbb1382657993d038be8059e4e7352c4b419408595` | 348.78839 / 359.30743 / 343.52692 / 152.75989 / 24.315746 | 25 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / True |
| O0 | 2 / `c8a319bec62e57b0e9c2d5ad8c1d2c09fb157f789d82cbdd79094d26daf200af` | 355.12576 / 369.20477 / 330.22937 / 118.1301 / 25.643057 | 25 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / True |
| native | 0 / `8f429c6ad8716e405e85ac670067edc18a20a59ba166302aecc29cc58769bf70` | 349.81525 / 365.17889 / 312.08026 / 110.34823 / 25.912693 | 25 | [1, 1]; 1.0 | prefix_success @20 (20); prefix_success @20 (20) | True / True |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / lewm / parent10 (WM-DIAG0-A2-v1:reacher:root-010)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `5ec08c443971f68d50c8dbd18c2cf28851f4124610230888bec900c6dc348f42`; accepted seal `0fb098dd333c74e0a6af27d4b0c3dfc6ae9d0afb843b151fb6c7508339de4ec9`. F25/P0 indices 1/1; max cost bridge residual 3.05175781e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 1 / `c22e1e9a6c58299f4f454a426f3998aa48fc62986e588c0177cbaca0a28bd28a` | 18.421947 / 219.1707 / 100.80742 / 20.961138 / 14.805464 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| F10 | 4 / `afd29f6320aa63bdce42e4e52cf7d34096f42f0a8d02d19b8f8bb7a4238b1ec1` | 249.2597 / 24.956108 / 167.42139 / 173.06461 / 15.175724 | 25 | [1, 1]; 1.0 | tail_success @28 (28); tail_success @29 (29) | False / False |
| F15 | 11 / `7ce0677cc09379e90e43f6cb9393c5677b735a97393f5b3d50dac1505588bf79` | 345.14172 / 187.38821 / 14.935118 / 35.578377 / 132.1805 | 15 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @49 (49) | False / False |
| F20 | 6 / `fd0c4ad2db09868baec9026ffbdcd3950873ba926c0518298b6512bf0f1c3b4e` | 193.44925 / 72.426208 / 17.447708 / 16.420504 / 15.199295 | 25 | [1, 1]; 1.0 | tail_success @36 (36); tail_success @50 (50) | False / False |
| F25 | 1 / `c22e1e9a6c58299f4f454a426f3998aa48fc62986e588c0177cbaca0a28bd28a` | 18.421947 / 219.1707 / 100.80742 / 20.961138 / 14.805464 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| MIN | 1 / `c22e1e9a6c58299f4f454a426f3998aa48fc62986e588c0177cbaca0a28bd28a` | 18.421947 / 219.1707 / 100.80742 / 20.961138 / 14.805464 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| P0 | 1 / `c22e1e9a6c58299f4f454a426f3998aa48fc62986e588c0177cbaca0a28bd28a` | 18.421947 / 219.1707 / 100.80742 / 20.961138 / 14.805464 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| O0 | 1 / `c22e1e9a6c58299f4f454a426f3998aa48fc62986e588c0177cbaca0a28bd28a` | 18.421947 / 219.1707 / 100.80742 / 20.961138 / 14.805464 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| native | 0 / `3633cb666da99e9e4a3102e8de64fcbec67be64fe0d1801d1b3bc1cc4c735a92` | 156.70323 / 57.386627 / 18.047436 / 16.662106 / 15.235006 | 25 | [1, 1]; 1.0 | tail_success @33 (33); tail_success @35 (35) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / lewm / parent11 (WM-DIAG0-A2-v1:reacher:root-011)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `d7e248d0e3b2a1d25563c5e2f3f3e1a9ae112ef565402ea14bb630fc3f48dbd1`; accepted seal `c6de07176c2dae25f2d711a8ef9664196ac895c8649a81b5dba0b78879ccbddb`. F25/P0 indices 1/1; max cost bridge residual 7.62939453e-06.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 3 / `fec8f67c98ad216f1108bb687c0658a85f2ab819a5ef0ee31cfdbfaf2f8b8623` | 24.594139 / 27.156549 / 26.117702 / 34.646904 / 28.313034 | 5 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / False |
| F10 | 3 / `fec8f67c98ad216f1108bb687c0658a85f2ab819a5ef0ee31cfdbfaf2f8b8623` | 24.594139 / 27.156549 / 26.117702 / 34.646904 / 28.313034 | 5 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / False |
| F15 | 3 / `fec8f67c98ad216f1108bb687c0658a85f2ab819a5ef0ee31cfdbfaf2f8b8623` | 24.594139 / 27.156549 / 26.117702 / 34.646904 / 28.313034 | 5 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / False |
| F20 | 3 / `fec8f67c98ad216f1108bb687c0658a85f2ab819a5ef0ee31cfdbfaf2f8b8623` | 24.594139 / 27.156549 / 26.117702 / 34.646904 / 28.313034 | 5 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / False |
| F25 | 1 / `ef3654bde585911235140b8868ce09c8555efab868be0ab90dc36dcb743823d3` | 107.70981 / 32.989799 / 139.45599 / 161.50986 / 28.015392 | 25 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @49 (49) | False / False |
| MIN | 3 / `fec8f67c98ad216f1108bb687c0658a85f2ab819a5ef0ee31cfdbfaf2f8b8623` | 24.594139 / 27.156549 / 26.117702 / 34.646904 / 28.313034 | 5 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / False |
| P0 | 1 / `ef3654bde585911235140b8868ce09c8555efab868be0ab90dc36dcb743823d3` | 107.70981 / 32.989799 / 139.45599 / 161.50986 / 28.015392 | 25 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @49 (49) | False / False |
| O0 | 2 / `18cdc67229140d0076758addee927d8f91e23d6c60bed1a80935d9ee671854fb` | 56.70974 / 116.19327 / 71.608932 / 59.333439 / 28.157896 | 25 | [1, 1]; 1.0 | prefix_success @20 (20); prefix_success @20 (20) | True / True |
| native | 0 / `e69f592fef0a739320bde161f8994d20e28895c2a06c5934a67c8a9c73908e8d` | 77.543144 / 91.385872 / 56.925423 / 199.66243 / 29.127335 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [3]; MIN selected candidate time ties [5].

### reacher / lewm / parent12 (WM-DIAG0-A2-v1:reacher:root-012)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `2a2fed292d9fb54728c7ea828e148f0f0f84f8c11ced8f9983277fc2d03afd62`; accepted seal `ca49b97ba258f58b00b5be74e3af3935109b935d3af10b94bca0251c62132f9d`. F25/P0 indices 1/1; max cost bridge residual 3.05175781e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 7 / `a21e171c47dddf4c10259875e0e7c3cbc9df3edb1ac89c6eb2b062e748249591` | 68.539246 / 38.142933 / 59.759674 / 78.012848 / 17.285347 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| F10 | 7 / `a21e171c47dddf4c10259875e0e7c3cbc9df3edb1ac89c6eb2b062e748249591` | 68.539246 / 38.142933 / 59.759674 / 78.012848 / 17.285347 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| F15 | 4 / `0726555d9413f08e47aa38a8da871d562e5afd1fa1967710abf49eec334f6525` | 121.0712 / 101.90512 / 30.294769 / 52.447281 / 17.206598 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| F20 | 2 / `da70cff33578a09d88f369e28927d4a9a6245c29cc37f1ab00e84e1ea2a8e315` | 224.00044 / 270.25351 / 109.10331 / 22.183048 / 17.156445 | 25 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @49 (49) | False / False |
| F25 | 1 / `2abfe7ef46926720169a1080cd74c14153ac92baf645bb77bdcaec10e2c911cb` | 124.26108 / 114.66505 / 34.646873 / 52.133591 / 17.153456 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| MIN | 1 / `2abfe7ef46926720169a1080cd74c14153ac92baf645bb77bdcaec10e2c911cb` | 124.26108 / 114.66505 / 34.646873 / 52.133591 / 17.153456 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| P0 | 1 / `2abfe7ef46926720169a1080cd74c14153ac92baf645bb77bdcaec10e2c911cb` | 124.26108 / 114.66505 / 34.646873 / 52.133591 / 17.153456 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| O0 | 8 / `6016ea9adf0a5c77745c5e51c08c8eaa5020396875cb546ff0de0ac00f1fbd1b` | 112.32112 / 114.73426 / 40.022018 / 91.464455 / 17.316822 | 25 | [1, 1]; 1.0 | prefix_success @17 (17); prefix_success @17 (17) | True / True |
| native | 0 / `fde9240a7979d5f2d57a521a2df1fa3763641abb50529522492d69201ef26005` | 124.74359 / 126.96674 / 45.281944 / 47.34359 / 17.236725 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / lewm / parent13 (WM-DIAG0-A2-v1:reacher:root-013)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `aa37f1ad770a65638118b1f20ed442d135b73c74cd7bab52f6f4c44e3b345948`; accepted seal `5000f9598a8ba18c776d2fc16626d67136e635b3e6550b4e634a467721195315`. F25/P0 indices 1/1; max cost bridge residual 7.62939453e-06.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 13 / `0d646c3bc26e06a26cf79d289f419ed917d8c231281ad3f547fd7bb507ebaa19` | 64.047363 / 129.16335 / 311.91345 / 332.5426 / 247.61856 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 1 / `bdbf99ccc565fbeed68eb4cc5804f50d5964765d3cffce72c4062c29e2b9199f` | 91.960304 / 35.561989 / 157.52403 / 129.9881 / 15.570606 | 25 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |
| F15 | 3 / `213804dd21b225b6adfddb2ccc69840e0cc63218cc2f00e8fcfc2dd6315fc03c` | 103.39384 / 75.448349 / 45.143917 / 139.2171 / 15.656176 | 25 | [1, 1]; 1.0 | prefix_success @16 (16); prefix_success @16 (16) | True / True |
| F20 | 12 / `ddcd004d0f2d95a0ed9d0b742361fad931e9ccd206c29f99e1d4faeb4ef37ecf` | 101.49591 / 132.74049 / 169.75836 / 37.263294 / 163.30786 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `bdbf99ccc565fbeed68eb4cc5804f50d5964765d3cffce72c4062c29e2b9199f` | 91.960304 / 35.561989 / 157.52403 / 129.9881 / 15.570606 | 25 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |
| MIN | 1 / `bdbf99ccc565fbeed68eb4cc5804f50d5964765d3cffce72c4062c29e2b9199f` | 91.960304 / 35.561989 / 157.52403 / 129.9881 / 15.570606 | 25 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |
| P0 | 1 / `bdbf99ccc565fbeed68eb4cc5804f50d5964765d3cffce72c4062c29e2b9199f` | 91.960304 / 35.561989 / 157.52403 / 129.9881 / 15.570606 | 25 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |
| O0 | 9 / `357ec8e74b2f288d7308620990ddb9344ec9865784d41352fb3abf8766d6a978` | 86.857544 / 81.90155 / 123.49802 / 123.63575 / 38.735744 | 25 | [1, 1]; 1.0 | prefix_success @18 (18); prefix_success @18 (18) | True / True |
| native | 0 / `8e13a1772d0fb6814a349ffbcfaad0ce446a648155d6eb7eb1baade3c45b0290` | 87.420624 / 75.995956 / 170.17342 / 61.295456 / 16.037872 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / lewm / parent14 (WM-DIAG0-A2-v1:reacher:root-014)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `ff6642580b55edc9021f94c71b367364656438a690a421e20002b4c1031a8628`; accepted seal `7a5e54759aea46841c5b056766344c52501efa39e5d7b969da0d39974931cd12`. F25/P0 indices 1/1; max cost bridge residual 3.81469727e-06.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 3 / `0eab18658298f66d6c2e17341b0b1507a595d4013090954355972796eae6cabb` | 66.55188 / 109.25225 / 107.19975 / 120.39484 / 58.495293 | 25 | [1, 1]; 1.0 | tail_success @49 (49); tail_success @46 (46) | False / False |
| F10 | 15 / `6a53379a7517e40c902c915ef603bae436202b8e824320bf26a19e66fcf96767` | 93.57489 / 68.182999 / 215.35605 / 326.55338 / 406.75198 | 10 | [1, 1]; 1.0 | prefix_success @8 (8); prefix_success @8 (8) | True / True |
| F15 | 11 / `db219cce1d7612daaab837d2c7caaed7eb14a3ce2d7d3abd62afde401a58ee2c` | 88.797714 / 155.71109 / 82.894844 / 67.438362 / 105.72134 | 20 | [1, 1]; 1.0 | prefix_success @16 (16); prefix_success @16 (16) | True / True |
| F20 | 11 / `db219cce1d7612daaab837d2c7caaed7eb14a3ce2d7d3abd62afde401a58ee2c` | 88.797714 / 155.71109 / 82.894844 / 67.438362 / 105.72134 | 20 | [1, 1]; 1.0 | prefix_success @16 (16); prefix_success @16 (16) | True / True |
| F25 | 1 / `51ec20ab5699f0c651239527a002ff0938db3c5f6f9713b264ac538b89f752eb` | 92.094856 / 89.613876 / 102.85869 / 130.29405 / 58.238091 | 25 | [1, 1]; 1.0 | prefix_success @8 (8); prefix_success @8 (8) | True / True |
| MIN | 1 / `51ec20ab5699f0c651239527a002ff0938db3c5f6f9713b264ac538b89f752eb` | 92.094856 / 89.613876 / 102.85869 / 130.29405 / 58.238091 | 25 | [1, 1]; 1.0 | prefix_success @8 (8); prefix_success @8 (8) | True / True |
| P0 | 1 / `51ec20ab5699f0c651239527a002ff0938db3c5f6f9713b264ac538b89f752eb` | 92.094856 / 89.613876 / 102.85869 / 130.29405 / 58.238091 | 25 | [1, 1]; 1.0 | prefix_success @8 (8); prefix_success @8 (8) | True / True |
| O0 | 11 / `db219cce1d7612daaab837d2c7caaed7eb14a3ce2d7d3abd62afde401a58ee2c` | 88.797714 / 155.71109 / 82.894844 / 67.438362 / 105.72134 | 20 | [1, 1]; 1.0 | prefix_success @16 (16); prefix_success @16 (16) | True / True |
| native | 0 / `817a7bbb65ee97c6e11732ef9d5d78d7ab463a5c4c53232e955039a968cf35e4` | 93.969009 / 153.6438 / 133.31674 / 132.02229 / 58.380142 | 25 | [1, 1]; 1.0 | tail_success @41 (41); tail_success @37 (37) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / lewm / parent15 (WM-DIAG0-A2-v1:reacher:root-015)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `6c083a9524d5e38cbca1578a70c8c6879473379222ff4f00be4c7e7e0571af79`; accepted seal `878ecbfb7a5910e0750ef81cfe595dd63b5d7a438b5b85c02f6b577f2ab53547`. F25/P0 indices 1/1; max cost bridge residual 7.62939453e-06.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 4 / `1f57039812eec34489eebab7bd4b33daf582556903f5ca308183a8a5e113aab7` | 26.192616 / 121.80284 / 210.03708 / 124.73592 / 19.415001 | 25 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @50 (50) | False / False |
| F10 | 13 / `ea8f7bfa94e316b50708e18b4a2c524e4f816bae43a2adf1a446fb7d98c3b1f0` | 123.21828 / 84.212692 / 160.87875 / 162.15256 / 226.71733 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 12 / `2d4d935c189726d5b7c170f42eaac8cff264a41b66de514e08f8abd40a9df9df` | 32.8424 / 261.5257 / 125.92252 / 219.13776 / 150.2664 | 5 | [0, 1]; 0.5 | failure @None (50); tail_success @41 (41) | False / False |
| F20 | 8 / `c9b9e20de95ecd076416009139b4b7cda3683f8f6d9c6134fdb00a8352519e5f` | 117.23126 / 161.56912 / 270.8197 / 62.648338 / 19.458292 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @37 (37) | False / False |
| F25 | 1 / `5c831d4227192d08cb6722632f39eec004976f5a71cd97162187ccddb2eab5e6` | 84.188377 / 125.14631 / 196.82925 / 97.392868 / 19.388514 | 25 | [1, 1]; 1.0 | tail_success @29 (29); tail_success @50 (50) | False / False |
| MIN | 1 / `5c831d4227192d08cb6722632f39eec004976f5a71cd97162187ccddb2eab5e6` | 84.188377 / 125.14631 / 196.82925 / 97.392868 / 19.388514 | 25 | [1, 1]; 1.0 | tail_success @29 (29); tail_success @50 (50) | False / False |
| P0 | 1 / `5c831d4227192d08cb6722632f39eec004976f5a71cd97162187ccddb2eab5e6` | 84.188377 / 125.14631 / 196.82925 / 97.392868 / 19.388514 | 25 | [1, 1]; 1.0 | tail_success @29 (29); tail_success @50 (50) | False / False |
| O0 | 15 / `f4768a6e304aff5f87447ea08c50159937063288a45f66b5e6593cf418941451` | 107.62115 / 202.87779 / 453.10229 / 467.50119 / 475.4939 | 5 | [1, 1]; 1.0 | prefix_success @3 (3); prefix_success @3 (3) | True / True |
| native | 0 / `9b63de170e27938c23eb86adbe82b1d3ffe1d6746a7f619244cc4301c8b8de1a` | 89.95314 / 138.7254 / 189.63086 / 101.45343 / 19.469448 | 25 | [1, 1]; 1.0 | tail_success @26 (26); tail_success @27 (27) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / lewm / parent16 (WM-DIAG0-A2-v1:reacher:root-016)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `1b60a79a5d3a238753e88c2935f01af72e199e32552dd441ec50e98a5fd58ef4`; accepted seal `ec6961cf0aeedafea765ead3b01e7c71dbf9f9c8b658fb7244f22f4337e278bc`. F25/P0 indices 1/1; max cost bridge residual 3.05175781e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 8 / `745d478468ab416ab5e22c0e3b9b1c5f3caadaf15cf06d60a6c0abc1cc4d058c` | 71.380119 / 77.382034 / 26.194246 / 58.078773 / 21.865761 | 25 | [1, 1]; 1.0 | prefix_success @14 (14); prefix_success @14 (14) | True / True |
| F10 | 12 / `74ec618468227b4fc8da73d12c78a5291680f58da8d1e17fd82ca7c98441255b` | 124.84689 / 54.106644 / 163.12189 / 265.81836 / 187.71561 | 10 | [0, 1]; 0.5 | failure @None (50); tail_success @49 (49) | False / False |
| F15 | 8 / `745d478468ab416ab5e22c0e3b9b1c5f3caadaf15cf06d60a6c0abc1cc4d058c` | 71.380119 / 77.382034 / 26.194246 / 58.078773 / 21.865761 | 25 | [1, 1]; 1.0 | prefix_success @14 (14); prefix_success @14 (14) | True / True |
| F20 | 2 / `885f255877a797e4c28dfdae43548b52937331ae742ddb42649f1b5977c72d07` | 128.23425 / 160.70129 / 112.19595 / 31.512527 / 21.746395 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| F25 | 1 / `e1d69a8b2baebe5999d6bdf3da495f6a3178a1715f5806253a32bebd3ead0348` | 144.48479 / 125.07283 / 108.26247 / 50.563469 / 21.735315 | 25 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / True |
| MIN | 1 / `e1d69a8b2baebe5999d6bdf3da495f6a3178a1715f5806253a32bebd3ead0348` | 144.48479 / 125.07283 / 108.26247 / 50.563469 / 21.735315 | 25 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / True |
| P0 | 1 / `e1d69a8b2baebe5999d6bdf3da495f6a3178a1715f5806253a32bebd3ead0348` | 144.48479 / 125.07283 / 108.26247 / 50.563469 / 21.735315 | 25 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / True |
| O0 | 3 / `cb586486e06fe370860994ec0db2029e45633457c17155c18b7e7dc3193e1398` | 112.11532 / 118.64156 / 138.07326 / 85.819626 / 21.781567 | 25 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / True |
| native | 0 / `8bf9895297121f212ea4aa634e4bdf338fdabdccce3e5fde28c148a25b1f428a` | 140.92398 / 128.59901 / 100.29169 / 39.528458 / 21.819092 | 25 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / True |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / lewm / parent17 (WM-DIAG0-A2-v1:reacher:root-017)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `4d4e04e089230a98aef52c748791d318752cdc1b63317b65bc696d966c35a3ad`; accepted seal `c8da4fbfe33f5a99a26b1f1c9f54d1ba53b64cd9e9204b5ab630f75cbdf9ecaf`. F25/P0 indices 1/1; max cost bridge residual 3.81469727e-06.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 14 / `9037a7850126ceb0293c211e02b78a5f8700fa16bb3abfc95ae74db32708c68e` | 35.34024 / 31.874928 / 74.592087 / 91.504433 / 254.8183 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 14 / `9037a7850126ceb0293c211e02b78a5f8700fa16bb3abfc95ae74db32708c68e` | 35.34024 / 31.874928 / 74.592087 / 91.504433 / 254.8183 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 13 / `8e388e05c5094620ae4eff14a0dd241e0b43ae4fad7157d9ca246f79c8e9f6a3` | 81.904129 / 50.38512 / 22.492676 / 58.920395 / 168.20987 | 15 | [1, 0]; 0.5 | tail_success @39 (39); failure @None (50) | False / False |
| F20 | 11 / `dd42159c7f48c908d1df4a4a0a59e98c96055cfa6fbf1146ea71981cbb9fa7eb` | 100.73645 / 108.22842 / 100.62844 / 32.685787 / 73.745491 | 20 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / False |
| F25 | 1 / `a84433c2b3242939d67072de8b396707ec407ad880e9eb47da5f6e77630c1c9c` | 125.29723 / 168.0631 / 193.46959 / 143.17361 / 25.054192 | 25 | [1, 0]; 0.5 | tail_success @27 (27); failure @None (50) | False / False |
| MIN | 13 / `8e388e05c5094620ae4eff14a0dd241e0b43ae4fad7157d9ca246f79c8e9f6a3` | 81.904129 / 50.38512 / 22.492676 / 58.920395 / 168.20987 | 15 | [1, 0]; 0.5 | tail_success @39 (39); failure @None (50) | False / False |
| P0 | 1 / `a84433c2b3242939d67072de8b396707ec407ad880e9eb47da5f6e77630c1c9c` | 125.29723 / 168.0631 / 193.46959 / 143.17361 / 25.054192 | 25 | [1, 0]; 0.5 | tail_success @27 (27); failure @None (50) | False / False |
| O0 | 11 / `dd42159c7f48c908d1df4a4a0a59e98c96055cfa6fbf1146ea71981cbb9fa7eb` | 100.73645 / 108.22842 / 100.62844 / 32.685787 / 73.745491 | 20 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / False |
| native | 0 / `093415bc75db451bc49c5f0523a63715a265ca9dc6dc20a0b805c099f42d9be8` | 112.79082 / 140.34961 / 171.77487 / 122.88604 / 25.068497 | 25 | [1, 1]; 1.0 | tail_success @48 (48); tail_success @45 (45) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [13]; MIN selected candidate time ties [15].

### reacher / lewm / parent18 (WM-DIAG0-A2-v1:reacher:root-018)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `4fb0f9f15492061acb76db440c9d5ff6f4cd7cc1c74f0353dbada67f4f94132e`; accepted seal `4437c04a8e2a1f53d6affdf7053b7e2fc969b0e52dd6ddd8200d39a78b52a236`. F25/P0 indices 1/1; max cost bridge residual 3.05175781e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 1 / `0e2e70012675330a51a9dad641772535026aba17f9cb04d54ed51270147ccd92` | 104.95815 / 56.783592 / 159.97473 / 139.77112 / 18.657711 | 25 | [1, 1]; 1.0 | tail_success @26 (26); tail_success @27 (27) | False / False |
| F10 | 2 / `9727a414940d6c03a05c0bdd24ac3d8c44aa29ab4beeeb0b8baf11232ed468f2` | 122.28083 / 24.084541 / 61.312958 / 39.392509 / 18.741783 | 25 | [1, 1]; 1.0 | prefix_success @9 (9); prefix_success @9 (9) | True / True |
| F15 | 9 / `a258149efa944f209673db288cb465f43560d63d95253a68a32a0e8ab7a3782a` | 136.32098 / 67.80658 / 22.016438 / 37.94754 / 52.859249 | 15 | [1, 1]; 1.0 | prefix_success @12 (12); prefix_success @12 (12) | True / True |
| F20 | 4 / `64bf2debca1aa2d78271bf84f6223900744f25c8d398ca66f8d5462abf54e637` | 124.45017 / 57.394615 / 23.739691 / 25.425728 / 18.955721 | 25 | [1, 1]; 1.0 | prefix_success @11 (11); prefix_success @11 (11) | True / True |
| F25 | 1 / `0e2e70012675330a51a9dad641772535026aba17f9cb04d54ed51270147ccd92` | 104.95815 / 56.783592 / 159.97473 / 139.77112 / 18.657711 | 25 | [1, 1]; 1.0 | tail_success @26 (26); tail_success @27 (27) | False / False |
| MIN | 1 / `0e2e70012675330a51a9dad641772535026aba17f9cb04d54ed51270147ccd92` | 104.95815 / 56.783592 / 159.97473 / 139.77112 / 18.657711 | 25 | [1, 1]; 1.0 | tail_success @26 (26); tail_success @27 (27) | False / False |
| P0 | 1 / `0e2e70012675330a51a9dad641772535026aba17f9cb04d54ed51270147ccd92` | 104.95815 / 56.783592 / 159.97473 / 139.77112 / 18.657711 | 25 | [1, 1]; 1.0 | tail_success @26 (26); tail_success @27 (27) | False / False |
| O0 | 2 / `9727a414940d6c03a05c0bdd24ac3d8c44aa29ab4beeeb0b8baf11232ed468f2` | 122.28083 / 24.084541 / 61.312958 / 39.392509 / 18.741783 | 25 | [1, 1]; 1.0 | prefix_success @9 (9); prefix_success @9 (9) | True / True |
| native | 0 / `c56941acfb66e790cf95c5472f27186ecc08308260e02a8da9952c44f35c3dad` | 144.74966 / 68.632393 / 23.447525 / 39.502884 / 19.234917 | 25 | [1, 1]; 1.0 | prefix_success @11 (11); prefix_success @11 (11) | True / True |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / lewm / parent19 (WM-DIAG0-A2-v1:reacher:root-019)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `822f0edf4b3251d71094e491c751189ec3024d8377e68e12b8af0c035aaecdda`; accepted seal `c2cd4ebfafbad45f45f50bc23fb60fd9c62773f8b48eb63ac92d69776cd29a4a`. F25/P0 indices 1/1; max cost bridge residual 6.10351562e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 13 / `a8e4b7d3247924c96a8d18b2c06479abc70d9ada2b32bbbc111fc1f93bbe5b7f` | 72.294853 / 142.93242 / 352.49435 / 88.603104 / 241.24873 | 5 | [1, 1]; 1.0 | tail_success @48 (48); tail_success @49 (49) | False / False |
| F10 | 11 / `66fe60444ecd9be5f18553ad4abe00d08c9cdda5e607f3bac8865acd56223ca0` | 216.53424 / 22.697189 / 55.052368 / 32.10463 / 101.03047 | 10 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @29 (29) | False / False |
| F15 | 10 / `a8dcf0fd52429406d521b05f109f1dae0d6651ed606ff41c2c1f3fff262710f4` | 266.45584 / 179.02081 / 28.584297 / 34.074883 / 65.483383 | 15 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @32 (32) | False / False |
| F20 | 0 / `b0389dbd343f3d3801cdcc771ab01788745bc6d6873d4525f2a9e79f0839cb31` | 186.83655 / 112.76143 / 123.48925 / 19.371916 / 18.67016 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `128eec2b301d37ddb00d20d5ed7f7b0b116d9ce32e6f1debe260ac12a0ed5632` | 90.667419 / 53.755241 / 86.807167 / 65.247795 / 18.188562 | 25 | [1, 1]; 1.0 | prefix_success @20 (20); prefix_success @20 (20) | True / True |
| MIN | 1 / `128eec2b301d37ddb00d20d5ed7f7b0b116d9ce32e6f1debe260ac12a0ed5632` | 90.667419 / 53.755241 / 86.807167 / 65.247795 / 18.188562 | 25 | [1, 1]; 1.0 | prefix_success @20 (20); prefix_success @20 (20) | True / True |
| P0 | 1 / `128eec2b301d37ddb00d20d5ed7f7b0b116d9ce32e6f1debe260ac12a0ed5632` | 90.667419 / 53.755241 / 86.807167 / 65.247795 / 18.188562 | 25 | [1, 1]; 1.0 | prefix_success @20 (20); prefix_success @20 (20) | True / True |
| O0 | 1 / `128eec2b301d37ddb00d20d5ed7f7b0b116d9ce32e6f1debe260ac12a0ed5632` | 90.667419 / 53.755241 / 86.807167 / 65.247795 / 18.188562 | 25 | [1, 1]; 1.0 | prefix_success @20 (20); prefix_success @20 (20) | True / True |
| native | 0 / `b0389dbd343f3d3801cdcc771ab01788745bc6d6873d4525f2a9e79f0839cb31` | 186.83655 / 112.76143 / 123.48925 / 19.371916 / 18.67016 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / lewm / parent20 (WM-DIAG0-A2-v1:reacher:root-020)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `f8da2c76a258222b2c6ff3b52168f4de3154d458a0d3e77fa9a457e65447b882`; accepted seal `5839fce619da18c55a646e8446f03cc66c0e9a252cf4df8ce73d6830aba044d3`. F25/P0 indices 1/1; max cost bridge residual 1.52587891e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 11 / `65414b2d446225c52663575848eb0eff056a7b29f793f8a22899c3f2faca4c0a` | 398.19293 / 428.12128 / 185.52034 / 24.450809 / 145.86415 | 20 | [0, 1]; 0.5 | failure @None (50); tail_success @48 (48) | False / False |
| F10 | 13 / `2259052b55cf565aca88c1a09c5408767f98bd4f3e8e5a4bea512123aecf2e4f` | 402.21545 / 347.17758 / 225.07365 / 317.69177 / 304.8877 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 11 / `65414b2d446225c52663575848eb0eff056a7b29f793f8a22899c3f2faca4c0a` | 398.19293 / 428.12128 / 185.52034 / 24.450809 / 145.86415 | 20 | [0, 1]; 0.5 | failure @None (50); tail_success @48 (48) | False / False |
| F20 | 11 / `65414b2d446225c52663575848eb0eff056a7b29f793f8a22899c3f2faca4c0a` | 398.19293 / 428.12128 / 185.52034 / 24.450809 / 145.86415 | 20 | [0, 1]; 0.5 | failure @None (50); tail_success @48 (48) | False / False |
| F25 | 1 / `c4b6d18a024bb4c319904e37a8513c6a659b2f35433e58b01a62f6152962ade4` | 407.07867 / 363.40714 / 203.74667 / 94.362793 / 23.495543 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 1 / `c4b6d18a024bb4c319904e37a8513c6a659b2f35433e58b01a62f6152962ade4` | 407.07867 / 363.40714 / 203.74667 / 94.362793 / 23.495543 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `c4b6d18a024bb4c319904e37a8513c6a659b2f35433e58b01a62f6152962ade4` | 407.07867 / 363.40714 / 203.74667 / 94.362793 / 23.495543 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 1 / `c4b6d18a024bb4c319904e37a8513c6a659b2f35433e58b01a62f6152962ade4` | 407.07867 / 363.40714 / 203.74667 / 94.362793 / 23.495543 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| native | 0 / `cda0a14234549782dddb06fbd2f80946624f723626af5f306e6d426e8bfe6c54` | 400.75803 / 428.84827 / 335.55957 / 125.44826 / 23.711416 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @48 (48) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / lewm / parent21 (WM-DIAG0-A2-v1:reacher:root-021)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `5d5b9efeb68b0e855fb4f2e9f0418f2d494344cdd09f38a705eb40e881554638`; accepted seal `897e7b3d76b3a31d37332b987ea8907681403f36f298e2ea260170bcb00969be`. F25/P0 indices 1/1; max cost bridge residual 3.05175781e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 12 / `64af1386d3bf2c6c7c82d5ef961830ce527ffe3b2bfb1217901b5ef995ecd212` | 112.47692 / 123.94792 / 205.69502 / 147.58261 / 162.27063 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 13 / `b1d074931c6672266d091fd95be048a5fc99b1162823cbf9a7e8c0026247baef` | 256.24426 / 101.57733 / 164.09946 / 95.080666 / 238.31583 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 15 / `82657790ebf3ebaebb9c29d48d6def71d430ebcb5cc4c520f7fa378f11553de3` | 429.27362 / 399.82657 / 30.601442 / 374.03107 / 476.42828 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 5 / `82f99b654c617f00cb2da5da7c4b90dbdca935a616f908ce89e2f7d53c7f16b9` | 293.97748 / 220.91858 / 221.00452 / 20.623859 / 18.512665 | 25 | [1, 1]; 1.0 | tail_success @26 (26); tail_success @30 (30) | False / False |
| F25 | 1 / `f5ed24a38731496e5d716f7eada6398098abbd7b23d45572cbc5cc06f45fe7ad` | 275.6279 / 279.55215 / 236.48642 / 25.409264 / 18.324905 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| MIN | 1 / `f5ed24a38731496e5d716f7eada6398098abbd7b23d45572cbc5cc06f45fe7ad` | 275.6279 / 279.55215 / 236.48642 / 25.409264 / 18.324905 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| P0 | 1 / `f5ed24a38731496e5d716f7eada6398098abbd7b23d45572cbc5cc06f45fe7ad` | 275.6279 / 279.55215 / 236.48642 / 25.409264 / 18.324905 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| O0 | 1 / `f5ed24a38731496e5d716f7eada6398098abbd7b23d45572cbc5cc06f45fe7ad` | 275.6279 / 279.55215 / 236.48642 / 25.409264 / 18.324905 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| native | 0 / `1c5c2cb2206e47e4a56d9286e9e2ed689e95e9821815577d10877cbb29117c6b` | 216.98627 / 256.01538 / 289.69424 / 45.153851 / 19.094574 | 25 | [1, 1]; 1.0 | tail_success @27 (27); tail_success @28 (28) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / lewm / parent22 (WM-DIAG0-A2-v1:reacher:root-022)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `6787964a4485258256bbadf89595702525181e562bc25a1ea98297a617d87e6c`; accepted seal `ef52a8833cd18957fdb0331e3d82a875eecad9fee3ccd13243d0ef687404e795`. F25/P0 indices 1/1; max cost bridge residual 6.10351562e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 1 / `0f6ee5933a1f9d17bff3184aaae38547410e1bf2ac17a6f6e7c668bd6e7b1a51` | 9.6577549 / 120.32413 / 375.71146 / 124.16969 / 11.095411 | 5 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / False |
| F10 | 2 / `303410e6a293c953e67a2a717162b1905b7948e5883fe1d83404b61af6b4d2f9` | 15.847602 / 21.845127 / 71.807655 / 13.327429 / 11.455393 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @49 (49) | False / False |
| F15 | 3 / `570e5a935e43d32442f2117f5f99d704e76799480639c1808586a5dc6eea852f` | 21.940784 / 33.75737 / 17.770058 / 17.1003 / 11.533222 | 25 | [1, 1]; 1.0 | tail_success @29 (29); tail_success @50 (50) | False / False |
| F20 | 2 / `303410e6a293c953e67a2a717162b1905b7948e5883fe1d83404b61af6b4d2f9` | 15.847602 / 21.845127 / 71.807655 / 13.327429 / 11.455393 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @49 (49) | False / False |
| F25 | 1 / `0f6ee5933a1f9d17bff3184aaae38547410e1bf2ac17a6f6e7c668bd6e7b1a51` | 9.6577549 / 120.32413 / 375.71146 / 124.16969 / 11.095411 | 5 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / False |
| MIN | 1 / `0f6ee5933a1f9d17bff3184aaae38547410e1bf2ac17a6f6e7c668bd6e7b1a51` | 9.6577549 / 120.32413 / 375.71146 / 124.16969 / 11.095411 | 5 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / False |
| P0 | 1 / `0f6ee5933a1f9d17bff3184aaae38547410e1bf2ac17a6f6e7c668bd6e7b1a51` | 9.6577549 / 120.32413 / 375.71146 / 124.16969 / 11.095411 | 5 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / False |
| O0 | 1 / `0f6ee5933a1f9d17bff3184aaae38547410e1bf2ac17a6f6e7c668bd6e7b1a51` | 9.6577549 / 120.32413 / 375.71146 / 124.16969 / 11.095411 | 5 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / False |
| native | 0 / `de78813b3350f6851e8ee75aa292e222d07f667d73ce4fceafb2812e1efedab9` | 23.834816 / 73.748779 / 45.943527 / 22.486862 / 11.930803 | 25 | [1, 1]; 1.0 | tail_success @36 (36); tail_success @50 (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [5].

### reacher / lewm / parent23 (WM-DIAG0-A2-v1:reacher:root-023)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `01f7c70d6b065e965823ae105d4ea75e9c04a671c12d096557cdb3b01630643f`; accepted seal `159f1c15eadaf5ff85d6dc6ab20854b6a678471a31e29ec0520f2fe150fdde5d`. F25/P0 indices 1/1; max cost bridge residual 6.10351562e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 15 / `f329679345f4b8f2ca71fe9ed2f72aec1b84df04e46f682b34d36a6a1b0f0268` | 224.26498 / 257.81451 / 106.71645 / 190.00558 / 444.05536 | 15 | [1, 1]; 1.0 | tail_success @49 (49); tail_success @49 (49) | False / False |
| F10 | 4 / `d4706edbe146ce84650ec9c4f7dd708b07f2f88f5e5aab141b4126b3a4532c87` | 272.32312 / 70.697998 / 33.450607 / 45.492569 / 32.355827 | 25 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @42 (42) | False / False |
| F15 | 4 / `d4706edbe146ce84650ec9c4f7dd708b07f2f88f5e5aab141b4126b3a4532c87` | 272.32312 / 70.697998 / 33.450607 / 45.492569 / 32.355827 | 25 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @42 (42) | False / False |
| F20 | 4 / `d4706edbe146ce84650ec9c4f7dd708b07f2f88f5e5aab141b4126b3a4532c87` | 272.32312 / 70.697998 / 33.450607 / 45.492569 / 32.355827 | 25 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @42 (42) | False / False |
| F25 | 1 / `a36da101d1f1006e8e7a581c3b0914d9e4c185e5b1095a0bec6e8a2a871c2b49` | 292.50394 / 208.81976 / 106.63055 / 58.283527 / 32.109322 | 25 | [1, 1]; 1.0 | tail_success @48 (48); tail_success @50 (50) | False / False |
| MIN | 1 / `a36da101d1f1006e8e7a581c3b0914d9e4c185e5b1095a0bec6e8a2a871c2b49` | 292.50394 / 208.81976 / 106.63055 / 58.283527 / 32.109322 | 25 | [1, 1]; 1.0 | tail_success @48 (48); tail_success @50 (50) | False / False |
| P0 | 1 / `a36da101d1f1006e8e7a581c3b0914d9e4c185e5b1095a0bec6e8a2a871c2b49` | 292.50394 / 208.81976 / 106.63055 / 58.283527 / 32.109322 | 25 | [1, 1]; 1.0 | tail_success @48 (48); tail_success @50 (50) | False / False |
| O0 | 0 / `f857ecf08700230690755bf259368a44a9f5afaff801d581926fa5373948f558` | 291.57605 / 204.21954 / 81.296112 / 86.396843 / 32.420799 | 25 | [1, 0]; 0.5 | tail_success @49 (49); failure @None (50) | False / False |
| native | 0 / `f857ecf08700230690755bf259368a44a9f5afaff801d581926fa5373948f558` | 291.57605 / 204.21954 / 81.296112 / 86.396843 / 32.420799 | 25 | [1, 0]; 0.5 | tail_success @49 (49); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / lewm / parent24 (WM-DIAG0-A2-v1:reacher:root-024)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `dc70cf0f539c9a47d2911db36cbfc8bd9af3c57f157fc3c8483ff471745d1cad`; accepted seal `56701419548ae3f30b2fe29d2c6791ff5e0fe47c374a1e129c898ff0f1338855`. F25/P0 indices 1/1; max cost bridge residual 6.10351562e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 9 / `dbcf15d81b278c6cf4b2fb31f55c1ae70541e013371fc75ae375441f1364cb17` | 172.31006 / 72.126534 / 146.12532 / 24.410185 / 46.35984 | 20 | [1, 1]; 1.0 | prefix_success @11 (11); prefix_success @11 (11) | True / True |
| F10 | 10 / `d83236b92dfa355186fec83eb6e8e79bc6c807a3f7903d5db46bc4ea915ee775` | 209.76151 / 59.629162 / 168.63231 / 42.115173 / 79.436638 | 20 | [1, 1]; 1.0 | prefix_success @12 (12); prefix_success @12 (12) | True / True |
| F15 | 12 / `39d1545669ff2243bc652fcf5e41cf36123417b80281a8f8f621078665ce605a` | 223.06012 / 78.120209 / 26.000538 / 52.222473 / 179.79117 | 15 | [1, 1]; 1.0 | tail_success @47 (47); tail_success @42 (42) | False / False |
| F20 | 0 / `b5fef7bd506c86f8fb7a92488706962a250d79f1d94f21a8064e87cdc12ac501` | 202.57895 / 127.75393 / 195.15591 / 21.190178 / 20.628902 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @33 (33) | False / False |
| F25 | 1 / `4dba7a3ade7a1305b28918f74b9e793df6fc927fd31046f9e51001354465192f` | 276.61365 / 274.85834 / 198.22243 / 36.053272 / 20.158524 | 25 | [1, 1]; 1.0 | prefix_success @18 (18); prefix_success @18 (18) | True / True |
| MIN | 1 / `4dba7a3ade7a1305b28918f74b9e793df6fc927fd31046f9e51001354465192f` | 276.61365 / 274.85834 / 198.22243 / 36.053272 / 20.158524 | 25 | [1, 1]; 1.0 | prefix_success @18 (18); prefix_success @18 (18) | True / True |
| P0 | 1 / `4dba7a3ade7a1305b28918f74b9e793df6fc927fd31046f9e51001354465192f` | 276.61365 / 274.85834 / 198.22243 / 36.053272 / 20.158524 | 25 | [1, 1]; 1.0 | prefix_success @18 (18); prefix_success @18 (18) | True / True |
| O0 | 5 / `0f4bb86d18b7054c97f8051b14701c07599553fd0ed1d2411157c9f862225caa` | 231.10544 / 341.45789 / 44.076828 / 103.25876 / 20.612337 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| native | 0 / `b5fef7bd506c86f8fb7a92488706962a250d79f1d94f21a8064e87cdc12ac501` | 202.57895 / 127.75393 / 195.15591 / 21.190178 / 20.628902 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @33 (33) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / lewm / parent25 (WM-DIAG0-A2-v1:reacher:root-025)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `90b2b8420f1662410f6c8fb42c59929e9e8884fe255276f21565cce39da8145c`; accepted seal `87fb085fb4b00efeb06a2673e59e1ffe903686a50d9e89d8fc23e61a91671738`. F25/P0 indices 1/1; max cost bridge residual 3.05175781e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 14 / `482222faae42115ea827a42a65d1d1a931c9094be7d9d228e1883472a076df19` | 229.76363 / 122.68869 / 308.97235 / 287.48169 / 341.00781 | 10 | [1, 0]; 0.5 | tail_success @44 (44); failure @None (50) | False / False |
| F10 | 3 / `eaca49575a2f1e41d1e4b0ba654a954f3b362fb8f7099c97981eb2a1f9781fc8` | 283.49677 / 107.71898 / 117.00461 / 42.091568 / 11.304805 | 25 | [1, 1]; 1.0 | tail_success @27 (27); tail_success @27 (27) | False / False |
| F15 | 1 / `574e6a106cc83813c2c79c3d4ad57799171e1e1d67b104a580f0d840aa4cf2f5` | 271.70377 / 161.72102 / 48.47612 / 20.423683 / 11.205927 | 25 | [1, 1]; 1.0 | tail_success @27 (27); tail_success @29 (29) | False / False |
| F20 | 9 / `cec940a2716f470eb1936b95c0d4c68e74ac5868cab8fe9fd22f5b661bedab7d` | 277.87549 / 176.19156 / 64.830597 / 13.81032 / 31.617439 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `574e6a106cc83813c2c79c3d4ad57799171e1e1d67b104a580f0d840aa4cf2f5` | 271.70377 / 161.72102 / 48.47612 / 20.423683 / 11.205927 | 25 | [1, 1]; 1.0 | tail_success @27 (27); tail_success @29 (29) | False / False |
| MIN | 1 / `574e6a106cc83813c2c79c3d4ad57799171e1e1d67b104a580f0d840aa4cf2f5` | 271.70377 / 161.72102 / 48.47612 / 20.423683 / 11.205927 | 25 | [1, 1]; 1.0 | tail_success @27 (27); tail_success @29 (29) | False / False |
| P0 | 1 / `574e6a106cc83813c2c79c3d4ad57799171e1e1d67b104a580f0d840aa4cf2f5` | 271.70377 / 161.72102 / 48.47612 / 20.423683 / 11.205927 | 25 | [1, 1]; 1.0 | tail_success @27 (27); tail_success @29 (29) | False / False |
| O0 | 6 / `55bb23b8e1946f18bbed7f0d98f77ca199a85fda645b3b711ba857223f706ef4` | 267.3291 / 203.90245 / 213.07394 / 206.98622 / 11.386206 | 25 | [1, 1]; 1.0 | tail_success @26 (26); tail_success @27 (27) | False / False |
| native | 0 / `670f73d49db48201709602068aa34b241a15bd8756c849d662693a13d4aabbc1` | 262.20227 / 185.39568 / 109.18758 / 21.799694 / 11.589457 | 25 | [1, 1]; 1.0 | tail_success @26 (26); tail_success @35 (35) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / lewm / parent26 (WM-DIAG0-A2-v1:reacher:root-026)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `4e8fd87b75ca5d0cec3f965b04d6fa309eeeb00ca2bc98c5a766a5f63a7b928c`; accepted seal `36e23166714fe4a12b498a7061e5363ea4a5426d9d7269484e25424a9037d56b`. F25/P0 indices 1/1; max cost bridge residual 3.05175781e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 11 / `dea95c68b59e4b00a6cc34852463bd3c106ca82022b3a2e44082e20199a45b63` | 289.30658 / 303.97528 / 291.44171 / 130.88171 / 134.22603 | 20 | [1, 1]; 1.0 | prefix_success @18 (18); prefix_success @18 (18) | True / True |
| F10 | 13 / `5504fd946ad0da017e3e1246165f4b96e78df67717ea36c38ade553d16f0dd13` | 311.1713 / 189.62051 / 37.810585 / 169.09744 / 256.29126 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 13 / `5504fd946ad0da017e3e1246165f4b96e78df67717ea36c38ade553d16f0dd13` | 311.1713 / 189.62051 / 37.810585 / 169.09744 / 256.29126 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 8 / `4876eea3623a16d97721f4a40fd238a428faf6ae655d3c4a3a0a7a9982d85214` | 306.28418 / 310.56564 / 154.21091 / 45.141968 / 31.432623 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `ad70e310f2d5eb12fdd6d4c08bb1a15a40ddc7a562b6a7cb080cae9976c94f2f` | 301.55661 / 209.21243 / 166.54227 / 70.934898 / 30.758684 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 1 / `ad70e310f2d5eb12fdd6d4c08bb1a15a40ddc7a562b6a7cb080cae9976c94f2f` | 301.55661 / 209.21243 / 166.54227 / 70.934898 / 30.758684 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `ad70e310f2d5eb12fdd6d4c08bb1a15a40ddc7a562b6a7cb080cae9976c94f2f` | 301.55661 / 209.21243 / 166.54227 / 70.934898 / 30.758684 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 6 / `c01a4fa44423c7e7e1961223ec744a46745289498af9fa72b08b380f0b017830` | 303.4158 / 218.67297 / 44.54081 / 54.691799 / 31.430592 | 25 | [1, 1]; 1.0 | prefix_success @14 (14); prefix_success @14 (14) | True / True |
| native | 0 / `599871e2d8c51b58df8602680186c4170cfa4893101a79c34ea8d98dd471bf3a` | 307.00192 / 325.23529 / 302.73135 / 148.80859 / 31.554184 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / lewm / parent27 (WM-DIAG0-A2-v1:reacher:root-027)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `84402ff53fdb2987c340ad72ec8ec3223c3c215c2319abebafdbf0d706772d7c`; accepted seal `904cca4d2ba0d6501052c75dfa3da73c3654ea0c1bbe69ca80d6bd8f445a0afa`. F25/P0 indices 1/1; max cost bridge residual 1.52587891e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 15 / `f0cd93a5f1709a674086c479fe2ff093fa18b3ffceb04cbbd311cfa89f9290f8` | 177.17056 / 139.54443 / 297.20813 / 370.30957 / 462.56146 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 15 / `f0cd93a5f1709a674086c479fe2ff093fa18b3ffceb04cbbd311cfa89f9290f8` | 177.17056 / 139.54443 / 297.20813 / 370.30957 / 462.56146 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 11 / `4b9eea1cc8f581ef3675c651e375e8da9a9f492795ee7d667e1aba810a4d3eb7` | 303.08704 / 363.8374 / 227.99884 / 79.771759 / 97.689583 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 11 / `4b9eea1cc8f581ef3675c651e375e8da9a9f492795ee7d667e1aba810a4d3eb7` | 303.08704 / 363.8374 / 227.99884 / 79.771759 / 97.689583 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `7f7a78ed2d6267b1a4f96e321d45a9ce7b5e493bf1247d5414a2dbb6b4e5fa5d` | 341.57867 / 355.37341 / 235.20325 / 154.04858 / 22.77227 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @47 (47) | False / False |
| MIN | 1 / `7f7a78ed2d6267b1a4f96e321d45a9ce7b5e493bf1247d5414a2dbb6b4e5fa5d` | 341.57867 / 355.37341 / 235.20325 / 154.04858 / 22.77227 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @47 (47) | False / False |
| P0 | 1 / `7f7a78ed2d6267b1a4f96e321d45a9ce7b5e493bf1247d5414a2dbb6b4e5fa5d` | 341.57867 / 355.37341 / 235.20325 / 154.04858 / 22.77227 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @47 (47) | False / False |
| O0 | 5 / `33de9812ccc1cb591f12dec194b124cd9b2a8c841a87d9f63d0fc3c3d5a11c6f` | 195.12192 / 367.63535 / 256.99588 / 148.45477 / 22.909845 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| native | 0 / `2c6b1f6e9f6895aedb19e38610af5a4d053c256d919a195833c9b4fd4b13d39a` | 331.89911 / 390.4845 / 368.89893 / 234.395 / 23.123741 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @28 (28) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / lewm / parent28 (WM-DIAG0-A2-v1:reacher:root-028)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `3861946e480c84693f37eafb141900cda1e3015cdebcbd48df349b0eb3df8ef5`; accepted seal `d85323c2794e6cc0a758b1b2983168f9104c65c8e4458690d6b6a4f9802a4428`. F25/P0 indices 1/1; max cost bridge residual 3.05175781e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 10 / `e90db058535f54f28014ec66a76cf021809f305446cb3c0912f6b37534ad43be` | 78.213531 / 149.40727 / 35.163025 / 45.681423 / 41.726765 | 15 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| F10 | 1 / `a035351d6acdb93af7ed81109e4f04e2f3c3026c4d3223c82f4b6a1d3f88f3ab` | 128.22108 / 127.38333 / 50.66098 / 37.844948 / 27.231915 | 25 | [1, 0]; 0.5 | tail_success @50 (50); failure @None (50) | False / False |
| F15 | 10 / `e90db058535f54f28014ec66a76cf021809f305446cb3c0912f6b37534ad43be` | 78.213531 / 149.40727 / 35.163025 / 45.681423 / 41.726765 | 15 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| F20 | 2 / `50527ff6b03379ce66a2e6ebc738bf38861d188740fed46705bc2c2cbfe4d977` | 168.78333 / 169.83545 / 52.242516 / 31.737787 / 27.384014 | 25 | [1, 0]; 0.5 | tail_success @27 (27); failure @None (50) | False / False |
| F25 | 1 / `a035351d6acdb93af7ed81109e4f04e2f3c3026c4d3223c82f4b6a1d3f88f3ab` | 128.22108 / 127.38333 / 50.66098 / 37.844948 / 27.231915 | 25 | [1, 0]; 0.5 | tail_success @50 (50); failure @None (50) | False / False |
| MIN | 1 / `a035351d6acdb93af7ed81109e4f04e2f3c3026c4d3223c82f4b6a1d3f88f3ab` | 128.22108 / 127.38333 / 50.66098 / 37.844948 / 27.231915 | 25 | [1, 0]; 0.5 | tail_success @50 (50); failure @None (50) | False / False |
| P0 | 1 / `a035351d6acdb93af7ed81109e4f04e2f3c3026c4d3223c82f4b6a1d3f88f3ab` | 128.22108 / 127.38333 / 50.66098 / 37.844948 / 27.231915 | 25 | [1, 0]; 0.5 | tail_success @50 (50); failure @None (50) | False / False |
| O0 | 10 / `e90db058535f54f28014ec66a76cf021809f305446cb3c0912f6b37534ad43be` | 78.213531 / 149.40727 / 35.163025 / 45.681423 / 41.726765 | 15 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| native | 0 / `2209005d5a608d427d5795330260d9f8133522d7f19c5156ab2d3f4d90f5359a` | 144.12871 / 165.66193 / 52.80352 / 35.705185 / 27.375998 | 25 | [1, 0]; 0.5 | tail_success @27 (27); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / lewm / parent29 (WM-DIAG0-A2-v1:reacher:root-029)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `052f98b6f190e04d428fee785429590a1419b7fabbc40b3f310992085b986c5f`; accepted seal `eaa355d738ee96949007d88ab99c83407be9b9e14494e34f469b155a2b75928a`. F25/P0 indices 1/1; max cost bridge residual 3.05175781e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 14 / `c567fc6eb2da79287b93cc1f90583f1717f7e224e90a8c7c4d0db849550e76c0` | 160.3165 / 114.07982 / 42.558975 / 190.47508 / 358.99075 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 14 / `c567fc6eb2da79287b93cc1f90583f1717f7e224e90a8c7c4d0db849550e76c0` | 160.3165 / 114.07982 / 42.558975 / 190.47508 / 358.99075 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 14 / `c567fc6eb2da79287b93cc1f90583f1717f7e224e90a8c7c4d0db849550e76c0` | 160.3165 / 114.07982 / 42.558975 / 190.47508 / 358.99075 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 3 / `3fc043b9cbe5ca473a0e52459106653ea98fae0ea10f4532c1cc14d9624de656` | 163.67053 / 258.38925 / 125.04651 / 31.580456 / 20.44062 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| F25 | 1 / `b2b666025a3489a330bce45a13670bc49cf3b41642487b48b9240f7f8bf10367` | 231.2632 / 256.25195 / 210.71823 / 88.425964 / 20.237259 | 25 | [1, 0]; 0.5 | tail_success @27 (27); failure @None (50) | False / False |
| MIN | 1 / `b2b666025a3489a330bce45a13670bc49cf3b41642487b48b9240f7f8bf10367` | 231.2632 / 256.25195 / 210.71823 / 88.425964 / 20.237259 | 25 | [1, 0]; 0.5 | tail_success @27 (27); failure @None (50) | False / False |
| P0 | 1 / `b2b666025a3489a330bce45a13670bc49cf3b41642487b48b9240f7f8bf10367` | 231.2632 / 256.25195 / 210.71823 / 88.425964 / 20.237259 | 25 | [1, 0]; 0.5 | tail_success @27 (27); failure @None (50) | False / False |
| O0 | 4 / `7b818fecd302d5815df5cb09e84fe1312766ba2f1dbdf2a15b242ef6fdceb1ed` | 259.85727 / 333.56308 / 259.81314 / 77.566925 / 20.457506 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| native | 0 / `14e22ba21cd5d4adc1ec24b1578c0369d09440e6f9bd6ba140524d69e3901a5f` | 201.15298 / 222.96863 / 163.74866 / 49.452431 / 20.609219 | 25 | [1, 0]; 0.5 | tail_success @26 (26); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / lewm / parent30 (WM-DIAG0-A2-v1:reacher:root-030)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `eebd723f13229de8853565a3cc96dd9ee7660aa5559a0e90ece90817fa5e1082`; accepted seal `695b0065286255a5d5fbd8d15010e5d38ed4dc009da9b5380aaeea7447a53cd7`. F25/P0 indices 1/1; max cost bridge residual 3.05175781e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 6 / `c40174d4122f478549b54308a3c7283c4b62c70270750480a508a97080738052` | 101.9892 / 139.67932 / 144.09755 / 154.51256 / 28.657948 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| F10 | 12 / `cc29b5d7a69f82c82c75df56de9b7a858780782d35b321b20fb95f661f0da16c` | 190.8049 / 61.592598 / 43.776684 / 47.153866 / 197.40332 | 15 | [1, 1]; 1.0 | prefix_success @11 (11); prefix_success @11 (11) | True / True |
| F15 | 10 / `6020afaec83b765c0f6a20393a80f4d9f2d16439c0fc8e182fa4cbb65b3671f7` | 124.76683 / 98.797852 / 29.860167 / 32.006092 / 92.585854 | 15 | [1, 0]; 0.5 | tail_success @44 (44); failure @None (50) | False / False |
| F20 | 10 / `6020afaec83b765c0f6a20393a80f4d9f2d16439c0fc8e182fa4cbb65b3671f7` | 124.76683 / 98.797852 / 29.860167 / 32.006092 / 92.585854 | 15 | [1, 0]; 0.5 | tail_success @44 (44); failure @None (50) | False / False |
| F25 | 1 / `c20f3ef41f0a04b27dddcd1c3e83749643ea704ab57d24de795edc178031cbd0` | 289.39093 / 201.97449 / 145.18118 / 184.08864 / 27.896734 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @43 (43) | False / False |
| MIN | 1 / `c20f3ef41f0a04b27dddcd1c3e83749643ea704ab57d24de795edc178031cbd0` | 289.39093 / 201.97449 / 145.18118 / 184.08864 / 27.896734 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @43 (43) | False / False |
| P0 | 1 / `c20f3ef41f0a04b27dddcd1c3e83749643ea704ab57d24de795edc178031cbd0` | 289.39093 / 201.97449 / 145.18118 / 184.08864 / 27.896734 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @43 (43) | False / False |
| O0 | 2 / `7d649fdbae2fab2118a45a855da29ab3c00229065b23ebe3d277a48cf9646a5c` | 150.77261 / 79.078293 / 234.62239 / 65.323418 / 28.223385 | 25 | [1, 1]; 1.0 | prefix_success @9 (9); prefix_success @9 (9) | True / True |
| native | 0 / `09ea2e99c7beee919ab1c9391a150c086770ee9ba577c4451fe58b1daa460980` | 201.56522 / 146.01953 / 83.826027 / 64.858795 / 28.842522 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / lewm / parent31 (WM-DIAG0-A2-v1:reacher:root-031)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `80cc6b9e75d2d0eb7f25b7f5b38727b59a9fe7fd807743ba4fad3fd251bbc9d3`; accepted seal `91811cbe1b35e3218c7b037f867b7fc563ac7a833e7243b67ce27c3f2537c763`. F25/P0 indices 1/1; max cost bridge residual 3.05175781e-05.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 15 / `e2e6136384e2121b985ca4ca54942d9d04b809feef140d3be10a7cd6b3c31a10` | 278.21146 / 333.86584 / 308.58917 / 292.04626 / 473.15851 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 9 / `915f7564bef6446cb0308cf445a36abb20153334bcd0194ba28d2b64a1234e9d` | 337.01776 / 204.62413 / 149.2419 / 159.64627 / 55.66312 | 25 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @50 (50) | False / False |
| F15 | 6 / `8569d662548f58ad9a002abf1ca93157b09004888b61276d6e81ac2460ec2a5c` | 303.83716 / 216.84914 / 101.86218 / 45.483414 / 26.814884 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 4 / `ea6078f250ada0f7f7f2becda46dd7aa9fae0c6845e3818a826d3498d853d830` | 337.83417 / 239.89246 / 122.97148 / 29.61459 / 26.571629 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `3835ee97e675fd90565d3521311f7932427c97a4ec9604949db1012c62c942e9` | 322.18918 / 246.48967 / 180.35971 / 145.45984 / 26.045254 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 1 / `3835ee97e675fd90565d3521311f7932427c97a4ec9604949db1012c62c942e9` | 322.18918 / 246.48967 / 180.35971 / 145.45984 / 26.045254 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `3835ee97e675fd90565d3521311f7932427c97a4ec9604949db1012c62c942e9` | 322.18918 / 246.48967 / 180.35971 / 145.45984 / 26.045254 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 8 / `f32f883a713ec9ac8ceaa887cc29ba6c39e2eaf29f7a6819ab6bcb39168c53b9` | 318.51593 / 280.1698 / 145.84485 / 69.863144 / 26.933765 | 25 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @50 (50) | False / False |
| native | 0 / `ce23a9cae8945c95127c8bbccc0b36d652dd131eb90a28a56cb3d3bc7c8b1a09` | 330.2774 / 248.56094 / 109.76965 / 51.712059 / 27.137747 | 25 | [1, 0]; 0.5 | tail_success @48 (48); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / dinowm_noprop / parent0 (WM-DIAG0-A2-v1:reacher:root-000)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `e9b6673d8a9c8a0ef4146d59042cccc2cc558795c73b3c90af4fa6f49de17599`; accepted seal `dab51d11fcfa66270dcfdce84ed8e2adfe129618ec1186af7975c683aae1d5e5`. F25/P0 indices 1/1; max cost bridge residual 1.1920929e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 9 / `85ed1ac39ad609007d88ecb106bff9a5fe34cf2b25e51a532d58adf880bf4548` | 1.1573901 / 1.1514292 / 0.39769241 / 0.65669829 / 0.51442558 | 15 | [1, 1]; 1.0 | tail_success @31 (31); tail_success @39 (39) | False / False |
| F10 | 14 / `4b67fd0cd18b3f5429ecbdd249f4121b8231114d251168b7bb1f47bd584c2bde` | 1.2928523 / 0.98676169 / 0.70395809 / 1.0143443 / 1.3108491 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 9 / `85ed1ac39ad609007d88ecb106bff9a5fe34cf2b25e51a532d58adf880bf4548` | 1.1573901 / 1.1514292 / 0.39769241 / 0.65669829 / 0.51442558 | 15 | [1, 1]; 1.0 | tail_success @31 (31); tail_success @39 (39) | False / False |
| F20 | 12 / `367fb239c466a5a0fb5ea28efbcf6d19cf03fbdf1c1e6890130cb2678fc79150` | 1.1852951 / 1.166358 / 0.96870041 / 0.4966495 / 0.90875876 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `06af4c3ec71a2e3610f1419d670ea450b6218b9abdc4b97add8d5d423a43f053` | 1.3335791 / 1.5767301 / 1.3141896 / 1.0260235 / 0.37076357 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 1 / `06af4c3ec71a2e3610f1419d670ea450b6218b9abdc4b97add8d5d423a43f053` | 1.3335791 / 1.5767301 / 1.3141896 / 1.0260235 / 0.37076357 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `06af4c3ec71a2e3610f1419d670ea450b6218b9abdc4b97add8d5d423a43f053` | 1.3335791 / 1.5767301 / 1.3141896 / 1.0260235 / 0.37076357 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 8 / `f8d6e515f36474f722d0e125952ee703d5c2d1ab9d37b7e0298738a0768bb7c3` | 1.2953521 / 1.455516 / 1.2853289 / 0.97295231 / 0.37165195 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| native | 0 / `094fadf93a4fa93bde64b1c0a8e846ffee92e7d0008ff8c2ab79af20d99e0dd8` | 1.2846226 / 1.4555194 / 1.3380908 / 0.97740996 / 0.37251979 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / dinowm_noprop / parent1 (WM-DIAG0-A2-v1:reacher:root-001)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `eff6819a4646f8eaf99d0c1bb902c1e68b61aa1407be1de6259fb664fcfbad64`; accepted seal `8a155edb99930c1da52d7bfbb3846c6162d3f12b8da065b21e6d0f0294aae2e7`. F25/P0 indices 1/1; max cost bridge residual 2.38418579e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 15 / `c15e88ec3dae0fe1a33319efe0f38ff4025a37ed9ba4d884552695b55d111a36` | 0.63345999 / 0.8459599 / 1.0535061 / 1.4759099 / 1.867505 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 15 / `c15e88ec3dae0fe1a33319efe0f38ff4025a37ed9ba4d884552695b55d111a36` | 0.63345999 / 0.8459599 / 1.0535061 / 1.4759099 / 1.867505 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 14 / `cf5f184fd13e5bf7d4d1fa3bd9e22160a99131df0959dcea000b85b4ec8bd640` | 0.98378074 / 0.85488564 / 0.50591373 / 0.74056447 / 1.1516368 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 13 / `4cbb30612692c3eeb869264e43b1e264ba5748f15d20fa2ff71bb9887d4efc93` | 1.1217781 / 1.1596658 / 0.74112505 / 0.39527959 / 0.91515368 | 20 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |
| F25 | 1 / `19c7927bea850b74ffe03782ef510357781810cbb4075a8fc95441ddbe8a5900` | 1.0677276 / 1.1488235 / 0.90222126 / 0.59381104 / 0.38156912 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @26 (26) | False / False |
| MIN | 1 / `19c7927bea850b74ffe03782ef510357781810cbb4075a8fc95441ddbe8a5900` | 1.0677276 / 1.1488235 / 0.90222126 / 0.59381104 / 0.38156912 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @26 (26) | False / False |
| P0 | 1 / `19c7927bea850b74ffe03782ef510357781810cbb4075a8fc95441ddbe8a5900` | 1.0677276 / 1.1488235 / 0.90222126 / 0.59381104 / 0.38156912 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @26 (26) | False / False |
| O0 | 2 / `f4bbcfe093e538291448efd682fb84102b91c624ef7b32c2c97ff979b436b274` | 1.1859925 / 1.233891 / 1.3040437 / 1.2334388 / 0.38270396 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| native | 0 / `c87d395091df140e08ccb696f09f225ddb1d246912b5a6d9a11978d8ea62ad56` | 1.1421551 / 1.1245408 / 0.77495134 / 0.64673769 / 0.38456839 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / dinowm_noprop / parent2 (WM-DIAG0-A2-v1:reacher:root-002)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `632a470ffe8b212fcf61016dc92282b7c62cd5a2588cd5100cad56d2f98589f9`; accepted seal `12224316ae8fe7a1f2f8baab41311a6453ab3991a42ff447ce9a66cbd7e7e977`. F25/P0 indices 1/1; max cost bridge residual 1.1920929e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 14 / `a555c84bf1b3acc19f140b69935000a1352c326c1d36f4fccfd7191f194ffcd2` | 0.42364565 / 0.76418406 / 0.70903695 / 0.90963143 / 0.97692269 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 2 / `5172bb8c846475bb5e08a70a2a9a3b4edcd45c2cd7d481ac11d0955c6b1f0a56` | 0.50154769 / 0.45679313 / 0.41588438 / 0.51513851 / 0.35507533 | 25 | [1, 1]; 1.0 | prefix_success @12 (12); prefix_success @12 (12) | True / True |
| F15 | 2 / `5172bb8c846475bb5e08a70a2a9a3b4edcd45c2cd7d481ac11d0955c6b1f0a56` | 0.50154769 / 0.45679313 / 0.41588438 / 0.51513851 / 0.35507533 | 25 | [1, 1]; 1.0 | prefix_success @12 (12); prefix_success @12 (12) | True / True |
| F20 | 9 / `44b0761cfb1f04e5b840257bb6fc20fdb71feda4c0b5130d62477df5e56f6e90` | 0.46533379 / 0.52217573 / 0.51698667 / 0.4040994 / 0.47143856 | 20 | [1, 1]; 1.0 | prefix_success @20 (20); prefix_success @20 (20) | True / False |
| F25 | 1 / `ac8300005bc069e73e1225fe8b7e0da06e1bb8a6835b0a89f655bff95dbb278a` | 0.49787721 / 0.56728381 / 0.54708719 / 0.48650303 / 0.35417411 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 1 / `ac8300005bc069e73e1225fe8b7e0da06e1bb8a6835b0a89f655bff95dbb278a` | 0.49787721 / 0.56728381 / 0.54708719 / 0.48650303 / 0.35417411 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `ac8300005bc069e73e1225fe8b7e0da06e1bb8a6835b0a89f655bff95dbb278a` | 0.49787721 / 0.56728381 / 0.54708719 / 0.48650303 / 0.35417411 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 6 / `0c4a23b13decef3c58ca57ea85648712a4e860b5dca0647b3647daa470b715d9` | 0.49220878 / 0.52025598 / 0.6049664 / 0.46511742 / 0.35697022 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| native | 0 / `c7a6dd0905e39b0723d1d34e83cc1e025be5763dcf080e31ec294b192c73fcae` | 0.48992765 / 0.53928268 / 0.52789658 / 0.45543307 / 0.36693639 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / dinowm_noprop / parent3 (WM-DIAG0-A2-v1:reacher:root-003)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `9604b0b63d39fe85bdaa1fff2060a870089bc8c474f0717582d574e2a4c5cd84`; accepted seal `824cfe1fcb3e8c13c77ba4ccf2f6bdfaea2b79d4488102c9f5997db6c9027e19`. F25/P0 indices 1/1; max cost bridge residual 5.96046448e-08.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 7 / `f00bdf03458f3689eb4afe302a3cfdf2a4beaae5e1985ef5d3d1a28b9dddd943` | 0.49890292 / 0.56362331 / 0.41083407 / 0.51386243 / 0.36365047 | 25 | [1, 1]; 1.0 | prefix_success @10 (10); prefix_success @10 (10) | True / True |
| F10 | 2 / `d9aa35f795888edc686250538916cee468aa62d2109789bf3faa622a82a701bc` | 0.54124588 / 0.41784468 / 0.62544566 / 0.40987712 / 0.36283916 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 4 / `70b52d93cf033a8efce13e6f764dc12dd72af6b51741c7bfb32c6edbc3dfd1a8` | 0.60197908 / 0.59720159 / 0.3988663 / 0.43883613 / 0.3631497 | 25 | [1, 1]; 1.0 | prefix_success @10 (10); prefix_success @10 (10) | True / True |
| F20 | 0 / `2883993c1bd5d86fbbcd163d32cf078ca8a8876deb026081d17c1f9dfc5fc0a1` | 0.61014974 / 0.59766537 / 0.40685898 / 0.39956591 / 0.36417729 | 25 | [1, 1]; 1.0 | prefix_success @10 (10); prefix_success @10 (10) | True / True |
| F25 | 1 / `cd0e3aefc60afb938f348ecb02a13f5737a30970352f8477da18421f3924f6e2` | 0.78816366 / 1.0565392 / 0.83505279 / 0.5997389 / 0.36142325 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| MIN | 1 / `cd0e3aefc60afb938f348ecb02a13f5737a30970352f8477da18421f3924f6e2` | 0.78816366 / 1.0565392 / 0.83505279 / 0.5997389 / 0.36142325 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| P0 | 1 / `cd0e3aefc60afb938f348ecb02a13f5737a30970352f8477da18421f3924f6e2` | 0.78816366 / 1.0565392 / 0.83505279 / 0.5997389 / 0.36142325 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| O0 | 9 / `7e3e7c907d98c37e6b71467a7feb9959058ea61f4ad4c6c364130f3a38ee037f` | 0.70859152 / 0.83665127 / 0.65118855 / 0.50050497 / 0.49229503 | 25 | [1, 1]; 1.0 | prefix_success @18 (18); prefix_success @18 (18) | True / True |
| native | 0 / `2883993c1bd5d86fbbcd163d32cf078ca8a8876deb026081d17c1f9dfc5fc0a1` | 0.61014974 / 0.59766537 / 0.40685898 / 0.39956591 / 0.36417729 | 25 | [1, 1]; 1.0 | prefix_success @10 (10); prefix_success @10 (10) | True / True |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / dinowm_noprop / parent4 (WM-DIAG0-A2-v1:reacher:root-004)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `198112f4173b1f8599b263205b18b012498c367dcc4114b9e51344b33bc4493f`; accepted seal `dabd22d322e6f50b63b5845c3fbb1c98c93b8c53644ac6fb6ebacf038d99fd6b`. F25/P0 indices 1/1; max cost bridge residual 2.38418579e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 15 / `9e17e5f374b8a919bf541483f4554bfcd17d2bb61d1ef21feef58840413b48ca` | 0.5887329 / 0.72302347 / 1.1925961 / 1.4863863 / 1.9542463 | 5 | [1, 1]; 1.0 | prefix_success @10 (10); prefix_success @10 (10) | True / False |
| F10 | 15 / `9e17e5f374b8a919bf541483f4554bfcd17d2bb61d1ef21feef58840413b48ca` | 0.5887329 / 0.72302347 / 1.1925961 / 1.4863863 / 1.9542463 | 5 | [1, 1]; 1.0 | prefix_success @10 (10); prefix_success @10 (10) | True / False |
| F15 | 2 / `aeb81f39265a6af45f6136610b5f0c5a113903a99a7b95f44518841a722a805b` | 0.70251882 / 0.84172469 / 0.76629186 / 0.88741463 / 0.40124968 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @50 (50) | False / False |
| F20 | 8 / `19500d68bd30798392073ac0099c38117789fc309698422e070a181ccc174b3e` | 0.84205866 / 1.136072 / 1.0293074 / 0.81134093 / 0.40161544 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @49 (49) | False / False |
| F25 | 1 / `52bcf76d8ef40f65ecf7851177765258cbfb66fdb1d0edf338d4be5718c9d8ab` | 0.91435295 / 1.1280016 / 1.0748774 / 1.0354463 / 0.40111026 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @31 (31) | False / False |
| MIN | 1 / `52bcf76d8ef40f65ecf7851177765258cbfb66fdb1d0edf338d4be5718c9d8ab` | 0.91435295 / 1.1280016 / 1.0748774 / 1.0354463 / 0.40111026 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @31 (31) | False / False |
| P0 | 1 / `52bcf76d8ef40f65ecf7851177765258cbfb66fdb1d0edf338d4be5718c9d8ab` | 0.91435295 / 1.1280016 / 1.0748774 / 1.0354463 / 0.40111026 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @31 (31) | False / False |
| O0 | 10 / `cd5979e0a51be0401368dbe5663e0688e6b8506efed8a111f764af7fbdd3e8c7` | 0.83036852 / 1.1225421 / 0.81570977 / 0.91204089 / 0.52176905 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| native | 0 / `a3c66ecde9bf94964c82480e78d75b96c5afa9028c1cb370cc67ce9c0ff3c999` | 0.68006003 / 0.97827458 / 1.04237 / 0.96065861 / 0.402942 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / dinowm_noprop / parent5 (WM-DIAG0-A2-v1:reacher:root-005)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `813b29e22207eb66ec17e8f6606fbb507309f5e3d0b8cd97c94acb09c3617457`; accepted seal `62935aeb67e7a882158bae28f497544d3183fdef85e8e968a23fc37bfb09d662`. F25/P0 indices 1/1; max cost bridge residual 1.1920929e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 13 / `af9e8e4de0fa7988e098ffff2b157b6b18b68c03346b07e6a7a6cb5a4b4777f8` | 0.86861962 / 0.80444586 / 0.52238071 / 0.66008747 / 1.0220044 | 15 | [1, 1]; 1.0 | tail_success @35 (35); tail_success @38 (38) | False / False |
| F10 | 13 / `af9e8e4de0fa7988e098ffff2b157b6b18b68c03346b07e6a7a6cb5a4b4777f8` | 0.86861962 / 0.80444586 / 0.52238071 / 0.66008747 / 1.0220044 | 15 | [1, 1]; 1.0 | tail_success @35 (35); tail_success @38 (38) | False / False |
| F15 | 11 / `aa011e977a182ec6a7f392d38701bf722e3fdaa963b15ddaf5cd4496bcf551be` | 0.97174424 / 0.97373194 / 0.47565615 / 0.80797291 / 0.75358361 | 15 | [1, 1]; 1.0 | tail_success @47 (47); tail_success @49 (49) | False / False |
| F20 | 9 / `db8579321a631b08618cb97bcee889d5c439ec4961c689e644576a459df0b067` | 1.054799 / 1.1217061 / 0.79663199 / 0.44360569 / 0.53149688 | 20 | [1, 1]; 1.0 | prefix_success @20 (20); prefix_success @20 (20) | True / False |
| F25 | 1 / `754c7ee4419d22d1eb2fd253b63883767ed5d2ce58ded3cbadd119264a38aefe` | 1.0699545 / 1.1754957 / 1.0440228 / 0.75448501 / 0.4298448 | 25 | [1, 1]; 1.0 | tail_success @31 (31); tail_success @27 (27) | False / False |
| MIN | 1 / `754c7ee4419d22d1eb2fd253b63883767ed5d2ce58ded3cbadd119264a38aefe` | 1.0699545 / 1.1754957 / 1.0440228 / 0.75448501 / 0.4298448 | 25 | [1, 1]; 1.0 | tail_success @31 (31); tail_success @27 (27) | False / False |
| P0 | 1 / `754c7ee4419d22d1eb2fd253b63883767ed5d2ce58ded3cbadd119264a38aefe` | 1.0699545 / 1.1754957 / 1.0440228 / 0.75448501 / 0.4298448 | 25 | [1, 1]; 1.0 | tail_success @31 (31); tail_success @27 (27) | False / False |
| O0 | 7 / `1b53f7ca1a9d9123988431f5fda552ae9f110d94020489559add3ee0945c980f` | 1.016036 / 1.1885798 / 0.7667653 / 0.60789698 / 0.43212399 | 25 | [1, 1]; 1.0 | tail_success @26 (26); tail_success @26 (26) | False / False |
| native | 0 / `cb725daaefa92ab891d6f94449c7228654f703d0de6df08461cb9e6657084ccf` | 1.0481523 / 1.1503069 / 1.0420811 / 0.48264104 / 0.43292105 | 25 | [1, 1]; 1.0 | tail_success @43 (43); tail_success @50 (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / dinowm_noprop / parent6 (WM-DIAG0-A2-v1:reacher:root-006)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `8a44ed3a0ecb2b640b315d4abc0cb02d5dfb3ac5514cb6f39f49a58c8e530619`; accepted seal `e80e840b5c13f3984253526eef3606ab53500fd1930c475f30412f0d5628c6ea`. F25/P0 indices 1/1; max cost bridge residual 5.96046448e-08.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 7 / `d42ddfaf318667c47e6923feb52c15355b077046d5849d7e97ba4c12ea05f44b` | 0.64109433 / 0.82458234 / 0.78909665 / 0.41457939 / 0.35216939 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| F10 | 13 / `df369b58dabb145a89986fae75a5494a976c8bba9c9821c38aadbe9bec3bda5d` | 0.64957422 / 0.69714284 / 0.49794182 / 0.44118017 / 0.80608845 | 20 | [1, 0]; 0.5 | tail_success @33 (33); failure @None (50) | False / False |
| F15 | 13 / `df369b58dabb145a89986fae75a5494a976c8bba9c9821c38aadbe9bec3bda5d` | 0.64957422 / 0.69714284 / 0.49794182 / 0.44118017 / 0.80608845 | 20 | [1, 0]; 0.5 | tail_success @33 (33); failure @None (50) | False / False |
| F20 | 0 / `ec54cd9a6a732363d81bea3d647c3ef4ebf379c50582d2fb5c881b8ccad9c012` | 0.68620867 / 0.77772945 / 0.72666198 / 0.39320344 / 0.35251147 | 25 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / True |
| F25 | 1 / `0cded1483552ac4eccc8246c0672cb76eceedd04815d949a27f450555a266949` | 0.69766432 / 0.80066544 / 0.66176236 / 0.44062328 / 0.3507314 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| MIN | 1 / `0cded1483552ac4eccc8246c0672cb76eceedd04815d949a27f450555a266949` | 0.69766432 / 0.80066544 / 0.66176236 / 0.44062328 / 0.3507314 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| P0 | 1 / `0cded1483552ac4eccc8246c0672cb76eceedd04815d949a27f450555a266949` | 0.69766432 / 0.80066544 / 0.66176236 / 0.44062328 / 0.3507314 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| O0 | 1 / `0cded1483552ac4eccc8246c0672cb76eceedd04815d949a27f450555a266949` | 0.69766432 / 0.80066544 / 0.66176236 / 0.44062328 / 0.3507314 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| native | 0 / `ec54cd9a6a732363d81bea3d647c3ef4ebf379c50582d2fb5c881b8ccad9c012` | 0.68620867 / 0.77772945 / 0.72666198 / 0.39320344 / 0.35251147 | 25 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / True |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / dinowm_noprop / parent7 (WM-DIAG0-A2-v1:reacher:root-007)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `286c65760e14c3f68386a4740bbc988641662ebb6ff0c4e4869b2c2db2eaae7e`; accepted seal `e3b302d252f8f17d89796bc8ff68cb6a84457e80e98103c9e610545e6feb8a6f`. F25/P0 indices 1/1; max cost bridge residual 1.1920929e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 2 / `65ff407c1065a9949e2e114667011ec2e7ce84836825ad368fe71257e7ed8cb4` | 0.47368595 / 0.5402115 / 0.68608999 / 0.46908051 / 0.40339243 | 25 | [1, 1]; 1.0 | tail_success @31 (31); tail_success @50 (50) | False / False |
| F10 | 2 / `65ff407c1065a9949e2e114667011ec2e7ce84836825ad368fe71257e7ed8cb4` | 0.47368595 / 0.5402115 / 0.68608999 / 0.46908051 / 0.40339243 | 25 | [1, 1]; 1.0 | tail_success @31 (31); tail_success @50 (50) | False / False |
| F15 | 9 / `fb0b58798f8507fa4d5b68137f40696dc5e969ea6cb56b23323e9d3dd5974858` | 0.50067282 / 0.58897042 / 0.46439782 / 0.45451745 / 0.57144314 | 20 | [1, 1]; 1.0 | prefix_success @18 (18); prefix_success @18 (18) | True / True |
| F20 | 9 / `fb0b58798f8507fa4d5b68137f40696dc5e969ea6cb56b23323e9d3dd5974858` | 0.50067282 / 0.58897042 / 0.46439782 / 0.45451745 / 0.57144314 | 20 | [1, 1]; 1.0 | prefix_success @18 (18); prefix_success @18 (18) | True / True |
| F25 | 1 / `15f2f4c72cfe65b183d4f06c76b987d338e11c355eadf83293b53a237f310bf2` | 0.64712518 / 0.91194338 / 0.80065948 / 0.74482101 / 0.4033635 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| MIN | 1 / `15f2f4c72cfe65b183d4f06c76b987d338e11c355eadf83293b53a237f310bf2` | 0.64712518 / 0.91194338 / 0.80065948 / 0.74482101 / 0.4033635 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| P0 | 1 / `15f2f4c72cfe65b183d4f06c76b987d338e11c355eadf83293b53a237f310bf2` | 0.64712518 / 0.91194338 / 0.80065948 / 0.74482101 / 0.4033635 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| O0 | 1 / `15f2f4c72cfe65b183d4f06c76b987d338e11c355eadf83293b53a237f310bf2` | 0.64712518 / 0.91194338 / 0.80065948 / 0.74482101 / 0.4033635 | 25 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / True |
| native | 0 / `57a767fd85d3907330cda69af43f8c11f4f0b07eee56cea7ab328b58f591bbc7` | 0.63828218 / 0.89310867 / 0.73289126 / 0.72127777 / 0.40725386 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / dinowm_noprop / parent8 (WM-DIAG0-A2-v1:reacher:root-008)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `ac403d447b2b8e1ebc1bd4030b18cfc2cee17f22e5a41f666ea5619f55a384e9`; accepted seal `5919edc01e7d31be179a28b3e0d2632a7e4d64794370acfac8b5876820926e61`. F25/P0 indices 1/1; max cost bridge residual 2.38418579e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 2 / `48dbddbc270e2730a7044eeda14b1e7af78a3804075b6f1bfffcd99aaf3a27cc` | 0.6813944 / 0.42273501 / 0.81310618 / 0.61558211 / 0.38215607 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| F10 | 10 / `28c9b85435087c0ef7a89678f70c228c8d99f7da544541c21407be4fa96c43b2` | 0.72278583 / 0.38519198 / 0.83998066 / 0.77042884 / 0.47376308 | 10 | [1, 0]; 0.5 | tail_success @27 (27); failure @None (50) | False / False |
| F15 | 4 / `9e93f28649840aaace8766310fbe6a401313c45ec4594bd280e64abe8a7df173` | 0.81637865 / 0.81684661 / 0.6336534 / 0.73834032 / 0.38233161 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| F20 | 12 / `3c21aa1ffac851fc4d23546761fe7d15936f5b41c235cfe8477b7a21719a2c21` | 0.80513942 / 0.57236844 / 0.78931236 / 0.50838608 / 0.68362808 | 20 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @50 (50) | False / False |
| F25 | 1 / `d77654022b177a7555fa5b770c9e53f97a93f25ae4822cb0608389739851706d` | 0.69254899 / 0.42366961 / 0.86904156 / 0.72026443 / 0.38128704 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| MIN | 1 / `d77654022b177a7555fa5b770c9e53f97a93f25ae4822cb0608389739851706d` | 0.69254899 / 0.42366961 / 0.86904156 / 0.72026443 / 0.38128704 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| P0 | 1 / `d77654022b177a7555fa5b770c9e53f97a93f25ae4822cb0608389739851706d` | 0.69254899 / 0.42366961 / 0.86904156 / 0.72026443 / 0.38128704 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| O0 | 2 / `48dbddbc270e2730a7044eeda14b1e7af78a3804075b6f1bfffcd99aaf3a27cc` | 0.6813944 / 0.42273501 / 0.81310618 / 0.61558211 / 0.38215607 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| native | 0 / `7096b4f4dbcc41df603db170963d8b8455a9977403924f6e9263c7e617780cf1` | 0.72805721 / 0.38671347 / 0.7161507 / 0.58747137 / 0.38394436 | 25 | [1, 1]; 1.0 | prefix_success @10 (10); prefix_success @10 (10) | True / True |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / dinowm_noprop / parent9 (WM-DIAG0-A2-v1:reacher:root-009)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `b8a3ccf2e11ad121c67fe7e94c35d87160b7a8177858b26f443891d86408a8f2`; accepted seal `9c98c220b733aacfa60e80e036a58f0f44e6e191dd791cddb88dd9487e7c781a`. F25/P0 indices 1/1; max cost bridge residual 2.38418579e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 15 / `f1f49ff0b1d506298b8cd07833c9af76db92fd66d2eb82e079d8eebfb6dad0a0` | 1.1268516 / 0.58241999 / 1.5134314 / 1.9367381 / 1.9998382 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 15 / `f1f49ff0b1d506298b8cd07833c9af76db92fd66d2eb82e079d8eebfb6dad0a0` | 1.1268516 / 0.58241999 / 1.5134314 / 1.9367381 / 1.9998382 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 11 / `05841648415d320576fed433a3a6600a3c70871c38dfce31910957674a6e5a0b` | 1.3478075 / 1.3353664 / 0.75892043 / 0.44580993 / 0.75703871 | 20 | [1, 1]; 1.0 | tail_success @48 (48); tail_success @49 (49) | False / False |
| F20 | 3 / `2e6d34ad1fea4b7b2d56a7dc9fa6bd71a8382859c0306c5d1067c0798ad6244e` | 1.3131714 / 1.3166742 / 0.95765954 / 0.4321698 / 0.39779618 | 25 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |
| F25 | 1 / `dda729f76d5c5a94c94895a620e123a72eee7209ce7f06519cc5c03d5f7d1e7c` | 1.3339272 / 1.2890922 / 0.959059 / 0.80786437 / 0.39683113 | 25 | [1, 1]; 1.0 | tail_success @38 (38); tail_success @50 (50) | False / False |
| MIN | 1 / `dda729f76d5c5a94c94895a620e123a72eee7209ce7f06519cc5c03d5f7d1e7c` | 1.3339272 / 1.2890922 / 0.959059 / 0.80786437 / 0.39683113 | 25 | [1, 1]; 1.0 | tail_success @38 (38); tail_success @50 (50) | False / False |
| P0 | 1 / `dda729f76d5c5a94c94895a620e123a72eee7209ce7f06519cc5c03d5f7d1e7c` | 1.3339272 / 1.2890922 / 0.959059 / 0.80786437 / 0.39683113 | 25 | [1, 1]; 1.0 | tail_success @38 (38); tail_success @50 (50) | False / False |
| O0 | 3 / `2e6d34ad1fea4b7b2d56a7dc9fa6bd71a8382859c0306c5d1067c0798ad6244e` | 1.3131714 / 1.3166742 / 0.95765954 / 0.4321698 / 0.39779618 | 25 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |
| native | 0 / `cd7709df96a7ae1bb395d29f2199eab08e176288fa9152d2dcc60bdf30b6271e` | 1.3456746 / 1.3525678 / 1.0457212 / 0.52440822 / 0.39867586 | 25 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / dinowm_noprop / parent10 (WM-DIAG0-A2-v1:reacher:root-010)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `2c274ca14ccdd298258efc92731898e881d15330e83195f4ea5a96eccb597208`; accepted seal `3881d4f67185199b08c43f3807b271d22222355f9b142fe6dad620e4dc046820`. F25/P0 indices 1/1; max cost bridge residual 2.38418579e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 15 / `436ad72ddf42d5d420218f1369343c1c4b1bcc65fea4b71231199d0d12287ebc` | 0.46791348 / 1.0957612 / 1.6412232 / 1.746654 / 1.8618295 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 9 / `bdb7d170063d7f2d8d0ae2ef213c933dcfd22537ae2b24a3e5d98a83533a9895` | 0.68477929 / 0.75354987 / 0.63832355 / 0.37444332 / 0.46509874 | 20 | [1, 1]; 1.0 | tail_success @47 (47); tail_success @46 (46) | False / False |
| F15 | 4 / `5af298aec31a740a37f855cd3e18e16841091e776408649a3a9e12e83314f3ca` | 0.63049012 / 0.75591576 / 0.43272507 / 0.46304622 / 0.36028722 | 25 | [1, 1]; 1.0 | prefix_success @12 (12); prefix_success @12 (12) | True / True |
| F20 | 9 / `bdb7d170063d7f2d8d0ae2ef213c933dcfd22537ae2b24a3e5d98a83533a9895` | 0.68477929 / 0.75354987 / 0.63832355 / 0.37444332 / 0.46509874 | 20 | [1, 1]; 1.0 | tail_success @47 (47); tail_success @46 (46) | False / False |
| F25 | 1 / `0904f79ce1db0d9d695a52c20146731eb37f5197e2809883f919c6ba2469bc16` | 0.6824531 / 0.80741501 / 0.57955474 / 0.37939206 / 0.359548 | 25 | [1, 1]; 1.0 | tail_success @35 (35); tail_success @32 (32) | False / False |
| MIN | 1 / `0904f79ce1db0d9d695a52c20146731eb37f5197e2809883f919c6ba2469bc16` | 0.6824531 / 0.80741501 / 0.57955474 / 0.37939206 / 0.359548 | 25 | [1, 1]; 1.0 | tail_success @35 (35); tail_success @32 (32) | False / False |
| P0 | 1 / `0904f79ce1db0d9d695a52c20146731eb37f5197e2809883f919c6ba2469bc16` | 0.6824531 / 0.80741501 / 0.57955474 / 0.37939206 / 0.359548 | 25 | [1, 1]; 1.0 | tail_success @35 (35); tail_success @32 (32) | False / False |
| O0 | 4 / `5af298aec31a740a37f855cd3e18e16841091e776408649a3a9e12e83314f3ca` | 0.63049012 / 0.75591576 / 0.43272507 / 0.46304622 / 0.36028722 | 25 | [1, 1]; 1.0 | prefix_success @12 (12); prefix_success @12 (12) | True / True |
| native | 0 / `63ff65e81aa00ef4e63f765b0fec44e92feb9d89448f646ba36d546f1fbb6aa1` | 0.6777584 / 0.7610659 / 0.6042133 / 0.38950634 / 0.36179739 | 25 | [1, 0]; 0.5 | tail_success @42 (42); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / dinowm_noprop / parent11 (WM-DIAG0-A2-v1:reacher:root-011)

MIN-F25 +100.000 pp; MIN-P0 +100.000 pp; F25-P0 +0.000 pp. Source `386a5aed44e823817815ed1a8a6bf19fc7ee50177e981dbcc68da750cfdef4c1`; accepted seal `fb8870e836cc38b88992c2b62e2f43218e794c87f3b88a2f81e8bd03c549e22a`. F25/P0 indices 1/1; max cost bridge residual 1.1920929e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 11 / `2ab4a4ad926b6d2ff6562ec44871bc0c3f29bf9f9f2c7f1474376152b06949e3` | 0.36001045 / 0.50487477 / 0.38177592 / 0.4541721 / 0.71407431 | 5 | [1, 1]; 1.0 | prefix_success @3 (3); prefix_success @3 (3) | True / True |
| F10 | 11 / `2ab4a4ad926b6d2ff6562ec44871bc0c3f29bf9f9f2c7f1474376152b06949e3` | 0.36001045 / 0.50487477 / 0.38177592 / 0.4541721 / 0.71407431 | 5 | [1, 1]; 1.0 | prefix_success @3 (3); prefix_success @3 (3) | True / True |
| F15 | 11 / `2ab4a4ad926b6d2ff6562ec44871bc0c3f29bf9f9f2c7f1474376152b06949e3` | 0.36001045 / 0.50487477 / 0.38177592 / 0.4541721 / 0.71407431 | 5 | [1, 1]; 1.0 | prefix_success @3 (3); prefix_success @3 (3) | True / True |
| F20 | 2 / `2c96c949542474da108fad3e23ddcaed826a138bf9a21797934e78f607612dfb` | 0.37124917 / 0.66984594 / 0.70471287 / 0.45345831 / 0.37903729 | 5 | [1, 1]; 1.0 | prefix_success @4 (4); prefix_success @4 (4) | True / True |
| F25 | 1 / `ebd179bb5c26d369ee61e25bbe65faabcd5763214fb699f45855c246bf3b6658` | 0.39348045 / 0.67842919 / 0.62059283 / 0.55723292 / 0.37890106 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 11 / `2ab4a4ad926b6d2ff6562ec44871bc0c3f29bf9f9f2c7f1474376152b06949e3` | 0.36001045 / 0.50487477 / 0.38177592 / 0.4541721 / 0.71407431 | 5 | [1, 1]; 1.0 | prefix_success @3 (3); prefix_success @3 (3) | True / True |
| P0 | 1 / `ebd179bb5c26d369ee61e25bbe65faabcd5763214fb699f45855c246bf3b6658` | 0.39348045 / 0.67842919 / 0.62059283 / 0.55723292 / 0.37890106 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 10 / `8d2c4bcc4d4eb6b0906b63cddd950393c00bb9eb07967489650bb0d86d36f14b` | 0.38263765 / 0.63219988 / 0.51039249 / 0.6019882 / 0.60408843 | 5 | [1, 1]; 1.0 | prefix_success @4 (4); prefix_success @4 (4) | True / True |
| native | 0 / `7d29bd09ed350ec186bce6f5a1622997617f0871a4f00a2a432f8430274a935d` | 0.39622727 / 0.71758711 / 0.68924379 / 0.58249927 / 0.38114214 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @44 (44) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [11]; MIN selected candidate time ties [5].

### reacher / dinowm_noprop / parent12 (WM-DIAG0-A2-v1:reacher:root-012)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `596814b976b330931db15fc9482f5d8fd45f824019c9e42ef5dcfa0f5e98f58d`; accepted seal `6bd58424a03efbad52371a51452a81a7d34868f3e6d39adcc534ecf9ca2dd2b0`. F25/P0 indices 1/1; max cost bridge residual 1.1920929e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 14 / `a1235ed8e5e4057b0016a40433efaf0e6a0f02804bd0ed18f7bf37b60ac37a13` | 0.46939871 / 1.0268399 / 1.199751 / 1.226747 / 1.2903361 | 5 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @50 (50) | False / False |
| F10 | 1 / `55999a202ba6a4d7365f461b3eb78514f4f579b9e67e0b46a6fb6b18fdd941c4` | 0.51355708 / 0.52565503 / 0.66037714 / 0.48759767 / 0.37455079 | 25 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @39 (39) | False / False |
| F15 | 13 / `d3ee39e05c4fc51e70fd780c88d758bd7a13793c86d98b9afcb4bc9d1676250c` | 0.53315198 / 0.64295328 / 0.49427375 / 0.81097311 / 1.0598371 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 8 / `d75d358848bdc97925afff7f92351aab6c90e45d0824aa9544dd760a9dff0d6c` | 0.63251793 / 0.73823267 / 0.82127702 / 0.39040694 / 0.37541777 | 25 | [1, 1]; 1.0 | tail_success @49 (49); tail_success @39 (39) | False / False |
| F25 | 1 / `55999a202ba6a4d7365f461b3eb78514f4f579b9e67e0b46a6fb6b18fdd941c4` | 0.51355708 / 0.52565503 / 0.66037714 / 0.48759767 / 0.37455079 | 25 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @39 (39) | False / False |
| MIN | 1 / `55999a202ba6a4d7365f461b3eb78514f4f579b9e67e0b46a6fb6b18fdd941c4` | 0.51355708 / 0.52565503 / 0.66037714 / 0.48759767 / 0.37455079 | 25 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @39 (39) | False / False |
| P0 | 1 / `55999a202ba6a4d7365f461b3eb78514f4f579b9e67e0b46a6fb6b18fdd941c4` | 0.51355708 / 0.52565503 / 0.66037714 / 0.48759767 / 0.37455079 | 25 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @39 (39) | False / False |
| O0 | 12 / `5666af5c4edf759f5d3a3b4bb84612e83619b50ff7b4fe9936527afeb055e367` | 0.69528347 / 0.88626647 / 1.1330073 / 0.39984339 / 0.89031482 | 20 | [1, 1]; 1.0 | tail_success @29 (29); tail_success @26 (26) | False / False |
| native | 0 / `19500b83bc34ba815f437cac0e88f87bd1e7facf02935efc430346109587945b` | 0.58099306 / 0.76715255 / 0.83815587 / 0.56022191 / 0.38238579 | 25 | [1, 1]; 1.0 | tail_success @37 (37); tail_success @49 (49) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / dinowm_noprop / parent13 (WM-DIAG0-A2-v1:reacher:root-013)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `3e72a9d6455652f9d0beabfcea02feebcc41fd35217e02ae59404a1535ca4568`; accepted seal `6aaf941d94dbe76aff8a8c820c1b4d16cdf1e5611a7993e3f26d3a19402fca3c`. F25/P0 indices 1/1; max cost bridge residual 1.1920929e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 3 / `925ec35793db02060eacf0f4290bfc21a7540e7b8540ac7dcb3b664663126c33` | 0.34293482 / 0.3665131 / 0.35968691 / 0.38585812 / 0.34702381 | 5 | [0, 1]; 0.5 | failure @None (50); tail_success @48 (48) | False / False |
| F10 | 11 / `880f335d78d55601e5c5e39c6c169473cbda6c56617f00becba06ac9644dc8f4` | 0.46305147 / 0.34165791 / 0.41262531 / 0.59045345 / 0.59768122 | 10 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @42 (42) | False / False |
| F15 | 8 / `9751055290be35782465817a55616c230a70fe08cd34c3705d72f167cba6ac74` | 0.408456 / 0.35661075 / 0.35628361 / 0.42183158 / 0.34745023 | 25 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @48 (48) | False / False |
| F20 | 3 / `925ec35793db02060eacf0f4290bfc21a7540e7b8540ac7dcb3b664663126c33` | 0.34293482 / 0.3665131 / 0.35968691 / 0.38585812 / 0.34702381 | 5 | [0, 1]; 0.5 | failure @None (50); tail_success @48 (48) | False / False |
| F25 | 1 / `0aea4c1d920877b783852ac29cdb906aca428f2412330b102144964c0288a709` | 0.37730628 / 0.40886658 / 0.37493867 / 0.40437609 / 0.34685782 | 25 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @50 (50) | False / False |
| MIN | 11 / `880f335d78d55601e5c5e39c6c169473cbda6c56617f00becba06ac9644dc8f4` | 0.46305147 / 0.34165791 / 0.41262531 / 0.59045345 / 0.59768122 | 10 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @42 (42) | False / False |
| P0 | 1 / `0aea4c1d920877b783852ac29cdb906aca428f2412330b102144964c0288a709` | 0.37730628 / 0.40886658 / 0.37493867 / 0.40437609 / 0.34685782 | 25 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @50 (50) | False / False |
| O0 | 12 / `1afec3b2fbce5b097afececfc3526615154cae605dcd922ffc32dee58c805472` | 0.51843119 / 0.55961424 / 0.49705568 / 0.6426959 / 0.6798895 | 15 | [1, 1]; 1.0 | prefix_success @23 (23); prefix_success @23 (23) | True / False |
| native | 0 / `f2a497cd8628a13bb7089c61a21eeccbdf92d151642c196b40f00d8f10b47157` | 0.37589297 / 0.39148968 / 0.3726396 / 0.39370292 / 0.34704041 | 25 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @48 (48) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [11]; MIN selected candidate time ties [10].

### reacher / dinowm_noprop / parent14 (WM-DIAG0-A2-v1:reacher:root-014)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `2dbeefdadeb9d5b76442fe66d2ec2c975eb814d90b09d977bfffdfa076e32ee7`; accepted seal `43c6bbda7a6e773be68136b908b38cba0d4dc574eb801a660122041c9ffefaf2`. F25/P0 indices 1/1; max cost bridge residual 1.1920929e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 14 / `0fd602197925ca1f43c82e8dedc8982fb3d45b8183490e96d2b4e167f873c6e0` | 0.39039758 / 0.68985641 / 0.7534638 / 1.0462112 / 1.0362167 | 5 | [1, 1]; 1.0 | prefix_success @4 (4); prefix_success @4 (4) | True / True |
| F10 | 2 / `1b8de3944a82d6003257d474a043a0f86c3cde27bd827abbd2a1ecfd0babc298` | 0.55480486 / 0.54363835 / 0.56751704 / 0.49063131 / 0.46346074 | 25 | [1, 1]; 1.0 | tail_success @26 (26); tail_success @30 (30) | False / False |
| F15 | 11 / `6256deb567fcf756a7afb94ec66dc03cd291257f74e2a0a658f51995179e7192` | 0.42009923 / 0.68088859 / 0.56335789 / 0.60584038 / 0.69760239 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 6 / `635d37802fe8256d331f764070ef71176155c311dcfda890ff45c0b32d07ba82` | 0.54619086 / 0.62014753 / 0.67469782 / 0.47306076 / 0.46516076 | 25 | [1, 1]; 1.0 | prefix_success @20 (20); prefix_success @20 (20) | True / True |
| F25 | 1 / `c4a36d6ca31aebef51c5f8a3ff38cd2f15018d5759436058a176974fc8346c67` | 0.56907791 / 0.5751912 / 0.60039198 / 0.47463065 / 0.4623563 | 25 | [1, 1]; 1.0 | prefix_success @20 (20); prefix_success @20 (20) | True / True |
| MIN | 14 / `0fd602197925ca1f43c82e8dedc8982fb3d45b8183490e96d2b4e167f873c6e0` | 0.39039758 / 0.68985641 / 0.7534638 / 1.0462112 / 1.0362167 | 5 | [1, 1]; 1.0 | prefix_success @4 (4); prefix_success @4 (4) | True / True |
| P0 | 1 / `c4a36d6ca31aebef51c5f8a3ff38cd2f15018d5759436058a176974fc8346c67` | 0.56907791 / 0.5751912 / 0.60039198 / 0.47463065 / 0.4623563 | 25 | [1, 1]; 1.0 | prefix_success @20 (20); prefix_success @20 (20) | True / True |
| O0 | 5 / `85ed25d52047a06a2016c096bbcaee99cce370233f003349df09095e45f5d6e1` | 0.61681765 / 0.64269036 / 0.62667489 / 0.5440082 / 0.46515831 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| native | 0 / `f239127827c303817d1826dd27602b4b1010b1e85c7d027b89ca2e0ca199558a` | 0.54590374 / 0.55100828 / 0.60083526 / 0.53320616 / 0.47546738 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [14]; MIN selected candidate time ties [5].

### reacher / dinowm_noprop / parent15 (WM-DIAG0-A2-v1:reacher:root-015)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `84b3a8cc1b8a0fd6d333301e09528f9a32db721f39c0c737c782c193d20e4fc3`; accepted seal `c9f908d6d72df7a6d2d852c62d306a6f5f89aef6bb925c9bacd6ae7a42dfcd7b`. F25/P0 indices 1/1; max cost bridge residual 2.38418579e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 3 / `6f9da9916723ad62966ad3a50f698ac4417fcd1d0b03bc95a584fc4ea3581772` | 0.41112328 / 0.69219708 / 0.85604978 / 0.73267162 / 0.4001784 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 10 / `05aeccbfdde78400f440fe2ef93b8c0d411438588e2c483258a086e512db6076` | 0.52585793 / 0.43864933 / 0.47283041 / 0.79753125 / 0.64363462 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 0 / `dbba2c9f15b943771402b1e162a490e9c5ed6c08f00301b7f378b5aa05118c26` | 0.50890046 / 0.52632362 / 0.41130856 / 0.65461046 / 0.40784419 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| F20 | 4 / `e66439f16a0c1d56b15647a7d929f5319077d89c6faae0d517ea5a8e459a89be` | 0.52132285 / 0.71465546 / 0.48185995 / 0.4060398 / 0.40019819 | 25 | [1, 1]; 1.0 | tail_success @27 (27); tail_success @26 (26) | False / False |
| F25 | 1 / `59573f75f22a1a4b5e8182672dd8275b5ba435449e3060c46e2b97d77c7279f7` | 0.54909003 / 0.71594208 / 0.71324801 / 0.51912194 / 0.40002632 | 25 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |
| MIN | 1 / `59573f75f22a1a4b5e8182672dd8275b5ba435449e3060c46e2b97d77c7279f7` | 0.54909003 / 0.71594208 / 0.71324801 / 0.51912194 / 0.40002632 | 25 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |
| P0 | 1 / `59573f75f22a1a4b5e8182672dd8275b5ba435449e3060c46e2b97d77c7279f7` | 0.54909003 / 0.71594208 / 0.71324801 / 0.51912194 / 0.40002632 | 25 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |
| O0 | 7 / `cba0058087dd61ad4e13084c74670efc247d38680e51a827410bb2c885839314` | 0.50286239 / 0.60515606 / 0.41404554 / 0.7302047 / 0.40093422 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| native | 0 / `dbba2c9f15b943771402b1e162a490e9c5ed6c08f00301b7f378b5aa05118c26` | 0.50890046 / 0.52632362 / 0.41130856 / 0.65461046 / 0.40784419 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / dinowm_noprop / parent16 (WM-DIAG0-A2-v1:reacher:root-016)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `53e4f081a4da0efc00c0394a88eae507c0072d5cb16bc7049ca7e0f1c54cd712`; accepted seal `9037c24411e96c600a5d64b693b63e19cd4da90d5327dcf1bf9f51cedd708bf7`. F25/P0 indices 1/1; max cost bridge residual 1.1920929e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 7 / `4b23518482eb15f24eabb2a6e6616c9d928ccf326649a3b449c9cc57b92236ce` | 0.5509963 / 0.62947756 / 0.80707484 / 0.65421689 / 0.35526705 | 25 | [1, 1]; 1.0 | tail_success @27 (27); tail_success @49 (49) | False / False |
| F10 | 3 / `c1ae703d2cd5a6363ec210b827fd57cff5d72270b42f59911e2304b4a0932049` | 0.65923339 / 0.55526924 / 0.67782092 / 0.51748008 / 0.35432783 | 25 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / True |
| F15 | 2 / `8ad5f4762dc0a07d24ac87d0935050dc6efa50682ead351720fa4263ddcd0efe` | 0.75262833 / 0.64944434 / 0.58371633 / 0.61497098 / 0.35413051 | 25 | [1, 0]; 0.5 | tail_success @30 (30); failure @None (50) | False / False |
| F20 | 6 / `93df0c4ed0dcb39361864fb9ab7154145c0fe9693df7dc411d9c0b2ce6b3565e` | 0.72014409 / 0.73266411 / 0.64153749 / 0.35545889 / 0.3549597 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @38 (38) | False / False |
| F25 | 1 / `8f854a1763acb90b300e0846298e9ee881bbacc2e2db2f61ea57942db158d359` | 0.66167736 / 0.69348699 / 0.69464219 / 0.37849858 / 0.35301861 | 25 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |
| MIN | 1 / `8f854a1763acb90b300e0846298e9ee881bbacc2e2db2f61ea57942db158d359` | 0.66167736 / 0.69348699 / 0.69464219 / 0.37849858 / 0.35301861 | 25 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |
| P0 | 1 / `8f854a1763acb90b300e0846298e9ee881bbacc2e2db2f61ea57942db158d359` | 0.66167736 / 0.69348699 / 0.69464219 / 0.37849858 / 0.35301861 | 25 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |
| O0 | 3 / `c1ae703d2cd5a6363ec210b827fd57cff5d72270b42f59911e2304b4a0932049` | 0.65923339 / 0.55526924 / 0.67782092 / 0.51748008 / 0.35432783 | 25 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / True |
| native | 0 / `8bbe9edc0072786b439427f93de7c14666e933c262ef734a6c32b1cba5afd4c6` | 0.70093274 / 0.71290731 / 0.72632515 / 0.3906267 / 0.36936155 | 25 | [1, 1]; 1.0 | tail_success @30 (30); tail_success @47 (47) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / dinowm_noprop / parent17 (WM-DIAG0-A2-v1:reacher:root-017)

MIN-F25 -50.000 pp; MIN-P0 -50.000 pp; F25-P0 +0.000 pp. Source `0b2da43a90e8ea47e26ff7190d2652b84ffea2f79e51b5d912c48ef9c9550b36`; accepted seal `ce353defdd2339a45805ff8114e549d6695ea00171ef19318c30835e29f5db8c`. F25/P0 indices 1/1; max cost bridge residual 1.1920929e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 15 / `b5c983fb71ffa515431a5730bfd05908e6a866e96b8f36f01f3b22dfcc7daf68` | 0.39628807 / 0.94035858 / 1.3884642 / 1.7325025 / 1.8364009 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 14 / `c0ad2872d72c0395017c60218d65e02ecd2234b118306ca1214bb4a68faabdde` | 0.65176892 / 0.50070125 / 0.5388515 / 0.9271208 / 1.0746806 | 10 | [1, 1]; 1.0 | prefix_success @16 (16); prefix_success @16 (16) | True / False |
| F15 | 14 / `c0ad2872d72c0395017c60218d65e02ecd2234b118306ca1214bb4a68faabdde` | 0.65176892 / 0.50070125 / 0.5388515 / 0.9271208 / 1.0746806 | 10 | [1, 1]; 1.0 | prefix_success @16 (16); prefix_success @16 (16) | True / False |
| F20 | 11 / `db347387027c7467eaba60a2ea9b3226aff55f722c6f40f620031f278365e449` | 0.72317725 / 0.94673407 / 0.75764006 / 0.50498915 / 0.74165082 | 20 | [1, 1]; 1.0 | tail_success @46 (46); tail_success @50 (50) | False / False |
| F25 | 1 / `10ccf9d608ff823b280bd1e42325d938c2c4ed138ee62b30ab0fd7bba6e8a764` | 0.76644248 / 1.1329948 / 0.94252634 / 0.59163988 / 0.43342912 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @29 (29) | False / False |
| MIN | 15 / `b5c983fb71ffa515431a5730bfd05908e6a866e96b8f36f01f3b22dfcc7daf68` | 0.39628807 / 0.94035858 / 1.3884642 / 1.7325025 / 1.8364009 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `10ccf9d608ff823b280bd1e42325d938c2c4ed138ee62b30ab0fd7bba6e8a764` | 0.76644248 / 1.1329948 / 0.94252634 / 0.59163988 / 0.43342912 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @29 (29) | False / False |
| O0 | 14 / `c0ad2872d72c0395017c60218d65e02ecd2234b118306ca1214bb4a68faabdde` | 0.65176892 / 0.50070125 / 0.5388515 / 0.9271208 / 1.0746806 | 10 | [1, 1]; 1.0 | prefix_success @16 (16); prefix_success @16 (16) | True / False |
| native | 0 / `9149a77426031fe56afb70ca09fbc685cd5cd3833cec3a1609e8e93d6bb462ad` | 0.88835478 / 1.1564524 / 1.1527479 / 0.97317213 / 0.43739548 | 25 | [1, 1]; 1.0 | tail_success @27 (27); tail_success @41 (41) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [15]; MIN selected candidate time ties [5].

### reacher / dinowm_noprop / parent18 (WM-DIAG0-A2-v1:reacher:root-018)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `7a294e161ef521e746de75fb25c84f68b4e60be12dddef4027062b0514d5dd77`; accepted seal `ac95928488906a5ebc5c28cebae205dc7835c3484a3a7ae4c2592fad721a0583`. F25/P0 indices 1/1; max cost bridge residual 2.38418579e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 3 / `daaac2bc699b7e431dfbfb82e9ab5cb996bcdd4a6f40685562bb168272f1becf` | 1.1313578 / 1.1440835 / 0.70507514 / 0.67792088 / 0.33994162 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| F10 | 11 / `65760b5c6f9c7fa730964770ed8d90322229086c80b8919b503cc4a5477f46ae` | 1.2143404 / 1.0131963 / 0.65635663 / 0.50831473 / 0.68733203 | 20 | [1, 1]; 1.0 | tail_success @49 (49); tail_success @47 (47) | False / False |
| F15 | 11 / `65760b5c6f9c7fa730964770ed8d90322229086c80b8919b503cc4a5477f46ae` | 1.2143404 / 1.0131963 / 0.65635663 / 0.50831473 / 0.68733203 | 20 | [1, 1]; 1.0 | tail_success @49 (49); tail_success @47 (47) | False / False |
| F20 | 9 / `d6267484e133d9539d7ce6874d22ee401bd3541b6281a6e5ee553292520d6071` | 1.1476458 / 1.0517579 / 0.78411466 / 0.43598485 / 0.48140499 | 20 | [1, 1]; 1.0 | prefix_success @17 (17); prefix_success @17 (17) | True / True |
| F25 | 1 / `242f410d4ecd6175a4fcf9e58365bd12dc6e942a9cb79a99c55ac2a423d03e18` | 1.2543484 / 1.1599059 / 0.97885287 / 0.67414379 / 0.3391566 | 25 | [1, 1]; 1.0 | tail_success @31 (31); tail_success @50 (50) | False / False |
| MIN | 1 / `242f410d4ecd6175a4fcf9e58365bd12dc6e942a9cb79a99c55ac2a423d03e18` | 1.2543484 / 1.1599059 / 0.97885287 / 0.67414379 / 0.3391566 | 25 | [1, 1]; 1.0 | tail_success @31 (31); tail_success @50 (50) | False / False |
| P0 | 1 / `242f410d4ecd6175a4fcf9e58365bd12dc6e942a9cb79a99c55ac2a423d03e18` | 1.2543484 / 1.1599059 / 0.97885287 / 0.67414379 / 0.3391566 | 25 | [1, 1]; 1.0 | tail_success @31 (31); tail_success @50 (50) | False / False |
| O0 | 6 / `22a16b0e4f7b58be9336bafdf3263c1f973ad5004de9f21f4544cb3bd91467be` | 1.3204472 / 1.2564616 / 1.0172687 / 0.76249105 / 0.34086797 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| native | 0 / `09b4462603db85af1bb21719580b8b4aa476e03e0fbd02167b7176181fc39db6` | 1.2564578 / 1.1322564 / 0.80530852 / 0.56821316 / 0.34981203 | 25 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @49 (49) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / dinowm_noprop / parent19 (WM-DIAG0-A2-v1:reacher:root-019)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `4f102d3d48295e20864249ee0f7dbe773a45c0c78189e4d53f7be7e25817258e`; accepted seal `0b2091fa19274b027e5f01410806183a86eee86ca15e1507a78f40d513f008e8`. F25/P0 indices 1/1; max cost bridge residual 1.1920929e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 14 / `81d8ad7bed37992c1d0dfd260939e443c7e489ba4fdba5560f971cb8d56a4df3` | 0.58302647 / 0.60695171 / 0.64873582 / 1.0546478 / 1.0606295 | 5 | [1, 1]; 1.0 | tail_success @49 (49); tail_success @50 (50) | False / False |
| F10 | 14 / `81d8ad7bed37992c1d0dfd260939e443c7e489ba4fdba5560f971cb8d56a4df3` | 0.58302647 / 0.60695171 / 0.64873582 / 1.0546478 / 1.0606295 | 5 | [1, 1]; 1.0 | tail_success @49 (49); tail_success @50 (50) | False / False |
| F15 | 4 / `6ba5152fce4fe6435bb3e70964daddad9a2b55a814948bc7596e9fcce7cfc899` | 0.70339704 / 0.62613803 / 0.40996844 / 0.39657375 / 0.37408403 | 25 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @39 (39) | False / False |
| F20 | 4 / `6ba5152fce4fe6435bb3e70964daddad9a2b55a814948bc7596e9fcce7cfc899` | 0.70339704 / 0.62613803 / 0.40996844 / 0.39657375 / 0.37408403 | 25 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @39 (39) | False / False |
| F25 | 1 / `b8671eb50a27323f2b825e095137dba95e048768182bc053a8006eb6f2d0c582` | 0.7668457 / 0.8991667 / 0.56405622 / 0.40460697 / 0.3729988 | 25 | [1, 0]; 0.5 | tail_success @50 (50); failure @None (50) | False / False |
| MIN | 1 / `b8671eb50a27323f2b825e095137dba95e048768182bc053a8006eb6f2d0c582` | 0.7668457 / 0.8991667 / 0.56405622 / 0.40460697 / 0.3729988 | 25 | [1, 0]; 0.5 | tail_success @50 (50); failure @None (50) | False / False |
| P0 | 1 / `b8671eb50a27323f2b825e095137dba95e048768182bc053a8006eb6f2d0c582` | 0.7668457 / 0.8991667 / 0.56405622 / 0.40460697 / 0.3729988 | 25 | [1, 0]; 0.5 | tail_success @50 (50); failure @None (50) | False / False |
| O0 | 12 / `a6c5ab82cf001859dd439e22298c7c4e40f157a5b32e6a6fd9aa2ed820844f13` | 0.7943933 / 0.86478764 / 0.62760609 / 0.6135754 / 0.70157683 | 20 | [1, 0]; 0.5 | tail_success @37 (37); failure @None (50) | False / False |
| native | 0 / `a17c4b43f49bfc22417159172f45356ee59adf1c856251e845e81543b555394c` | 0.77231419 / 0.8050707 / 0.55081338 / 0.42245835 / 0.38150769 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @48 (48) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / dinowm_noprop / parent20 (WM-DIAG0-A2-v1:reacher:root-020)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `75e59cb6f28a03fbceb8ad9d5c3a46a8263625175ee3e2337d1b284b6ca916bc`; accepted seal `4984f25cfc0c6af36dbc2d2d4ca39feb469a0df433c6015bee697ca2df818372`. F25/P0 indices 1/1; max cost bridge residual 2.38418579e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 4 / `6188aa282b253f6720ad7dd7f31b3929ec11f12a034388a7e18f20fa6b2c2c2f` | 1.1562924 / 1.0426561 / 0.76683599 / 0.61704552 / 0.38527367 | 25 | [1, 1]; 1.0 | tail_success @42 (42); tail_success @27 (27) | False / False |
| F10 | 2 / `450510a4a9bc94da2b105a3b39d4d22a327a284444594c67d844832f5f7ad4b5` | 1.1745434 / 0.99286067 / 0.61137342 / 0.40488127 / 0.38464767 | 25 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @45 (45) | False / False |
| F15 | 2 / `450510a4a9bc94da2b105a3b39d4d22a327a284444594c67d844832f5f7ad4b5` | 1.1745434 / 0.99286067 / 0.61137342 / 0.40488127 / 0.38464767 | 25 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @45 (45) | False / False |
| F20 | 2 / `450510a4a9bc94da2b105a3b39d4d22a327a284444594c67d844832f5f7ad4b5` | 1.1745434 / 0.99286067 / 0.61137342 / 0.40488127 / 0.38464767 | 25 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @45 (45) | False / False |
| F25 | 1 / `b22fcd164a8eb5690872301986c7bb6a25b0d3141ccf59d7ff34672a503b6fd6` | 1.339083 / 1.5026262 / 1.1850197 / 0.51912516 / 0.38457134 | 25 | [1, 1]; 1.0 | tail_success @40 (40); tail_success @33 (33) | False / False |
| MIN | 1 / `b22fcd164a8eb5690872301986c7bb6a25b0d3141ccf59d7ff34672a503b6fd6` | 1.339083 / 1.5026262 / 1.1850197 / 0.51912516 / 0.38457134 | 25 | [1, 1]; 1.0 | tail_success @40 (40); tail_success @33 (33) | False / False |
| P0 | 1 / `b22fcd164a8eb5690872301986c7bb6a25b0d3141ccf59d7ff34672a503b6fd6` | 1.339083 / 1.5026262 / 1.1850197 / 0.51912516 / 0.38457134 | 25 | [1, 1]; 1.0 | tail_success @40 (40); tail_success @33 (33) | False / False |
| O0 | 3 / `4d340bc02fbe576bca68257f2bb5f8e49eafcd500c49a01f11f3e0653e0683e7` | 1.3119044 / 1.4606327 / 1.1608179 / 0.53859681 / 0.38512874 | 25 | [1, 1]; 1.0 | tail_success @45 (45); tail_success @28 (28) | False / False |
| native | 0 / `351f2491a67f837cbecbb12a1ea3d66ebbd2c3584fceb2c9b4633681fa895551` | 1.3203927 / 1.5340654 / 1.136812 / 0.68526691 / 0.3866224 | 25 | [1, 1]; 1.0 | tail_success @40 (40); tail_success @28 (28) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / dinowm_noprop / parent21 (WM-DIAG0-A2-v1:reacher:root-021)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `3bf2666e9ffc9751e1ffd6cbae01980aeca430839edaecf8454ef8a5e3709ced`; accepted seal `ba934acceb0976db4f9705a45edeb380779f9d4d1700f2caf494f3e0662789d6`. F25/P0 indices 1/1; max cost bridge residual 1.78813934e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 9 / `93ae88d2f6e47328f5db0a2aa4b46607eae5a3f966b7f74aacd0ac2af0caa0a6` | 0.66962123 / 0.83232754 / 0.83771056 / 0.49844635 / 0.54820657 | 20 | [1, 0]; 0.5 | tail_success @49 (49); failure @None (50) | False / False |
| F10 | 14 / `9e239e10008c3ea976b9a58d32f6c778c613d5e83660530bfc97181c5317e05b` | 0.68371981 / 0.61653453 / 0.54385227 / 0.92213058 / 1.2899107 | 15 | [1, 1]; 1.0 | prefix_success @16 (16); prefix_success @16 (16) | True / False |
| F15 | 2 / `56601fa6d6e439d5a81c6ffaf332eb3d1740d992845cd7de6aa7b77a72ad576f` | 0.74943459 / 0.86938071 / 0.46055135 / 0.74643975 / 0.39262801 | 25 | [1, 1]; 1.0 | tail_success @27 (27); tail_success @28 (28) | False / False |
| F20 | 7 / `364e9ee5de80ae0251cf79c0a6f02c78f6eab982cdcd22b79795a495b5dbf6f9` | 0.71940827 / 0.81408477 / 0.65883845 / 0.40299618 / 0.3936598 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| F25 | 1 / `ddd2bf3938f9e7f071ec905cde60703320bf456d76da5482bfe934c650f6d974` | 0.68144286 / 0.78571117 / 0.67332023 / 0.45202243 / 0.39160728 | 25 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |
| MIN | 1 / `ddd2bf3938f9e7f071ec905cde60703320bf456d76da5482bfe934c650f6d974` | 0.68144286 / 0.78571117 / 0.67332023 / 0.45202243 / 0.39160728 | 25 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |
| P0 | 1 / `ddd2bf3938f9e7f071ec905cde60703320bf456d76da5482bfe934c650f6d974` | 0.68144286 / 0.78571117 / 0.67332023 / 0.45202243 / 0.39160728 | 25 | [1, 1]; 1.0 | prefix_success @19 (19); prefix_success @19 (19) | True / True |
| O0 | 14 / `9e239e10008c3ea976b9a58d32f6c778c613d5e83660530bfc97181c5317e05b` | 0.68371981 / 0.61653453 / 0.54385227 / 0.92213058 / 1.2899107 | 15 | [1, 1]; 1.0 | prefix_success @16 (16); prefix_success @16 (16) | True / False |
| native | 0 / `6f3133e3b4e257d3279de5a7072260edcb71d707d4b64097d1afe212bdfabd92` | 0.7037223 / 0.80042255 / 0.64263892 / 0.5027684 / 0.3943077 | 25 | [1, 1]; 1.0 | tail_success @45 (45); tail_success @43 (43) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / dinowm_noprop / parent22 (WM-DIAG0-A2-v1:reacher:root-022)

MIN-F25 +50.000 pp; MIN-P0 +50.000 pp; F25-P0 +0.000 pp. Source `510dca7c344ae4827a07068f25d67473e516c99af69e1c67eabf67f886ad1887`; accepted seal `482856d4eb646eac2651e40228e9bdbe673d371f0e495c4aef2b2368a250a108`. F25/P0 indices 1/1; max cost bridge residual 4.76837158e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 13 / `7789b5b3eba1bbf5198c6bf50fdc0d384040465ad6e7485fb28113c17e337099` | 0.27767572 / 0.51596016 / 0.62028641 / 0.70568687 / 0.94948125 | 5 | [1, 1]; 1.0 | prefix_success @13 (13); prefix_success @13 (13) | True / False |
| F10 | 8 / `ad7c816a26905a4ac9eefc97225133417417b1b54ae1e34137e478a2f408fa74` | 0.30114663 / 0.37297559 / 0.47940344 / 0.50475687 / 0.29431403 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 11 / `dad1508ef3622a8fc6f5f608fefa74aa20a25bf60fc18ae44ef2f8070f2d46ed` | 0.37731662 / 0.41232136 / 0.34092265 / 0.44355682 / 0.66309536 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 7 / `b2b1ab04690ac15fe01167da183aed7d8cd015c823cb84605ee4c25da52e6f6f` | 0.39238286 / 0.58059281 / 0.60993016 / 0.29872796 / 0.29414579 | 25 | [1, 1]; 1.0 | tail_success @49 (49); tail_success @49 (49) | False / False |
| F25 | 1 / `1ad0a9718a01066144dc696393ff28a82945ba92f3f0c8d3b523d3f93e7366ee` | 0.32163838 / 0.38557693 / 0.38551429 / 0.63422817 / 0.29364243 | 25 | [1, 0]; 0.5 | tail_success @30 (30); failure @None (50) | False / False |
| MIN | 13 / `7789b5b3eba1bbf5198c6bf50fdc0d384040465ad6e7485fb28113c17e337099` | 0.27767572 / 0.51596016 / 0.62028641 / 0.70568687 / 0.94948125 | 5 | [1, 1]; 1.0 | prefix_success @13 (13); prefix_success @13 (13) | True / False |
| P0 | 1 / `1ad0a9718a01066144dc696393ff28a82945ba92f3f0c8d3b523d3f93e7366ee` | 0.32163838 / 0.38557693 / 0.38551429 / 0.63422817 / 0.29364243 | 25 | [1, 0]; 0.5 | tail_success @30 (30); failure @None (50) | False / False |
| O0 | 15 / `2d755aecf6952aa6b339b28a229092e94cf2f4b9afd9d6c2232a34b52b1443d6` | 0.45726553 / 1.3502717 / 1.5624151 / 1.8003287 / 1.8560206 | 5 | [1, 1]; 1.0 | prefix_success @4 (4); prefix_success @4 (4) | True / True |
| native | 0 / `db32fc3b9e49047f34c5da94766f5677b46cb88170c0de345c587e0faffbcb5e` | 0.36937466 / 0.47614807 / 0.40164286 / 0.32161501 / 0.29754287 | 25 | [1, 0]; 0.5 | tail_success @50 (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [13]; MIN selected candidate time ties [5].

### reacher / dinowm_noprop / parent23 (WM-DIAG0-A2-v1:reacher:root-023)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `6cc4deab9f30b7602aa537f7f5ef3ed11a4d61eaa81fb05fd501262b6610e529`; accepted seal `708e02b8ee2d534ab8982cd4b559d374fde297a32f27a2027c83bddb108a8c5e`. F25/P0 indices 1/1; max cost bridge residual 2.38418579e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 8 / `75daca49402710e7e9ec51291bb3ba96fbad63847d0d13dfdb233b04f15665f9` | 0.60728168 / 0.55783534 / 0.50232953 / 0.45594797 / 0.38916844 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| F10 | 14 / `b62efac88d497e7f6f664d2332af7ac36c972d74e10a769a0fb54540a786dd32` | 0.71883577 / 0.48591298 / 0.50913554 / 1.0763301 / 0.99910325 | 10 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F15 | 12 / `33aaf53ac868a0652e91767ec2251a75ec3a0950ecb4a5a9c55fc694255e0c30` | 0.62767333 / 0.49927148 / 0.45158598 / 0.64723206 / 0.76735049 | 15 | [1, 1]; 1.0 | prefix_success @18 (18); prefix_success @18 (18) | True / False |
| F20 | 1 / `a3512d795b584a0d629f0a097be5608dc5e467c5d20f771ee683825878b70471` | 0.71605313 / 0.61993492 / 0.53147119 / 0.43256339 / 0.38659337 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `a3512d795b584a0d629f0a097be5608dc5e467c5d20f771ee683825878b70471` | 0.71605313 / 0.61993492 / 0.53147119 / 0.43256339 / 0.38659337 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 1 / `a3512d795b584a0d629f0a097be5608dc5e467c5d20f771ee683825878b70471` | 0.71605313 / 0.61993492 / 0.53147119 / 0.43256339 / 0.38659337 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `a3512d795b584a0d629f0a097be5608dc5e467c5d20f771ee683825878b70471` | 0.71605313 / 0.61993492 / 0.53147119 / 0.43256339 / 0.38659337 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 0 / `0226d092dce491b3eb6d669d3e4cdfed8faed14669bc139a8acfe1286479f662` | 0.64551103 / 0.59266633 / 0.5102039 / 0.46547469 / 0.43705118 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| native | 0 / `0226d092dce491b3eb6d669d3e4cdfed8faed14669bc139a8acfe1286479f662` | 0.64551103 / 0.59266633 / 0.5102039 / 0.46547469 / 0.43705118 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / dinowm_noprop / parent24 (WM-DIAG0-A2-v1:reacher:root-024)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `0edbea7d4ce6d253ae177bb83f90c3e028f42e1f09a92d1b423d146f778b0ca7`; accepted seal `3f4dafd7a5ae6632d2996624b895ffd9554db7412d4f6442d4ebd3d670b3b8b2`. F25/P0 indices 1/1; max cost bridge residual 2.38418579e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 2 / `e4a48d49a83be30603b90052fe4afe8952afcf33e7d7b6bfaee800ab51d0a94d` | 0.74429941 / 0.74165487 / 0.7026704 / 0.76421058 / 0.37266645 | 25 | [1, 0]; 0.5 | tail_success @42 (42); failure @None (50) | False / False |
| F10 | 2 / `e4a48d49a83be30603b90052fe4afe8952afcf33e7d7b6bfaee800ab51d0a94d` | 0.74429941 / 0.74165487 / 0.7026704 / 0.76421058 / 0.37266645 | 25 | [1, 0]; 0.5 | tail_success @42 (42); failure @None (50) | False / False |
| F15 | 12 / `b871833e8426e9c8ce7adc01f8b89b72281cc35b0197471c11ecf10fd92990ed` | 0.88777274 / 0.98231226 / 0.67844069 / 0.71269304 / 0.76235241 | 15 | [1, 0]; 0.5 | tail_success @46 (46); failure @None (50) | False / False |
| F20 | 3 / `31de124bfbee4a4ed6c1ba8690197522eb8a0a7efe308598ca74be230ebd4ba3` | 0.87145197 / 0.92303175 / 0.73943317 / 0.62020677 / 0.37267825 | 25 | [1, 0]; 0.5 | tail_success @41 (41); failure @None (50) | False / False |
| F25 | 1 / `abbe741310a7e5166431f189222bc4c7b45be27f8625e29b281e74fdaf6ff023` | 0.81956261 / 0.88246661 / 0.71082729 / 0.6660822 / 0.37260982 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| MIN | 1 / `abbe741310a7e5166431f189222bc4c7b45be27f8625e29b281e74fdaf6ff023` | 0.81956261 / 0.88246661 / 0.71082729 / 0.6660822 / 0.37260982 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| P0 | 1 / `abbe741310a7e5166431f189222bc4c7b45be27f8625e29b281e74fdaf6ff023` | 0.81956261 / 0.88246661 / 0.71082729 / 0.6660822 / 0.37260982 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| O0 | 10 / `620cac6e371f1734f7818e120d48206672337ea6e770a22964f86ce9f53af441` | 0.81475055 / 0.96849048 / 0.91568303 / 0.94714594 / 0.59231174 | 25 | [1, 1]; 1.0 | tail_success @48 (48); tail_success @43 (43) | False / False |
| native | 0 / `a571024a48318e7ec8f512bb095f4aa0526ab5b3f6d01810963a970ca4e41c41` | 0.83860576 / 0.85494882 / 0.6922887 / 0.71124691 / 0.3794201 | 25 | [1, 0]; 0.5 | tail_success @43 (43); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / dinowm_noprop / parent25 (WM-DIAG0-A2-v1:reacher:root-025)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `4dcc097afb5e6e94325be426f88621e24c81f702883c43131c48702e5e9e17d0`; accepted seal `9ced244faa6e4b3274f074d0e6eb24d6b48b3cb780b5e9148f1c093999ff26f8`. F25/P0 indices 1/1; max cost bridge residual 1.1920929e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 14 / `f366b8b37943447f8af25343d390a8a4f2240c89e1b9378c5c2a92c6e12c512a` | 0.60788667 / 0.65655285 / 0.7826584 / 0.83548605 / 0.89452887 | 5 | [1, 0]; 0.5 | tail_success @49 (49); failure @None (50) | False / False |
| F10 | 1 / `a685ff431075c6f8e2bd1c0bd1c3b04f6d82c7d205bbb4b578c0d760c5a094f1` | 0.77943176 / 0.58890617 / 0.41453624 / 0.59500444 / 0.34983158 | 25 | [1, 1]; 1.0 | prefix_success @15 (15); prefix_success @15 (15) | True / True |
| F15 | 7 / `a389dae7c0d7e4cc6eb7d58c974f878d27b8f2524e427bbb26e29fa82fd18c36` | 0.84440601 / 0.64585286 / 0.40357432 / 0.37746212 / 0.35030785 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| F20 | 0 / `16a50af8efdd7e12bdbd45c36074496db84b447837caf61e74f4dbf81e7d409d` | 0.8393622 / 0.66782719 / 0.42475206 / 0.36272767 / 0.3515377 | 25 | [1, 1]; 1.0 | prefix_success @17 (17); prefix_success @17 (17) | True / True |
| F25 | 1 / `a685ff431075c6f8e2bd1c0bd1c3b04f6d82c7d205bbb4b578c0d760c5a094f1` | 0.77943176 / 0.58890617 / 0.41453624 / 0.59500444 / 0.34983158 | 25 | [1, 1]; 1.0 | prefix_success @15 (15); prefix_success @15 (15) | True / True |
| MIN | 1 / `a685ff431075c6f8e2bd1c0bd1c3b04f6d82c7d205bbb4b578c0d760c5a094f1` | 0.77943176 / 0.58890617 / 0.41453624 / 0.59500444 / 0.34983158 | 25 | [1, 1]; 1.0 | prefix_success @15 (15); prefix_success @15 (15) | True / True |
| P0 | 1 / `a685ff431075c6f8e2bd1c0bd1c3b04f6d82c7d205bbb4b578c0d760c5a094f1` | 0.77943176 / 0.58890617 / 0.41453624 / 0.59500444 / 0.34983158 | 25 | [1, 1]; 1.0 | prefix_success @15 (15); prefix_success @15 (15) | True / True |
| O0 | 8 / `49e3026ef27f41f8abbd9fc15dfd6ef6cadabd15c970aae1b0bc18b2bdc06880` | 0.81088531 / 0.64469731 / 0.47630799 / 0.43619969 / 0.35046679 | 25 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / True |
| native | 0 / `16a50af8efdd7e12bdbd45c36074496db84b447837caf61e74f4dbf81e7d409d` | 0.8393622 / 0.66782719 / 0.42475206 / 0.36272767 / 0.3515377 | 25 | [1, 1]; 1.0 | prefix_success @17 (17); prefix_success @17 (17) | True / True |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / dinowm_noprop / parent26 (WM-DIAG0-A2-v1:reacher:root-026)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `2c9651332b24ecaee30eb38df421b2aad4cede6c2dc71364efb6e5f89aaeaf90`; accepted seal `2457a7e45730f45f8378a804a809778a0a3d1b14cfe3c7f193e138fd04bcacd6`. F25/P0 indices 1/1; max cost bridge residual 1.1920929e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 8 / `d3a2c4c4413b2565bf936febece262d14730781319767fd3f0df56953d7cfdf0` | 0.60918278 / 0.89998776 / 0.61751199 / 0.59106684 / 0.39775148 | 25 | [1, 1]; 1.0 | prefix_success @16 (16); prefix_success @16 (16) | True / True |
| F10 | 12 / `00937f1e461ec02f15adf14dbaf32a4fe1e7c5ea222a710509f75b9e78237e4d` | 0.72143263 / 0.70597899 / 0.42677957 / 0.41848114 / 0.76191533 | 20 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / False |
| F15 | 12 / `00937f1e461ec02f15adf14dbaf32a4fe1e7c5ea222a710509f75b9e78237e4d` | 0.72143263 / 0.70597899 / 0.42677957 / 0.41848114 / 0.76191533 | 20 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / False |
| F20 | 12 / `00937f1e461ec02f15adf14dbaf32a4fe1e7c5ea222a710509f75b9e78237e4d` | 0.72143263 / 0.70597899 / 0.42677957 / 0.41848114 / 0.76191533 | 20 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / False |
| F25 | 1 / `1e55ef76610718cf77fa1be4e638871e730517d3630595826d0281fcfaab6841` | 0.71166408 / 0.86985165 / 0.59915328 / 0.46526092 / 0.39733294 | 25 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / True |
| MIN | 1 / `1e55ef76610718cf77fa1be4e638871e730517d3630595826d0281fcfaab6841` | 0.71166408 / 0.86985165 / 0.59915328 / 0.46526092 / 0.39733294 | 25 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / True |
| P0 | 1 / `1e55ef76610718cf77fa1be4e638871e730517d3630595826d0281fcfaab6841` | 0.71166408 / 0.86985165 / 0.59915328 / 0.46526092 / 0.39733294 | 25 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / True |
| O0 | 1 / `1e55ef76610718cf77fa1be4e638871e730517d3630595826d0281fcfaab6841` | 0.71166408 / 0.86985165 / 0.59915328 / 0.46526092 / 0.39733294 | 25 | [1, 1]; 1.0 | prefix_success @21 (21); prefix_success @21 (21) | True / True |
| native | 0 / `daf3ea226d598ecf66b264260bb9b03c470269946d9ef5a72ce092c8d5c0dd6f` | 0.73766106 / 0.9250049 / 0.7613759 / 0.5158115 / 0.39788729 | 25 | [1, 1]; 1.0 | prefix_success @16 (16); prefix_success @16 (16) | True / True |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / dinowm_noprop / parent27 (WM-DIAG0-A2-v1:reacher:root-027)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `bf664f4658f1daf41606714378f5244268b2fe6f18fecff620a9c69c9d277714`; accepted seal `4ec803e40c0faf96ccf902760324deddf613ca9b40e7a68f5019b09fc127a333`. F25/P0 indices 1/1; max cost bridge residual 1.1920929e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 15 / `998a16c58f00ddcb228f8b0044ea0a2528bb1fe22663643b5072db08f0e81c4f` | 0.42963704 / 1.3173858 / 1.6758702 / 1.8117522 / 2.0066071 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 7 / `a55f3b73e31005c2f0cffb16736d9cf1c1f065603f52aaa7635ca5787d16197d` | 0.67467308 / 0.48890308 / 0.63103873 / 0.70093864 / 0.38284552 | 25 | [1, 0]; 0.5 | tail_success @48 (48); failure @None (50) | False / False |
| F15 | 12 / `e5ace338cc46ef3dd4be90510145ec27dcc65e00fd356dc6005f11c9c501dbad` | 0.76391047 / 0.71379966 / 0.50141531 / 0.55192709 / 0.7403779 | 15 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 6 / `28af6832859607d5fa9945b6bdfb84e6e394a124301f07ccc9d19eab27c122fd` | 0.82512593 / 0.80912709 / 0.72514266 / 0.44904503 / 0.3828387 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `4ad166707dc6d1b47625c254ef7ecbfc2634e198d51c5940314c95d0fec0d60f` | 0.76062679 / 0.57039148 / 0.5772084 / 0.64997327 / 0.38187796 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| MIN | 1 / `4ad166707dc6d1b47625c254ef7ecbfc2634e198d51c5940314c95d0fec0d60f` | 0.76062679 / 0.57039148 / 0.5772084 / 0.64997327 / 0.38187796 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| P0 | 1 / `4ad166707dc6d1b47625c254ef7ecbfc2634e198d51c5940314c95d0fec0d60f` | 0.76062679 / 0.57039148 / 0.5772084 / 0.64997327 / 0.38187796 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| O0 | 1 / `4ad166707dc6d1b47625c254ef7ecbfc2634e198d51c5940314c95d0fec0d60f` | 0.76062679 / 0.57039148 / 0.5772084 / 0.64997327 / 0.38187796 | 25 | [1, 1]; 1.0 | prefix_success @22 (22); prefix_success @22 (22) | True / True |
| native | 0 / `c7eadf2bb6698b576e2460d324e1c73b65182636f89c6918b185a173b8a3bc7a` | 0.75145066 / 0.71523184 / 0.7088837 / 0.79773104 / 0.39069757 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / dinowm_noprop / parent28 (WM-DIAG0-A2-v1:reacher:root-028)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `829459fb859b9669b67e56fc5eaea938eb064ab57b469b1775994d65b192528c`; accepted seal `ebd0999f414b8a8f31b3dbbef8efc8b44495be528ffb3da658c91bc6f12bfd5a`. F25/P0 indices 1/1; max cost bridge residual 1.1920929e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 11 / `1a12d7d533c452a554a86ebbf948b3615f13159a198ab93368fb725822ceadbe` | 0.70082879 / 0.79919815 / 0.69638395 / 0.66751689 / 0.59140265 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| F10 | 3 / `b1f8995189f9f607b164f53b783f2863b3e053edf933a6fe7d390d4820e55329` | 0.76314884 / 0.72989857 / 0.73821157 / 0.71749002 / 0.41602862 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| F15 | 1 / `0c82658ca72766935c2b7267c82e9659b40dd4c4681e1b65717cda79bc52837a` | 0.79435229 / 0.74044782 / 0.4923858 / 0.83664304 / 0.41597772 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| F20 | 6 / `f3a613cde0dd3aa95fb821b6fd22006904a3c13162ed058d0eea1374a3346b0c` | 0.77659792 / 0.9162612 / 0.6337148 / 0.66552705 / 0.41620839 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| F25 | 1 / `0c82658ca72766935c2b7267c82e9659b40dd4c4681e1b65717cda79bc52837a` | 0.79435229 / 0.74044782 / 0.4923858 / 0.83664304 / 0.41597772 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| MIN | 1 / `0c82658ca72766935c2b7267c82e9659b40dd4c4681e1b65717cda79bc52837a` | 0.79435229 / 0.74044782 / 0.4923858 / 0.83664304 / 0.41597772 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| P0 | 1 / `0c82658ca72766935c2b7267c82e9659b40dd4c4681e1b65717cda79bc52837a` | 0.79435229 / 0.74044782 / 0.4923858 / 0.83664304 / 0.41597772 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| O0 | 10 / `9586da7355deadf3141fe357cd47c0c1cb9c9c4071faae4d2d646f8b1e56d86c` | 0.79086727 / 0.91496754 / 0.63921857 / 0.69389975 / 0.49870571 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |
| native | 0 / `cc0c7c878e475943696157b53335f3ac1762f065d727aec1db2008e355fb433c` | 0.7377938 / 0.8928321 / 0.66456008 / 0.67819381 / 0.41666761 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @26 (26) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / dinowm_noprop / parent29 (WM-DIAG0-A2-v1:reacher:root-029)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `a7753438b8ae2d0ee81c0c0acc39710ff9bdcd8202ebb98326e8d602f8ae4b22`; accepted seal `a3c48348534cc48992eb8c1ebcc75fff70fb95c52ea39e137b16d138cfc87430`. F25/P0 indices 1/1; max cost bridge residual 1.1920929e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 12 / `d55a4eb3055e63cc89c610b95a2f46a852efab30759901d9dad5c080667a1636` | 0.73030925 / 0.86983228 / 0.85819691 / 0.6812517 / 0.89309901 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 10 / `cc18e825ce29b0d1b3922b32be5eaf66cf9b51387e40df2ffaec2f79fd54c0f6` | 0.75794041 / 0.86077213 / 0.481318 / 0.90037578 / 0.67625165 | 15 | [1, 1]; 1.0 | prefix_success @15 (15); prefix_success @15 (15) | True / False |
| F15 | 10 / `cc18e825ce29b0d1b3922b32be5eaf66cf9b51387e40df2ffaec2f79fd54c0f6` | 0.75794041 / 0.86077213 / 0.481318 / 0.90037578 / 0.67625165 | 15 | [1, 1]; 1.0 | prefix_success @15 (15); prefix_success @15 (15) | True / False |
| F20 | 9 / `470ae6400a1848477ea760b93c0637dff79e297c3ae10e4b21630f9641d74673` | 0.81638271 / 0.91343272 / 0.67276078 / 0.43623483 / 0.58339834 | 20 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `c55a9b58337cc17e4c374958711901286fa0dbb64e39cb67fcfff95a79d4688e` | 0.76097345 / 0.95633519 / 0.77921355 / 0.43703789 / 0.3707999 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| MIN | 1 / `c55a9b58337cc17e4c374958711901286fa0dbb64e39cb67fcfff95a79d4688e` | 0.76097345 / 0.95633519 / 0.77921355 / 0.43703789 / 0.3707999 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| P0 | 1 / `c55a9b58337cc17e4c374958711901286fa0dbb64e39cb67fcfff95a79d4688e` | 0.76097345 / 0.95633519 / 0.77921355 / 0.43703789 / 0.3707999 | 25 | [1, 1]; 1.0 | prefix_success @24 (24); prefix_success @24 (24) | True / True |
| O0 | 10 / `cc18e825ce29b0d1b3922b32be5eaf66cf9b51387e40df2ffaec2f79fd54c0f6` | 0.75794041 / 0.86077213 / 0.481318 / 0.90037578 / 0.67625165 | 15 | [1, 1]; 1.0 | prefix_success @15 (15); prefix_success @15 (15) | True / False |
| native | 0 / `f184be49ce939248c7c618b4aca84bbd9f90f09dec6dfb1e436d0aa0dd1c31a9` | 0.79936343 / 0.91051376 / 0.77359378 / 0.55940157 / 0.37403491 | 25 | [1, 1]; 1.0 | prefix_success @25 (25); prefix_success @25 (25) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / dinowm_noprop / parent30 (WM-DIAG0-A2-v1:reacher:root-030)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `71140efcd57a375fffa561aa6d636c9cf795d4ab767f0cb614343c9c2eaa8b91`; accepted seal `f1a3c80c67f7c1a6c9610d0439ea29ff80b614e048001092705a251fae459f8a`. F25/P0 indices 1/1; max cost bridge residual 5.96046448e-08.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 15 / `54b167d242eb9b9324dc40a7911ab7c35b5dbc9669d8a42ca614d2e9430e8a2f` | 0.52706236 / 1.5702696 / 1.7377002 / 1.8997993 / 2.0248501 | 5 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F10 | 12 / `ee0df83ee4feb8b745d9d96ffe207d5747980e6be9ea5c18220c997248235398` | 1.0193933 / 0.9915182 / 1.0149193 / 0.61463398 / 0.8225854 | 20 | [1, 1]; 1.0 | prefix_success @20 (20); prefix_success @20 (20) | True / False |
| F15 | 9 / `e93cd8aa52d47d6fb1ce8a9bee7e53f54c99e1c498ad551183fc04966d276121` | 1.0477157 / 1.1514615 / 0.96774083 / 0.4891794 / 0.46821168 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F20 | 9 / `e93cd8aa52d47d6fb1ce8a9bee7e53f54c99e1c498ad551183fc04966d276121` | 1.0477157 / 1.1514615 / 0.96774083 / 0.4891794 / 0.46821168 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `c61de0eda492c4b22aedf1e43801ba1ecec72c686e70b2eddf6068eb523dccf3` | 1.0119733 / 1.1241176 / 1.2067546 / 0.77521878 / 0.35896495 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @44 (44) | False / False |
| MIN | 1 / `c61de0eda492c4b22aedf1e43801ba1ecec72c686e70b2eddf6068eb523dccf3` | 1.0119733 / 1.1241176 / 1.2067546 / 0.77521878 / 0.35896495 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @44 (44) | False / False |
| P0 | 1 / `c61de0eda492c4b22aedf1e43801ba1ecec72c686e70b2eddf6068eb523dccf3` | 1.0119733 / 1.1241176 / 1.2067546 / 0.77521878 / 0.35896495 | 25 | [0, 1]; 0.5 | failure @None (50); tail_success @44 (44) | False / False |
| O0 | 12 / `ee0df83ee4feb8b745d9d96ffe207d5747980e6be9ea5c18220c997248235398` | 1.0193933 / 0.9915182 / 1.0149193 / 0.61463398 / 0.8225854 | 20 | [1, 1]; 1.0 | prefix_success @20 (20); prefix_success @20 (20) | True / False |
| native | 0 / `02dcbbfa3d31a4bccd933f686d6a3c4ec2211362f71a4b73f342bcadfe9cbb60` | 1.0045229 / 1.1366196 / 1.209183 / 0.76242048 / 0.35958511 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

### reacher / dinowm_noprop / parent31 (WM-DIAG0-A2-v1:reacher:root-031)

MIN-F25 +0.000 pp; MIN-P0 +0.000 pp; F25-P0 +0.000 pp. Source `60f0da5b72a464bc435947bd69a12a79bc770b7fffeba7cae63b1c7f2abab0a2`; accepted seal `35cc8ebcc5f3b96d25b0494a4ab92e5f06ee9779fd265a1aedb2adede9fa14ab`. F25/P0 indices 1/1; max cost bridge residual 2.38418579e-07.

| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |
|---|---|---|---:|---|---|---|
| F5 | 14 / `eb5a7bd4cfe7d426edcf04290c9d17019f88b020ed5c9cc2ba5f26dee7ca6552` | 0.72145873 / 0.65822095 / 0.5951879 / 0.65245646 / 0.92419195 | 15 | [1, 0]; 0.5 | tail_success @45 (45); failure @None (50) | False / False |
| F10 | 14 / `eb5a7bd4cfe7d426edcf04290c9d17019f88b020ed5c9cc2ba5f26dee7ca6552` | 0.72145873 / 0.65822095 / 0.5951879 / 0.65245646 / 0.92419195 | 15 | [1, 0]; 0.5 | tail_success @45 (45); failure @None (50) | False / False |
| F15 | 14 / `eb5a7bd4cfe7d426edcf04290c9d17019f88b020ed5c9cc2ba5f26dee7ca6552` | 0.72145873 / 0.65822095 / 0.5951879 / 0.65245646 / 0.92419195 | 15 | [1, 0]; 0.5 | tail_success @45 (45); failure @None (50) | False / False |
| F20 | 3 / `067de709a17ab7ba17133ea98d40c099ccc9ae61972519f4bde1a6e4bc5c55ec` | 0.73803633 / 0.74374217 / 0.65000933 / 0.38494498 / 0.35942635 | 25 | [0, 0]; 0.0 | failure @None (50); failure @None (50) | False / False |
| F25 | 1 / `a836f9c6d19a76ea2abe7185d2087cdc494a4669faa5b15a0c95c0fac7525829` | 0.83431244 / 1.0055728 / 0.80908144 / 0.5830313 / 0.35673526 | 25 | [1, 0]; 0.5 | tail_success @48 (48); failure @None (50) | False / False |
| MIN | 1 / `a836f9c6d19a76ea2abe7185d2087cdc494a4669faa5b15a0c95c0fac7525829` | 0.83431244 / 1.0055728 / 0.80908144 / 0.5830313 / 0.35673526 | 25 | [1, 0]; 0.5 | tail_success @48 (48); failure @None (50) | False / False |
| P0 | 1 / `a836f9c6d19a76ea2abe7185d2087cdc494a4669faa5b15a0c95c0fac7525829` | 0.83431244 / 1.0055728 / 0.80908144 / 0.5830313 / 0.35673526 | 25 | [1, 0]; 0.5 | tail_success @48 (48); failure @None (50) | False / False |
| O0 | 9 / `d1a1af7b14ad0194c28c446e7d98d014098c9fb64b2feeb691e8b3e767b4979c` | 0.81542665 / 0.85303128 / 0.68120629 / 0.41304427 / 0.48098329 | 20 | [1, 1]; 1.0 | tail_success @50 (50); tail_success @48 (48) | False / False |
| native | 0 / `843f06c520e0cf87eb1f8148024c3e20d0d074e695b1d504a36f80eb928103ba` | 0.80346954 / 0.8256712 / 0.7162255 / 0.52971065 / 0.36973771 | 25 | [1, 1]; 1.0 | tail_success @48 (48); tail_success @48 (48) | False / False |

Historical minimum ties [1]; F25 minimum ties [1]; MIN candidate ties [1]; MIN selected candidate time ties [25].

## One bounded interpretation and decision

### One decision: these fixed data do not support advancing MIN

Do not advance this identical five-position trajectory-minimum rule to prospective planner evaluation on the strength of this analysis. It provides no full-budget success change in either Le-WM setting, only a small uncertain Reacher/DINO increase, and an adverse PushT/DINO change. This is the stopping decision for this assignment—not an arbitrary percentage gate or a rejection of all possible first-chunk-success learning. No prospective evaluation, learned correction or replacement scoring family is selected or launched.

### Primary comparison and complete four-setting result

The same-arithmetic F25 control and historical P0 choose the same candidate for all128 parent/backbone evaluations, with identical outcomes. Their costs are not bit-identical: maximum absolute candidate differences are0.000030517578125 for PushT/Le-WM,0.00006103515625 for Reacher/Le-WM,0.0000002384185791015625 for PushT/DINO and0.000000476837158203125 for Reacher/DINO. Every residual, exact tie group and historical choice is retained. There are no historical or CPU endpoint minimum-tie parents. No precision/tie convention was changed to obtain this agreement.

| Setting | F25 / historical P0 success | MIN success | MIN-F25 and MIN-P0, percentage points [descriptive95% interval] | Parent gains/losses/ties |
|---|---:|---:|---|---:|
| PushT / Le-WM |50.000%|50.000%|0.000 [0.000,0.000]|0/0/32|
| PushT / DINO |76.5625%|64.0625%|-12.500 [-26.5625,-1.5625]|1/5/26|
| Reacher / Le-WM |71.875%|71.875%|0.000 [0.000,0.000]|0/0/32|
| Reacher / DINO |73.4375%|76.5625%|+3.125 [-3.125,+10.9375]|2/1/29|

The degenerate Le-WM intervals result from all32 observed within-parent full-budget differences being exactly zero. They describe this empirical cohort and do not prove a population effect of exactly zero. The intervals are outcome-informed descriptive paired bootstraps, not confirmatory or multiplicity-controlled tests; backbones share physical parents and do not supply independent training seeds.

### Fixed-time controls do not establish a MIN-specific advantage

Success percentages for every prespecified control are:

| Setting |F5|F10|F15|F20|F25|MIN|
|---|---:|---:|---:|---:|---:|---:|
|PushT / Le-WM|46.875|48.4375|43.750|50.000|50.000|50.000|
|PushT / DINO|48.4375|42.1875|53.125|71.875|76.5625|64.0625|
|Reacher / Le-WM|65.625|64.0625|68.750|59.375|71.875|71.875|
|Reacher / DINO|64.0625|70.3125|73.4375|75.000|73.4375|76.5625|

All MIN-minus-fixed-time intervals are in the full report; none supports a clear positive MIN-specific advantage for Reacher/DINO. Its difference versus F20 is+1.5625 points [-14.0625,+15.625], versus F15+3.125 [-15.625,+21.875], versus F10+6.25 [-10.9375,+23.4375], and versus F5+12.5 [-6.25,+29.6875]. These controls leave a generic horizon effect unresolved; they do not demonstrate equivalence or prove that one shorter horizon explains the result. No best time is nominated or substituted for MIN. Beating an adverse short-horizon control in PushT/DINO would not undo MIN's deterioration versus the primary endpoint.

### Changed choices, full-budget outcomes and actual clocks

MIN agrees with historical P0 on30/32 PushT/Le-WM,28/32 Reacher/Le-WM,18/32 PushT/DINO and27/32 Reacher/DINO parents. The two PushT/Le-WM and four Reacher/Le-WM choice changes all have tied mean full-budget outcomes. In Reacher/Le-WM, four recorded tail-success draws become prefix-success draws: prefix counts26→30, tail20→16, failures18→18. Earlier successes alone are not new full-budget successes.

For Reacher/DINO, MIN changes only five choices. Parent11 gains1.0 mean success, parent22 gains0.5, parent17 loses0.5; all other29 parent differences are zero. Across64 recorded draws there are3 failure→prefix-success transitions,1 tail→prefix and1 tail→failure. Prefix successes26→30, tail21→19, failures17→15. The resulting two additional successful draws yield the uncertain+3.125-point mean change. This does not reproduce the original O0 benefit or justify selecting only this system to advance the same general rule.

For PushT/DINO, the one gain (parent29,+0.5) is outweighed by losses at parents4,16,24,31 (-1.0 each) and30 (-0.5). There is1 failure→tail-success transition, but5 prefix-success→failure and4 tail-success→failure transitions. Prefix counts32→28, tail17→13 and failures15→23. Other phase changes include2 tail→prefix and1 prefix→tail, neither of which alone changes full-budget success. Low predicted intermediate distance therefore does not reliably identify a better complete candidate under these saved outcomes.

MIN's earliest attaining-time counts at5/10/15/20/25 are respectively2/0/0/1/29 for PushT/Le-WM,3/1/1/1/26 for Reacher/Le-WM,9/3/3/1/16 for PushT/DINO and4/1/0/0/27 for Reacher/DINO. These are predicted-distance minima, not native hit clocks or instructions to stop/replan early. Every joined outcome remains the original complete25-action chunk with native early termination and original tail to50 actions.

Selected MIN oracle terminal features are post-stop absorbed in9,15,14,13 parents respectively in that same setting order; absorption at the selected candidate's predicted-minimum time occurs in8,11,13,12. Actual success/termination can occur between the five samples. The flags and clocks are retained for interpretation and never enter the selector. No absorbed case is excluded, and this comparison does not isolate a stopping/absorption cause.

### Bounded conclusion

Existing intermediate predicted features do not, under this one uncalibrated native-S0 trajectory-minimum rule, deliver a sufficiently consistent fixed-bank selection benefit to support advancing it. This is not proof that intermediate information is useless, dynamics are correct, all first-chunk-success learning is impossible, or some fitted/hybrid scoring method would fail. Costs may systematically differ by prediction horizon, but no normalization, threshold, horizon tuning or new search is justified or performed here. No repaired-dynamics, architectural-superiority, novelty or state-of-the-art claim is made. All cohorts are exposed discovery; PushT is not held-out validation. Any later proposal remains separate work requiring independent new-parent evaluation and its own review.


## Provenance and limits

- Frozen source identity: `a90a621b1df21036f520892e4de88acf0a83598f93c6080a83025ba4d99eb476`; original publication `4837834b15cffae1fd848108b8737187f4caee06`; DIAG1 `1b1afe8ae24ff02a3aa2c41211754544fd70d11b`.
- MIN is minimum predicted latent goal distance, not a calibrated success probability, literal first-hit detector or changed physical stopping rule.
- Fixed-bank/single-decision evidence does not establish a repeatedly deployed or newly MIN-optimized CEM planner. No CEM populations, sources, predictions or outcomes were regenerated.
- Success clocks/absorbed oracle records were joined only after immutable selection seals. Absorption/stopping mechanisms are not isolated by this comparison.
- No best-horizon nomination, thresholds, learned correction, additional correction families or automatic prospective launch. No novelty, repaired-dynamics or state-of-the-art claim.
- Existing model/representation, finite-bank, two-draw and all original study limitations remain; no old intervals replaced.
