"""Recompute the control comparisons and exploratory checks on CPU."""
from pathlib import Path
import json
import os
import sys

for k in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[k] = "1"
import numpy as np

HERE = Path(__file__).resolve().parent
B, CHUNK = 100_000, 1000
STUDY, CHECK = 2026102002, 734291
ONE, D, G, T, C = "vp_k1", "vp_k300", "gauss_k300", "gauss_tuned_k300", "plain_cem"


def load(file):
    with np.load(HERE / file, allow_pickle=False) as f:
        return {key: f[key] for key in f.files}


def intervals(x, samples, lower=2.5):
    """Point, lower percentile, upper percentile. Each column is one statistic."""
    return np.vstack((x, np.percentile(samples, [lower, 100-lower], axis=0))).T.tolist()


def resample(values, rng, dtype=np.int32, tail=None):
    """Stream indices in the order of the study scripts. Keep full precision at zero."""
    n = len(values)
    draws = np.empty((B, values.shape[1]))
    for j in range(0, B, CHUNK):
        index = rng.integers(0, n, size=(CHUNK, n), dtype=dtype)
        flat = (index + np.arange(CHUNK)[:, None] * n).ravel()
        freq = np.bincount(flat, minlength=CHUNK*n).reshape(CHUNK, n)
        draws[j:j+CHUNK] = freq @ values / n
        # The study's one-sided p values use the original summation order.
        for col in (tail or []):
            draws[j:j+CHUNK, col] = values[:, col][index].mean(axis=1)
    return draws


def original(goal, arm):
    name = "F" if goal == "F_render" else goal
    v = data["pusht_" + name + "__" + arm]
    if goal == "F_dataset":
        return (v * 100.).mean(axis=1)
    return v.mean(axis=1) * 100.


def unlearned():
    out = {}
    groups = {}
    arms = [D, G, T, C, ONE]
    for g in ("F_dataset", "F_render", "M16", "M24", "U", "P20", "StackT", "Antigoal"):
        ref = (100. * data["unlearned_" + g + "__random_k300"]).mean(axis=1)
        x = np.column_stack([ref] + [original(g, arm) - ref for arm in arms])
        groups[g] = x
        out[g] = intervals(x.mean(axis=0), resample(x, np.random.default_rng(STUDY)))
    rng = np.random.default_rng(STUDY)
    aligned = [sum(groups[g] for g in ("M16", "M24", "P20"))]
    aligned.extend(groups[g] for g in ("U", "StackT", "Antigoal"))
    out["six_sets"] = intervals(sum(x.mean(axis=0) for x in aligned) / 6,
                                sum(resample(x, rng) for x in aligned) / 6)
    return out


def prism():
    out = {}
    for g in ("F_dataset", "F_render", "M16", "P20"):
        arms = ["prism_h25_k128", "prism_endframe_k128", "mppi_k128", T]
        a, b, m, t = [(data["prism_" + g + "__" + k] * 100.).mean(axis=1) for k in arms]
        d, c = original(g, D), original(g, C)
        x = np.column_stack([a, b, m, t, d, c, a-m, a-d, a-c])
        out[g] = intervals(x.mean(axis=0), resample(x, np.random.default_rng(STUDY)))
    return out


def mixture(bounds):
    arms = (ONE, D, G, T)
    def row(variant, goal):
        base = {a: original(goal, a) for a in (*arms, C)}
        if variant != "original":
            group = f"mixture_{bounds}_{variant}_{goal}__"
            for a in arms:
                base[a] = (100. * data[group + a]).mean(axis=1)
        return base

    values, rates, shifts = {}, {}, {}
    for v in ("original", "controller", "demo"):
        f, p = row(v, "F_render"), row(v, "P20")
        rates[v] = [[float(z[a].mean()) for a in (*arms, C)] for z in [f, p]]
        shifts[v] = (p[D]-p[C]) - (f[D]-f[C])
        if v == "original":
            f0, p0 = f, p
            values["original_shift"] = shifts[v]
        else:
            values[v + "_recovery"] = shifts[v] - shifts["original"]
            values[v + "_retention"] = f[D] - f0[D]
            gain = {a: p[a]-p0[a] for a in arms}
            for a in arms:
                values[v + "_gain_" + a] = gain[a]
            for a in (G, T):
                values[v + "_versus_" + a] = gain[D] - gain[a]
    values["difference_in_recovery"] = shifts["controller"] - shifts["demo"]
    values["difference_on_P20"] = row("controller", "P20")[D] - row("demo", "P20")[D]
    keys = list(values)
    tail = [i for i, k in enumerate(keys) if k.endswith("_recovery") or "_versus_" in k]
    x = np.column_stack(list(values.values()))
    y = resample(x, np.random.default_rng(STUDY), tail=tail)
    ci = dict(zip(keys, intervals(x.mean(axis=0), y)))
    ci90 = dict(zip(keys, intervals(x.mean(axis=0), y, 5)))
    p = {keys[i]: float(np.mean(y[:, i] <= 0.)) for i in tail}
    holm = {}
    for v in ("controller", "demo"):
        a, b = sorted([v + "_versus_" + arm for arm in (G, T)], key=p.get)
        holm[a] = min(1., 2 * p[a])
        holm[b] = max(holm[a], p[b])
    return dict(rates=rates, contrasts=ci, retention90={k: ci90[k] for k in ci if k.endswith("retention")},
                one_sided=p, holm=holm)


def banks():
    out = {}
    for k, v in data.items():
        if not k.startswith(("replay_", "mixture_banks_")):
            continue
        tests = ["terminal", "anytime"] if k.startswith("replay_") else ["anytime"]
        for i, test in enumerate(tests):
            w = v[:, :, i] if len(tests) == 2 else v
            m = w.mean(axis=(0, 1)) * 100.
            m[0] /= 300.
            r, s, a = m[0], m[1], m[-1]
            out[k + "__" + test] = m.tolist() + [100. * (s-r)/(a-r)]
    return out

def robustness():
    b = load("budget/budget.npz")
    assert b["goals"].tolist() == ["F", "M16", "P20"]
    arms = b["arms"].tolist()
    out = {}
    for limit in [25, 50]:
        y = b["success"].astype(float) * (b["steps"] <= limit)
        v = y[..., arms.index("vp_refine")] - y[..., arms.index("diff9000")]
        z = np.concatenate((v, v[:, 1:] - v[:, :1]), axis=1)
        x = z.mean(axis=2)
        out["success_by_" + str(limit)] = dict(
            block_pp=(100. * z.mean(axis=0)).tolist(),
            paired_pp=intervals(100. * x.mean(axis=0),
                                100. * resample(x, np.random.default_rng(CHECK if limit == 25 else 20261213), np.int64)))

    def gain(means):
        values = means.reshape(-1, 2, 2, 2)
        one, ranked = values[..., 0], values[..., 1]
        share = (ranked - one) / (1. - one)
        return 100. * np.column_stack((share.reshape(-1, 4), share[:, :, 1] - share[:, :, 0]))

    x = np.column_stack([data[m + "__" + arm].mean(axis=1)
                         for m in ("pusht_F", "pusht_M16", "dino_pusht_F", "dino_pusht_M16")
                         for arm in (ONE, D)])
    out["gain_over_available_improvement"] = intervals(
        gain(x.mean(axis=0))[0], gain(resample(x, np.random.default_rng(CHECK), np.int64)))

    def selection(means):
        m = means.reshape(-1, 2, 3)
        r, s, a = m[..., 0] / 300., m[..., 1], m[..., 2]
        eta = (s-r)/(a-r)
        return 100. * np.column_stack((eta, eta[:, 1]-eta[:, 0]))

    x = np.column_stack([data["replay_P20__" + arm][:, :, 0, :].mean(axis=1)[:, [0, 1, 3]]
                         for arm in (D, G)])
    out["terminal_P20_selection"] = intervals(
        selection(x.mean(axis=0))[0], selection(resample(x, np.random.default_rng(CHECK), np.int64)))
    return out


def checks():
    paired = load("counts.npz")
    for g, counts in paired.items():
        if "__" not in g and g != "bank_success_totals":
            obs = np.column_stack([data[g + "__" + a].sum(axis=1) for a in (ONE, D, C)])
            np.testing.assert_array_equal(obs, counts)
    for i, g in enumerate(("F", "P20")):
        for j, a in enumerate((D, T, G)):
            for t, test in enumerate(("terminal_native", "anytime_native")):
                v = data["replay_" + g + "__" + a][:, :, t, :]
                assert v[:, :, 0].sum() == paired["bank_success_totals"][t, i, j]
                np.testing.assert_array_equal(v[:, :, 1:].sum(axis=1), paired[test + "__" + g + "__" + a])
    for key, x in data.items():
        assert x.shape[:2] == (392 if "StackT" in key else 400, 3)
        assert np.issubdtype(x.dtype, np.integer)
        if x.ndim == 2:
            assert np.isin(x, (0, 1)).all()
        else:
            assert np.isin(x[..., 1:], (0, 1)).all()
            assert np.all((0 <= x[..., 0]) & (x[..., 0] <= 300))
            assert np.all((x[..., 0] > 0) == x[..., -1])
            assert np.all(x[..., 1:-1] <= x[..., -1:])
    assert len(data) == 263


def compare(x, y):
    if isinstance(x, dict):
        assert x.keys() == y.keys()
        return sum(compare(v, y[k]) for k, v in x.items())
    np.testing.assert_allclose(x, y, rtol=0., atol=1e-8)
    return np.size(x)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions for data checks.")
    data = load("outcomes.npz")
    checks()
    rates = {k: 100. * x.mean() for k, x in data.items() if x.ndim == 2}
    for group in ("cube_F", "cube_P", "cube_A", "cube_confirm_dataset"):
        eligible = data[group + "__initial"] == 0
        for key, arr in data.items():
            if key.startswith(group + "__") and not key.endswith("__initial"):
                rates[key + "__unsatisfied"] = 100. * arr[eligible].mean()
    results = dict(success_percent=rates, unlearned=unlearned(), prism=prism(),
                   fitted=mixture("fitted"), common=mixture("common"),
                   banks=banks(), exploratory=robustness())
    if "--json" in sys.argv:
        print(json.dumps(results, indent=2, sort_keys=True))
    else:
        expected = json.loads((HERE / "controls.json").read_text(encoding="utf-8"))
        count = compare(expected, results)
        print(f"Verified {count} control and sensitivity values.")
        def show(name, triple):
            point, low, high = triple
            print(f"{name}: {point:+.2f} [{low:+.2f}, {high:+.2f}] pp")
        show("Ranked diffusion minus first CEM batch", results["unlearned"]["six_sets"][1])
        show("Recovery with controller data", results["fitted"]["contrasts"]["controller_recovery"])
        show("M16 minus F change by action 25", results["exploratory"]["success_by_25"]["paired_pp"][3])
