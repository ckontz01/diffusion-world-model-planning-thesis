"""Cohort exclusions, GPU agreement and log-odds sensitivity on paired PushT trials."""

from collections import defaultdict

import numpy as np
from model_comparisons import draws, rows

GOALS = ("F", "M16")
QUANTILES = [0.05 / 6, 0.0125, 0.025, 0.975, 0.9875, 1 - 0.05 / 6]
SEEDS = {
    "fresh": 2026121411,
    "fresh397": 2026121412,
    "original": 2026121413,
    "hardware": 2026121414,
}


def load():
    # 51 is a censoring code for no hit within 50 actions.
    times = defaultdict(lambda: np.zeros((400, 2, 3), dtype=np.int16))
    for r in rows("trials.csv"):
        if (
            r["cohort"] == "reach"
            or r["goal"] not in GOALS
            or r["system"] == "sensorimotor"
        ):
            continue
        key = tuple(r[k] for k in ("cohort", "system", "planner", "proposer", "device"))
        i = int(r["index"]) - (400 if r["cohort"] == "fresh" else 0)
        idx = i, GOALS.index(r["goal"]), int(r["block"]) - 6101
        assert times[key][idx] == 0
        times[key][idx] = int(r["actions"]) if r["success"] == "1" else 51
    for x in times.values():
        assert ((x >= 1) & (x <= 51)).all()
    return dict(times)


def hits(times, study, system, planner, cap, device="A5000", shared=False):
    cohort = {"fresh397": "fresh", "hardware": "original"}.get(study, study)
    proposer = "none" if planner == "CEM" else "lewm" if shared else system
    y = (times[cohort, system, planner, proposer, device] <= cap).astype(np.int16)
    if study == "fresh397":
        return y[~np.isin(np.arange(400, 800), [627, 630, 775])]
    return y


def differences(times, study, cap):
    cols = {}

    def add(name, diff):
        for j, g in enumerate(GOALS):
            cols[cap, name, g] = diff[:, j]
        cols[cap, name, "M16-F"] = diff[:, 1] - diff[:, 0]

    for p in ("CEM", "D300"):
        if study == "hardware":
            fast = hits(times, study, "dino", p, cap)
            ada = hits(times, study, "dino", p, cap, "Ada")
            add("A5000 minus Ada " + p, fast - ada)
        elif study == "original":
            add(
                p + " Ada",
                hits(times, study, "dino", p, cap, "Ada")
                - hits(times, study, "lewm", p, cap),
            )
    if study != "hardware":
        gap = {}
        for p in ("CEM", "D9k", "D+CEM", "D300"):
            gap[p] = hits(times, study, "dino", p, cap) - hits(
                times, study, "lewm", p, cap
            )
            add(p, gap[p])
            if p != "CEM":
                add("CEM minus " + p, gap["CEM"] - gap[p])
        for model in ("lewm", "dino"):
            for a, b in (("D+CEM", "D9k"), ("D300", "CEM")):
                add(
                    f"{model} {a} minus {b}",
                    hits(times, study, model, a, cap)
                    - hits(times, study, model, b, cap),
                )
    return cols


def paired_limits(times):
    ref = rows("../results/sensitivity.csv")
    assert len(ref) == 222
    for study, seed in SEEDS.items():
        cols = {**differences(times, study, 50), **differences(times, study, 25)}
        records = [r for r in ref if r["study"] == study]
        assert len(cols) == len(records)
        names = list(cols)
        block = np.stack(list(cols.values()), axis=-1)
        n = len(block)
        boots = np.concatenate(list(draws(block.sum(axis=1), seed)))
        limits = np.quantile(boots, QUANTILES, axis=0) * 100 / (3 * n)
        for r in records:
            name = (int(r["cap"]), r["contrast"], r["goal"])
            j = names.index(name)
            counts = block[:, :, j].sum(axis=0)
            assert int(r["numerator"]) == counts.sum() and int(r["starts"]) == n
            keys = "pp lo9833 lo975 lo95 hi95 hi975 hi9833 pp6101 pp6102 pp6103".split()
            calc = np.r_[100 * counts.sum() / (3 * n), limits[:, j], 100 * counts / n]
            np.testing.assert_allclose(
                calc,
                [float(r[k]) for k in keys],
                rtol=0,
                atol=1.0e-7,
                err_msg=str(name),
            )
    for r in rows("../results/hardware.csv"):
        g = GOALS.index(r["goal"])
        a, b = [
            hits(times, "original", "dino", r["planner"], int(r["cap"]), d)[:, g]
            for d in ("A5000", "Ada")
        ]
        expected = [
            int(r[k])
            for k in ("A5000_hits", "Ada_hits", "A5000_only", "Ada_only", "discordant")
        ]
        np.testing.assert_array_equal(
            [a.sum(), b.sum(), (a > b).sum(), (b > a).sum(), (a != b).sum()], expected
        )
    print(
        "Paired limits, three-block estimates, 397-start analysis and device comparisons match."
    )


def odds(times):
    # Marginal log odds, with no additive count or continuity correction.
    variants = [
        "CEM",
        "D9k-native",
        "D+CEM-native",
        "D300-shared",
        "D9k-shared",
        "D+CEM-shared",
    ]
    columns = []
    for name in variants:
        p = name.split("-")[0]
        systems = [
            hits(times, "fresh", m, p, 50, shared=name.endswith("-shared")).sum(axis=2)
            for m in ("dino", "lewm")
        ]
        columns.append(np.stack(systems, axis=1))
    by_start = np.stack(columns, axis=1)

    def shift(totals):
        with np.errstate(divide="ignore", invalid="ignore"):
            logit = np.log(totals) - np.log(1200 - totals)
            gap = logit[..., 0, :] - logit[..., 1, :]
            return gap[..., 1] - gap[..., 0]

    point = shift(by_start.sum(axis=0))
    boot = np.concatenate([shift(v) for v in draws(by_start, 2026121503)])
    ref = rows("../results/log-odds.csv")
    assert len(ref) == 11
    for r in ref:
        j = variants.index(r["variant"])
        est, b = point[j], boot[:, j]
        if r["contrast"] == "CEM-minus-shift":
            est, b = point[0] - est, boot[:, 0] - b
        else:
            assert r["contrast"] == "M16-F"
        # Preserve infinite observations at the extremes of the distribution.
        assert len(b) == int(r["draws"]) == 100000
        assert np.isnan(b).sum() == int(r["undefined_draws"]) == 0
        assert (~np.isfinite(b)).sum() == int(r["nonfinite_draws"])
        np.testing.assert_allclose(
            [est, *np.quantile(b, [0.025, 0.975])],
            [float(r[k]) for k in ("log_odds", "lo95", "hi95")],
            atol=1.0e-8,
            rtol=0,
        )
    print(
        "Unsmoothed log-odds intervals verified, including the two infinite native D+CEM draws."
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    data = load()
    paired_limits(data)
    odds(data)
