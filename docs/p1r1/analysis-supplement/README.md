# Paired goal and search-budget analyses

[Download the tagged source ZIP](https://github.com/ckontz01/diffusion-world-model-planning-thesis/archive/refs/tags/v1.5.1-p1r1-20261214.zip) for `v1.5.1-p1r1-20261214`. This supplement combines the earlier analyses with equal-budget comparisons on PushT and Cube. It includes the reduced, paired outcomes for all 42,000 main episodes across the three equal-budget studies, the analysis code, the study protocols and the compute ledger.

## Run the checks

Extract the ZIP and open a terminal in `docs/p1r1/analysis-supplement`. For a standalone copy, use the directory containing this file. From a fresh Python 3.10 environment with assertions enabled, run

```sh
python -m pip install -r requirements.txt
python verify.py
```

The numerical checks require only NumPy 1.26.4. Once it is installed, verification runs offline on a CPU. No GPU, cluster account, simulator or checkpoint is required. Optional plot scripts have extra dependencies.

The command checks SHA-256 digests, runs the three study verifiers, compares overlapping records across studies, rebuilds the five typeset tables below and checks the GPU ledger. It prints the pooled counts, estimates and intervals and finishes with `All analysis, table and compute checks passed.` A failed check exits with a nonzero status.

### Windows checkouts

This patch handles Git's CRLF conversion in the four historical JSON records outside the supplement. In v1.5 a Windows checkout could fail the comparison even when every value matched. Use this tag for a fresh checkout. The v1.5 source ZIP also retains the original line endings. All SHA-256 checks on files in this supplement remain byte-exact. The data, analyses and numerical results are unchanged.

## Why the goal sets matter

On Le-WM PushT each planner has 400 starts and three blocks for each goal set. D9k draws more diffusion samples after the first 300 proposals. D+CEM switches to CEM updates after the same first 300 proposals. Both score 9,000 candidates per decision and return the best scored sequence. Standard CEM starts with Gaussian proposals and returns the final elite mean.

| Goal set | Trials per planner | D9k successes | D+CEM successes | Standard CEM successes |
| --- | ---: | ---: | ---: | ---: |
| Demonstration (F) | 1,200 | 1,137 | 1,085 | 1,035 |
| Random controller (M16) | 1,200 | 880 | 933 | 910 |
| Scripted pusher (P20) | 1,200 | 1,003 | 1,020 | 1,014 |

Pooling just F and M16 with equal weight gives 2,017 successes for D9k and 2,018 for D+CEM in 2,400 trials per planner. D9k leads by 52 successes on F and D+CEM leads by 53 on M16. This descriptive total depends on the mixture of goals. It does not establish equivalence. The paired 95% intervals comparing D9k with standard CEM include zero on M16 and P20. Run `python verify.py` to check both comparisons directly from the [paired observations](original/budget/budget.npz).

## Where each result comes from

| Directory or file | Contents |
| --- | --- |
| [original](original/README.md) | Earlier goal comparisons, first-round, PRISM and training controls, replay and uncertainty estimates from [v1.4-p1r1-20261213](https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/v1.4-p1r1-20261213/docs/p1r1/analysis-supplement). |
| [original/budget](original/budget/README.md) | Le-WM on PushT. All seven planners, 25,200 episodes and estimates for Appendix K. |
| [dino](dino/README.md) | DINO-WM on PushT. F and M16, 7,200 episodes and a separate D300 hardware replay. [Plan](dino/code/PROTOCOL.md) and [tables](dino/Tables.md). |
| [cube](cube/README.md) | Le-WM on Cube. Rendered demonstration and scripted-push targets, 9,600 episodes and a Gaussian-start comparator. [Plan](cube/code/PROTOCOL.md) and [tables](cube/Tables.md). |
| [p1r1-outcomes](p1r1-outcomes/) | Four earlier public records for independent checks of 30 block estimates and 406 control values, also available in the standalone package. |
| [table_rows.py](table_rows.py) | Run `python table_rows.py` to print the seven rows of Table 3. |
| [appendix_rows.py](appendix_rows.py) | Run `python appendix_rows.py` to print the counts, contrasts, alternative comparisons and start frequencies in Tables 33 to 36. |
| [paired.py](paired.py) | Run `python paired.py` for the six principal DINO-WM and Cube estimates and their 95% limits in percentage points (Appendix M.2). |
| [ledger.py](ledger.py) and [compute.csv](compute.csv) | Run `python ledger.py` to verify the combined accounting for Appendices K.2 and L. The 39-second CPU analysis appears in the CSV and is excluded from GPU time. |

The five `*-rows.tex` files match the table inputs in the paper. The earlier analysis code and data in `original/` are unchanged from v1.4. Only links and guidance in `original/CONTROLS.md` and the corresponding manifest entry were updated. The earlier documentation retains its original study title. When following the optional private-record reconstruction instructions in the two new study folders, use the absolute path to `original/` here for `SUPPLEMENT`.

## How to read the paired comparisons

For DINO-WM and Cube, the axes of `data/paired.npz` for `success` and `steps` are physical start, goal, block and planner. Read the stored `goals`, `blocks` and `arms` keys for the ordered labels. Each goal and planner has 400 starts and three observations per start. A trial counts as a success after a hit through action 50. For the earlier endpoint, require success and at most 25 executed actions. Zero-action matches are recorded separately.

D300 ranks 300 proposals. The signed difference for switching is D+CEM minus D9k. The paired change subtracts this difference for demonstration goals from its value for the controller goals. CEM best on Cube starts with a Gaussian and returns a scored sequence.

The 100,000 bootstrap resamples keep each physical start intact over policies, goals and the three fitted blocks. The Le-WM PushT analysis uses its published draws (seed 20261213). The DINO-WM comparison with Le-WM uses common draws (2026121307) for both models, so the recomputed Le-WM bounds in the DINO-WM tables can differ slightly from the published single-model bounds. Cube uses 2026121308. The empirical convolution in `paired.py` reproduces the six primary point estimates and interval endpoints to two decimal places. It is not a separate experiment.

The historical DINO-WM D300 records are from an RTX 6000 Ada. The new comparison is on the RTX A5000. The archive retains both sets of results. The 2,400 Ada and 36 A5000 replay episodes are controls and never replace primary observations. The budget-matched policies were only run on the A5000 for DINO-WM. All primary Cube arms ran on the 6000 Ada. The analyses reuse the original evaluation starts.

## Scope of verification

The files reproduce the analyses from reduced outcomes. They do not contain the full training runs, task assets, policy weights, raw trajectories, cluster logs or per-candidate tensors. Fresh data collection needs those additional inputs, the simulator and the evaluation environment described in the study documents. Some historical diagnostics are available only in aggregate. The optional reconstruction commands in the study documentation assume the corresponding full local data tree.

The [project license](LICENSE) covers the original project software and documentation. See the [asset register](original/ASSETS.md), [file provenance](original/asset-sources.csv), [third-party notices](original/THIRD_PARTY_NOTICES.md) and [runtime package inventory](original/runtime-licenses.csv) for attribution and upstream terms. No source dataset or trained checkpoint is redistributed.
