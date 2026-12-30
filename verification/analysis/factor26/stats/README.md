# Paired Cube analysis

This script implements the analyses specified in the parent directory's `PLAN.md`. It reads complete logical trial records. It never fits a verifier or runs a planner.

## Running

From `factor26`, with Python, NumPy and pandas available, run

```text
python -B stats/test_analyze.py -v
python -B stats/analyze.py TRIALS.csv OUTPUTDIR --eligible eligible.tsv --tiers tiers.tsv
```

The two manifest arguments are optional. Supply both for the final analysis. The eligible manifest establishes the expected parents and offsets, including parents that might otherwise be missing from every method. The tier manifest establishes the P2/P3 labels. The upstream pipeline must verify the exclusions, reset predicate, render hashes, solver bank, world-model costs and weight selection. The analysis checks the reported reset flags, complete paired grid, settings, outcomes and reuse. Use a fresh output directory for each run.

Supply one logical CSV row per index, seed and method, including tuned conditions that reuse an existing outcome. The required columns are `index,episode,start,seed,tier,arm,weight,success25,success50,actions,t0`. Use integer 0/1 flags, and the number of commands through the first hit or 50 on failure. A success on command 50 counts. Logical row counts include reused outcomes and do not measure unique runs or compute.

## Interpreting the files

- `primary.csv` gives the single interaction at command 50 with the common weight of 0.25, pooled over parents and seeds. Positive values mean a larger action advantage when the proposed change is hidden. Either individual action advantage can have either sign.
- `equivalence.csv` tests whether the pooled fixed-weight D+ minus D0 90% interval lies strictly inside ±3 percentage points. The `not_established` label leaves equivalence unresolved. Evidence of improvement over plain must be assessed separately.
- `replication.csv` gives the three original-verifier contrasts with Bonferroni intervals at 1 − 0.05/3 coverage per contrast, plus descriptive 95% intervals.
- `rates.csv` gives arm-level rates. `paired.csv` gives pair differences with counts of unique successes and ties. `contrasts.csv` gives the fixed and development-selected interactions. All include commands 25 and 50 and descriptive 95% intervals. Filter to tier and seed both `all` for pooled results. The tier-specific rows pool seeds. The seed-specific rows pool tiers.
- `audit.json` records input digests, weights, verified tuned aliases, inference settings and whether the descriptive interval for the tuned interaction changes direction classification. Inspect the magnitude and both intervals as well.

Every bootstrap resamples parents in ascending index order, carrying all methods, seeds and both horizons together. It uses 50,000 draws of a NumPy PCG64 generator initialized with 20261226. Each subset uses its own parent count with the same seed. For one parent the script reports a point estimate with blank interval fields. No inference generalizes over new verifier training runs. Synthetic tests include direct bootstrap calculations and checks on data rejection. They make no predictions about the actual results.
