"""Exploratory pooling of paired PushT contrasts, stratified by sample."""
from argparse import ArgumentParser
from pathlib import Path

import numpy as np
import pandas as pd

from paired import DATA, KEYS, OUTCOMES, SEEDS, bank, check, check_matched, emit, validate

BASE = {"plain": 0., "d_free": .25, "d_act": .25, "p_free": .25, "p_act": .25}
SELECTED = {**BASE, "p_free": 0., "p_act": .10, "d_free": .10}
SHARED = ["episode", "start", "initial_sha256", "planner_seed", "environment_seed", "opening_sha256"]
SAME_GOAL = SHARED + ["target_sha256", "opening_cost_sha256", "t0"]
SAMPLES = ("main_demo", "main_controller", "replay_demo", "replay_controller", "Antigoal", "StackT")
REPLICATES = 50_000
SEED = 20261230


def source(data, pattern):
    matches = list(data.glob(pattern + "/trials.csv"))
    check(len(matches) == 1, f"Expected one archive for {pattern}")
    df = pd.read_csv(matches[0])
    check(df.task.eq("pusht").all(), f"Unexpected task in {pattern}")
    return df


def read(data):
    main = source(data, "inputs26/ivresults-*")
    replay = source(data, "transfer27/rp27-results-*")
    tuned = source(data, "follow27/pt27-results-*")
    external = source(data, "transfer27/ag27-results-*")
    light = source(data, "anygoal28/ag28-results-*")
    for frame in (main, replay, tuned):
        check(set(frame.goal) == {"F", "M16"}, "Missing PushT goals")
        check_matched(frame, SHARED, "paired PushT goals")
    for frame in (external, light):
        check(set(frame.goal) == {"Antigoal", "StackT"}, "Missing external goals")

    def get(frame, goal):
        return frame[frame.goal == goal]

    samples = {}
    seen = set()
    for name in SAMPLES:
        if name in ("Antigoal", "StackT"):
            base, extra = get(external, name), get(light, name)
            extra_weights = {"d_act": .10, "d_free": .10}
        else:
            goal = "F" if name.endswith("_demo") else "M16"
            is_main = name.startswith("main")
            base = get(main if is_main else replay, goal)
            extra = get(tuned, goal) if is_main else None
            extra_weights = SELECTED
        validate(base, BASE, name)
        arrays = bank(base)
        frames = [base]
        if extra is not None:
            validate(extra, extra_weights, name + " weight follow-up")
            frames.append(extra)
            lighter = bank(extra)
            arrays["copy10"] = lighter["d_free"]
            if name in ("Antigoal", "StackT"):
                arrays["both10"] = lighter["d_act"]
            else:
                def trace(group, arm):
                    rows = group[group.arm == arm].set_index(KEYS).sort_index()
                    return rows[OUTCOMES + ["plan_sha256"]]
                for arm in ("plain", "d_act", "p_free"):
                    original = "plain" if arm == "p_free" else arm
                    check(trace(base, original).equals(trace(extra, arm)), f"Invalid reuse in {name}")
        paired = pd.concat(frames, ignore_index=True)
        check_matched(paired, SAME_GOAL, name)
        starts = set(base.initial_sha256)
        check(len(starts) == 300, f"Repeated initial states in {name}")
        if not name.endswith("_controller"):
            check(seen.isdisjoint(starts), f"Overlap between independent samples at {name}")
            seen.update(starts)
        samples[name] = arrays
    return samples


def resampling_counts(rng):
    # Within each 300-start sample, count appearances in each bootstrap draw.
    # Batching leaves the PCG64 stream unchanged and bounds peak memory.
    counts = np.empty((REPLICATES, 300), dtype=np.int16)
    for begin in range(0, REPLICATES, 1000):
        batch = min(1000, REPLICATES - begin)
        ids = rng.integers(300, size=(batch, 300), dtype=np.int64)
        ids += 300 * np.arange(batch)[:, None]
        counts[begin:begin + batch] = np.bincount(ids.ravel(), minlength=batch * 300).reshape(batch, 300)
    return counts


def analyze(data):
    samples = read(data)
    rng = np.random.Generator(np.random.PCG64(SEED))
    draws = {}
    for name, arrays in samples.items():
        # Demonstrations and controller goals are paired on the same starts.
        if not name.endswith("_controller"):
            counts = resampling_counts(rng)
        outcomes = np.column_stack([x.sum(axis=1) for x in arrays.values()])
        draws[name] = dict(zip(arrays, (counts @ outcomes).T))

    records = []

    def summarize(label, names, left, right, paired_goals=False):
        # If paired_goals, compare the gain on the controller goal with
        # the gain on the demonstration goal at that very same start.
        def values(source, sample, method):
            x = source[sample][method]
            if paired_goals:
                x = x - source[sample.replace("_controller", "_demo")][method]
            return x

        x, y = [np.vstack([values(samples, s, arm) for s in names]) for arm in (left, right)]
        d = x - y
        bootstrap = sum(values(draws, s, left) - values(draws, s, right) for s in names)
        lo, hi = np.quantile(bootstrap, [.025, .975], method="linear") * 100. / d.size
        records.append(dict(
            sample=label, left=left, right=right,
            contrast="controller_minus_demo" if paired_goals else "left_minus_right",
            starts=len(d), pairs=d.size, pp=100. * d.mean(), low_pp=lo, high_pp=hi,
            left_successes=None if paired_goals else int(x.sum()),
            right_successes=None if paired_goals else int(y.sum()),
            positive=int((d > 0).sum()), negative=int((d < 0).sum()),
            **{f"pp_{s}": 100. * d[:, j].mean() for j, s in enumerate(SEEDS)}))

    ctrl = ["main_controller", "replay_controller"]
    ext = ["Antigoal", "StackT"]
    pools = {s: [s] for s in SAMPLES}
    pools.update(demos=["main_demo", "replay_demo"], shifted_four=ctrl + ext,
                 matched_three=["main_controller", *ext], paired_goal_change=ctrl)
    for label, names in pools.items():
        for left, right in [("d_free", "plain"), ("p_free", "plain"), ("d_act", "plain"),
                            ("p_act", "plain"), ("d_free", "p_free"), ("d_act", "p_free"),
                            ("p_act", "p_free"), ("d_act", "d_free"), ("copy10", "plain"),
                            ("copy10", "d_free"), ("d_act", "copy10"), ("both10", "plain"),
                            ("both10", "copy10")]:
            if all(left in samples[s] and right in samples[s] for s in names):
                summarize(label, names, left, right, label == "paired_goal_change")
    return records


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA, help="Archived analysis/data directory")
    parser.add_argument("--out", type=Path, help="Output folder. Default prints CSV.")
    args = parser.parse_args()
    emit(analyze(args.data), args.out, "pusht.csv")
