# Paired goal and search-budget analyses

This release contains three sets of analyses for *Evaluation Goals Reverse What Matters in Frozen World-Model Planning*. Recompute the estimates from the supplied data on a CPU. Once NumPy is installed, verification needs no network, simulator, model checkpoint, GPU or cluster account.

See [Sources and licenses](ASSETS.md) for the dataset and model records, [third-party notices](THIRD_PARTY_NOTICES.md) and [environment inventory](runtime-licenses.csv).

## Reproduce the analyses

Download the [tagged source ZIP](https://github.com/ckontz01/diffusion-world-model-planning-thesis/archive/refs/tags/v1.4-p1r1-20261213.zip) and extract it. Open a terminal in `docs/p1r1/analysis-supplement`. For a standalone copy, use the directory containing this README. Use Python 3.10 in a fresh environment. The reference dependency is NumPy 1.26.4.

```sh
python -m pip install -r requirements.txt
python verify.py
```

The second command checks the file hashes and matches seven arrays of PushT counts across analyses. It also checks the earlier two baselines for each shared start. In a full repository download it compares 30 block estimates with the earlier study record. After the checks pass, the command prints the original and matched PushT rates, median solver times and two paired comparisons. Run Python with assertions enabled.

| Analysis | Outputs to expect | Data and code |
| --- | --- | --- |
| Paired estimates | 361 verified values | [Per-start counts](counts.npz), [calculation](reproduce.py), [reference estimates](results.json) |
| Equal-budget follow-up and sensitivity checks | 432 verified values plus checks of the pilot and 144 evaluation jobs | [Documentation](budget/README.md), [paired outcomes](budget/budget.npz), [calculation](budget/verify.py), [reference estimates](budget/results.json) |
| Matched first round, PRISM, retraining and sensitivity checks | 954 verified values | [Data guide](CONTROLS.md), [outcomes](outcomes.npz), [calculation](controls.py), [reference estimates](controls.json) |

To print unrounded estimates, run `python reproduce.py`, `python budget/verify.py --json` or `python controls.py --json`. In a full download the controls are also checked against 406 values from three earlier study records. The [allocation ledger](compute.csv) covers the earlier and later studies. See [the data guide](CONTROLS.md) for units, denominators, seeds and scope.

## What the public data support

The control analyses add the unlearned first round, both training mixtures, the corrected PRISM comparison and the checks before replanning and against random selection. The equal-budget follow-up includes 25,200 closed-loop PushT outcomes, timings, checks of the initial proposals, reduced job summaries, the compute ledger and records of the cross-device diagnostic. The [experiment protocol](budget/experiment/PROTOCOL.md) distinguishes this exploratory comparison from the earlier studies. The launch example and reducer are provided for teams with the original simulation setup.

The [study index](https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/v1.0-p1r1-20261206/docs/p1r1) links the protocols, code and aggregate outcomes. The earlier [paired release](https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/v1.1-p1r1-20261212/docs/p1r1/analysis-supplement) supplies the same counts, calculation and reference estimates as the first row above. This supplement reproduces the listed analyses. It omits the trained models, full historical episodes, images and candidate trajectories needed to repeat all original experiments.

The original software and documentation are available under the [MIT License](LICENSE). Third-party assets retain their own terms.

## Earlier paired analyses

The per-start arrays in counts.npz contain success counts from zero through three per start, summed across the three trained-instance and random-stream blocks. The reduction preserves the paired start averages used by these analyses. It discards block identity. There are no images, states, action sequences or original episode identifiers.

* Each of the 14 keys without a double underscore describes a closed-loop goal set. The columns count successes for one diffusion draw, ranked diffusion at 300 and CEM at 9,000. The units are 400 starts per set except StackT with 392. PushT F and Cube F use rendered targets. DINO-WM shares the physical PushT starts. The earlier script uses three aggregate E10 counts for CubeDiagonal. The control calculation also gives that comparison from individual outcomes. It does not contribute to any interval in this package.
* Twelve keys of the form TEST__GOAL__ARM represent the 7,200 original first-decision banks. They store counts for S, L and A in that order. S uses the sequence with the lowest predicted cost, L the sequence with the lowest observed endpoint cost and A any successful sequence in the bank. Observed costs always use the terminal observation. terminal_native requires the task predicate at action 25. anytime_native permits a hit at actions 1 through 25.
* bank_success_totals holds a single additional aggregate per replay condition for the empirical random-selection rate R, with 360,000 candidate outcomes per condition. Its axes are test (terminal, anytime), goal (F, P20) and proposer (diffusion, tuned Gaussian, untuned Gaussian).
* vp_k300, gauss_tuned_k300 and gauss_k300 denote diffusion, the tuned Gaussian and the untuned Gaussian. The same row index links F and P20, all six replay conditions for each test, and the paired shifted goals M16 and M24. U, StackT and Antigoal are independent samples for pooling. Matching numerical row indices across unrelated sets do not imply shared starts.

Before reduction, episode records were aligned by evaluation index and seed. Physical start identity was checked across paired conditions. For replay, the selected index and hit steps agreed with all 7,200 original banks. Each bank comprised 300 candidate sequences. The counts suffice for these calculations. They cannot reconstruct trajectories, the crossed bootstrap, candidate-level rankings or all other reported analyses.

### Reading the paired results.json

* diff_cem gives the six-set mean planner gap and its interval. omit_one and external_mean give the leave-one-set-out estimates and the mean of StackT and Antigoal. All are in percentage points.
* paired gives the change from familiar goals for each named destination. The first entry is the change in the planner gap. The second is the change in ranking gain. The PushT M24 entry reproduces the direct F-to-M24 comparison. Other entries include auxiliary checks using this supplement's seed. The original study-level tests have their own random streams and multiplicity rules.
* set_gap and set_rank are the data for Figure 2. Each three-element vector is a point estimate followed by the lower and upper paired 95% percentile limits, in percentage points.
* survey_one_ranked_cem_pct gives the 15 descriptive success-rate triples in percent. Several comparisons share starts and models. The rates have no fitted decision threshold.
* replay gives R, S, L, A, the net gain L minus S, the residual A minus L, the recovered percentage of the gap and 95% intervals for the gain, residual and share, as in Tables 4 and 22. The share is a ratio of means recomputed within each bootstrap sample. The original replay used seed 2026102002 and 32-bit bootstrap indices.
* components gives the four columns of Table 23, ordered as total loss, availability loss, increase in reranking gain and increase in residual. The two rows of ci are the lower and upper limits. availability_share_pct divides availability loss by total loss. These percentages have a different denominator from the recovered shares above.

All intervals use 100,000 start resamples. The decomposition and new episode contrasts use seed 20261211. The script generates one shared bank resample across tests, goals and methods for each replicate. It resamples independent goal sets separately and weights them equally. The unrounded results may differ from the displayed values by the reported rounding precision.
