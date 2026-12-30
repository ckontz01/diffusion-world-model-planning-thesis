# Paired verifier comparisons

Run these commands from this folder with Python 3.10 or later, NumPy and pandas. The [parent package](../../README.md) includes the archived trials and [tested package versions](../../requirements.txt).

```sh
python -B analyze.py --out results
python -B pusht.py --out results
python -B -m unittest test_analysis
```

Both analyses accept `--data DIR` to point to a different copy of [analysis/data](../../analysis/data/). Without `--out`, each script prints its contrasts to standard output. To check the original Cube comparison alone, use `python -B analyze.py --original-only`. No GPU or simulator is needed.

## Cube

The outcome is success within 50 commands. Each start contributes three trials per arm, one for each paired seed (6101–6103). Copy only scores a noisy version of the predicted change without using explicit commands. ACID and round trip predict actions from states. Forward predicts the successor from state and action. The penalties use their previously selected weights.

| Arm | Weight | Original sample | Follow-up sample |
|---|---:|---|---|
| Plain CEM | 0 | `screen.csv`, plain | `factor26/trials.csv`, plain |
| Copy only | 0.25 | `intervene.csv`, free in cube_old | `factor26/trials.csv`, d_free |
| ACID | 0.50 | `screen.csv`, acid | [trials.csv](trials.csv), acid |
| Round trip | 0.25 | `screen.csv`, rtc | [trials.csv](trials.csv), rtc |
| Forward | 0.10 | `screen.csv`, forward | [trials.csv](trials.csv), forward |

The original comparison is exploratory. Of 300 starts, 169 began outside the goal. The `original_unmet` rows show that subset again. The follow-up uses 300 other episodes, all initially outside the goal. Outcomes for copy only and plain CEM on these starts were already known before running the three comparators. Do not count the subset as a new sample or pool it with the original 300.

The script checks trial completeness, episode and step identities, seeds, weights, reset status and stopping times. The two original files share plain and matched records, which must agree. On the follow-up, all arms must also share opening-plan, opening-cost and Cube bank hashes for each paired start and seed. The new CSV contains only the three additional arms. Its `first_seconds` column records the time for the first planning decision.

- `cube-rates.csv` gives success counts overall and by seed.
- `cube.csv` gives left minus right in percentage points. A win is a success for the left arm only. Losses, ties and per-seed contrasts use the same paired trials.

For each comparison the script sums the three signed trial differences within each start. It then convolves the histogram of these integer sums with itself to obtain the distribution of totals from drawing *n* starts with replacement from *n* observed starts. The coefficients count ordered resamples and sum to *n* raised to the power *n*. The quantile is the smallest total whose cumulative probability reaches the requested level. Dividing by 3*n* and multiplying by 100 gives percentage points. This computes the discrete bootstrap distribution exactly. Statistical coverage is still approximate.

The three copy-only comparisons within each sample use Bonferroni-adjusted 98⅓% percentile intervals (tail probability 1/120). The four comparisons with plain CEM use descriptive 95% intervals (tail probability 1/40). All intervals condition on the trained fits and selected weights. Adjustment does not address the retrospective choice of the original comparisons.

### Results on 300 initially unmet goals

Each row uses the same 900 trials. The third column compares each verifier with plain CEM in percentage points. The last column gives the three planned comparisons with paired 98.33% intervals.

| Method | Successes | Gain over CEM | Copy only minus method |
|---|---:|---:|---:|
| Plain CEM | 473 | — | — |
| ACID | 583 | +12.22 | +14.56 [9.44, 19.78] |
| Round trip | 590 | +13.00 | +13.78 [9.33, 18.44] |
| Forward | 688 | +23.89 | +2.89 [0.44, 5.44] |
| Copy only | 714 | +26.78 | — |

The closest comparison was with Forward. Copy only won 50 trials that Forward lost, and Forward won 24 that copy only lost. All three seeds favored copy only. The methods have different training targets and computational costs. The four-input experiment isolates the contribution of commands more directly.

The [plan](PLAN.md) was written privately before the three additional runs. The [compute ledger](compute.csv) covers 54 jobs of 50 trials each, totaling 7.38 GPU-hours. See [trial counts](tables/cube-rates.csv), [paired estimates](tables/cube.csv) and [implementation](implementation/).

## PushT

[pusht.py](pusht.py) is a separate, post hoc analysis of existing trials. It writes `pusht.csv` with contrasts in percentage points and descriptive 95% intervals. The four input conditions all have access to the current state. At the common weight of 0.25, `p_free` has neither additional input, `p_act` has commands, `d_free` has the noisy copy and `d_act` has both. Plain CEM has no penalty. The suffix in `copy10` and `both10` indicates a weight of 0.10.

| Sample | Archived records under analysis/data | Goals |
|---|---|---|
| Main | `inputs26/ivresults-*`, `follow27/pt27-results-*` | Demonstration and controller |
| Replay | `transfer27/rp27-results-*` | Demonstration and controller |
| External | `transfer27/ag27-results-*`, `anygoal28/ag28-results-*` | Antigoal and StackT |

Each sample and goal contributes 300 starts with three seeds per start. The script checks pooling identities using states, targets, seeds and opening hashes. The groups below reuse those observations.

- `demos` averages the two demonstration samples. `shifted_four` averages the two controller samples, Antigoal and StackT. These pools have different compositions.
- `matched_three` uses the main controller sample, Antigoal and StackT at **both** weights. The replay has no copy-only run at 0.10. Compare the effect of changing the weight within these three samples.
- `paired_goal_change` subtracts the demonstration contrast from the controller contrast within each start of the main and replay samples. External windows have no paired demonstration. Raw single-arm totals are blank for this difference of differences.

The analysis draws 50,000 bootstrap samples within each stratum in the order main, replay, Antigoal and StackT, using one PCG64 stream seeded with 20261230. It retains all three seeds, arms, weights and paired goals within a start. Each stratum has equal weight in a pool. Interval endpoints use linear interpolation at the 2.5th and 97.5th percentiles. Positive and negative counts refer to the sign of the trial-level contrast. These analyses describe the observed tasks and fits. Goal generation, travel distance and horizon vary together.
