"""Exploratory score shuffling on archived Stage A candidate pools.

Each pool is the final round of the first plain CEM solve for one start.
The outcome is the fraction of the selected 30 candidates that individually
succeeded in simulation within 25 commands. Neither execution of their mean
nor subsequent search is observed for these alternative selections.

Input arrays follow TASKS order. Cost and success have axes task, start,
candidate. Matched raw penalties add the SEEDS axis just after task.
"""
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "data" / "fixedpools.npz"
OUTPUT = ROOT.parent / "generated" / "noise.tex"
TASKS = ("cube", "pusht", "reacher")  # Also fixes both random stream orders.
LABELS = {"pusht": "PushT", "reacher": "Reacher", "cube": "Cube"}
SEEDS = (6101, 6102, 6103)
STARTS, CANDIDATES, ELITES = 50, 300, 30
WEIGHT, SHUFFLES, BATCH, RESAMPLES = 0.25, 1000, 10, 10000


def select(cost, ties):
    """Keep the cheapest 30 and check the boundary at positions 30 and 31."""
    idx = np.argpartition(cost, (ELITES - 1, ELITES), axis=-1)
    boundary = np.take_along_axis(cost, idx[..., ELITES-1:ELITES+1], axis=-1)
    ties[0] += np.count_nonzero(boundary[..., 0] == boundary[..., 1])
    ties[1] += boundary[..., 0].size
    return idx[..., :ELITES]


def summarize(task, goal, success, matched, shuffle_rng, boot_rng):
    assert goal.shape == success.shape == (STARTS, CANDIDATES)
    assert matched.shape == (len(SEEDS), STARTS, CANDIDATES)
    assert np.isin(success, (0, 1)).all()
    if task == "cube":
        totals = success.sum(axis=-1)
        assert np.sum(totals == CANDIDATES) == 23 and np.sum(totals == 0) == 7
    assert np.isfinite(goal).all() and np.isfinite(matched).all()
    goal_sd = goal.std(axis=-1, ddof=1, keepdims=True)
    score_sd = matched.std(axis=-1, ddof=1, keepdims=True)
    assert (goal_sd > 1e-8).all() and (score_sd > 1e-8).all()
    scale = WEIGHT * goal_sd / score_sd  # A shuffle leaves the sample SD unchanged.
    ties = [0, 0]
    original = np.zeros_like(goal, dtype=bool)
    np.put_along_axis(original, select(goal, ties), True, axis=-1)
    plain_rate = (success * original).sum(axis=-1) / ELITES

    def evaluate(penalties):
        # Axes are draw, scorer seed, start, candidate.
        score = goal + scale * penalties
        idx = select(score, ties)
        retained = np.take_along_axis(np.broadcast_to(original, score.shape), idx, axis=-1)
        hits = np.take_along_axis(np.broadcast_to(success, score.shape), idx, axis=-1)
        replacements = ELITES - retained.sum(axis=-1)
        change_pp = 100 * (hits.mean(axis=-1) - plain_rate)
        return np.stack((replacements, change_pp), axis=-1).mean(axis=1)

    aligned = evaluate(matched[None])[0]
    # Each row gets its own uniform shuffle of all 300 scalar penalties.
    # The forecasts, goal costs and individual successes stay in place.
    draws = []
    for first in range(0, SHUFFLES, BATCH):
        count = min(BATCH, SHUFFLES - first)
        rows = np.broadcast_to(matched, (count,) + matched.shape)
        draws.append(evaluate(shuffle_rng.permuted(rows, axis=-1)))
    shuffled = np.concatenate(draws).mean(axis=0)
    expected = STARTS * (1 + len(SEEDS) * (1 + SHUFFLES))
    print(f"{task} boundary ties {ties[0]}/{ties[1]} ({ties[0]/ties[1]:.6%})")
    if ties != [0, expected]:
        raise ValueError(f"{task} unexpected boundary tie or selection count")

    # Pair by start after averaging over the fixed scorer seeds and shuffles.
    delta = aligned[:, 1] - shuffled[:, 1]
    indices = boot_rng.integers(0, STARTS, size=(RESAMPLES, STARTS))
    lo, hi = np.percentile(delta[indices].mean(axis=1), (2.5, 97.5))
    plain = 100 * plain_rate.mean()
    return (aligned[:, 0].mean(), shuffled[:, 0].mean(), plain,
            plain + aligned[:, 1].mean(), plain + shuffled[:, 1].mean(),
            delta.mean(), lo, hi)


def main():
    shuffle_rng = np.random.default_rng(20261225)
    boot_rng = np.random.default_rng(20261224)
    with np.load(INPUT, allow_pickle=False) as data:
        assert set(data.files) == {"cost", "success", "matched"}
        cost, success, matched = (data[key].astype(float) for key in ("cost", "success", "matched"))
    assert cost.shape[0] == success.shape[0] == matched.shape[0] == len(TASKS)
    results = {}
    for i, task in enumerate(TASKS):
        results[task] = summarize(task, cost[i], success[i], matched[i], shuffle_rng, boot_rng)
    rows = []
    for task, name in LABELS.items():
        *values, diff, lo, hi = results[task]
        cells = [name, *(f"{v:.2f}" for v in values), f"${diff:+.2f}$", f"$[{lo:.2f}, {hi:.2f}]$"]
        rows.append(" & ".join(cells) + r" \\")
    text = "\n".join(rows) + "\n"
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(text, encoding="utf-8")
    print(text, end="")


if __name__ == "__main__":
    main()
