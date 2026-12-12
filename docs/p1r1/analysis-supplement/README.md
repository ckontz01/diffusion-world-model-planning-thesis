# Paired analyses for Evaluation Goals Reverse What Matters in Frozen World-Model Planning

This independent supplement reproduces selected paired estimates from stored outcomes. It requires Python and NumPy, with no network, simulator, model, GPU or original file paths. It is separate from the [public study index](https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/v1.0-p1r1-20261206/docs/p1r1).

## Run

Use this directory from the tagged repository. You can also download the [tagged source archive](https://github.com/ckontz01/diffusion-world-model-planning-thesis/archive/refs/tags/v1.1-p1r1-20261212.zip) and extract it. Open a terminal in `docs/p1r1/analysis-supplement` and run the following command.

    python reproduce.py

The script writes JSON to standard output. To compare all of its numeric results with the supplied results.json, run the following instead.

    python verify.py

The reference build used NumPy 1.26.4. The check allows for small floating point differences. The order and type of random draws are specified in the script.

## Data

The per-start arrays in counts.npz contain success counts from zero through three per start, summed across the three trained-instance and random-stream blocks. The reduction preserves the paired start averages used by these analyses. It discards block identity. There are no images, states, action sequences or original episode identifiers.

* Each of the 14 keys without a double underscore describes a closed-loop goal set. The columns count successes for one diffusion draw, ranked diffusion at 300 and CEM at 9,000. The units are 400 starts per set except StackT with 392. PushT F and Cube F use rendered targets. DINO-WM shares the physical PushT starts. The 15th comparison, CubeDiagonal, uses only the three published aggregate E10 counts in the script. It does not contribute to any interval in this package.
* Twelve keys of the form TEST__GOAL__ARM represent the 7,200 original first-decision banks. They store counts for S, L and A in that order. S uses the sequence with the lowest predicted cost, L the sequence with the lowest observed endpoint cost and A any successful sequence in the bank. Observed costs always use the terminal observation. terminal_native requires the task predicate at action 25. anytime_native permits a hit at actions 1 through 25.
* bank_success_totals holds a single additional aggregate per replay condition for the empirical random-selection rate R, with 360,000 candidate outcomes per condition. Its axes are test (terminal, anytime), goal (F, P20) and proposer (diffusion, tuned Gaussian, untuned Gaussian).
* vp_k300, gauss_tuned_k300 and gauss_k300 denote diffusion, the tuned Gaussian and the untuned Gaussian. The same row index links F and P20, all six replay conditions for each test, and the paired shifted goals M16 and M24. U, StackT and Antigoal are independent samples for pooling. Matching numerical row indices across unrelated sets do not imply shared starts.

Before reduction, episode records were aligned by evaluation index and seed. Physical start identity was checked across paired conditions. For replay, the selected index and hit steps agreed with all 7,200 original banks. Each bank comprised 300 candidate sequences. The counts suffice for these calculations. They cannot reconstruct trajectories, the crossed bootstrap, candidate-level rankings or all other reported analyses.

## Reading results.json

* diff_cem gives the six-set mean planner gap and its interval. omit_one and external_mean give the leave-one-set-out estimates and the mean of StackT and Antigoal. All are in percentage points.
* paired gives the change from familiar goals for each named destination. The first entry is the change in the planner gap. The second is the change in ranking gain. The PushT M24 entry reproduces the direct F-to-M24 comparison. Other entries include auxiliary checks using this supplement's seed. The original study-level tests have their own random streams and multiplicity rules.
* set_gap and set_rank are the data for Figure 2. Each three-element vector is a point estimate followed by the lower and upper paired 95% percentile limits, in percentage points.
* survey_one_ranked_cem_pct gives the 15 descriptive success-rate triples in percent. Several comparisons share starts and models. The rates have no fitted decision threshold.
* replay gives R, S, L, A, the net gain L minus S, the residual A minus L, the recovered percentage of the gap and 95% intervals for the gain, residual and share, as in Tables 3 and 21. The share is a ratio of means recomputed within each bootstrap sample. The original replay used seed 2026102002 and 32-bit bootstrap indices.
* components gives the four columns of Table 22, ordered as total loss, availability loss, increase in reranking gain and increase in residual. The two rows of ci are the lower and upper limits. availability_share_pct divides availability loss by total loss. These percentages have a different denominator from the recovered shares above.

All intervals use 100,000 start resamples. The decomposition and new episode contrasts use seed 20261211. The script generates one shared bank resample across tests, goals and methods for each replicate. It resamples independent goal sets separately and weights them equally. The unrounded results may differ from the displayed values by the reported rounding precision.
