#!/usr/bin/env python3
"""Prospective paired Cube analysis. See ../PLAN.md. All differences use percentage points."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

SEEDS = (6101, 6102, 6103)
TIERS = ("P2", "P3")
FACTORS = ("d_act", "d_free", "p_act", "p_free")
ARMS = ("plain", "rdx", "masked", "permuted", "free") + FACTORS + tuple(a+"_opt" for a in FACTORS)
I = {arm: i for i, arm in enumerate(ARMS)}
GRID = (0., .005, .04, .07, .1, .25, .5, 1., 2.)
REPLICATION = (("rdx", "masked"), ("rdx", "permuted"), ("rdx", "free"))
PAIRS = (REPLICATION + (("masked", "permuted"),) +
         tuple((a, "plain") for a in ARMS[1:]) +
         tuple((x+s, y+s) for s in ("", "_opt") for x, y in (
             ("p_act", "p_free"), ("d_act", "d_free"),
             ("d_act", "p_act"), ("d_free", "p_free"))) +
         tuple((a+"_opt", a) for a in FACTORS))
B, RNG_SEED = 50_000, 20261226
MARGIN_PP = 3.0
INT_FIELDS = "index episode start seed success25 success50 actions t0".split()


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_rows(path, fields, sep=","):
    """Permit extra metadata but reject malformed CSVs rather than guessing a shifted index."""
    with Path(path).open(encoding="utf-8-sig", newline="") as src:
        reader = csv.reader(src, delimiter=sep, strict=True)
        header = next(reader, [])
        require(len(header) == len(set(header)) and set(fields).issubset(header),
                f"{path}: missing or duplicate columns")
        rows = []
        for i, row in enumerate(reader, 2):
            require(len(row) == len(header), f"{path}: incorrect column count at row {i}")
            rows.append(row)
    require(rows, f"{path}: empty table")
    return pd.DataFrame(rows, columns=header)[fields]


def integers(frame, cols):
    for col in cols:
        require(frame[col].str.fullmatch("[0-9]+").all(), f"invalid integer in {col}")
        frame[col] = frame[col].astype("int64")


def load(trials, eligible=None, tiers=None):
    """Check all logical labels, including the labels of settings that reuse other trials."""
    q = read_rows(trials, INT_FIELDS + ["tier", "arm", "weight"])
    integers(q, INT_FIELDS)
    require(q["index"].ge(30000).all(), "index below 30000")
    require(q.tier.isin(TIERS).all() and q.seed.isin(SEEDS).all() and q.arm.isin(ARMS).all(),
            "unrecognized tier, seed, or arm")
    require(q.t0.eq(0).all(), "goal already met at reset")
    require(q.success25.isin([0, 1]).all() and q.success50.isin([0, 1]).all(), "invalid hit flag")
    require(q.actions.between(1, 50).all() and (q.success50.eq(1) | q.actions.eq(50)).all() and
            q.success25.eq(q.success50.eq(1) & q.actions.le(25)).all(), "inconsistent hit time or budget")
    meta = q[["index", "episode", "start", "tier"]].drop_duplicates().sort_values("index")
    n = len(meta)
    require(1 <= n <= 300 and meta["index"].is_unique and meta.episode.is_unique,
            "inconsistent start identity, repeated parent, or more than 300 starts")
    if eligible is not None:
        m = read_rows(eligible, ["eval_index", "episode_id", "start_step"], "\t")
        integers(m, list(m))
        require(np.array_equal(m.sort_values("eval_index").to_numpy(), meta.iloc[:, :3].to_numpy()),
                "eligible manifest and trial parents differ")
    if tiers is not None:
        t = read_rows(tiers, ["eval_index", "episode_id", "tier"], "\t")
        integers(t, ["eval_index", "episode_id"])
        require(t.eval_index.is_unique and t.episode_id.is_unique, "duplicate tier assignment")
        subset = t[t.eval_index.isin(meta["index"])].sort_values("eval_index")
        require(np.array_equal(subset.to_numpy(), meta[["index", "episode", "tier"]].to_numpy()),
                "tier manifest and trial parents differ")
    require(not q.duplicated(["index", "seed", "arm"]).any(), "duplicate logical trial")
    require(len(q) == n * len(SEEDS) * len(ARMS), "incomplete paired grid")
    q["weight"] = pd.to_numeric(q.weight, errors="raise")
    require(q.weight.isin(GRID).all() and q.groupby("arm").weight.nunique().eq(1).all(),
            "each arm needs one common grid weight")
    weights = {a: float(q.loc[q.arm == a, "weight"].iloc[0]) for a in ARMS}
    require(weights["plain"] == 0 and all(weights[a] == .25 for a in ARMS[1:9]),
            "invalid fixed or plain weight")
    order = pd.MultiIndex.from_product([meta["index"], SEEDS, ARMS], names=["index", "seed", "arm"])
    cube = (q.set_index(order.names).loc[order, ["success25", "success50", "actions"]]
            .to_numpy(dtype=np.int32).reshape(n, len(SEEDS), len(ARMS), 3))
    reuse = {}
    for arm in FACTORS:
        opt = arm + "_opt"
        if weights[opt] in (0., .25):
            source = arm if weights[opt] == .25 else "plain"
            require(np.array_equal(cube[:, :, I[opt]], cube[:, :, I[source]]),
                    f"outcomes or action counts differ for {opt} and {source} at reused weight")
            reuse[opt] = source
    # Return shape [parent, seed, horizon, arm] in increasing manifest index order.
    return cube[..., :2].transpose(0, 1, 3, 2), meta.tier.to_numpy(), weights, reuse


def bootstrap(y):
    """One draw of parent multiplicities for every outcome, seed and method in a group."""
    n = len(y)
    if n < 2:
        return None
    rng = np.random.Generator(np.random.PCG64(RNG_SEED))
    result = np.empty((B, *y.shape[1:]), dtype=np.int32)
    rows = y.reshape(n, -1).astype(np.int32)
    for lo in range(0, B, 512):
        count = min(B - lo, 512)
        draw = rng.integers(0, n, size=(count, n), dtype=np.int64)
        draw += np.arange(count)[:, None] * n
        freq = np.bincount(draw.ravel(), minlength=count*n).reshape(count, n)
        result[lo:lo+count] = (freq.astype(np.int32) @ rows).reshape(count, *y.shape[1:])
    return result


def percentile(values, trials, alpha=.05):
    if values is None:
        return None, None
    lo, hi = np.percentile(values, [50 * alpha, 100 - 50 * alpha])
    return float(lo * 100 / trials), float(hi * 100 / trials)


def direction(lo, hi):
    if lo is None:
        return "insufficient_parents"
    if lo > 0:
        return "greater_for_state_only"
    if hi < 0:
        return "greater_with_noisy_change"
    return "uncertain"


def equivalence(lo, hi):
    if lo is None:
        return "insufficient_parents"
    return ("within_margin" if -MARGIN_PP < lo and hi < MARGIN_PP else "not_established")


def interaction(x, suffix=""):
    """Accepts successes or sums with arm as the final axis. No subtraction of CI endpoints."""
    return ((x[..., I["p_act"+suffix]] - x[..., I["p_free"+suffix]]) -
            (x[..., I["d_act"+suffix]] - x[..., I["d_free"+suffix]]))


def summarize(out, x, draws, tier, seed, horizon, weights):
    n, nseeds = x.shape[:2]
    total = n * nseeds
    main = tier == "all" and seed == "all" and horizon == 50
    meta = dict(tier=tier, seed=seed, horizon=horizon, parents=n, trials=total)
    for arm, k in I.items():
        count = int(x[..., k].sum())
        lo, hi = percentile(None if draws is None else draws[:, k], total)
        out["rates"].append(dict(**meta, arm=arm, weight=weights[arm], successes=count,
                                 rate_pct=100*count/total, lower95_pct=lo, upper95_pct=hi))

    for arm, ref in PAIRS:
        a, b = I[arm], I[ref]
        delta = x[..., a] - x[..., b]
        boot = None if draws is None else draws[:, a] - draws[:, b]
        lo, hi = percentile(boot, total)
        wins, losses = int((delta > 0).sum()), int((delta < 0).sum())
        both = int((x[..., a] * x[..., b]).sum())
        pair = dict(**meta, lhs=arm, rhs=ref, lhs_weight=weights[arm], rhs_weight=weights[ref],
                    lhs_only=wins, rhs_only=losses, both=both, neither=total-wins-losses-both,
                    difference_pp=100*(wins-losses)/total, lower95_pp=lo, upper95_pp=hi)
        out["paired"].append(pair)
        if main and (arm, ref) in REPLICATION:
            low, high = percentile(boot, total, alpha=.05/len(REPLICATION))
            out["replication"].append(dict(**pair, lower_bonferroni_pp=low, upper_bonferroni_pp=high))
        if main and (arm, ref) == ("d_act", "d_free"):
            low, high = percentile(boot, total, alpha=.10)
            out["equivalence"].append(dict(**pair, lower90_pp=low, upper90_pp=high, margin_pp=MARGIN_PP,
                                           decision=equivalence(low, high)))
    for suffix, setting in [("", "fixed"), ("_opt", "development")]:
        diff = interaction(x, suffix)
        boot = None if draws is None else interaction(draws, suffix)
        lo, hi = percentile(boot, total)
        row = dict(**meta, setting=setting, difference_pp=100*int(diff.sum())/total,
                   lower95_pp=lo, upper95_pp=hi)
        out["contrasts"].append(row)
        if main and setting == "fixed":
            out["primary"].append(dict(**row, decision=direction(lo, hi)))


def analyze(y, tiers, weights):
    out = {k: [] for k in ("primary", "replication", "equivalence", "contrasts", "paired", "rates")}
    for tier in ("all", *TIERS):
        sample = y if tier == "all" else y[tiers == tier]
        if not len(sample):
            continue
        boot = bootstrap(sample)
        # Reuse the exact pooled draws for the three per-seed summaries.
        for seed in (("all", *SEEDS) if tier == "all" else ("all",)):
            sel = slice(None) if seed == "all" else slice(SEEDS.index(seed), SEEDS.index(seed)+1)
            totals = None if boot is None else boot[:, sel].sum(axis=1, dtype=np.int32)
            for h, horizon in enumerate((25, 50)):
                summarize(out, sample[:, sel, h], None if totals is None else totals[:, h],
                          tier, seed, horizon, weights)
    return out


def run(trials, output, eligible=None, tiers=None):
    y, labels, weights, reuse = load(trials, eligible, tiers)
    result = analyze(y, labels, weights)
    tuned = next(r for r in result["contrasts"] if r["tier"] == r["seed"] == "all"
                 and r["setting"] == "development" and r["horizon"] == 50)
    tuned_direction = direction(tuned["lower95_pp"], tuned["upper95_pp"])
    primary = result["primary"][0]
    plan = Path(__file__).resolve().parent.parent / "PLAN.md"
    audit = dict(trials_sha256=sha(trials), script_sha256=sha(__file__),
                 plan_sha256=sha(plan) if plan.exists() else None,
                 eligible_sha256=sha(eligible) if eligible else None,
                 tiers_sha256=sha(tiers) if tiers else None,
                 numpy_version=np.__version__, pandas_version=pd.__version__,
                 parents=len(y), parents_by_tier={t: int((labels == t).sum()) for t in TIERS},
                 logical_trials=int(np.prod(y.shape[:2])*len(ARMS)),
                 seeds=SEEDS, weights=weights, verified_tuned_reuse=reuse,
                 bootstrap=dict(repetitions=B, bit_generator="PCG64", seed=RNG_SEED,
                                unit="parent", parent_order="ascending index",
                                quantiles="linear", replication_alpha=.05/len(REPLICATION)),
                 interaction="(p_act - p_free) - (d_act - d_free)",
                 primary=primary, equivalence=result["equivalence"][0],
                 weight_sensitivity=tuned, descriptive_tuned_direction=tuned_direction,
                 tuned_direction_changed=tuned_direction != primary["decision"],
                 scope=("All decisions are conditional on fitted networks. One-parent intervals are blank. "
                        "Complete within-parent grids and reuse checked. Entire missing parents require --eligible. "
                        "Upstream checks cover opening pools, rendering, reset distances and development selection."))
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    for key, rows in result.items():
        with (output/(key+".csv")).open("x", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    with (output/"audit.json").open("x", encoding="utf-8") as stream:
        json.dump(audit, stream, indent=2, allow_nan=False)
        stream.write("\n")
    return audit


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("trials", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--eligible", type=Path, help="frozen eligible.tsv to check all parent IDs and offsets")
    ap.add_argument("--tiers", type=Path, help="tiers.tsv to check parent partition labels")
    args = ap.parse_args()
    report = run(args.trials, args.output, args.eligible, args.tiers)
    print(json.dumps({k: report[k] for k in ("primary", "equivalence", "weight_sensitivity",
                                            "tuned_direction_changed")}, indent=2))
