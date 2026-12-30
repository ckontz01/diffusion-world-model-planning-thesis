"""Run python -B analyze.py NEW_TRIALS.csv [--prior ARCHIVED_TRIALS.csv].

The two transfer sets have distinct starts. Resample whole starts in increasing
index order independently, keeping all fits and all treatments paired.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np


PRIOR = (Path(__file__).resolve().parents[1] / "data" / "transfer27"
         / "ag27-results-9001285" / "trials.csv")
PRIOR_SHA = "39442e6dc991fbfac4bbbd9554231c8efb5b72b2309bc3643e8c56f5d2e28096"
SEED, REPS = 20261228, 50_000
FITS = (6101, 6102, 6103)
STARTS = {"Antigoal": range(50000, 50300), "StackT": range(51000, 51300)}
FLAGGED = {51099, 51179, 51235}
DENOISERS = ("d_free", "d_act")
LABELS = ("plain", "d_free_0.25", "d_act_0.25", "d_free_0.10", "d_act_0.10")
# Indices into LABELS. The last contrast changes both command access and weight.
CONTRASTS = [(i, 0) for i in range(1, 5)] + [(3, 1), (4, 2), (4, 3), (2, 1), (2, 3)]
PAIRED = ("episode start original_index replay_flagged t0 initial_sha256 target_sha256 "
          "initial_pixels_sha256 target_pixels_sha256 planner_seed environment_seed "
          "opening_sha256 opening_cost_sha256").split()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_rows(stream, prior, pairs):
    arms = DENOISERS + (("plain", "p_free", "p_act") if prior else ())
    rows = {}
    reader = csv.DictReader(stream)
    columns = reader.fieldnames or []
    required = PAIRED + "task goal index seed arm weight success25 success50 actions decisions".split()
    require(len(columns) == len(set(columns)) and set(required) <= set(columns), "CSV columns")
    for line, row in enumerate(reader, 2):
        label = f"{'archived' if prior else 'new'} line {line}: "
        g, i, s, arm = row["goal"], int(row["index"]), int(row["seed"]), row["arm"]
        require(row["task"] == "pusht" and g in STARTS and i in STARTS[g], label+"start")
        require(s in FITS and arm in arms, label+"arm/seed")
        require(float(row["weight"]) == (0 if arm == "plain" else .25 if prior else .10),
                label+"weight")
        require(int(row["replay_flagged"]) == int(i in FLAGGED), label+"replay flag")
        key = (g, i, s)
        ids = tuple(row[k] for k in PAIRED)
        if prior:
            pairs.setdefault(key, ids)
        require(all(ids) and pairs.get(key) == ids, label+"initial conditions or streams differ")
        key += (arm,)
        require(key not in rows, label+"duplicate trial")
        a, b, steps, decisions = (int(row[k]) for k in ("success25","success50","actions","decisions"))
        require(0 <= a <= b <= 1 and 1 <= steps <= 50 and (b or steps == 50)
                and a == (b and steps <= 25) and decisions == 1 + (steps > 25), label+"endpoint")
        rows[key] = (a, b)
    require(len(rows) == 600*len(FITS)*len(arms), "incomplete trial grid")
    return rows


def combine(prior, new):
    # dimensions: start, fit, treatment, horizon
    for goal, indices in STARTS.items():
        def cells(i, seed):
            key = (goal, i, seed)
            return ([prior[key+(arm,)] for arm in ("plain",)+DENOISERS]
                    + [new[key+(arm,)] for arm in DENOISERS])
        yield goal, np.array([[cells(i, s) for s in FITS] for i in indices], dtype=np.int16)


def bootstrap(rng, outcomes):
    # Count selected starts before aggregating to keep the memory footprint small.
    n = len(outcomes)
    totals = outcomes.sum(axis=1)
    draws = np.empty((REPS, totals.shape[1]), dtype=np.int64)
    for lo in range(0, REPS, 500):
        m = min(500, REPS-lo)
        ids = rng.integers(n, size=(m, n), dtype=np.int64)
        ids += np.arange(m)[:, None]*n
        weights = np.bincount(ids.ravel(), minlength=m*n).reshape(m, n)
        draws[lo:lo+m] = weights @ totals
    return draws


def summarize(rng, data):
    n = len(data)*len(FITS)
    by50 = data[:, :, :, 1]
    draws = bootstrap(rng, by50)
    rates = {}
    for j, label in enumerate(LABELS):
        a, b = map(int, data[:, :, j, :].sum(axis=(0, 1)))
        rates[label] = dict(count25=a, count50=b, pct25=100*a/n, pct50=100*b/n,
                            count50_by_seed=by50[:, :, j].sum(axis=0).tolist())
    effects = {}
    for lhs, rhs in CONTRASTS:
        diff = by50[:, :, lhs] - by50[:, :, rhs]
        ci = np.quantile((draws[:, lhs]-draws[:, rhs])*100/n, [.025, .975])
        effects[LABELS[lhs]+" - "+LABELS[rhs]] = dict(
            pp=int(diff.sum())*100/n, ci95_pp=ci.tolist(),
            wins=int((diff == 1).sum()), losses=int((diff == -1).sum()),
            pp_by_seed=(diff.sum(axis=0)*100/len(data)).tolist())
    return dict(starts=len(data), trials_per_condition=n, rates=rates, contrasts50=effects)


def analyze(old, new):
    rng = np.random.default_rng(SEED)
    data = dict(combine(old, new))
    full = {g: summarize(rng, x) for g, x in data.items()}
    keep = [i not in FLAGGED for i in STARTS["StackT"]]
    sensitivity = {"Antigoal": full["Antigoal"], "StackT": summarize(rng, data["StackT"][keep])}
    return dict(
        endpoint="success within 50 commands", seed_order=FITS,
        inference="Descriptive 95% paired percentile intervals, fixed fits, resample starts",
        rng="numpy.default_rng", seed=SEED, draws=REPS,
        draw_order=["Antigoal", "StackT", "StackT excluding flagged starts"],
        mixed_comparison="d_act_0.25 - d_free_0.10 changes both weight and command access",
        all_starts=full, excluded_indices=sorted(FLAGGED), excluding_flagged=sensitivity)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trials", type=Path)
    parser.add_argument("--prior", type=Path, default=PRIOR)
    args = parser.parse_args()
    require(digest(args.prior) == PRIOR_SHA, "archived trial file changed")
    pairs = {}
    with args.prior.open(encoding="utf-8-sig", newline="") as src:
        old = read_rows(src, True, pairs)
    with args.trials.open(encoding="utf-8-sig", newline="") as src:
        new = read_rows(src, False, pairs)
    report = analyze(old, new)
    report["sha256"] = {"prior": PRIOR_SHA, "new": digest(args.trials)}
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()

