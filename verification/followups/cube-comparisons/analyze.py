"""Compare copy-only with inverse and forward penalties on paired Cube trials."""
from argparse import ArgumentParser
from bisect import bisect_left
from itertools import accumulate
from pathlib import Path

import numpy as np
import pandas as pd

from paired import (COLUMNS, DATA, HERE, KEYS, SEEDS, bank, check, check_matched,
                    emit, validate)

CONTROLS = {"acid": .50, "rtc": .25, "forward": .10}
WEIGHTS = {"plain": 0., "copy": .25, **CONTROLS}
HASHES = ["opening_sha256", "opening_cost_sha256", "cube_bank_sha256"]


def exact_interval(delta, tail_denominator):
    """Integer convolution of the paired start bootstrap. Each tail has mass 1/d."""
    n = len(delta)
    check(delta.shape == (n, 3) and n > 0, "Expected three seed differences per start")
    check(np.isin(delta, [-1, 0, 1]).all(), "Differences must be binary outcome contrasts")
    per_start = delta.sum(axis=1).astype(int)
    offset = int(per_start.min())
    # The coefficient at j counts draws with sum n*offset + j. Object arrays
    # preserve Python's arbitrary-precision integers throughout convolution.
    hist = np.array(np.bincount(per_start - offset).tolist(), dtype=object)
    ways = np.array([1], dtype=object)
    for _ in range(n):
        ways = np.convolve(ways, hist)
    cdf = list(accumulate(ways))
    total = n ** n
    check(cdf[-1] == total, "Bootstrap mass mismatch")

    def quantile(p):
        rank = (total * p + tail_denominator - 1) // tail_denominator
        units = n * offset + bisect_left(cdf, rank)
        return units * 100. / delta.size

    return quantile(1), quantile(tail_denominator - 1)


def original(data):
    screen = pd.read_csv(data / "screen.csv")
    screen = screen[(screen.task == "cube") & (screen.goal == "F")]
    intervention = pd.read_csv(data / "intervene.csv")
    intervention = intervention[(intervention.group == "cube_old")
                                & (intervention.task == "cube") & (intervention.goal == "F")]
    # Plain and the original matched network occur in both archives. Check
    # their full outcome histories before taking the free refit from the latter.
    repeated = ["plain", "rdx"]
    for field in (screen, intervention):
        validate(field[field.arm.isin(repeated)], {"plain": 0., "rdx": .25}, "repeated controls")
    def common(frame):
        return frame.loc[frame.arm.isin(repeated), COLUMNS].sort_values(KEYS + ["arm"]).reset_index(drop=True)
    check(common(screen).equals(common(intervention)), "Repeated archived outcomes differ")
    rows = pd.concat([screen.loc[screen.arm.isin(["plain", *CONTROLS]), COLUMNS],
                      intervention.loc[intervention.arm == "free", COLUMNS]], ignore_index=True)
    rows["arm"] = rows.arm.replace({"free": "copy"})
    validate(rows, WEIGHTS, "original Cube")
    check(rows.loc[rows.t0 == 0, "index"].nunique() == 169, "Original unmet subset mismatch")
    return rows


def followup(data, trials):
    baseline = pd.read_csv(data / "factor26" / "trials.csv")
    baseline = baseline[baseline.arm.isin(["d_free", "plain"])].copy()
    baseline["arm"] = baseline.arm.replace({"d_free": "copy"})
    validate(baseline, {"plain": 0., "copy": .25}, "archived follow-up starts")
    extra = pd.read_csv(trials)
    validate(extra, CONTROLS, "new comparator runs")
    rows = pd.concat([baseline, extra], ignore_index=True)
    validate(rows, WEIGHTS, "follow-up Cube")
    check(rows.t0.eq(0).all(), "A follow-up goal was met at reset")
    check(np.isfinite(rows.first_seconds).all() and (rows.first_seconds > 0).all(),
          "Missing first-decision timing")
    for key in HASHES:
        check(rows[key].str.fullmatch("[0-9a-f]{64}", na=False).all(), f"Malformed {key}")
    check_matched(rows, HASHES, "follow-up Cube")
    return rows


def summarize(name, frame):
    results = bank(frame)
    rates, contrasts = [], []
    for arm, weight in WEIGHTS.items():
        x = results[arm]
        rates.append(dict(sample=name, arm=arm, weight=weight, starts=len(x), trials=x.size,
                          successes=int(x.sum()), success_pct=100. * x.mean(),
                          **{f"n_{s}": int(x[:, j].sum()) for j, s in enumerate(SEEDS)}))
    # Three comparisons with copy-only share the error budget. Comparisons
    # against plain CEM are separate descriptive estimates.
    pairs = [("copy", arm, 120) for arm in CONTROLS]
    pairs.extend((arm, "plain", 40) for arm in WEIGHTS if arm != "plain")
    for left, right, denominator in pairs:
        d = results[left] - results[right]
        lo, hi = exact_interval(d, denominator)
        detail = {}
        for j, s in enumerate(SEEDS):
            z = d[:, j]
            detail[f"wins_{s}"] = int((z == 1).sum())
            detail[f"losses_{s}"] = int((z == -1).sum())
            detail[f"pp_{s}"] = 100. * z.mean()
        contrasts.append(dict(sample=name, left=left, right=right, starts=len(d), trials=d.size,
                              left_successes=int(results[left].sum()), right_successes=int(results[right].sum()),
                              wins=int((d == 1).sum()), losses=int((d == -1).sum()), ties=int((d == 0).sum()),
                              pp=100. * d.mean(), confidence_pct=100. * (1 - 2 / denominator),
                              low_pp=lo, high_pp=hi, **detail))
    return rates, contrasts


def analyze(data, trials):
    old = original(data)
    groups = {"original": old, "original_unmet": old[old.t0 == 0]}
    if trials is not None:
        new = followup(data, trials)
        check(set(old.episode).isdisjoint(new.episode), "Overlapping Cube test episodes")
        groups["followup_unmet"] = new
    rates, contrasts = [], []
    for name, records in groups.items():
        a, b = summarize(name, records)
        rates.extend(a)
        contrasts.extend(b)
    return rates, contrasts


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA, help="Archived analysis/data directory")
    parser.add_argument("--trials", type=Path, default=HERE / "trials.csv")
    parser.add_argument("--original-only", action="store_true", help="Skip the new comparators")
    parser.add_argument("--out", type=Path, help="Output folder. Default prints the contrast table.")
    args = parser.parse_args()
    rates, comparisons = analyze(args.data, None if args.original_only else args.trials)
    if args.out:
        emit(rates, args.out, "cube-rates.csv")
    emit(comparisons, args.out, "cube.csv")


if __name__ == "__main__":
    main()
