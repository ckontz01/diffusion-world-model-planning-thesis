# Compute ledger

[Machine-readable totals](summary.csv) · [Verification code](../analysis/ledger.py) · [Earlier grouped records](../../compute.csv)

The new studies account for **68,328 evaluation episodes** and **905.96 GPU-hours** of cluster allocations. In addition, two decision replays evaluated **1,944,419 candidate sequences**. Training, replay and checks consume time but do not add evaluation episodes.

| Allocation records | Evaluation episodes added | Decision replay sequences | GPU-hours |
| --- | ---: | ---: | ---: |
| [Second PushT cohort](second-cohort.csv) | 4,800 | — | 4.96 |
| [StackT and Antigoal](variants.csv) | 7,128 | — | 3.89 |
| [Model comparisons and first decision](model-comparisons.csv) | 36,000 | 1,441,200 | 445.13 |
| [Additional goals, shared proposals and second decision](additional-comparisons.csv) | 8,400 | 503,219 | 269.44 |
| [Random-window fits and state reconstruction](refits.csv) | 4,800 | — | 47.46 |
| [Rate-matched CEM and episode holdout](controls.csv) | 7,200 | — | 135.09 |
| **New since v1.5.1** | **68,328** | **1,944,419** | **905.96** |

Totals use the unrounded seconds in [summary.csv](summary.csv). The first row there carries forward 2,919,206 completed and 9,904 unsuccessful GPU-seconds. The new allocations add 3,261,219 completed and 244 unsuccessful GPU-seconds. Together these give **1,719.60 GPU-hours** including **2.82 GPU-hours** from unsuccessful allocations. The total covers the recorded cluster studies. It is not a measure of wall time or accelerator utilization.

## Accounting rules

- Multiply elapsed seconds by the number of allocated GPUs, including time for loading, simulation and saving. Exclude CPU-only work from GPU time. Aggregate completed and unsuccessful allocations separately.
- Count a new evaluation once even if multiple analyses use it. The Le-WM P20 device check accounts for 1,200 of the 8,400 additional evaluations. The timing ledger includes pilots and engineering checks. Their episodes stay outside the analysis counts.
- The second-cohort records charge shared allocations in full. Only the two reported planners contribute to `reported_trials` and `reported_decisions`. The allocation time is an upper bound on the time attributable to these two planners.
- The variants ledger contains 7,128 main trials, six pilot trials and 30 replay checks. The main table counts the 7,128 once.
- A decision replay evaluates 1,200 candidates and the executed mean. Replay counts here cover 1,200 first decisions and 419 second decisions. The later position reconstruction has a separate line in [refit costs](../results/refit-compute.csv).

## Devices and fields

PushT model comparisons used RTX A5000 GPUs (24 GB), and Reacher used RTX 6000 Ada GPUs (48 GB). The first two ledgers use one GPU per allocation, as do the model-comparison and additional-comparison ledgers. The main variant jobs used A5000s. The variant checks record their own devices. The paired model runs reserved four CPUs and 24 GiB host memory per job.

The fit and control ledgers include device multiplicity. Each training job used four A5000s. The single-GPU control evaluations used four CPUs and 24 GiB host memory. For the control training jobs the corresponding values are 12 CPUs and 86 GiB. See [fit subtotals](../results/refit-compute.csv) and [control subtotals](../results/control-compute.csv).

`elapsed_s`, `elapsed_seconds` and `seconds` in the allocation files measure elapsed allocation time in seconds. `rss_gib` is host resident memory. Peak tensor allocation, reserved device memory and device capacity are distinct fields where recorded. Trial-level time can exclude setup. The ledger uses the allocation duration for accounting. Allocation IDs and slots are local to each table.
