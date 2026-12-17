"""Reproduce the cross-task comparisons from archived trials, offline, using NumPy 1.26.4."""

import csv
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import numpy as np

root = Path(__file__).resolve().parents[1]
src = root / "data"


def read_rows(p):
    with p.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def check_intervals(label, seed, comparisons):
    """Match the original joint start resamples. Each input is a (start, block) count contrast."""
    x = np.stack([c[1].sum(axis=1) for c in comparisons], axis=1).astype(float)
    n = len(x)
    assert all(c[1].shape == (n, 3) for c in comparisons)
    rng = np.random.default_rng(seed)
    sums = np.empty((100000, x.shape[1]))
    for j in range(0, 100000, 500):
        idx = rng.integers(0, n, size=(500, n))
        ix = (idx + n * np.arange(500)[:, None]).ravel()
        freq = np.bincount(ix, minlength=500 * n).reshape(500, n)
        sums[j : j + 500] = freq @ x
    for k, (name, _, coverage, expected) in enumerate(comparisons):
        alpha = (100 - coverage) / 2
        q = np.percentile(sums[:, k], [alpha, 100 - alpha])
        values = 100 * np.r_[x[:, k].sum(), q] / (3 * n)
        np.testing.assert_allclose(values, expected, rtol=0, atol=0.005001)
        print(
            f"{label} | {name}, {coverage}%: {values[0]:+.2f} [{values[1]:.2f}, {values[2]:.2f}]"
        )


def reacher():
    targets = read_rows(src / "reacher_goals.csv")
    goals = ["F", "R24", "H4"]
    ids = sorted(set(int(t["index"]) for t in targets))
    assert (
        len(targets) == 600
        and len(ids) == len(set(t["episode"] for t in targets)) == 200
    )
    starts, pairs = {}, {}
    distance = np.full((200, 3), np.nan)
    for t in targets:
        i = ids.index(int(t["index"]))
        g = goals.index(t["goal"])
        start = tuple(
            t[k] for k in ("episode", "start", "q0", "q1", "v0", "v1", "torque_seed")
        )
        assert starts.setdefault(i, start) == start and (i, g) not in pairs
        pairs[i, g] = (t["episode"], t["start"], t["initial"])
        delta = [float(t["q" + k]) - float(t["target" + k]) for k in ("0", "1")]
        distance[i, g] = np.linalg.norm(delta)
        assert abs(distance[i, g] - float(t["distance"])) < 1e-10
    med = np.median(distance, axis=0)
    np.testing.assert_allclose(med, [0.611, 0.575, 1.155], atol=0.0005, rtol=0)
    print("Reacher median distances, F, R24 and H4:", np.round(med, 3))
    h = np.full((200, 3, 2, 2, 3), -1, dtype=int)
    for t in read_rows(root / "data/trials.csv"):
        if t["cohort"] != "reach":
            continue
        i = ids.index(int(t["index"]))
        b = int(t["block"]) - 6101
        g = goals.index(t["goal"])
        p = ["CEM", "D300"].index(t["planner"])
        m = ["dino", "lewm"].index(t["system"])
        assert pairs[i, g] == (t["episode"], t["start"], t["initial"])
        assert 0 <= b < 3 and h[i, b, p, m, g] == -1
        assert t["proposer"] == ("lewm" if p else "none")
        h[i, b, p, m, g] = int(t["success"])
    assert h.size == 7200 and np.isin(h, [0, 1]).all()
    counts = h.sum(axis=(0, 1))
    np.testing.assert_array_equal(
        counts, [[[461, 468, 426], [491, 486, 404]], [[495, 499, 469], [509, 510, 478]]]
    )
    losses = counts[0, :, 0] - counts[0, :, 2]
    assert list(losses) == [35, 87]
    print("Reacher CEM and shared D300 totals (600 trials per cell):", counts.tolist())
    print("Reacher CEM, fewer hits on H4 than F, DINO-WM and Le-WM:", losses.tolist())
    gap = h[:, :, :, 0] - h[:, :, :, 1]
    shift = gap - gap[:, :, :, :1]
    check_intervals(
        "Reacher",
        2026121422,
        [
            ("CEM gap on F", gap[:, :, 0, 0], 95, (-5.0, -9.67, -0.33)),
            ("CEM gap on H4", gap[:, :, 0, 2], 95, (3.67, -1.83, 9.17)),
            ("CEM shift to R24", shift[:, :, 0, 1], 95, (2.0, -4.33, 8.33)),
            ("CEM shift to H4", shift[:, :, 0, 2], 95, (8.67, 1.50, 15.83)),
            ("D300 shift to H4", shift[:, :, 1, 2], 95, (0.83, -5.0, 6.67)),
            (
                "CEM minus D300, shift to H4",
                shift[:, :, 0, 2] - shift[:, :, 1, 2],
                95,
                (7.83, -1.33, 17.17),
            ),
        ],
    )


def cube():
    with np.load(root.parent / "cube/data/paired.npz", allow_pickle=False) as z:
        assert list(z["blocks"]) == [6101, 6102, 6103] and list(z["goals"]) == [
            "Fr",
            "P",
        ]
        assert list(z["arms"]) == ["vp_k300", "diff9000", "vp_refine", "cem_best"]
        h = z["success"].astype(int)
        assert h.shape == (400, 2, 3, 4) and h.size == 9600 and np.isin(h, [0, 1]).all()
        early = h * (z["steps"] <= 25)
        for key in ["bank_hash", "score_hash"]:
            v = z[key]
            assert v.shape == h.shape and np.all(v[..., :3] == v[..., :1])
    overall = h.sum(axis=(0, 2))
    np.testing.assert_array_equal(
        overall, [[1200, 1200, 1200, 803], [544, 595, 624, 639]]
    )
    np.testing.assert_array_equal(
        early.sum(axis=(0, 2)), [[1200, 1200, 1200, 798], [466, 501, 603, 608]]
    )
    print(
        "Cube totals through action 50, D300, D9k, D+CEM, CEM best:", overall.tolist()
    )
    refinement = h[..., 2] - h[..., 1]
    lead = early[:, 1, :, 2] - early[:, 1, :, 1]
    assert lead.sum() == 102 and refinement[:, 1].sum() == 29
    opening = h[..., 2] - h[..., 3]
    assert refinement[:, 0].sum() == 0
    check_intervals(
        "Cube",
        2026121308,
        [
            (
                "D+CEM minus D9k, pushes through action 25",
                lead,
                95,
                (8.50, 5.92, 11.17),
            ),
            (
                "D+CEM minus D9k, pushes through action 50",
                refinement[:, 1],
                95,
                (2.42, -0.25, 5.08),
            ),
            (
                "planned change, push minus demonstration",
                refinement[:, 1] - refinement[:, 0],
                95,
                (2.42, -0.25, 5.08),
            ),
            (
                "D+CEM minus CEM best, demonstrations",
                opening[:, 0],
                95,
                (33.08, 28.92, 37.25),
            ),
            ("D+CEM minus CEM best, pushes", opening[:, 1], 95, (-1.25, -4.50, 1.92)),
            (
                "change, push minus demonstration",
                opening[:, 1] - opening[:, 0],
                95,
                (-34.33, -39.67, -29.08),
            ),
        ],
    )


def variants():
    records = read_rows(src / "anygoal_outcomes.csv")
    assert len(records) == 2376
    for goal, n, seed, counts, ci in (
        ("StackT", 392, 2026121402, [507, 570, 592], (1.87, -2.04, 5.78)),
        ("Antigoal", 400, 2026121403, [600, 611, 622], (0.92, -3.17, 5.00)),
    ):
        h = np.full((n, 3, 3), -1, dtype=int)
        for t in records:
            if t["goal"] != goal:
                continue
            i, b = int(t["index"]), int(t["block"]) - 6101
            assert 0 <= i < n and 0 <= b < 3 and np.all(h[i, b] == -1)
            h[i, b] = [int(t[p]) for p in ["D300", "D9k", "D+CEM"]]
        assert np.isin(h, [0, 1]).all()
        np.testing.assert_array_equal(h.sum(axis=(0, 1)), counts)
        print(goal, "D300, D9k, D+CEM hits:", counts)
        contrasts = [("D+CEM minus D9k", h[..., 2] - h[..., 1], 97.5, ci)]
        if goal == "StackT":
            contrasts += [
                ("D9k minus D300", h[..., 1] - h[..., 0], 95, (5.36, 2.81, 7.91)),
                ("D+CEM minus D300", h[..., 2] - h[..., 0], 95, (7.23, 3.66, 10.80)),
            ]
        else:
            contrasts += [
                ("D9k minus D300", h[..., 1] - h[..., 0], 95, (0.92, -1.92, 3.75)),
                ("D+CEM minus D300", h[..., 2] - h[..., 0], 95, (1.83, -2.17, 5.92)),
            ]
        check_intervals(goal, seed, contrasts)


def unranked():
    with np.load(root.parent / "original/outcomes.npz", allow_pickle=False) as f:
        for name, count in [
            ("pusht_F", 1095),
            ("pusht_M16", 530),
            ("reacher_U", 1153),
            ("cube_Diagonal", 1187),
        ]:
            v = f[name + "__vp_k1"]
            assert v.shape == (400, 3) and np.isin(v, [0, 1]).all() and v.sum() == count
            rate = (Decimal(100 * count) / Decimal(v.size)).quantize(
                Decimal("0.1"), rounding=ROUND_HALF_UP
            )
            print(f"One draw, {name}: {count}/{v.size} ({rate}%)")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    reacher()
    cube()
    variants()
    unranked()
    print("Cross-task checks passed.")
