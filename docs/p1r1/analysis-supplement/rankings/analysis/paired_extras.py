"""Reconstruct the pooled F and shared-search checks from the paired trials.

Use python -B analysis/paired_extras.py to print the estimates. The functions also
verify the input joins to the main studies and the example target coordinates.
"""

import csv
import json
from itertools import product
from pathlib import Path

import numpy as np

HOME = Path(__file__).resolve().parents[1]
G = ("F", "M16")


def read(p):
    with (HOME / p).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def key(r):
    return int(r["index"]), int(r["block"]), r["goal"]


def time(r):
    assert int(r["success"]) in (0, 1) and 1 <= int(r["actions"]) <= 50
    assert int(r["success"]) or int(r["actions"]) == 50
    return int(r["actions"]) if int(r["success"]) else 51


def inputs():
    rows = read("data/paired.csv")
    old = {key(r): r for r in rows}
    keys = list(product(range(800), range(6101, 6104), G))
    assert len(rows) == len(old) == 4800 and list(old) == keys
    starts = json.loads((HOME / "data/holdout.json").read_text())
    assert len(starts) == len(set(r["episode_id"] for r in starts)) == 800
    for (i, b, g), r in old.items():
        s = starts[i]
        assert (i, int(r["episode"]), int(r["start"])) == (
            s["eval_index"],
            s["episode_id"],
            s["start_step"],
        )
        assert s["goal_global_row"] - s["source_global_row"] == 24
        assert (r["rm_lewm"] != "") == (i < 400)
        for t in (3073, 3074):
            assert (r["original_" + str(t)] != "") == (i >= 400)

    original = np.load(HOME.parent / "original/budget/budget.npz", allow_pickle=False)
    assert original["arms"].tolist()[-2:] == ["plain_cem", "rm_mean"]
    assert original["goals"].tolist() == ["F", "M16", "P20"]
    for i, b, g in keys[:2400]:
        k = (i, G.index(g), b - 6101)
        r = old[i, b, g]
        assert int(original["init"][k]) == int(r["initial"])
        for j, h in ((5, "cem_lewm"), (6, "rm_lewm")):
            a = int(original["steps"][k + (j,)])
            outcome = a if original["success"][k + (j,)] else 51
            assert outcome == int(r[h]) and 1 <= outcome <= 51

    trials = {}
    for r in read("data/trials.csv"):
        if (
            r["cohort"] not in ("original", "fresh")
            or r["device"] != "A5000"
            or r["goal"] not in G
        ):
            continue
        model = r["system"]
        if model not in ("dino", "lewm"):
            continue
        p = r["planner"]
        if p != "CEM" and not (
            r["cohort"] == "fresh" and p in ("D9k", "D+CEM") and r["proposer"] == "lewm"
        ):
            continue
        z = key(r)
        other = old[z]
        assert all(r[j] == other[j] for j in ("episode", "start", "initial"))
        assert (z[0] < 400) == (r["cohort"] == "original")
        assert (z, model, p) not in trials
        trials[z, model, p] = time(r)
        if p == "CEM":
            assert int(other["cem_" + model]) == time(r)
    assert len(trials) == 19200
    seen = set()
    for r in read("data/fit-trials.csv"):
        z = key(r)
        other = old[z]
        fit = r["fit"]
        assert fit in ("3073", "3074") and (z, fit) not in seen and z[0] >= 400
        assert all(r[j] == other[j] for j in ("episode", "start", "initial"))
        assert int(other["original_" + fit]) == time(r)
        seen.add((z, fit))
    assert len(seen) == 4800
    return keys, old, trials


def check_examples():
    examples = json.loads((HOME / "data/example.json").read_text())
    geom = read("data/displacements.csv")
    assert [r["label"] for r in examples] == ["F", "M16", "P20"]
    for r in examples[:2]:
        g = geom[G.index(r["label"])]
        assert [r["index"], r["episode"], r["step"]] == [
            int(g[k]) for k in ("index", "episode", "start")
        ]
        d = np.asarray(r["target"]) - np.asarray(r["start"])
        p, b = np.linalg.norm(d[:2]), np.linalg.norm(d[2:4])
        assert (
            abs(b - float(g["block_px"])) < 1e-5
            and abs(p - float(g["pusher_px"])) < 1e-5
        )
        print("Example", r["label"], "block %.3f, pusher %.3f px" % (b, p))


def ci(x, seed):
    """x has shape (cohort, 400, 2) and is in signed counts across three blocks."""
    n = len(x)
    assert x.shape == (n, 400, 2)
    y = np.column_stack([x.reshape(-1, 2), np.diff(x, axis=2).reshape(-1)])
    rng = np.random.default_rng(seed)
    q = []
    for rep in range(200):
        take = rng.integers(400, size=(500, n, 400)) + 400 * np.arange(n)[None, :, None]
        q.append(y[take.reshape(500, n * 400)].sum(1))
    return np.column_stack(
        [y.sum(0), np.percentile(np.concatenate(q), [2.5, 97.5], axis=0).T]
    ) / (12 * n)


def extra():
    keys, old, trials = inputs()
    check_examples()
    v = (
        np.array(
            [
                [
                    int(int(r["cem_dino"]) <= a) - int(int(r["cem_lewm"]) <= a)
                    for a in (25, 50)
                ]
                for r in old.values()
                if r["goal"] == "F"
            ]
        )
        .reshape(2, 400, 3, 2)
        .sum(2)
    )
    df = lambda z, p: int(trials[z, "dino", p] <= 50) - int(trials[z, "lewm", p] <= 50)
    shared = (
        np.array([df(z, "D+CEM") - df(z, "D9k") for z in keys[2400:]])
        .reshape(1, 400, 3, 2)
        .sum(2)
    )
    pooled = ci(v, 2026121615)
    switch = ci(shared, 2026121616)
    assert np.array_equal(
        np.round(pooled, 3),
        [[3.792, 0.417, 7.167], [-6.708, -9.667, -3.792], [-10.500, -12.667, -8.375]],
    )
    assert np.array_equal(
        np.round(switch, 3),
        [[4.583, 2.50, 6.750], [6.167, 2.833, 9.50], [1.583, -2.583, 5.75]],
    )
    print("F, standard CEM. Actions 25, 50 and change, pp [95%].")
    print(pooled.round(4))
    print("Shared D+CEM minus shared D9k, model gap on F, M16 and change, pp [95%].")
    print(switch.round(4))
    return pooled, switch


if __name__ == "__main__":
    assert __debug__
    extra()
