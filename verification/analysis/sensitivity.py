"""Reproduce the sensitivity analyses from the archived data.

Run python -B analysis/sensitivity.py. Outcomes are binary successes by command
50. The 6101 omission is post hoc. It does not redefine the planned family.
The rank correlations come from previously aggregated fixed-pool diagnostics.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUT = ROOT.parent / "generated"
SEED, DRAWS = 20261225, 50_000
TASKS = ("pusht", "reacher", "cube")
SEEDS = (6101, 6102, 6103)
TUNED = {"acid": "ACID", "rtc": "Round trip", "forward": "Forward",
         "dtv": "Noise prediction", "rdx": "Denoiser", "raw": "Action RMS"}
LABELS = {"plain": "Plain", "rdx": "Matched", "masked": "Masked",
          "permuted": "Permuted", "free": "Copy only", "direct": "Direct"}
INTERVENTIONS = [("rdx", a) for a in ("masked", "permuted", "free")]
TABLE_PAIRS = [("rdx", "plain"), *INTERVENTIONS, ("free", "direct")]


def load(name):
    return pd.read_csv(DATA / f"{name}.csv")


def write_rows(name, rows):
    lines = [" & ".join(row) + r" \\" for row in rows]
    (OUT / f"{name}.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def generator():
    return np.random.Generator(np.random.PCG64(SEED))


def totals(counts, rng):
    """Draw starts jointly for all columns. Use multiplicities to limit memory."""
    n = len(counts)
    values = np.asarray(counts, dtype=np.int32).reshape(n, -1)
    out = np.empty((DRAWS, values.shape[1]), dtype=np.int32)
    for lo in range(0, DRAWS, 512):
        size = min(512, DRAWS - lo)
        idx = rng.integers(n, size=(size, n), dtype=np.int64)
        idx += n * np.arange(size)[:, None]
        freq = np.bincount(idx.ravel(), minlength=size * n).reshape(size, n)
        out[lo:lo + size] = freq.astype(np.int32) @ values
    return out.reshape(DRAWS, *counts.shape[1:])


def reset_counts(dev, screen, pooled):
    """A reset predicate belongs to a start and goal, independent of method or seed."""
    rows = []
    for source, field, frame, expected in [
        ("dev", "task", dev, {"pusht": (0, 0), "reacher": (0,), "cube": (19,)}),
        ("screen", "task", screen, {"pusht": (0, 2), "reacher": (0,), "cube": (131,)}),
        ("pooled", "group", pooled, {"push_new": (0, 1), "cube_old": (131,), "cube_new": (17,)}),
    ]:
        assert (frame.actions.between(1, 50) & frame.t0.isin([0, 1])).all()
        assert set(frame[field]) == set(expected)
        for sample, hits in expected.items():
            trial = frame[frame[field] == sample]
            flags = trial.groupby(["index", "goal"]).t0
            assert flags.nunique().eq(1).all()
            starts = flags.first().unstack().sort_index(axis=1)
            assert not starts.isna().any().any()
            assert tuple(starts.sum()) == hits
            assert len(starts) == (50 if source == "dev" else 31 if sample == "cube_new" else 300)
            for goal, values in starts.items():
                rows.append(dict(source=source, sample=sample, goal=goal,
                                 starts=len(values), t0_hits=values.sum()))
    pd.DataFrame(rows).to_csv(OUT / "t0.csv", index=False)


def panel(frame, goals):
    """Rows are ordered by start, then goal and then fixed seed."""
    keys = ["index", "episode", "start", "goal", "seed", "t0"]
    x = frame.pivot(index=keys, columns="arm", values="success50").sort_index()
    assert x.isin([0, 1]).all().all()
    starts = x.index.get_level_values("index").unique()
    assert len(starts) == x.index.get_level_values("episode").nunique() == 300
    assert len(frame[["index", "episode", "start"]].drop_duplicates()) == len(starts)
    expected = pd.MultiIndex.from_product([starts, goals, SEEDS])
    assert x.index.droplevel(["episode", "start", "t0"]).equals(expected)
    return x


def contrasts(x, pairs, sample, subset):
    """Restart the paired bootstrap for each scope, matching the follow-up plan."""
    n = x.index.get_level_values("index").nunique()
    delta = np.stack([(x[a] - x[b]).to_numpy() for a, b in pairs], axis=1)
    counts = delta.reshape(n, -1, len(pairs)).sum(axis=1)
    draws = totals(counts, generator())
    bounds = np.quantile(draws, [.025, .975, .05/6, 1-.05/6], axis=0) * 100 / len(x)
    rows = []
    for j, (a, b) in enumerate(pairs):
        d = delta[:, j]
        row = dict(sample=sample, subset=subset, lhs=a, rhs=b, starts=n, trials=len(x),
                   lhs_successes=x[a].sum(), rhs_successes=x[b].sum(),
                   lhs_only=(d > 0).sum(), rhs_only=(d < 0).sum(), ties=(d == 0).sum(),
                   difference_pp=d.sum() * 100 / len(x),
                   lower95_pp=bounds[0, j], upper95_pp=bounds[1, j])
        for seed in x.index.get_level_values("seed").unique():
            row[f"seed_{seed}_pp"] = 100 * d[x.index.get_level_values("seed") == seed].mean()
        if subset == "omit_6101" and (a, b) in INTERVENTIONS:
            row["posthoc_lower98_33_pp"], row["posthoc_upper98_33_pp"] = bounds[2:, j]
        rows.append(row)
    return pd.DataFrame(rows).set_index(["lhs", "rhs"])


def signed(value):
    return f"${value:+.2f}$" if value else "$0.00$"


def seed_checks(pooled, screen):
    push = panel(pooled[pooled.group == "push_new"], ["F", "M16"])
    pairs = TABLE_PAIRS + [("masked", "permuted"), ("masked", "free"), ("permuted", "free")]
    full = contrasts(push, pairs, "push_new", "all")
    late = contrasts(push[push.index.get_level_values("seed") != 6101], pairs, "push_new", "omit_6101")
    commands = push.xs("M16", level="goal")
    controller = contrasts(commands, pairs, "push_new", "M16")
    common = commands[["masked", "permuted", "free"]].sum(axis=1)
    assert ((common == 3).sum(), (common == 0).sum(), common.isin([1, 2]).sum()) == (571, 128, 201)
    assert tuple(full.loc[("rdx", "permuted"), ["lhs_only", "rhs_only"]]) == (161, 89)
    mask = full.loc[("masked", "permuted")]
    assert (mask.lhs_only, mask.rhs_only) == (150, 105)
    np.testing.assert_allclose([mask.difference_pp, mask.lower95_pp, mask.upper95_pp],
                               [2.50, .50, 4.56], atol=.005)
    np.testing.assert_allclose(
        late.loc[("masked", "permuted"), ["difference_pp", "lower95_pp", "upper95_pp"]].to_numpy(float),
        [3.00, .83, 5.25], atol=.005)
    for pair, wins in zip(pairs[-3:], [74, 47, 80]):
        r = controller.loc[pair]
        assert (r.lhs_successes, r.rhs_successes, r.lhs_only, r.rhs_only) == (676, 676, wins, wins)
    np.testing.assert_allclose(
        late.loc[INTERVENTIONS, ["difference_pp", "posthoc_lower98_33_pp", "posthoc_upper98_33_pp"]],
        [[-.08, -2.33, 2.17], [2.92, -.08, 5.92], [-.42, -2.67, 1.83]], atol=.005)

    # Two archived first-study controls can be compared on the original Cube starts only.
    original = panel(pooled[pooled.group == "cube_old"], ["F"])
    initial = panel(screen[screen.task == "cube"], ["F"])
    overlap = ["plain", "rdx"]
    pd.testing.assert_frame_equal(original[overlap], initial[overlap])
    cube = original.join(initial[["raw", "shuffled"]], validate="one_to_one")
    outside = cube.xs(0, level="t0")
    cube_pairs = [("rdx", "shuffled"), ("free", "raw"), ("rdx", "raw"), ("free", "shuffled")]
    all_cube = contrasts(cube, cube_pairs, "cube_old", "all")
    unmet = contrasts(outside, cube_pairs, "cube_old", "initially_unmet")
    assert len(outside) == 507
    assert tuple(outside[["rdx", "shuffled", "free", "raw", "plain"]].sum()) == (380, 380, 382, 274, 261)
    np.testing.assert_allclose(
        all_cube.loc[cube_pairs[:2], ["lhs_only", "rhs_only", "difference_pp", "lower95_pp", "upper95_pp"]],
        [[21, 21, 0, -1.56, 1.56], [116, 8, 12, 8.78, 15.44]], atol=.005)
    np.testing.assert_allclose(
        unmet.loc[cube_pairs[:2], ["difference_pp", "lower95_pp", "upper95_pp"]],
        [[0, -2.76, 2.76], [21.30, 15.98, 27.02]], atol=.005)
    pd.concat([full, late, controller, all_cube, unmet]).reset_index().to_csv(OUT / "seed.csv", index=False)
    rows = []
    for a, b in TABLE_PAIRS:
        r = late.loc[(a, b)]
        seeds = [signed(full.loc[(a, b), f"seed_{s}_pp"]) for s in SEEDS]
        rows.append([LABELS[a] + " $-$ " + LABELS[b], *seeds, signed(r.difference_pp),
                     f"$[{r.lower95_pp:.2f}, {r.upper95_pp:.2f}]$"])
    write_rows("seed", rows)


def development(dev):
    grid = np.array([0, .005, .04, .07, .1, .25, .5, 1, 2])
    lock = json.loads((DATA / "metadata.json").read_text())["weights"]
    rng = generator()  # One stream, advanced once per task, shared by all methods.
    results = []
    freq = {a: [] for a in TUNED}
    assert set(dev.seed) == {6101}
    for task in TASKS:
        frame = dev[dev.task == task]
        columns = [("plain" if w == 0 else a, w) for a in TUNED for w in grid]
        trial = frame.pivot(index=["index", "episode", "start", "goal"],
                            columns=["arm", "weight"], values="success50").loc[:, columns]
        goals = ["F", "M16"] if task == "pusht" else ["F"]
        keys = trial.index.droplevel(["episode", "start"])
        starts = sorted(frame["index"].unique())
        assert len(starts) == frame.episode.nunique() == 50
        assert len(frame[["index", "episode", "start"]].drop_duplicates()) == len(starts)
        assert keys.equals(pd.MultiIndex.from_product([starts, goals]))
        assert trial.isin([0, 1]).all().all()
        counts = trial.to_numpy().reshape(50, len(goals), len(TUNED), len(grid)).sum(axis=1)
        # Ascending weights + first argmax implement the fixed smaller-weight tie rule.
        original = counts.sum(axis=0).argmax(axis=1)
        selected = totals(counts, rng).argmax(axis=2)
        for j, a in enumerate(TUNED):
            assert grid[original[j]] == lock[task][a]
            hits = np.bincount(selected[:, j], minlength=len(grid))
            freq[a].append(f"{100 * hits[original[j]] / DRAWS:.1f}")
            for k, w in enumerate(grid):
                results.append(dict(task=task, arm=a, weight=w, original=int(k == original[j]),
                                    selected_draws=hits[k], draws=DRAWS, percent=100 * hits[k] / DRAWS))
    assert (freq["acid"][0], freq["rdx"][0], freq["rdx"][2]) == ("30.4", "61.1", "95.6")
    pd.DataFrame(results).to_csv(OUT / "devfreq.csv", index=False)
    write_rows("devfreq", [[label, *freq[a]] for a, label in TUNED.items()])


def rank_correlations():
    methods = {"ACID": "ACID", "Forward": "Forward", "epsilon-DTV": "Noise prediction",
               "RDX": "Denoiser", "RDX-shuffled": "Shuffled training"}
    offline = load("offline")
    pool = offline[offline.scope == "pool"].set_index(["method", "task", "metric"])
    keys = pd.MultiIndex.from_product([list(methods), TASKS, ["raw_action_rms", "rollout_rmse"]])
    rho = pool.loc[keys].copy()
    assert len(rho) == 30 and rho.mean_rho.between(-1, 1).all()
    assert round(rho.loc[("ACID", "reacher", "raw_action_rms"), "mean_rho"], 3) == .893
    rho.to_csv(OUT / "a1rho.csv")
    write_rows("a1rho", [[label, *(f"{v:.3f}" for v in rho.loc[arm].mean_rho)]
                         for arm, label in methods.items()])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to keep numerical checks enabled.")
    OUT.mkdir(parents=True, exist_ok=True)
    dev, screen, pooled = (load(k) for k in ("dev", "screen", "pooled"))
    reset_counts(dev, screen, pooled)
    seed_checks(pooled, screen)
    development(dev)
    rank_correlations()
    print("Verified paired contrasts, reset counts, weight reselection and archived rank summaries.")
