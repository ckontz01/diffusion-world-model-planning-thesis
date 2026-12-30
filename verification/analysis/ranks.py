"""Reproduce the candidate-pool Spearman correlations and top-30 check.

Run python -B analysis/ranks.py with the bundled data/ranks.npz. The archive
contains one scalar per task, start, and candidate for goal cost, command RMS
and rollout RMSE. The five penalties add a leading axis for the three seeds.
Correlations are computed within pools before averaging across seeds, starts
and tasks. The historical bootstrap samples starts separately by task.
"""
from pathlib import Path

import numpy as np
import pandas as pd


DATA = Path(__file__).resolve().parent / "data"
TASKS = ("cube", "pusht", "reacher")  # Historical order for the bootstrap stream
SEEDS = (6101, 6102, 6103)
METHODS = {"ACID": "acid", "Forward": "forward", "epsilon-DTV": "dtv",
           "RDX": "rdx_true", "RDX-shuffled": "rdx_shuffled"}
LABELS = ("ACID", "Forward", "Noise prediction", "Denoiser", "Shuffled training")
METRICS = ("raw_action_rms", "rollout_rmse")
SCOPES = ("pool", "plain_top30")


def rank_vectors(x):
    """Return centered, unit-length midrank vectors along the candidate axis."""
    assert np.isfinite(x).all()
    rows = x.reshape(-1, x.shape[-1])
    ranks = pd.DataFrame(rows).rank(axis=1, method="average").to_numpy().reshape(x.shape)
    ranks -= ranks.mean(axis=-1, keepdims=True)
    norm = np.linalg.norm(ranks, axis=-1, keepdims=True)
    assert (norm > 0).all(), "A candidate pool has undefined correlation"
    return ranks / norm


def by_start(archive, task):
    goal = archive[f"{task}_goal"]
    measures = np.stack([archive[f"{task}_{name}"] for name in METRICS])
    penalties = np.stack([archive[f"{task}_{key}"] for key in METHODS.values()])
    assert goal.shape == (50, 300) and np.isfinite(goal).all()
    assert measures.shape == (2, 50, 300) and (measures >= 0).all()
    assert penalties.shape == (5, len(SEEDS), 50, 300)
    order = np.argsort(goal, axis=-1, kind="stable")
    ordered = np.take_along_axis(goal, order, axis=-1)
    assert (ordered[:, 29] < ordered[:, 30]).all(), "Tie across plain top-30 boundary"
    results = []
    for k in (300, 30):
        # Select by unpenalized goal cost, then rank from scratch in this subset.
        idx = order[:, :k]
        x = rank_vectors(np.take_along_axis(penalties, idx[None, None], axis=-1))
        y = rank_vectors(np.take_along_axis(measures, idx[None], axis=-1))
        # Axes are method, seed, start, candidate and metric, start, candidate.
        rho = np.einsum("msic,qic->msqi", x, y)
        results.append(rho.mean(axis=1))
    return np.stack(results)  # scope, method, metric, start


def reproduce():
    with np.load(DATA / "ranks.npz", allow_pickle=False) as archive:
        scores = np.stack([by_start(archive, task) for task in TASKS])
    rng = np.random.Generator(np.random.PCG64(20261224))
    # One multinomial vector per task and draw. Keep all candidates, methods
    # and scoring seeds together when a start is drawn more than once.
    draws = []
    for task_scores in scores:
        weights = rng.multinomial(50, np.full(50, 1 / 50), size=10_000)
        draws.append(np.einsum("bi,smqi->bsmq", weights, task_scores) / 50)
    means = scores.mean(axis=-1)
    point = np.concatenate([means, means.mean(axis=0, keepdims=True)])
    samples = np.stack([*draws, np.mean(draws, axis=0)])
    lower, upper = np.quantile(samples, [.025, .975], axis=1)
    idx = pd.MultiIndex.from_product([(*TASKS, "all"), SCOPES, METHODS, METRICS],
                                     names=["task", "scope", "method", "metric"])
    return pd.DataFrame(dict(mean_rho=point.ravel(), lo95=lower.ravel(), hi95=upper.ravel()), index=idx)


def verify(results):
    original = pd.read_csv(DATA / "offline.csv").set_index(results.index.names)
    expected = original.loc[results.index, results.columns]
    assert len(results) == 80
    # Offline means and percentile limits were stored to seven decimal places.
    np.testing.assert_allclose(results, expected, rtol=0, atol=5.0001e-8)
    error = np.abs(results.to_numpy() - expected.to_numpy()).max()
    print(f"Verified 80 means and 160 interval endpoints. Maximum error {error:.3g}.")


def show_table(results):
    rho = results.mean_rho
    print("PushT, Reacher, Cube. Each pair gives command RMS then rollout RMSE.")
    for method, label in zip(METHODS, LABELS):
        cells = [f"{rho.loc[(task, 'pool', method, metric)]:.3f}"
                 for task in ("pusht", "reacher", "cube") for metric in METRICS]
        print(" & ".join([label, *cells]) + r" \\")
    for method in ("RDX", "ACID"):
        values = [rho.loc[("all", scope, method, "rollout_rmse")] for scope in SCOPES]
        print(f"{method} mean rollout RMSE correlation, pool {values[0]:.6f}, top 30 {values[1]:.6f}")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to keep numerical checks enabled.")
    table = reproduce()
    verify(table)
    show_table(table)
