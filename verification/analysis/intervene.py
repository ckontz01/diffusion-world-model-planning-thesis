#!/usr/bin/env python3
"""Paired action-input analysis. Run as python report.py FLAT_CSV OUTPUT_DIR."""
import argparse
import csv
import hashlib
import json
import os
import tempfile
from itertools import combinations
from pathlib import Path

import numpy as np


GROUPS = {
    "push_new": ("pusht", ("F", "M16"), 300),
    "cube_new": ("cube", ("F",), 31),
    "cube_old": ("cube", ("F",), 300),
}
SEEDS = (6101, 6102, 6103)
WEIGHT = dict(plain=0., rdx=.25, masked=.25, permuted=.25, free=.25)
ARMS = tuple(WEIGHT)
PRIMARY = (("rdx", "masked"), ("rdx", "permuted"), ("rdx", "free"))
PAIRS = tuple(combinations(ARMS[1:], 2)) + tuple((a, "plain") for a in ARMS[1:])
BOOT_SEED, B = 20261225, 50_000
TAIL = .05 / (2 * len(PRIMARY))
FIELDS = "group task goal seed index episode start arm weight t0 success25 success50 actions zero_alias".split()
ROWS = sum(len(goals)*n for _, goals, n in GROUPS.values()) * len(SEEDS) * len(ARMS)


def check(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def integer(value):
    check(isinstance(value, str) and value.isascii() and value.isdecimal(), f"Invalid integer {value!r}")
    return int(value)


def load(path):
    starts = {g: {} for g in GROUPS}
    owners, initial, results = {}, {}, {}
    with path.open(newline="", encoding="utf-8-sig") as src:
        reader = csv.DictReader(src)
        h = reader.fieldnames or []
        check(set(FIELDS) <= set(h) and len(h) == len(set(h)), "Invalid header")
        for line, r in enumerate(reader, 2):
            check(None not in r and line <= ROWS + 1, f"Extra data at line {line}")
            g, task, goal, arm = (r[k] for k in ("group", "task", "goal", "arm"))
            check(g in GROUPS and task == GROUPS[g][0] and goal in GROUPS[g][1], f"Wrong group at {line}")
            seed, idx, ep, step = (integer(r[k]) for k in ("seed", "index", "episode", "start"))
            check(seed in SEEDS and arm in ARMS, f"Unknown seed or arm at {line}")
            check(float(r["weight"]) == WEIGHT[arm] and r["zero_alias"] == "0", f"Weight or alias at {line}")
            check(starts[g].setdefault(idx, (ep, step)) == (ep, step), f"Start identity at {line}")
            # Cube cohorts may use different local indices but must never share parent episodes.
            check(owners.setdefault((task, ep), (g, idx)) == (g, idx), f"Reused parent at {line}")
            check(all(r[k] in ("0", "1") for k in ("t0", "success25", "success50")), f"Hit flag at {line}")
            t0, early, full = (int(r[k]) for k in ("t0", "success25", "success50"))
            n = integer(r["actions"])
            check(1 <= n <= 50 and (full or n == 50) and early == int(full and n <= 25),
                  f"Hit time or budget at {line}")
            check(initial.setdefault((g, idx, goal), t0) == t0, f"Initial predicate at {line}")
            key = g, idx, goal, seed, arm
            check(key not in results, f"Duplicate trial at {line}")
            results[key] = early, full, n
    check(len(results) == ROWS, f"Expected {ROWS} rows, found {len(results)}")
    blocks = {}
    for g, (_, goals, size) in GROUPS.items():
        check(len(starts[g]) == size, f"Expected {size} distinct starts in {g}")
        x = np.empty((size, len(goals), len(SEEDS), len(ARMS), 3), dtype=np.int16)
        t0 = np.empty((size, len(goals)), dtype=bool)
        for i, idx in enumerate(sorted(starts[g])):
            for j, goal in enumerate(goals):
                t0[i, j] = initial[g, idx, goal]
                for k, seed in enumerate(SEEDS):
                    for a, arm in enumerate(ARMS):
                        x[i, j, k, a] = results[g, idx, goal, seed, arm]
        blocks[g] = x, t0
    return blocks


def bootstrap(counts):
    """Draw parents only. Each sampled row carries both horizons, all arms, goals and seeds."""
    n = len(counts)
    if n < 2:
        return None
    rng = np.random.Generator(np.random.PCG64(BOOT_SEED))
    out = np.empty((B, *counts.shape[1:]), dtype=np.int32)
    scores = counts.reshape(n, -1).astype(np.int32)
    for lo in range(0, B, 512):
        hi = min(lo + 512, B)
        # Convert the same PCG64 index draws to start multiplicities for all outcomes.
        idx = rng.integers(0, n, size=(hi-lo, n), dtype=np.int64)
        idx += n * np.arange(hi-lo)[:, None]
        freq = np.bincount(idx.ravel(), minlength=(hi-lo)*n).reshape(hi-lo, n)
        out[lo:hi] = (freq.astype(np.int32) @ scores).reshape(hi-lo, *counts.shape[1:])
    return out


def scopes(blocks):
    for group, (task, goals, _) in GROUPS.items():
        x, t0 = blocks[group]
        views = [(goal, slice(j, j+1)) for j, goal in enumerate(goals)]
        if len(goals) > 1:
            views.insert(0, ("paired_goals", slice(None)))
        for goal, cols in views:
            hits = t0[:, cols]
            for subset, keep in (("all", np.ones(len(x), bool)),
                                 ("initially_unmet", ~hits.any(axis=1)),
                                 ("initially_met", hits.all(axis=1))):
                sub = x[keep, cols]
                meta = dict(group=group, task=task, goal=goal, subset=subset,
                            parents=len(sub), goal_pairs=hits[keep].size,
                            arm_trials=hits[keep].size * len(SEEDS), t0_hits=int(hits[keep].sum()))
                yield meta, sub


def summarize(blocks):
    rates, paired, seeds, primary = [], [], [], []
    for meta, x in scopes(blocks):
        total = meta["arm_trials"]
        counts = x[..., :2].sum(axis=(1, 2), dtype=np.int32)
        boot = bootstrap(counts)

        def percent(v):
            return 100 * int(v) / total if total else None

        def interval(v, tail=.025):
            if v is None:
                return None, None
            q = np.quantile(v, [tail, 1-tail], method="linear")
            return tuple(float(value)*100/total for value in q)

        for a, arm in enumerate(ARMS):
            r = dict(**meta, arm=arm, weight=WEIGHT[arm],
                     initial_pct=percent(meta["t0_hits"] * len(SEEDS)),
                     mean_actions=float(x[..., a, 2].mean()) if total else None)
            for h, horizon in enumerate((25, 50)):
                hits = int(counts[:, a, h].sum())
                lo, hi = interval(boot[:, a, h] if boot is not None else None)
                r[f"hit_count{horizon}"] = hits
                r[f"success{horizon}_pct"] = percent(hits)
                r[f"success{horizon}_lower95_pct"] = lo
                r[f"success{horizon}_upper95_pct"] = hi
            rates.append(r)
            for b, seed in enumerate(SEEDS):
                y = x[:, :, b, a]
                seeds.append(dict(**meta, arm=arm, seed=seed, seed_trials=total//len(SEEDS),
                                  success25_pct=float(y[..., 0].mean()*100) if total else None,
                                  success50_pct=float(y[..., 1].mean()*100) if total else None))
        for lhs, rhs in PAIRS:
            i, j = ARMS.index(lhs), ARMS.index(rhs)
            for h, horizon in enumerate((25, 50)):
                d = x[..., i, h] - x[..., j, h]
                diff = percent(d.sum())
                pos, neg = int((d > 0).sum()), int((d < 0).sum())
                draws = boot[:, i, h] - boot[:, j, h] if boot is not None else None
                lo, hi = interval(draws)
                is_primary = (meta["group"] == "push_new" and meta["goal"] == "paired_goals"
                              and meta["subset"] == "all" and horizon == 50 and (lhs, rhs) in PRIMARY)
                common = dict(**meta, horizon=horizon, lhs=lhs, rhs=rhs, difference_pp=diff)
                effects = {f"seed_{s}_pp": float(d[..., k].mean()*100) if total else None
                           for k, s in enumerate(SEEDS)}
                paired.append(dict(**common, primary=int(is_primary), descriptive_lower95_pp=lo,
                                   descriptive_upper95_pp=hi, lhs_only=pos, rhs_only=neg,
                                   ties=total-pos-neg, **effects))
                if is_primary:
                    lower, upper = interval(draws, TAIL)
                    primary.append(dict(**common, lower_pp=lower, upper_pp=upper,
                                        interval_pct=100*(1-2*TAIL), excludes_zero=lower > 0 or upper < 0))
    check(tuple((r["lhs"], r["rhs"]) for r in primary) == PRIMARY, "Primary family mismatch")
    return primary, rates, paired, seeds


def write_csv(path, rows):
    with path.open("x", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def run(path, dest):
    if dest.exists() and (not dest.is_dir() or any(dest.iterdir())):
        raise FileExistsError("Use a new or empty output directory")
    original = sha(path)
    blocks = load(path)
    primary, rates, paired, seeds = summarize(blocks)
    check(sha(path) == original, "Input changed during analysis")
    meta = dict(status="ok", rows=ROWS, input_sha256=original, analysis_sha256=sha(Path(__file__)),
                numpy_version=np.__version__, weights=WEIGHT, primary=primary,
                parents={g: len(x) for g, (x, _) in blocks.items()},
                initial_hits={g: {goal: int(t0[:, j].sum()) for j, goal in enumerate(GROUPS[g][1])}
                              for g, (_, t0) in blocks.items()},
                paired_unmet={g: int((~t0.any(axis=1)).sum()) for g, (_, t0) in blocks.items()},
                bootstrap=dict(rng="PCG64", seed=BOOT_SEED, draws=B, order="ascending numeric index",
                               unit="parent start within group and subset", paired_seeds=SEEDS,
                               familywise_alpha=.05, method="Bonferroni percentile",
                               primary_quantiles=[TAIL, 1-TAIL], descriptive_quantiles=[.025, .975],
                               interpolation="linear", reset_rng_per_scope=True),
                notes=[
                    "Only primary.csv gives adjusted inference. It uses all 300 new PushT starts at 50 commands, with equal weights for both goals and all three seed blocks.",
                    "Rates and paired.csv use descriptive 95% intervals. These do not adjust for multiple comparisons. Intervals spanning zero do not establish equivalence.",
                    "Cube cohorts are separate. The old cohort uses previously evaluated starts.",
                    "Hits at reset are counted separately from hits after commands. Paired PushT subsets require both goals to have the indicated initial status. Single-goal subsets use that goal alone.",
                    "An empty subset has no estimate. Intervals are omitted for fewer than two parents. Discordant counts and ties include all goal and seed repetitions."
                ])
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        root = Path(tmp)
        files = {"primary.csv": primary, "rates.csv": rates, "paired.csv": paired, "seeds.csv": seeds}
        for name, rows in files.items():
            write_csv(root/name, rows)
        meta["outputs"] = {name: sha(root/name) for name in files}
        (root/"summary.json").write_text(json.dumps(meta, sort_keys=True, indent=2, allow_nan=False)+"\n",
                                         encoding="utf-8")
        dest.mkdir(exist_ok=True)
        check(not any(dest.iterdir()), "Output directory changed during analysis")
        for name in (*files, "summary.json"):
            os.replace(root/name, dest/name)
    return meta


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("flat_csv", type=Path)
    ap.add_argument("output_dir", type=Path)
    args = ap.parse_args()
    print(json.dumps(run(args.flat_csv, args.output_dir), indent=2))
