"""Descriptive geometry check from held-out episode identities and the archived CEM outcomes alone."""

import csv
from pathlib import Path

import numpy as np

p = Path(__file__).resolve().parents[1]


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


records = read(p / "data/displacements.csv")
baseline = read(p / "data/paired.csv")
assert len(records) == 1600 and len(baseline) == 4800
for k, row in enumerate(records):
    assert row["goal"] == ["F", "M16"][k % 2] and int(row["index"]) == k // 2
    for b in range(3):
        other = baseline[k // 2 * 6 + 2 * b + k % 2]
        assert all(
            row[field] == other[field]
            for field in ("index", "episode", "start", "goal")
        )
        assert int(other["block"]) == 6101 + b
dist = np.array([float(r["block_px"]) for r in records]).reshape(800, 2)
assert np.allclose(np.median(dist[:400], axis=0), [22.5, 41.3], atol=0.05)
gap = (
    np.array([(int(r["cem_dino"]) < 51) - (int(r["cem_lewm"]) < 51) for r in baseline])
    .reshape(800, 3, 2)
    .sum(1)
)
assert np.array_equal(gap.reshape(2, 400, 2).sum(1), [[-78, 132], [-83, 146]])


def summarize(w):
    values = []
    for k in range(2):
        x = dist[:, k]
        y = gap[:, k] * 100.0 / 3
        low = x < 20
        n = w @ low
        near = (w @ (low * y)) / n
        far = (w @ (~low * y)) / (800 - n)
        values.extend([near, far, far - near])
    for x, y in [
        (dist[:, 0], gap[:, 0]),
        (dist[:, 1], gap[:, 1]),
        (dist[:, 1] - dist[:, 0], gap[:, 1] - gap[:, 0]),
    ]:
        slope = ((w @ (x * y)) - (w @ x) * (w @ y) / 800) / (
            (w @ (x * x)) - (w @ x) ** 2 / 800
        )
        values.append(slope * 20 * 100 / 3)
    return np.column_stack(values)


print(
    "Post hoc. Existing standard CEM trials on the same 800 starts. DINO-WM minus Le-WM, in pp."
)
print("Numbers of target block movements below 20 px on F and M16", (dist < 20).sum(0))
point = summarize(np.ones((1, 800)))[0]
rng = np.random.default_rng(2026121617)
B = []
for _ in range(200):
    idx = rng.integers(0, 400, (500, 2, 400)) + np.array([0, 400])[None, :, None]
    w = (
        np.bincount(
            (idx.reshape(500, -1) + np.arange(500)[:, None] * 800).ravel(),
            minlength=500 * 800,
        )
        .reshape(500, 800)
        .astype(float)
    )
    B.append(summarize(w))
ci = np.percentile(np.concatenate(B), [2.5, 97.5], axis=0).T
for label, x, (l, h) in zip(
    [
        "F <20",
        "F >=20",
        "F difference",
        "M16 <20",
        "M16 >=20",
        "M16 difference",
        "F per 20 px",
        "M16 per 20 px",
        "Paired difference per 20 px",
    ],
    point,
    ci,
):
    print(f"{label:<30} {x:7.3f} [{l:7.3f}, {h:7.3f}]")
print(
    "Descriptive pointwise 95% intervals. The threshold is for displacement, distinct from the joint hit rule."
)
print(
    "The paired slope regresses the within-start gap change on the within-start displacement change with an intercept."
)
print(
    "These are associations. The analysis does not control for rotation, pusher movement, contact geometry or representation quality."
)
