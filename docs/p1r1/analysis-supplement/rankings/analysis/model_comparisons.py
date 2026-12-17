"""Audit paired PushT comparisons and actual replay choices from the exported records.

Use --output with a new directory. Starts and blocks stay paired in each bootstrap draw.
"""

import argparse
import csv
import hashlib
import os
from collections import Counter
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
data = ROOT / "data"
MODELS = ("dino", "lewm", "sensorimotor")
PLANS = ("CEM", "D9k", "D+CEM", "D300")
GOALS = ("F", "M16")
PAIRS = ((0, 1), (2, 0), (2, 1))


def rows(name):
    with (data / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def sha(p):
    h = hashlib.sha256()
    with Path(p).open("rb") as f:
        for b in iter(lambda: f.read(2**20), b""):
            h.update(b)
    return h.hexdigest()


def dump(dest, name, rr):
    with (dest / name).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rr[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rr)


def draws(x, seed):
    """Integer counts from the same whole-start draws as sampling rows with replacement."""
    n = len(x)
    rng = np.random.default_rng(seed)
    v = x.reshape(n, -1).astype(float)
    add = n * np.arange(500)[:, None]
    for _ in range(200):
        take = add + rng.integers(n, size=(500, n))
        freq = np.bincount(take.ravel(), minlength=500 * n).reshape(500, n)
        yield (freq @ v).reshape((500,) + x.shape[1:])


def stats(x, seed, fn):
    point = fn(x.sum(0)[None])[0]
    b = np.concatenate([fn(d) for d in draws(x, seed)])
    assert len(b) == 100000 and np.isfinite(b).all()
    return np.concatenate(
        [point[None], np.quantile(b, [0.025, 0.975, 0.0125, 0.9875], axis=0)], axis=0
    )


def ci(q):
    return dict(zip(("estimate", "lo95", "hi95", "lo975", "hi975"), map(float, q)))


def raw():
    """Pair outcomes by physical start, block, system, planner and goal. The last axis stores hit and action."""
    ix = {}
    ep = {}
    init = {}
    keys = set()
    a = np.full((400, 3, 3, 4, 2, 2), -1, dtype=np.int16)
    orig = np.full((400, 3, 2, 2, 2), -1, dtype=np.int16)
    for r in rows("trials.csv"):
        k = tuple(
            r[t]
            for t in (
                "cohort",
                "index",
                "block",
                "goal",
                "system",
                "planner",
                "proposer",
                "device",
            )
        )
        assert k not in keys
        keys.add(k)
        label = r["cohort"]
        if label == "reach":
            continue
        i = int(r["index"])
        b = int(r["block"]) - 6101
        g = r["goal"]
        p = r["planner"]
        m = r["system"]
        assert 0 <= b < 3 and 0 <= i < 800 and (label == "fresh") == (i >= 400)
        val = (int(r["episode"]), int(r["start"]))
        assert ix.setdefault(i, val) == val
        assert ep.setdefault(val[0], i) == i
        assert init.setdefault((i, g), int(r["initial"])) == int(r["initial"])
        y, t = int(r["success"]), int(r["actions"])
        assert (y == 1 and 1 <= t <= 50) or (y == 0 and t == 50)
        if g not in GOALS or r["device"] != "A5000":
            continue
        if r["proposer"] != ("none" if p == "CEM" else "lewm"):
            continue
        if label == "fresh":
            pos = (i - 400, b, MODELS.index(m), PLANS.index(p), GOALS.index(g))
            assert a[pos][0] == -1
            a[pos] = (y, t)
        elif p == "CEM":
            pos = (i, b, MODELS.index(m), GOALS.index(g))
            assert orig[pos][0] == -1
            orig[pos] = (y, t)
    assert len(keys) == 73200 and len(ix) == len(ep) == 800
    assert a.min() == orig.min() == 0
    return a, orig, ix, init


def rankings(a, dest):
    """Estimate all three model pairs using the common Le-WM proposer for diffusion searches."""
    y = a[..., 0].sum(1)
    assert y.shape == (400, 3, 4, 2)
    assert y.sum(0)[:, :3].tolist() == [
        [[907, 1024], [1174, 964], [1183, 1033]],
        [[990, 878], [1137, 883], [1091, 878]],
        [[1018, 821], [1147, 793], [1112, 823]],
    ]
    gaps = np.stack([y[:, i] - y[:, j] for i, j in PAIRS], axis=1)
    assert np.array_equal(gaps[:, 0] + gaps[:, 1], gaps[:, 2])
    shifted = gaps[..., 1] - gaps[..., 0]
    measure = np.concatenate([gaps, shifted[..., None]], axis=-1)
    delta = shifted[:, :, :1] - shifted[:, :, 1:3]
    scale = lambda z: z * 100.0 / 1200
    z = stats(measure, 2026121423, scale)
    zc = stats(delta, 2026121503, scale)
    out = []
    contrast = []
    for h, (i, j) in enumerate(PAIRS):
        for p, planner in enumerate(PLANS):
            for m, name in enumerate(("F", "M16", "shift")):
                out.append(
                    dict(
                        first=MODELS[i],
                        second=MODELS[j],
                        planner=planner,
                        metric=name,
                        **ci(z[:, h, p, m]),
                    )
                )
        for p, name in enumerate(PLANS[1:3]):
            contrast.append(
                dict(
                    first=MODELS[i],
                    second=MODELS[j],
                    contrast="CEM minus " + name,
                    **ci(zc[:, h, p]),
                )
            )
    dump(dest, "all-pairs.csv", out)
    dump(dest, "planner-contrasts.csv", contrast)
    print("Three pairs, CEM / D9k / D+CEM (pp), shared Le-WM proposer")
    print(np.round(z[0, :, :3, 2], 3))
    print("Direct CEM contrasts and 97.5% intervals")
    print(np.round(zc[[0, 3, 4]].transpose(1, 2, 0), 3))
    assert np.allclose(
        zc[[0, 3, 4], 0].T, [[15.42, 8.5, 22.5], [13.83, 6.83, 20.83]], atol=0.006
    )
    assert np.allclose(
        z[:3, 1, 1:3, 2].T, [[-12, -15.25, -8.75], [-11.58, -15.83, -7.42]], atol=0.006
    )


def timing(a, orig, dest):
    """Count first hits through each action, keeping the chosen plans fixed."""
    out = []
    for scope, x in [("original", orig), ("second", a[:, :, :2, 0])]:
        for g, goal in enumerate(GOALS):
            t = np.where(x[:, :, :, g, 0], x[:, :, :, g, 1], 51)
            counts = (t[..., None] <= np.arange(1, 51)).sum((0, 1))
            for k, (d, l) in enumerate(counts.T, 1):
                out.append(
                    dict(cohort=scope, goal=goal, action=k, dino=int(d), lewm=int(l))
                )
            if g == 0:
                first = 26 + np.flatnonzero(counts[1, 25:] > counts[0, 25:])[0]
                late = counts[1, 49] - counts[1, 24]
                last5 = counts[1, 49] - counts[1, 44]
                print(
                    scope,
                    "Le-WM first ahead after 25",
                    first,
                    "at 46-50",
                    last5,
                    "of",
                    late,
                )
                assert (first, last5, late) == (
                    (47, 120, 181) if scope == "original" else (26, 92, 171)
                )
    dump(dest, "timing.csv", out)


def replay(a, dest):
    """Join both decisions to the sampled trials and check realized outcomes and selected candidates."""
    rec = {r["id"]: r for r in rows("second-identities.csv")}

    def ident(i, b, m, g):
        return "%s-%04d-%d-%s" % (m, i, b, g)

    expected = {}
    for i in range(400, 800, 4):
        for b in (6101, 6102, 6103):
            for m in MODELS[:2]:
                for g in GOALS:
                    y, t = a[i - 400, b - 6101, MODELS.index(m), 0, GOALS.index(g)]
                    expected[ident(i, b, m, g)] = (y, t, i, b, m, g)
    assert len(rec) == 419 and set(rec) == {k for k, v in expected.items() if v[1] > 25}
    report = []
    second = {}
    mean_h = []
    for d, stage in enumerate(("first", "second"), 1):
        with np.load(data / (stage + ".npz"), allow_pickle=False) as f:
            if d == 1:
                assert np.array_equal(f["starts"], np.arange(400, 800, 4))
                ids = [
                    ident(i, b, m, g)
                    for i in f["starts"]
                    for b in f["seeds"]
                    for g in f["goals"]
                    for m in f["systems"]
                ]
                assert len(ids) == len(expected) and set(ids) == set(expected)
            else:
                ids = list(f["id"])
                opening = f["opening"]
                assert len(ids) == len(rec) and set(ids) == set(rec)
            assert list(f["rounds"]) == [1, 5, 15, 30]
            n = len(ids)
            hit = f["first_hit"].reshape(n, 1201)
            terminal = f["terminal"].reshape(n, 1201)
            dist = f["distance"].reshape(n, 1201)
            angle = f["angle"].reshape(n, 1201)
            assert np.array_equal((dist < 20) & (angle < np.pi / 9), terminal)
            assert np.isfinite(dist).all() and np.isfinite(angle).all()
            assert np.all((hit >= 0) & (hit <= 25)) and np.all(terminal <= hit)
            pred = f["predicted"].reshape(n, 4, 300)
            obs = f["observed"].reshape(n, 1201)[:, :1200].reshape(n, 4, 300)
            selected = f["index"].reshape(n, 4)
            assert np.all((selected >= 0) & (selected < 300))
            assert np.isfinite(pred).all() and np.isfinite(obs).all()
            sel = lambda t, index: np.take_along_axis(t, index[..., None], axis=-1)[
                ..., 0
            ]
            assert np.array_equal(sel(pred, selected), pred.min(-1))
            for z, k in enumerate(ids):
                y, t, i, b, m, g = expected[k]
                observed = int(hit[z, -1])
                target = (t if y and t <= 25 else 0) if d == 1 else (t - 25 if y else 0)
                assert observed == target, (k, d, observed, target)
                if d == 2:
                    v = rec[k]
                    assert int(v["old_hit"]) == int(v["new_hit"]) == observed
                    assert int(v["mean"]) == 1 and all(
                        int(v[t]) == 30
                        for t in ("match_index", "match_scores", "match_candidates")
                    )
                    assert (
                        int(v["index"]),
                        int(v["block"]),
                        v["system"],
                        v["goal"],
                    ) == (i, b, m, g)
                    second[i, b, m, g] = (opening[z], int(hit[z, :300].any()))
            for rule, test in [("any", hit > 0), ("terminal", terminal > 0)]:
                t = test[:, :1200].reshape(n, 4, 300)
                vals = [t.any(-1), sel(t, obs.argmin(-1)), sel(t, selected)]
                for g in GOALS:
                    for m in MODELS[:2]:
                        group = np.array([expected[k][4:] == (m, g) for k in ids])
                        counts = [q[group].sum(0) for q in vals]
                        for j, rnd in enumerate((1, 5, 15, 30)):
                            row = dict(
                                decision=d,
                                goal=g,
                                system=m,
                                rule=rule,
                                round=rnd,
                                N=int(group.sum()),
                                A=int(counts[0][j]),
                                L=int(counts[1][j]),
                                S=int(counts[2][j]),
                                M=int(test[group, -1].sum()),
                            )
                            report.append(row)
                            if d == 2 and rule == "any" and rnd == 30:
                                mean_h.append(
                                    [row[k] for k in ("N", "A", "L", "S", "M")]
                                )
    assert mean_h == [
        [97, 21, 19, 17, 18],
        [101, 65, 61, 48, 48],
        [86, 31, 28, 26, 25],
        [135, 76, 60, 55, 53],
    ]
    print("Second search N,A,L,S,M for F then M16, DINO then Le", mean_h)
    dump(dest, "replay-counts.csv", report)
    common = []
    for gi, (g, correct) in enumerate(zip(GOALS, [(54, 11, 30), (66, 20, 25)])):
        v = np.zeros((100, 3), int)
        q = []
        for i, b, m, cell in second:
            if g == cell and m == "dino" and (i, b, "lewm", cell) in second:
                d, l = second[i, b, m, cell], second[i, b, "lewm", cell]
                assert d[0] == l[0]
                q.append([d[1], l[1]])
                v[(i - 400) // 4] += (1, d[1], l[1])
        assert (len(q), *np.sum(q, axis=0)) == correct
        print(
            g, "joint misses in replay and round-1 availability, DINO then Le", correct
        )
        for measure, x in [("availability", v), ("recovery", None)]:
            if x is None:
                cohort = a[:, :, :2, 0, gi]
                miss = (cohort[:, :, :, 1] > 25).all(2)
                x = np.column_stack(
                    [miss.sum(1), (cohort[:, :, :, 0] * miss[:, :, None]).sum(1)]
                )
                assert x.sum(0).tolist() == [[166, 23, 71], [185, 56, 50]][gi]
            out = stats(x, 2026121503, lambda h: 100 * (h[:, 1] - h[:, 2]) / h[:, 0])
            total, d, l = x.sum(0)
            common.append(
                dict(
                    goal=g,
                    statistic=measure,
                    frame=len(x),
                    included_starts=(x[:, 0] > 0).sum(),
                    pairs=total,
                    dino=d,
                    lewm=l,
                    **ci(out),
                )
            )
    dump(dest, "joint-misses.csv", common)
    print(
        "Joint misses conditional comparisons (F, then M16): availability and recovery"
    )
    print(np.round([[t[k] for k in ("estimate", "lo95", "hi95")] for t in common], 2))


def position(a, dest):
    """Check position errors at action 25 on joint misses, including the overlap with decision replay."""
    ids = set()
    v = np.zeros((400, 2, 11))
    median = [[[], []], [[], []]]
    origin = Counter()
    with np.load(data / "first.npz", allow_pickle=False) as f:
        order = list(f["systems"])
        assert list(f["goals"]) == list(GOALS) and list(f["seeds"]) == [
            6101,
            6102,
            6103,
        ]
        pos25 = f["distance"][..., -1]
        block25 = f["block"][..., -1]
        angle25 = np.rad2deg(f["angle"][..., -1])
    for r in rows("position.csv"):
        i, b, g = int(r["index"]) - 400, int(r["block"]) - 6101, GOALS.index(r["goal"])
        assert (i, b, g) not in ids and 0 <= i < 400 and 0 <= b < 3
        ids.add((i, b, g))
        assert np.all(a[i, b, :2, 0, g, 1] > 25)
        assert r["source"] == ("archived" if i % 4 == 0 else "recomputed")
        assert int(r["exact"]) == 1 and int(r["same_target"]) == 1
        origin[r["source"]] += 1
        q = []
        for m, name in enumerate(MODELS[:2]):
            pos = float(r[name + "_error_px"])
            ang = float(r[name + "_error_deg"])
            pusher = float(r[name + "_pusher_px"])
            block = float(r[name + "_block_px"])
            assert (
                pusher >= 0
                and block >= 0
                and abs(np.hypot(pusher, block) - pos) < 1.0e-8
            )
            if i % 4 == 0:
                ref = (i // 4, b, g, order.index(name))
                assert abs(block - block25[ref]) < 1e-8
                assert abs(pos - pos25[ref]) < 1e-8 and abs(ang - angle25[ref]) < 1e-8
            hit = int(r[name + "_recovered"])
            assert 0 <= pos and 0 <= ang <= 180 and not (pos < 20 and ang < 20)
            assert a[i, b, m, 0, g, 0] == hit
            value = [pos, ang, hit * 100, pusher, block]
            q.extend(value)
            median[g][m].append(value)
        v[i, g] += [1] + q
    assert len(ids) == 351 and origin == dict(archived=120, recomputed=231)
    assert np.array_equal(v[:, :, 0].sum(0), [166, 185])
    assert np.array_equal((v[:, :, 0] > 0).sum(0), [79, 85])
    assert np.array_equal((a[:, :, :2, 0, :, 1] > 25).all(2).sum(1), v[:, :, 0])

    def f(x):
        d = x[:, :, 1:6] / x[:, :, :1]
        l = x[:, :, 6:] / x[:, :, :1]
        return np.stack((d, l, d - l), axis=-2)

    s = stats(v, 2026121602, f)
    out = []
    for g, name in enumerate(GOALS):
        for j, key in enumerate(("dino", "lewm", "difference")):
            for m, metric in enumerate(
                (
                    "position_px",
                    "angle_deg",
                    "recovery_percent",
                    "pusher_px",
                    "block_px",
                )
            ):
                med = np.median(median[g][j], axis=0)[m] if j < 2 and m != 2 else ""
                out.append(
                    dict(
                        goal=name,
                        system=key,
                        metric=metric,
                        starts=int((v[:, g, 0] > 0).sum()),
                        pairs=int(v[:, g, 0].sum()),
                        median=med,
                        **ci(s[:, g, j, m]),
                    )
                )
    dump(dest, "position-summary.csv", out)
    print("Position means at action 25, DINO / Le / difference (px)")
    print(np.round(s[0, :, :, 0], 2))
    print("Position differences and paired 97.5% intervals")
    print(np.round(s[[0, 3, 4], :, 2, 0].T, 2))


def fitted(a, ix, init, dest):
    """Compare each random-window Le-WM fit with the fixed second-cohort DINO-WM comparator."""
    z = np.full((400, 3, 2, 2), -1, dtype=np.int16)
    sha_by_seed = {}
    key = lambda r: (r["index"], r["block"], r["goal"])
    ref = {key(r): r for r in rows("reference-openings.csv")}
    assert len(ref) == 2400
    seen = {}
    for r in rows("fit-trials.csv"):
        i, b, g = int(r["index"]), int(r["block"]) - 6101, GOALS.index(r["goal"])
        seed = int(r["fit"])
        assert 400 <= i < 800 and 0 <= b < 3 and seed in (3073, 3074)
        assert ix[i] == (int(r["episode"]), int(r["start"]))
        assert init[i, GOALS[g]] == int(r["initial"])
        assert sha_by_seed.setdefault(seed, r["weights_sha256"]) == r["weights_sha256"]
        assert len(r["weights_sha256"]) == 64 and int(r["matched_opening"]) == 1
        check = ref[key(r)]
        assert all(
            len(check[t]) == 64 and check[t] == r[t]
            for t in ("pixels", "target", "opening")
        )
        assert r["scores"] != check["scores"] and len(r["scores"]) == 64
        assert seen.setdefault(key(r), set()).isdisjoint({r["scores"]})
        seen[key(r)].add(r["scores"])
        y, t = int(r["success"]), int(r["actions"])
        assert (y == 1 and 1 <= t <= 50) or (y == 0 and t == 50)
        j = (i - 400, b, seed - 3073, g)
        assert z[j] == -1
        z[j] = y
    assert z.min() >= 0 and len(set(sha_by_seed.values())) == 2
    assert set(seen) == set(ref) and all(len(t) == 2 for t in seen.values())
    for r in rows("training.csv"):
        assert sha_by_seed[int(r["fit"])] == r["weights_sha256"]
    agg = a[:, :, :2, 0, :, 0].sum(1)
    count = z.sum(1)
    lhs = np.concatenate([agg[:, 1:2], count, count.mean(1, keepdims=True)], axis=1)
    delta = agg[:, :1] - lhs
    inp = np.concatenate([lhs, delta, delta[:, :, 1:] - delta[:, :, :1]], axis=2)
    est = stats(inp, 2026121601, lambda x: 100 * x / 1200)
    out = []
    for j, key in enumerate(("released", "3073", "3074", "mean_of_new")):
        for k, m in enumerate(("le_F", "le_M16", "gap_F", "gap_M16", "shift")):
            out.append(
                dict(fit=key, metric=m, count=inp[:, j, k].sum(), **ci(est[:, j, k]))
            )
    dump(dest, "fits.csv", out)
    print("Le-WM F, M16, DINO minus Le on F, M16, change (percentage units)")
    print(np.round(est[0], 3))
    print("Two-fit average signed gaps and 97.5% intervals")
    print(np.round(est[[0, 3, 4], 3, 2:4].T, 3))


def other(dest):
    """Earlier comparisons on the same starts. Native and shared analyses retain their own draw seeds."""
    readout = {}
    for q in rows("trials.csv"):
        if q["cohort"] == "reach":
            continue
        i = int(q["index"])
        b = int(q["block"]) - 6101
        g, m, p, pr, dev = [
            q[k] for k in ("goal", "system", "planner", "proposer", "device")
        ]
        if dev != "A5000" and not (g == "P20" and m == "lewm"):
            continue
        g = "P20*" if g == "P20" and m == "lewm" and dev == "A5000" else g
        name = (q["cohort"], m, p, pr, g)
        a = readout.setdefault(name, np.full((400, 3, 2), -1, dtype=np.int16))
        ix = i % 400
        assert a[ix, b, 0] == -1
        a[ix, b] = (int(q["success"]), int(q["actions"]))
    assert all(v.min() >= 0 for v in readout.values())

    def y(group, m, goal, plan="CEM", proposal="none", limit=50):
        if m == "dino" and goal == "P20*":
            goal = "P20"
        q = readout[group, m, plan, proposal, goal]
        return (q[:, :, 0] * (q[:, :, 1] <= limit)).sum(1)

    def extract(out, scope, time, tag, t, seed):
        a = np.column_stack(list(t.values()))
        z = stats(a, seed, lambda x: 100 * x / 1200)
        for k, r in zip(t, z.T):
            out.append(
                dict(cohort=scope, cap=time, analysis=tag, metric=k, rng=seed, **ci(r))
            )

    out = []
    for group, seed in (("original", 2026121413), ("fresh", 2026121411)):
        for t in (25, 50):
            main = {}
            xtra = {}
            low = {}
            for tag, plan, pr in [
                ("CEM", "CEM", "none"),
                ("D9k", "D9k", "dino"),
                ("D+CEM", "D+CEM", "dino"),
                ("D300", "D300", "dino"),
                ("shared D300", "D300", "lewm"),
                ("shared D9k", "D9k", "lewm"),
                ("shared D+CEM", "D+CEM", "lewm"),
            ]:
                if group == "original" and tag.startswith("shared"):
                    continue
                q = (
                    low
                    if tag == "shared D300"
                    else (xtra if tag.startswith("shared D") else main)
                )
                for g in GOALS:
                    d = y(group, "dino", g, plan, pr, t)
                    l = y(
                        group, "lewm", g, plan, "none" if plan == "CEM" else "lewm", t
                    )
                    q[tag + " DINO " + g] = d
                    q[tag + " Le " + g] = l
                    q[tag + " gap " + g] = d - l
                q[tag + " shift"] = q[tag + " gap M16"] - q[tag + " gap F"]
                if tag != "CEM":
                    q["CEM minus " + tag] = main["CEM shift"] - q[tag + " shift"]
            extract(out, group, t, "main", main, seed)
            if group == "original":
                for g in ("M24", "P20", "P20*"):
                    d = y(group, "dino", g, limit=t)
                    l = y(group, "lewm", g, limit=t)
                    xtra[g + " DINO"] = d
                    xtra[g + " Le"] = l
                    xtra[g + " gap"] = d - l
                    xtra[g + " shift"] = d - l - main["CEM gap F"]
                xtra["M24 minus M16"] = xtra["M24 shift"] - main["CEM shift"]
                extract(out, group, t, "goals", xtra, 2026121502)
            else:
                for p in ("D9k", "D+CEM"):
                    xtra["sharing effect " + p] = (
                        xtra["shared " + p + " shift"] - main[p + " shift"]
                    )
                for g in GOALS:
                    low["shared D300 effect " + g] = (
                        low["shared D300 gap " + g] - main["D300 gap " + g]
                    )
                    xtra["shared DINO switch " + g] = (
                        xtra["shared D+CEM DINO " + g] - xtra["shared D9k DINO " + g]
                    )
                xtra["shared DINO switch change"] = (
                    xtra["shared DINO switch M16"] - xtra["shared DINO switch F"]
                )
                extract(out, group, t, "shared", xtra, 2026121503)
                extract(out, group, t, "common D300", low, 2026121423)
    dump(dest, "paired-comparisons.csv", out)
    print(
        "Earlier model gaps, horizon checks and search controls", len(out), "estimates"
    )


def reacher(dest):
    """Reconstruct the Reacher gaps on F, R24 and H4 at both action limits."""
    names = ("F", "R24", "H4")
    by = {}
    ep = set()
    initial = {}
    a = np.full((200, 3, 2, 2, 3, 2), -1, dtype=np.int16)
    for r in rows("trials.csv"):
        if r["cohort"] != "reach":
            continue
        i = int(r["index"])
        info = int(r["episode"]), int(r["start"])
        assert by.setdefault(i, info) == info
        ep.add(info[0])
    assert len(by) == len(ep) == 200
    ix = {i: j for j, i in enumerate(sorted(by))}
    for r in rows("trials.csv"):
        if r["cohort"] != "reach":
            continue
        i = ix[int(r["index"])]
        b = int(r["block"]) - 6101
        g = names.index(r["goal"])
        m = MODELS[:2].index(r["system"])
        p = ("CEM", "D300").index(r["planner"])
        assert (
            0 <= b < 3
            and r["device"] == "Ada"
            and r["proposer"] == ("lewm" if p else "none")
        )
        assert initial.setdefault((i, g), int(r["initial"])) == int(r["initial"])
        y, t = int(r["success"]), int(r["actions"])
        assert (y == 1 and 1 <= t <= 50) or (y == 0 and t == 50)
        assert a[i, b, p, m, g, 0] == -1
        a[i, b, p, m, g] = [y * int(t <= 25), y]
    assert (
        a.min() == 0
        and len(initial) == 600
        and [sum(initial[i, g] for i in range(200)) for g in range(3)] == [1, 3, 1]
    )
    hits = a.sum(1)
    gap = hits[:, :, 0] - hits[:, :, 1]
    change = gap - gap[:, :, :1]
    contrast = change[:, 0] - change[:, 1]
    z = np.concatenate((gap, change, contrast[:, None]), axis=1)
    q = stats(z, 2026121422, lambda w: 100 * w / 600)
    assert np.allclose(q[:3, 2, 2, 1], [8.67, 1.50, 15.83], atol=0.006)
    assert np.allclose(q[:3, 4, 2, 1], [7.83, -1.33, 17.17], atol=0.006)
    result = []
    for j, key in enumerate(
        ("CEM gap", "D300 gap", "CEM shift", "D300 shift", "CEM minus D300 shift")
    ):
        for g, goal in enumerate(names):
            if g == 0 and j >= 2:
                continue
            for k, cap in enumerate((25, 50)):
                d, l = hits[:, j, :, g, k].sum(0) if j < 2 else ("", "")
                result.append(
                    dict(
                        measure=key,
                        goal=goal,
                        cap=cap,
                        dino_hits=d,
                        lewm_hits=l,
                        **ci(q[:, j, g, k]),
                    )
                )
    dump(dest, "reacher.csv", result)
    print("Reacher pairs, ordered by start ID", len(result), "estimates")


def fit_records(ix):
    """Validate training identity, window permutations and exposure counts for the two fits."""
    audit = rows("exposure.csv")
    epoch = rows("epochs.csv")
    info = rows("training.csv")
    assert len(audit) == 800 and len(epoch) == 20
    assert len({r["training_order_sha256"] for r in epoch}) == 20
    for e in epoch:
        assert e["training_order_sha256"] == e["exposure_order_sha256"]
        assert len(e["training_order_sha256"]) == len(e["head_sha256"]) == 64
    assert [int(r["fit"]) for r in info] == [3073, 3074]
    assert len({r["split_sha256"] for r in info}) == 1
    assert (
        len({r["weights_sha256"] for r in info})
        == len({r["init_sha256"] for r in info})
        == 2
    )
    for r in info:
        used = [t for t in audit if t["fit"] == r["fit"]]
        assert [int(t["index"]) for t in used] == list(range(400, 800))
        assert [int(e["epoch"]) for e in epoch if e["fit"] == r["fit"]] == list(
            range(1, 11)
        )
        for key, total in [
            ("episode_used", "exposed_episodes"),
            ("start_row", "start_rows"),
            ("demo_target_row", "demo_target_rows"),
        ]:
            assert all(t[key] in ("0", "1") for t in used)
            assert sum(int(t[key]) for t in used) == int(r[total])
        assert int(r["steps"]) == 139330 and int(r["epochs"]) == 10
        assert (
            int(r["exposed_episodes"]) == 400
            and int(r["start_rows"]) == 398
            and int(r["demo_target_rows"]) == 383
        )
        assert float(r["final_train_loss"]) > 0
    assert {r["weights_sha256"] for r in rows("fit-trials.csv")} == {
        r["weights_sha256"] for r in info
    }


def verify(dest):
    assert __debug__, "do not use python -O"
    dest.mkdir(exist_ok=False, parents=True)
    for line in (ROOT / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        h, p = line.split("  ", 1)
        assert not Path(p).is_absolute() and ".." not in Path(p).parts
        assert sha(ROOT / p) == h, p
    a, orig, ix, init = raw()
    rankings(a, dest)
    timing(a, orig, dest)
    other(dest)
    reacher(dest)
    replay(a, dest)
    position(a, dest)
    fit_records(ix)
    fitted(a, ix, init, dest)
    expected_names = {
        "all-pairs",
        "planner-contrasts",
        "timing",
        "replay-counts",
        "position-summary",
        "fits",
        "paired-comparisons",
        "reacher",
        "joint-misses",
    }
    for name in sorted(expected_names):
        p = ROOT / "results" / (name + ".csv")
        produced = list(csv.DictReader((dest / p.name).open(encoding="utf-8")))
        expected = list(csv.DictReader(p.open(encoding="utf-8")))
        assert len(produced) == len(expected) > 0, p.name
        for u, v in zip(produced, expected):
            assert list(u) == list(v)
            for k in u:
                if u[k] != v[k]:
                    assert np.isclose(float(u[k]), float(v[k]), rtol=0, atol=1.0e-7), (
                        p.name,
                        k,
                        u[k],
                        v[k],
                    )
    print("Model comparisons, timing, replay and fit summaries match all nine tables.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, default=ROOT / "reproduced")
    dest = ap.parse_args().output.resolve()
    if dest == ROOT or any(
        p == dest or p in dest.parents for p in (ROOT / "data", ROOT / "results")
    ):
        raise SystemExit("Choose a separate output directory.")
    verify(dest)
