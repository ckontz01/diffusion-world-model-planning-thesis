"""Estimate signed contrasts by resampling physical starts with all blocks intact."""
import numpy as np

from records import CAPS, FITS, PLANNERS, PRODUCTION


DRAWS = 100_000
SEED = 2026121411


def cohorts(first):
    return {"all": (np.arange(400), 2026121901),
            "original_200": (np.asarray(first), 2026121422),
            "additional_200": (np.setdiff1d(np.arange(400), first), 2026121902)}


def counts(times, first, near):
    for (task, s, p, g), y in sorted(times.items()):
        groups = {"all": np.arange(400)}
        if task == "Reacher":
            groups.update({k: v[0] for k, v in cohorts(first).items()})
        elif g == "F" and p == "CEM" and s in ("lewm", "upstream", "alpha0"):
            groups.update(lt20=np.flatnonzero(near), ge20=np.flatnonzero(~near))
        for scope, ids in groups.items():
            yield dict(task=task, scope=scope, system=s, planner=p, goal=g, starts=len(ids),
                       trials=y[ids].size, hits25=int((y[ids] <= 25).sum()),
                       hits50=int((y[ids] <= 50).sum()))


def contrasts(study, times, cap):
    """Use six as denominator to represent both a single fit and the two-fit mean."""
    task = "Reacher" if study == "reacher" else "PushT"
    goals = ("F", "H4" if task == "Reacher" else "M16")
    systems = ["dino", "lewm"]
    if study == "held":
        systems.extend(FITS)
    if study == "upstream":
        systems.append("upstream")

    effects = {}
    primary = set()

    def hits(s, p, g):
        return 2 * (times[task, s, p, g] <= cap).sum(axis=1)

    if study == "proprio":
        for name, s in (("alpha0", "alpha0"), ("alpha1", "upstream"), ("lewm", "lewm")):
            for g in goals:
                effects[f"rate/{name}/{g}"] = hits(s, "CEM", g)
        for name in ("alpha0", "alpha1"):
            for g in goals:
                effects[f"gap/{name}-lewm/{g}"] = (
                    effects[f"rate/{name}/{g}"] - effects[f"rate/lewm/{g}"])
            effects[f"shift/{name}-lewm"] = (
                effects[f"gap/{name}-lewm/M16"] - effects[f"gap/{name}-lewm/F"])
        for g in goals:
            effects[f"effect/alpha0-alpha1/{g}"] = effects[f"rate/alpha0/{g}"] - effects[f"rate/alpha1/{g}"]
        change = effects["shift/alpha0-lewm"] - effects["shift/alpha1-lewm"]
        assert np.array_equal(change, effects["effect/alpha0-alpha1/M16"] - effects["effect/alpha0-alpha1/F"])
        effects["shift_change/alpha0-alpha1"] = change
        return effects, {"shift_change/alpha0-alpha1"}

    values = {}
    for s in systems:
        for p in PLANNERS:
            for g in goals:
                effects[f"rate/{s}/{p}/{g}"] = values[s, p, g] = hits(s, p, g)
    if study == "one":
        for g in goals:
            effects[f"rate/policy/K1/{g}"] = hits("policy", "K1", g)
        f, m = goals
        effects["K1/change"] = effects[f"rate/policy/K1/{m}"] - effects[f"rate/policy/K1/{f}"]
        for s in systems:
            for p in PLANNERS[1:]:
                for g in goals:
                    effects[f"gain_over_K1/{s}/{p}/{g}"] = values[s, p, g] - effects[f"rate/policy/K1/{g}"]
                effects[f"gain_change/{s}/{p}"] = (effects[f"gain_over_K1/{s}/{p}/{m}"]
                                                    - effects[f"gain_over_K1/{s}/{p}/{f}"])
        return effects, primary

    pairs = [("dino", "lewm")]
    if study == "held":
        for p in PLANNERS:
            for g in goals:
                values["heldMean", p, g] = sum(values[s, p, g] for s in FITS) // 2
        pairs = [("dino", s) for s in ("heldMean", *FITS)] + pairs
    if study == "upstream":
        pairs.insert(0, ("upstream", "lewm"))
    for left, right in pairs:
        pair = f"{left}-{right}"
        for p in PLANNERS:
            for g in goals:
                effects[f"gap/{pair}/{p}/{g}"] = values[left, p, g] - values[right, p, g]
            effects[f"shift/{pair}/{p}"] = (effects[f"gap/{pair}/{p}/{goals[1]}"]
                                             - effects[f"gap/{pair}/{p}/F"])
        for p in PLANNERS[1:]:
            name = f"interaction/{pair}/CEM-{p}"
            effects[name] = effects[f"shift/{pair}/CEM"] - effects[f"shift/{pair}/{p}"]
            if (left, right) == pairs[0]:
                primary.add(name)
    if task == "PushT":
        for p in PLANNERS[1:]:
            first = "-".join(pairs[0])
            effects[f"interaction_change_vs_released/CEM-{p}"] = (
                effects[f"interaction/{first}/CEM-{p}"] - effects[f"interaction/dino-lewm/CEM-{p}"])
    return effects, primary


def bootstrap(study, scope, ids, seed, effects, primary, near):
    """Resample the same ordered starts for all conditions and both time limits."""
    n = len(ids)
    labels = list(effects)
    sizes = [n] * len(labels)
    x = np.column_stack(list(effects.values()))[ids].astype(float)
    strata = np.column_stack((near, ~near)).astype(float)
    terms = []
    if study == "proprio":
        for cap in CAPS:
            base = "effect/alpha0-alpha1/F"
            labels.extend((cap, f"{base}/{s}") for s in ("lt20", "ge20", "lt20-minus-ge20"))
            sizes.extend([int(near.sum()), int((~near).sum()), n])
            terms.append(strata * effects[cap, base][:, None])

    def evaluate(weights):
        parts = [(weights @ x) * (100 / (6 * n))]
        if terms:
            groups = weights @ strata
            assert np.all(groups > 0)
            for contribution in terms:
                rates = (weights @ contribution) * (100 / (6 * groups))
                parts.extend([rates, rates[:, 0] - rates[:, 1]])
        return np.column_stack(parts)

    point = evaluate(np.ones((1, n)))[0]
    rng = np.random.default_rng(seed)
    samples = np.empty((DRAWS, len(labels)))
    batch = 500
    for start in range(0, DRAWS, batch):
        draws = rng.integers(n, size=(batch, n))
        draws += np.arange(batch)[:, None] * n
        freq = np.bincount(draws.ravel(), minlength=batch * n).reshape(batch, n)
        samples[start:start + batch] = evaluate(freq)
    limits = np.percentile(samples, [2.5, 97.5, 1.25, 98.75], axis=0, method="linear")
    for j, (cap, name) in enumerate(labels):
        values = [f"{v:.10f}" for v in [point[j], *limits[:, j]]]
        if study == "proprio":
            values[3:] = ["", ""]
        yield dict(study=study, scope=scope, cap=cap, metric=name, n=sizes[j],
                   unit="%" if name.startswith("rate/") else "pp",
                   primary=int(scope == "all" and cap == 50 and name in primary),
                   estimate=values[0], lo95=values[1], hi95=values[2], lo975=values[3],
                   hi975=values[4], seed=seed, resamples=DRAWS)


def analyze(times, first, near):
    for study in PRODUCTION:
        effects = {}
        for cap in CAPS:
            terms, primary = contrasts(study, times, cap)
            effects.update({(cap, name): x for name, x in terms.items()})
        groups = cohorts(first) if study == "reacher" else {"all": (np.arange(400), SEED)}
        for scope, (ids, seed) in groups.items():
            yield from bootstrap(study, scope, ids, seed, effects, primary, near)
