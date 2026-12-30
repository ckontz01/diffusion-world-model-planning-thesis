# Cube direct predictor weight sweep

The development sweep selected **0.07** with **38/50** successes by command 50. Weights 0.07, 0.25, 1 tied for first, so the smallest won. The selected arm was evaluated in 993 new trials using the same inputs as the six saved arms.

Both panels had already been examined. This comparison is exploratory and post hoc. All weights were chosen using development outcomes alone.

## Development results

The first 50 Cube development starts used seed 6101. Zero reuses plain CEM from job 9000030. Each positive weight uses the same direct predictor trained in job 9000037.

| Weight | Hits by 25 | Hits by 50 |
| ---: | ---: | ---: |
| 0 | 34 | 34 |
| 0.005 | 36 | 37 |
| 0.04 | 36 | 36 |
| 0.07 | 38 | 38 |
| 0.1 | 37 | 37 |
| 0.25 | 38 | 38 |
| 0.5 | 35 | 35 |
| 1 | 38 | 38 |
| 2 | 33 | 33 |

## Hits by command 50

Each cell gives a hit count out of the indicated number of trials. The final column gives a paired difference in percentage points with a 95% interval.

| Panel | Starts | Trials | Plain CEM | Direct 0.25 | Selected | Denoiser 0.25 | Denoiser minus selected |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original 300 | All (300) | 900 | 654 | 638 | 641 | 775 | +14.89 [11.44, 18.56] |
| Original 300 | Initially unmet (169) | 507 | 261 | 245 | 248 | 382 | +26.43 [20.71, 32.35] |
| Extension 31 | All (31) | 93 | 79 | 81 | 81 | 84 | +3.23 [-2.15, 10.75] |
| Extension 31 | Initially unmet (14) | 42 | 28 | 30 | 30 | 33 | +7.14 [-4.76, 23.81] |

## Hits by command 25

Each cell gives a hit count out of the indicated number of trials. The final column gives a paired difference in percentage points with a 95% interval.

| Panel | Starts | Trials | Plain CEM | Direct 0.25 | Selected | Denoiser 0.25 | Denoiser minus selected |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original 300 | All (300) | 900 | 647 | 630 | 633 | 762 | +14.33 [10.89, 17.89] |
| Original 300 | Initially unmet (169) | 507 | 254 | 237 | 240 | 369 | +25.44 [19.92, 31.16] |
| Extension 31 | All (31) | 93 | 79 | 81 | 81 | 84 | +3.23 [-2.15, 10.75] |
| Extension 31 | Initially unmet (14) | 42 | 28 | 30 | 30 | 33 | +7.14 [-4.76, 23.81] |

## Interpretation

Each start contributes all three paired seeds, 6101 through 6103. The intervals use 50,000 paired bootstrap resamples of starts within the indicated panel and subset, using PCG64 seed 20261226. They are pointwise percentile intervals conditional on the chosen weight and trained checkpoints. They omit uncertainty from training and tuning. An interval containing zero does not establish equivalence.

The action-free denoiser and direct predictor differ in their training and input information. Their comparison cannot isolate the effect of injected noise alone.

[Arm rates](rates.csv) · [Paired contrasts](paired.csv) · [By seed](seeds.csv) · [Development curve](../tuning.csv) · [Trial table](../trials.csv) · [Checks](../verification.json)
