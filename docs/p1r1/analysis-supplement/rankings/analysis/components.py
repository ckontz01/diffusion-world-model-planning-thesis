"""Descriptive checks for the paired goal-by-planner comparison.

Use the archived starts, all three evaluation blocks, and the same resampling
streams as the common-proposer contrasts and block-displacement regression.
Intervals for the separate goal contributions and the intercept are pointwise.
"""

import numpy as np
from paired_extras import inputs, read


def summarize(theta, samples, labels):
    bounds = np.quantile(samples, [0.025, 0.975], axis=0).T
    for name, value, (lo, hi) in zip(labels, theta, bounds):
        print(f"{name:30} {value:+.5f} [{lo:+.5f}, {hi:+.5f}]")
    return bounds


def main():
    keys, base, trials = inputs()
    selectors = ("CEM", "D9k", "D+CEM")
    models = ("dino", "lewm")
    q = np.array(
        [
            [[trials[k, m, p] <= 50 for m in models] for p in selectors]
            for k in keys
            if k[0] >= 400
        ],
        dtype=np.int64,
    )
    assert q.shape == (2400, 3, 2)
    q = q.reshape(400, 3, 2, 3, 2).sum(axis=1)
    print("Second cohort. Rows F, M16. Columns CEM, shared D9k, shared D+CEM.")
    print("Each column contains counts for DINO-WM, Le-WM, out of 1200.")
    print(q.sum(axis=0))
    dif = q[:, :, :, 0] - q[:, :, :, 1]
    change = dif[:, :, 1:] - dif[:, :, 0:1]
    interaction = change[:, 0, :] - change[:, 1, :]
    assert np.array_equal(interaction.sum(0), [185, 166])
    vals = np.column_stack((change[:, 0, :], change[:, 1, :], interaction))
    geom = read("data/displacements.csv")
    dist = np.array([float(r["block_px"]) for r in geom]).reshape(800, 2)
    near = (dist[400:] < 20).astype(np.int64)
    assert np.array_equal(near.sum(0), [190, 124])
    idx = np.array([0, 0, 1, 1])
    terms = np.column_stack((vals, near, near[:, idx] * vals[:, :4]))
    rng = np.random.default_rng(2026121503)
    weights = []
    for _ in range(200):
        ix = rng.integers(400, size=(500, 400))
        w = np.bincount(
            (ix + 400 * np.arange(500)[:, None]).ravel(), minlength=500 * 400
        ).reshape(500, 400)
        weights.append(w @ terms)
    stats = np.concatenate(weights)
    boot = stats[:, :6] / 12.0
    print("Per-goal changes are shared search minus standard CEM.")
    print("Interaction is F change minus M16 change. Pointwise 95% limits in pp.")
    summarize(
        vals.sum(axis=0) / 12.0,
        boot,
        [
            "D9k F",
            "D+CEM F",
            "D9k M16",
            "D+CEM M16",
            "D9k interaction",
            "D+CEM interaction",
        ],
    )
    print("Paired 97.5% limits for the two planned contrasts")
    limits = np.quantile(boot[:, -2:], [0.0125, 0.9875], axis=0).T
    print(limits)
    assert np.allclose(limits, np.array([[102, 270], [82, 250]]) / 12.0)

    def by_block(sums):
        n = sums[:, 6:8][:, idx]
        assert np.all((n > 0) & (n < 400))
        a = sums[:, 8:] / n
        b = (sums[:, :4] - sums[:, 8:]) / (400 - n)
        return np.hstack((a, b, a - b)) * 100 / 3.0

    print("Block displacement below 20 px on second cohort, F and M16", near.sum(0))
    print("Post hoc. Per-goal gap changes conditional on target block displacement.")
    labels = [
        k + " " + what
        for k in ("below 20", "at least 20", "below minus at least")
        for what in ("D9k F", "D+CEM F", "D9k M16", "D+CEM M16")
    ]
    summarize(by_block(terms.sum(0, keepdims=True))[0], by_block(stats), labels)
    print("Unsmoothed log-odds point estimates, ordered CEM, D9k and D+CEM")
    count = q.sum(axis=0).astype(float)
    logit = np.log(count / (1200 - count))
    gap = logit[:, :, 0] - logit[:, :, 1]
    shift = gap[1] - gap[0]
    print("shifts", shift, "interactions", shift[0] - shift[1:])
    assert len(geom) == 1600
    for i, r in enumerate(geom):
        trial = base[i // 2, 6101, ["F", "M16"][i % 2]]
        assert all(r[j] == trial[j] for j in ("episode", "start", "goal", "index"))
    x = (dist[:, 1] - dist[:, 0]) / 20.0
    gaps = (
        np.array(
            [
                int(int(base[k]["cem_dino"]) < 51) - int(int(base[k]["cem_lewm"]) < 51)
                for k in keys
            ]
        )
        .reshape(800, 3, 2)
        .mean(axis=1)
    )
    y = (gaps[:, 1] - gaps[:, 0]) * 100
    assert np.array_equal(np.round(gaps[400:] * 3), dif[:, :, 0])

    def fit(w):
        a, b, c, d = (w @ np.column_stack((x, y, x * x, x * y)) / 800.0).T
        slope = (d - a * b) / (c - a * a)
        return np.column_stack((b - a * slope, slope))

    estimate = fit(np.ones((1, 800)))[0]
    assert np.allclose(
        estimate, np.linalg.lstsq(np.column_stack((np.ones(800), x)), y, rcond=None)[0]
    )
    rng = np.random.default_rng(2026121617)
    values = []
    for _ in range(200):
        ix = rng.integers(0, 400, (500, 2, 400)) + np.array([0, 400])[None, :, None]
        w = (
            np.bincount(
                (ix.reshape(500, -1) + 800 * np.arange(500)[:, None]).ravel(),
                minlength=500 * 800,
            )
            .reshape(500, 800)
            .astype(float)
        )
        values.append(fit(w))
    print("Pooled CEM, 400 starts per cohort. Pointwise 95% limits in pp.")
    ci = summarize(
        estimate,
        np.concatenate(values),
        ["Intercept at zero difference", "Slope per 20 pixels"],
    )
    assert np.allclose([estimate[1], *ci[1]], [5.13, 3.8, 6.48], atol=0.005)
    print(
        "Observed displacement changes in pixels, min, mean and max",
        x.min() * 20,
        x.mean() * 20,
        x.max() * 20,
    )
    print(
        "The intercept gives a fitted value at equal displacement. The analysis is observational."
    )


if __name__ == "__main__":
    main()
