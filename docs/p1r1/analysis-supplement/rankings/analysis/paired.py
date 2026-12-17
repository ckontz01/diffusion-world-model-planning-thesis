"""Reproduce the two paired analyses offline with Python 3.10+ and NumPy. No Torch or GPU required."""

import argparse
import csv
from pathlib import Path

import numpy as np

HOME = Path(__file__).resolve().parents[1]


def read(p):
    with open(p, newline="") as f:
        return list(csv.DictReader(f))


def encode(rows):
    return "".join(
        ",".join(map(str, line)) + "\n"
        for line in [list(rows[0])] + [list(r.values()) for r in rows]
    )


def store(out, name, rows):
    p = out / (name + ".csv")
    s = encode(rows)
    assert p.read_text(encoding="utf-8") == s, ("mismatch", name)


def paired(kind):
    assert __debug__ and kind in ("rm", "heldout")
    rm = kind == "rm"
    base = 0 if rm else 400
    out = HOME / "results" / kind
    inputs = read(HOME / "data/paired.csv")
    assert len(inputs) == 4800
    previous = {(int(r["index"]), int(r["block"]), r["goal"]): r for r in inputs}
    assert len(previous) == 4800
    assert len({int(r["episode"]) for r in inputs}) == 800
    rows = read(HOME / "data" / kind / "trials.csv")
    new = {
        (int(r["fit"]), int(r["index"]), int(r["block"]), r["goal"]): r for r in rows
    }
    assert len(new) == len(rows) == (2400 if rm else 4800)
    a = {
        name: np.zeros((400, 3, 2), dtype=np.int16)
        for name in (
            ["DINO_CEM", "Le_CEM", "Le_RM", "DINO_RM"]
            if rm
            else [
                "DINO_CEM",
                "Le_CEM",
                "previous3073",
                "previous3074",
                "held3073",
                "held3074",
            ]
        )
    }
    for j in range(400):
        i = j + base
        for k in range(3):
            for c, g in enumerate(["F", "M16"]):
                t = (i, 6101 + k, g)
                ix = (j, k, c)
                old = previous[t]
                a["DINO_CEM"][ix] = int(old["cem_dino"])
                a["Le_CEM"][ix] = int(old["cem_lewm"])
                if rm:
                    a["Le_RM"][ix] = int(old["rm_lewm"])
                else:
                    for fit in (3073, 3074):
                        a["previous%d" % fit][ix] = int(old["original_%d" % fit])
                for fit in [0] if rm else [3073, 3074]:
                    r = new[(fit,) + t]
                    assert all(r[h] == old[h] for h in ("episode", "start", "initial"))
                    assert 1 <= int(r["actions"]) <= 50 and int(r["success"]) in (0, 1)
                    assert int(r["success"]) or int(r["actions"]) == 50
                    assert int(r["decisions"]) == 1 + (int(r["actions"]) > 25)
                    a["DINO_RM" if rm else "held%d" % fit][ix] = (
                        int(r["actions"]) if int(r["success"]) else 51
                    )
    assert all(np.all((v >= 1) & (v <= 51)) for v in a.values())
    assert (a["DINO_CEM"] <= 50).sum((0, 1)).tolist() == (
        [957, 1042] if rm else [907, 1024]
    )
    assert (a["Le_CEM"] <= 50).sum((0, 1)).tolist() == (
        [1035, 910] if rm else [990, 878]
    )
    if rm:
        assert (a["Le_RM"] <= 50).sum((0, 1)).tolist() == [966, 826]
    else:
        assert (a["previous3073"] <= 50).sum((0, 1)).tolist() == [1059, 972]
        assert (a["previous3074"] <= 50).sum((0, 1)).tolist() == [1058, 956]
    result = []
    defs = []
    columns = []
    raw = []
    blocks = []
    for limit in [50, 25]:
        rates = {name: (v <= limit).astype(np.int16) * 2 for name, v in a.items()}
        for name, z in rates.items():
            for c, g in enumerate(["F", "M16"]):
                raw.append(
                    dict(
                        actions=limit,
                        system=name,
                        goal=g,
                        hits=int(z[:, :, c].sum() // 2),
                        trials=1200,
                        percent=round(float(z[:, :, c].mean() * 50), 8),
                    )
                )
        d, l = rates["DINO_CEM"], rates["Le_CEM"]
        contrasts = {"DINO-Le_CEM": d - l}
        if rm:
            dr, lr = rates["DINO_RM"], rates["Le_RM"]
            contrasts.update(
                {
                    "DINO-Le_RM": dr - lr,
                    "standard_minus_RM_gap": (d - l) - (dr - lr),
                    "DINO_RM-standard": dr - d,
                    "Le_RM-standard": lr - l,
                }
            )
        else:
            x, y = rates["held3073"], rates["held3074"]
            u, v = rates["previous3073"], rates["previous3074"]
            m = (x + y) // 2
            old = (u + v) // 2
            contrasts.update(
                {
                    "DINO-held3073": d - x,
                    "DINO-held3074": d - y,
                    "DINO-held_mean": d - m,
                    "DINO-previous_mean": d - old,
                    "held3073-previous3073": x - u,
                    "held3074-previous3074": y - v,
                    "held_mean-previous_mean": m - old,
                }
            )
        for name, z in contrasts.items():
            for tag, arr in [
                ("F", z[:, :, 0]),
                ("M16", z[:, :, 1]),
                ("M16-F", z[:, :, 1] - z[:, :, 0]),
            ]:
                defs.append((limit, name, tag))
                columns.append(arr.sum(axis=1))
                blocks.append(
                    dict(
                        actions=limit,
                        contrast=name,
                        goal=tag,
                        **{
                            "b%d" % (6101 + k): round(float(arr[:, k].sum() / 8), 9)
                            for k in range(3)
                        },
                    )
                )
    X = np.stack(columns, axis=1).astype(np.float64)
    # A value of 2 encodes one hit. For two fits, a value of 1 encodes one of the two.
    # Keep integer totals until after jointly resampling the same physical starts.
    assert X.shape[0] == 400
    rng = np.random.default_rng(2026121618 if rm else 2026121619)
    totals = np.empty((100000, X.shape[1]), np.float64)
    offsets = (np.arange(1000) * 400)[:, None]
    for step in range(0, 100000, 1000):
        ids = rng.integers(0, 400, (1000, 400))
        hist = np.bincount((offsets + ids).ravel(), minlength=400000).reshape(1000, 400)
        totals[step : step + 1000] = hist @ X
        if step == 0:
            assert np.array_equal(totals[:10], X[ids[:10]].sum(axis=1))
    qs = np.percentile(totals, [1.25, 2.5, 97.5, 98.75], axis=0) / 24
    means = X.sum(axis=0) / 24
    for (limit, name, tag), est, bounds in zip(defs, means, qs.T):
        lo975, lo, hi, hi975 = [round(float(t), 9) for t in bounds]
        result.append(
            dict(
                actions=limit,
                contrast=name,
                goal=tag,
                pp=round(float(est), 9),
                lo95=lo,
                hi95=hi,
                lo975=lo975,
                hi975=hi975,
            )
        )
    store(out, "rates", raw)
    store(out, "blocks", blocks)
    store(out, "contrasts", result)
    print(kind, "verified", len(rows), "episodes")
    for r in result:
        if r["actions"] != 50:
            continue
        if r["contrast"] in (
            "DINO-Le_RM",
            "DINO-held_mean",
            "standard_minus_RM_gap",
            "held_mean-previous_mean",
        ):
            adj = r["goal"] != "M16-F" and r["contrast"] in (
                "DINO-Le_RM",
                "DINO-held_mean",
            )
            a, b = ("lo975", "hi975") if adj else ("lo95", "hi95")
            print(
                "%s %s %.3f [%.3f, %.3f] %s"
                % (
                    r["contrast"],
                    r["goal"],
                    r["pp"],
                    r[a],
                    r[b],
                    "97.5%" if adj else "95%",
                )
            )
    return raw, result, blocks


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("kind", nargs="?", choices=("heldout", "rm", "both"), default="both")
    args = p.parse_args()
    for study in ["rm", "heldout"] if args.kind == "both" else [args.kind]:
        paired(study)
