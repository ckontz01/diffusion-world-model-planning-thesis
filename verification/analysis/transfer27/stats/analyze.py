"""Analyze the frozen PushT transfer tests. Only NumPy and Python are required.

python -B stats/analyze.py REPLAY.csv ANYGOAL.csv P3.csv NEW_OUTPUT_DIR

A start is one parent episode at one offset. Replay and P3 preserve the F/M16
pair. Antigoal and StackT use independent resamples and receive equal weight.
All fits, arms and endpoints for a sampled start stay together. The two
prespecified contrasts concern the denoiser's command gain by command 50.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

SEED, REPS, N = 20261227, 50_000, 300
FITS = (6101, 6102, 6103)
ARMS = ("plain", "p_free", "p_act", "d_free", "d_act")
PUSH, AG = ("F", "M16"), ("Antigoal", "StackT")
FIELDS = "index episode start seed goal arm success25 success50".split()
P3_SHA = "4b35ff739fc692a55df28a224dd7cf8a373e1a7d5f133fc2b45476e4532562cb"
PRIMARY = {("replay", "M16"), ("anygoal", "mean")}
GAIN = "d_act - d_free"
PAIRS = [(a, "plain") for a in ARMS[1:]] + [
    ("p_act", "p_free"), ("d_act", "d_free"),
    ("d_act", "p_act"), ("d_free", "p_free")]
PAIR_FIELDS = ("planner_seed", "environment_seed", "initial_sha256", "target_sha256",
               "initial_pixels_sha256", "target_pixels_sha256", "opening_sha256",
               "opening_cost_sha256", "t0")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load(path, goals, n=N):
    """Return one (start, seed, endpoint, arm) array per goal, sorted by index."""
    records = {g: {} for g in goals}
    identities = {g: {} for g in goals}
    pairing = {}
    with path.open(encoding="utf-8-sig", newline="") as src:
        reader = csv.DictReader(src)
        names = reader.fieldnames or []
        require(set(FIELDS) <= set(names) and len(names) == len(set(names)), f"{path}: columns")
        keys = [k for k in PAIR_FIELDS if k in names]
        for line, row in enumerate(reader, 2):
            mark = f"{path}:{line}"
            i, episode, start, seed, a, b = (int(row[k]) for k in
                ("index", "episode", "start", "seed", "success25", "success50"))
            g, arm = row["goal"], row["arm"]
            require(g in goals and seed in FITS and arm in ARMS, mark + " condition")
            require(min(i, episode, start) >= 0 and 0 <= a <= b <= 1, mark + " state or outcome")
            if "weight" in row:
                require(float(row["weight"]) == (0 if arm == "plain" else .25), mark + " weight")
            if "actions" in row:
                t = int(row["actions"])
                require(1 <= t <= 50 and (b or t == 50) and a == (b and t <= 25), mark + " endpoint")
            require(identities[g].setdefault(i, (episode, start)) == (episode, start), mark + " identity")
            common = tuple(row[k] for k in keys)
            require(all(common) and pairing.setdefault((g, i, seed), common) == common, mark + " pairing")
            key = i, seed, arm
            require(key not in records[g], mark + " duplicate")
            records[g][key] = a, b
    if goals == PUSH:
        require(identities["F"] == identities["M16"], f"{path}: unpaired goals")
    cube = {}
    for g in goals:
        ids = identities[g]
        require(len(ids) == len({v[0] for v in ids.values()}) == n, f"{path}: {g} parents")
        require(len(records[g]) == n*len(FITS)*len(ARMS), f"{path}: {g} incomplete")
        cube[g] = np.array([[[records[g][i,s,a] for a in ARMS] for s in FITS]
                            for i in sorted(ids)], dtype=np.int16).transpose(0,1,3,2)
    return cube, identities


def resample(rng, outcomes, reps):
    """Use one series of whole-start draws for all cells in a stratum."""
    n = len(outcomes)
    flat = outcomes.reshape(n, -1).astype(np.float64)
    totals = np.empty((reps, flat.shape[1]))
    for lo in range(0, reps, 1000):
        m = min(1000, reps-lo)
        ids = rng.integers(n, size=(m,n), dtype=np.int64)
        ids += n * np.arange(m)[:, None]
        counts = np.bincount(ids.ravel(), minlength=m*n).reshape(m,n)
        totals[lo:lo+m] = counts @ flat
    return totals.reshape((reps,) + outcomes.shape[1:])


def effects(x):
    """Last axis follows ARMS. The interaction is the no-copy gain minus copy gain."""
    a = dict(zip(ARMS, np.moveaxis(x, -1, 0)))
    for k in ARMS:
        yield "rate", k, a[k]
    for lhs, rhs in PAIRS:
        yield "pair", lhs+" - "+rhs, a[lhs] - a[rhs]
    yield "interaction", "command_by_copy", (a["p_act"]-a["p_free"])-(a["d_act"]-a["d_free"])


def samples(data, rng, reps):
    # Rows 0..2 are the totals by fit, remaining rows are resampled totals over all fits.
    if tuple(data) == PUSH:
        stacked = np.stack(list(data.values()), axis=1)
        draws = resample(rng, stacked.sum(axis=2), reps)
        return {g: np.concatenate([data[g].sum(axis=0), draws[:,j]]) for j,g in enumerate(PUSH)}
    return {g: np.concatenate([x.sum(axis=0), resample(rng, x.sum(axis=1), reps)])
            for g,x in data.items()}


def analyze(data, reps=REPS):
    rng = np.random.Generator(np.random.PCG64(SEED))
    rows, seeds, counts = [], [], {}
    for study in ("replay", "anygoal", "p3"):
        counts[study] = samples(data[study], rng, reps)

    def report(study, goal, totals, denominator, difference=False):
        for j,h in enumerate((25,50)):
            for kind, name, vector in effects(totals[:,j,:]):
                lead = (study,goal) in PRIMARY and h == 50 and name == GAIN
                meta = dict(study=study, goal=goal, horizon=h, kind=kind, contrast=name)
                value = int(vector[:3].sum())
                scale = 100.0 / denominator
                lo, hi = np.quantile(vector[3:], [.025,.975]) * scale
                adj = np.quantile(vector[3:], [.0125,.9875]) * scale if lead else ("","")
                rows.append(dict(**meta, leading=int(lead), denominator=denominator,
                                 successes=value if kind=="rate" and not difference else "",
                                 numerator=value, estimate=value*scale, low95=lo, high95=hi,
                                 low_adj=adj[0], high_adj=adj[1]))
                for k,s in enumerate(FITS):
                    num = int(vector[k])
                    seeds.append(dict(**meta, seed=s, denominator=denominator//3,
                                      numerator=num, estimate=100*num/(denominator//3)))

    for study, metrics in counts.items():
        g,h = metrics
        a,b = metrics.values()
        n = len(data[study][g])*len(FITS)
        report(study,g,a,n)
        report(study,h,b,n)
        report(study,"mean",a+b,2*n)
        report(study,g+" - "+h,a-b,n,True)
    # The replay and P3 have distinct parents. This is a descriptive cohort comparison.
    for g in PUSH:
        report("replay - p3", g, counts["replay"][g]-counts["p3"][g],
               len(data["replay"][g])*len(FITS), True)
    return rows, seeds


def write_csv(path, rows):
    with path.open("x", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def run(replay, anygoal, p3, output):
    paths = dict(replay=replay, anygoal=anygoal, p3=p3)
    hashes = {k:digest(v) for k,v in paths.items()}
    require(hashes["p3"] == P3_SHA, "Expected unmodified P3 trials.csv from ivresults-9000904")
    data, parents = {}, {}
    for k,path in paths.items():
        data[k],ids = load(path, AG if k=="anygoal" else PUSH)
        parents[k] = {episode for values in ids.values() for episode,start in values.values()}
    require(parents["p3"].isdisjoint(parents["replay"]), "Replayed and P3 parents overlap")
    rows, seeds = analyze(data)
    primary = [r for r in rows if r["leading"]]
    require(len(primary) == 2, "Wrong number of primary comparisons")
    output.mkdir(parents=True, exist_ok=False)
    for name, entries in (("primary",primary), ("estimates",rows), ("seeds",seeds)):
        write_csv(output/(name+".csv"), entries)
    record = dict(bootstrap_seed=SEED, generator="PCG64", draws=REPS, unit="parent episode",
                  strata=["replay paired F/M16","Antigoal","StackT","p3 paired F/M16"],
                  starts_per_stratum=N, fits=FITS, primary_CI_percent=97.5,
                  other_CI_percent=95, percentile_method="linear", numpy=np.__version__,
                  inputs_sha256=hashes, analysis=digest(Path(__file__)),
                  sha256={p.name:digest(p) for p in output.glob("*.csv")})
    (output/"verification.json").write_text(json.dumps(record, indent=2, sort_keys=True)+"\n")
    print((output/"primary.csv").read_text())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("replay","anygoal","p3","output"):
        parser.add_argument(name, type=Path)
    run(**vars(parser.parse_args()))
