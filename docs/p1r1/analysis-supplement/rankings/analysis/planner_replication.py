"""Reproduce the within-Le-WM comparison of refinement and continued sampling."""

import csv
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
GOALS = ("F", "M16")
PLANNERS = ("D9k", "D+CEM")


def original():
    budget = ROOT.parent / "original/budget/budget.npz"
    with np.load(budget, allow_pickle=False) as data:
        assert data["goals"].tolist()[:2] == list(GOALS)
        arms = data["arms"].tolist()
        pick = [arms.index(k) for k in ("diff9000", "vp_refine")]
        return data["success"][:, :2, :, pick].astype(np.int16)


def second():
    hits = np.full((400, 2, 3, 2), -1, dtype=np.int16)
    at_start = np.full((400, 2), -1, dtype=np.int16)
    decisions = 0
    with (ROOT / "data/trials.csv").open(newline="", encoding="utf-8-sig") as file:
        for t in csv.DictReader(file):
            if t["source"] != "prior-fresh":
                continue
            assert t["cohort"] == "fresh" and t["system"] == t["proposer"] == "lewm"
            i = int(t["index"]) - 400
            b = int(t["block"]) - 6101
            g = GOALS.index(t["goal"])
            p = PLANNERS.index(t["planner"])
            assert 0 <= i < 400 and 0 <= b < 3 and hits[i, g, b, p] == -1
            y, actions = int(t["success"]), int(t["actions"])
            assert 1 <= actions <= 50 and (actions == 50 or y == 1)
            decisions += 1 + (actions > 25)
            hits[i, g, b, p] = y
            initial = int(t["initial"])
            assert at_start[i, g] in (-1, initial)
            at_start[i, g] = initial
    assert np.isin(hits, [0, 1]).all() and np.isin(at_start, [0, 1]).all()
    assert at_start.sum(0).tolist() == [0, 2] and decisions == 6216
    return hits


def summarize(label, hits, seed):
    # Resample a whole start across both goals, all three blocks and both planners.
    n = len(hits)
    assert hits.shape == (n, 2, 3, 2)
    diff = hits[..., 1] - hits[..., 0]
    by_goal = diff.sum(axis=2)
    contrasts = np.column_stack((by_goal, by_goal[:, 1] - by_goal[:, 0]))
    rng = np.random.default_rng(seed)
    draws = np.empty((100_000, 3), dtype=np.int32)
    offsets = n * np.arange(500)[:, None]
    for j in range(0, len(draws), 500):
        ids = rng.integers(n, size=(500, n), dtype=np.int64)
        counts = np.bincount((ids + offsets).ravel(), minlength=n * 500).reshape(500, n)
        draws[j : j + 500] = counts @ contrasts
    ends = np.quantile(draws, [0.025, 0.975], axis=0, method="linear")
    est = np.vstack([contrasts.sum(axis=0), ends]).T * (100 / (3 * n))
    result = []
    for i, goal in enumerate((*GOALS, "M16-F")):
        values = (
            [int((diff[:, i, :] == v).sum()) for v in (-1, 1)] if i < 2 else ["", ""]
        )
        result.append(
            dict(
                cohort=label,
                starts=n,
                goal=goal,
                D9k_only=values[0],
                refinement_only=values[1],
                pp=f"{est[i, 0]:.6f}",
                lo95=f"{est[i, 1]:.6f}",
                hi95=f"{est[i, 2]:.6f}",
                rng=seed,
            )
        )
    print(
        f"{label} ({n} starts), change in D+CEM minus D9k: {est[2, 0]:+.2f} [{est[2, 1]:.2f}, {est[2, 2]:.2f}] pp"
    )
    return result, est


def results():
    first = original()
    fresh = second()
    np.testing.assert_array_equal(first.sum((0, 2)), [[1137, 1085], [880, 933]])
    np.testing.assert_array_equal(fresh.sum((0, 2)), [[1137, 1091], [883, 878]])
    one, ci = summarize("original", first, 20261213)
    earlier = json.loads(
        (ROOT.parent / "original/budget/results.json").read_text(encoding="utf-8")
    )
    intervals = earlier["followup"]["contrasts"]["vp_refine - diff9000"]
    np.testing.assert_allclose(ci, np.array(intervals)[[0, 1, 3]], atol=1.0e-7, rtol=0)
    two, ci = summarize("fresh", fresh, 2026121401)
    np.testing.assert_array_equal(
        ci.round(2), [[-3.83, -5.92, -1.83], [-0.42, -3.08, 2.25], [3.42, -0.08, 7]]
    )
    # Sensitivity to three replacements, using original stream indices.
    keep = ~np.isin(np.arange(400, 800), [627, 630, 775])
    subset, ci = summarize("fresh_no_replacements", fresh[keep], 2026121401)
    np.testing.assert_array_equal(
        ci.round(2), [[-3.86, -5.96, -1.85], [-0.34, -3.02, 2.35], [3.53, 0, 7.14]]
    )
    return one + two + subset


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    with (ROOT / "results/planner-replication.csv").open(
        newline="", encoding="utf-8"
    ) as file:
        reference = list(csv.DictReader(file))
    assert reference == [{k: str(v) for k, v in row.items()} for row in results()]
