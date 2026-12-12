"""Paired analyses for the ICWM manuscript. Requires only NumPy and counts.npz."""
import json
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
N, BATCH = 100_000, 1_000
SEED = 20261211
REPLAY_SEED = 2026102002
ARMS = ("vp_k300", "gauss_tuned_k300", "gauss_k300")
GOALS = ("F", "P20")
TESTS = ("terminal_native", "anytime_native")
SHIFTS = ["pusht_" + name for name in ("M16", "M24", "P20", "U", "StackT", "Antigoal")]
with np.load(HERE / "counts.npz", allow_pickle=False) as archive:
    bank_totals = archive["bank_success_totals"].astype(float)
    assert bank_totals.shape == (2, 2, 3) and np.all((0 <= bank_totals) & (bank_totals <= 360000))
    data = {k: a.astype(float) / 3 for k, a in archive.items() if k != "bank_success_totals"}
assert all(v.shape == (392 if k == "pusht_StackT" else 400, 3)
           and np.all((0 <= v) & (v <= 1)) for k, v in data.items())


def bounds(draws):
    return np.percentile(draws, (2.5, 97.5), axis=0).tolist()


def boot(values, rng):
    n = len(values)
    return np.concatenate([values[rng.integers(0, n, size=(BATCH, n))].mean(axis=1)
                           for _ in range(N // BATCH)])


def gap(cell):
    single, ranked, cem = data[cell].T
    return ranked - cem


def rank(cell):
    single, ranked, cem = data[cell].T
    return ranked - single


def episodes():
    # The order of calls follows the original analysis, including checks
    # on M16, P20, DINO-WM and Cube before the individual gap intervals.
    rng = np.random.default_rng(SEED)

    def estimate(a):
        return [100 * a.mean(), *bounds(100 * boot(a, rng))]

    shared = sum(gap(c) for c in SHIFTS[:3])
    pooled = (boot(shared, rng) + sum(boot(gap(c), rng) for c in SHIFTS[3:])) * 100 / 6
    means = np.array([100 * gap(c).mean() for c in SHIFTS])
    out = {"diff_cem": [means.mean(), *bounds(pooled)],
           "omit_one": {c: np.delete(means, i).mean() for i, c in enumerate(SHIFTS)},
           "external_mean": means[-2:].mean(), "paired": {}}
    for a, b in [("pusht_F", "pusht_M16"), ("pusht_F", "pusht_M24"),
                 ("pusht_F", "pusht_P20"), ("dino_pusht_F", "dino_pusht_M16"),
                 ("cube_F", "cube_P")]:
        out["paired"][b] = [estimate(f(b) - f(a)) for f in (gap, rank)]
    out["set_gap"] = {c: estimate(gap(c)) for c in ["pusht_F"] + SHIFTS}
    rng = np.random.default_rng(SEED)
    out["set_rank"] = {c: estimate(rank(c)) for c in ["pusht_F"] + SHIFTS}
    # CubeDiagonal is used only for the descriptive survey, with totals from E10.
    cells = {c: v.mean(axis=0) for c, v in data.items() if "__" not in c}
    cells["cube_diagonal"] = np.array([1187, 1189, 824]) / 1200
    assert len(cells) == 15
    out["survey_one_ranked_cem_pct"] = {k: (v * 100).tolist() for k, v in cells.items()}
    return out


def bootstrap_banks(flat, seed, dtype):
    rng = np.random.default_rng(seed)
    n = len(flat)
    for _ in range(N // BATCH):
        ids = rng.integers(0, n, size=(BATCH, n), dtype=dtype)
        # One frequency vector per replicate for all columns from the same starts.
        w = np.bincount((ids + n * np.arange(BATCH)[:, None]).ravel(),
                        minlength=n * BATCH).reshape(BATCH, n) / n
        yield (w @ flat).reshape(BATCH, 2, 2, 3, 3)


def terms(f, p):
    s, l, a = (f - p).T
    return np.stack((s, a, s - l, l - a), axis=-1) * 100


def banks():
    panel = np.stack([data["__".join((t, g, a))]
                      for t in TESTS for g in GOALS for a in ARMS], axis=1)
    panel = panel.reshape(400, 2, 2, 3, 3)
    assert np.all(panel[..., :2] <= panel[..., 2:3])
    flat = panel.reshape(400, -1)
    # Tables 3 and 21 use the original replay stream. Table 22 uses the
    # later paired decomposition stream. Both keep all blocks together.
    replay = np.concatenate(list(bootstrap_banks(flat, REPLAY_SEED, np.int32)))
    paired = np.concatenate(list(bootstrap_banks(flat, SEED, np.int64)))
    out = {"components": {}, "replay": {}}
    for i, test in enumerate(TESTS):
        for j, arm in enumerate(ARMS):
            draws = terms(paired[:, i, 0, j], paired[:, i, 1, j])
            values = terms(panel[:, i, 0, j], panel[:, i, 1, j]).mean(axis=0)
            assert np.allclose(draws[:, 0], draws[:, 1:].sum(axis=1))
            out["components"][test + "-" + arm] = {
                "values": values.tolist(), "ci": bounds(draws),
                "availability_share_pct": 100 * values[1] / values[0]}
            for k, goal in enumerate(GOALS):
                s, l, a = panel[:, i, k, j].mean(axis=0) * 100
                sb, lb, ab = replay[:, i, k, j].T
                assert np.all(ab > sb)
                out["replay"]["-".join((test, goal, arm))] = {
                    "R": 100 * bank_totals[i, k, j] / (400 * 3 * 300),
                    "S": s, "L": l, "A": a, "gain": l - s,
                    "residual": a - l, "residual_ci": bounds(100 * (ab - lb)),
                    "gain_ci": bounds(100 * (lb - sb)),
                    "share": 100 * (l - s) / (a - s),
                    "ci": bounds(100 * (lb - sb) / (ab - sb))}
    return out


if __name__ == "__main__":
    results = {**episodes(), **banks()}
    print(json.dumps(results, indent=2, sort_keys=True, allow_nan=False))
