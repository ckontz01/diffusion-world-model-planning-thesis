#!/usr/bin/env python3
"""Block B, fixed-weight paired closed-loop analysis. Input is a verified long CSV.

Usage: python -B analysis/analyze_b.py FLAT_CSV OUTPUT_DIR
Only the three prespecified 50-command equal-task differences receive intervals.
"""
from __future__ import annotations

import argparse
import csv
from decimal import Decimal
import hashlib
from itertools import combinations
import json
import os
from pathlib import Path
import tempfile

import numpy as np


TASKS = {"pusht": ("F", "M16"), "reacher": ("F",), "cube": ("F",)}
SEEDS = (6101, 6102, 6103)
ARMS = ("plain", "acid", "forward", "rdx", "dtv", "shuffled", "raw", "rtc")
PRIMARY = (("rdx", "acid"), ("rdx", "forward"), ("acid", "raw"))
ARM_PAIRS = PRIMARY + tuple((b, a) for a,b in combinations(ARMS, 2)
                            if (a,b) not in PRIMARY and (b,a) not in PRIMARY)
GRID = {Decimal(x) for x in ("0", ".005", ".04", ".07", ".1", ".25", ".5", "1", "2")}
FIELDS = ("task", "goal", "seed", "index", "episode", "start", "arm", "weight", "t0",
          "success25", "success50", "actions", "zero_alias")
N = 300
ROWS = N * sum(map(len, TASKS.values())) * len(SEEDS) * len(ARMS)
BOOT_SEED, B = 20261224, 50_000
TAIL = 0.05 / (2 * len(PRIMARY))


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(p):
    h = hashlib.sha256()
    with Path(p).open("rb") as f:
        for buf in iter(lambda: f.read(4 << 20), b""):
            h.update(buf)
    return h.hexdigest()


def integer(v):
    check(isinstance(v, str) and v.isascii() and v.isdecimal(), f"Not a nonnegative integer: {v!r}")
    return int(v)


def load(path):
    trials, starts, init, weights = {}, {t:{} for t in TASKS}, {}, {}
    aliases = 0
    with path.open(encoding="utf-8-sig", newline="") as stream:
        r = csv.DictReader(stream)
        check(r.fieldnames and set(FIELDS).issubset(r.fieldnames)
              and len(set(r.fieldnames)) == len(r.fieldnames), "Invalid header")
        for i,row in enumerate(r, 1):
            check(None not in row and i <= ROWS, f"Extra data at row {i}")
            task, goal, arm = (row[k] for k in ("task", "goal", "arm"))
            check(goal in TASKS.get(task,()) and arm in ARMS, f"Unexpected task/goal/arm at {i}")
            seed, idx, episode, start = (integer(row[k]) for k in ("seed","index","episode","start"))
            check(seed in SEEDS, f"Unexpected paired repetition at {i}")
            check(starts[task].setdefault(idx, (episode,start)) == (episode,start), f"Start mismatch at {i}")
            for k in ("t0","success25","success50","zero_alias"):
                check(row[k] in ("0","1"), f"Invalid {k} at {i}")
            t0, early, full, alias = (int(row[k]) for k in ("t0","success25","success50","zero_alias"))
            actions = integer(row["actions"])
            check(1 <= actions <= 50 and (full or actions == 50) and early == int(full and actions <= 25),
                  f"Hit time or command budget at {i}")
            check(init.setdefault((task,idx,goal),t0) == t0, f"Initial predicate mismatch at {i}")
            w = Decimal(row["weight"])
            check(w.is_finite() and w in GRID and (arm != "plain" or w == 0), f"Bad tuned weight at {i}")
            check(weights.setdefault((task,arm),w) == w, f"Weight varies over goal, seed or start at {i}")
            check(alias == int(arm != "plain" and w == 0), f"Bad alias indicator at {i}")
            aliases += alias
            key = task, idx, goal, seed, arm
            check(key not in trials, f"Duplicate trial at {i}")
            trials[key] = (early, full, actions)
    check(len(trials)==ROWS, f"Expected {ROWS} trial records, found {len(trials)}")
    blocks = {}
    for task, goals in TASKS.items():
        check(len(starts[task]) == N and len({e for e,s in starts[task].values()}) == N,
              f"{task}: each start must have its own parent episode")
        check(weights[task,"rdx"] == weights[task,"shuffled"], f"{task}: shuffled and RDX weights differ")
        x = np.empty((N,len(goals),len(SEEDS),len(ARMS),3), dtype=np.int16)
        t0 = np.empty((N,len(goals)), dtype=bool)
        for j, idx in enumerate(sorted(starts[task])):
            for g, goal in enumerate(goals):
                t0[j,g] = init[task,idx,goal]
                for b, seed in enumerate(SEEDS):
                    for a, arm in enumerate(ARMS):
                        observed = trials[task,idx,goal,seed,arm]
                        if weights[task,arm] == 0:
                            check(observed == trials[task,idx,goal,seed,"plain"], "Plain alias has different outcome")
                        x[j,g,b,a] = observed
        blocks[task] = (x,t0)
    return blocks, weights, aliases


def scope_data(blocks):
    """Emit per-goal counts first, then paired task and equal-task summaries."""
    for subset in ("all","initially_unmet"):
        joint = {}
        for task, (x,t0) in blocks.items():
            for j, g in enumerate(TASKS[task]):
                mask = ~t0[:,j] if subset == "initially_unmet" else np.ones(N,bool)
                yield subset, task, g, [(x[mask,j:j+1], t0[mask,j:j+1])]
            mask = ~t0.any(axis=1) if subset == "initially_unmet" else np.ones(N,bool)
            joint[task] = (x[mask], t0[mask])
            if task == "pusht":
                yield subset, task, "paired_goals", [joint[task]]
        yield subset, "equal_task", "paired_goals", list(joint.values())


def descriptive(blocks, weights):
    rates, paired, seeds = [], [], []
    for subset, task, goal, groups in scope_data(blocks):
        meta = dict(subset=subset, task=task, goal=goal, parents=sum(len(x) for x,_ in groups),
                    goal_pairs=sum(t0.size for x,t0 in groups), arm_trials=sum(t0.size for x,t0 in groups)*3,
                    t0_hits=sum(int(t0.sum()) for x,t0 in groups))
        valid = all(len(x)>0 for x,t0 in groups)
        # Within each task weight parent, paired goals and fixed seed blocks equally.
        # The equal-task rows give each task weight 1/3, even with unequal unmet counts.
        if valid:
            by_seed = np.mean([x.mean(axis=(0,1)) for x,t0 in groups], axis=0)
            pooled = by_seed.mean(axis=0)
            initial = float(np.mean([t0.mean() for x,t0 in groups]))
        for j, arm in enumerate(ARMS):
            weight = float(weights[task,arm]) if task != "equal_task" else None
            raw = sum((x[:,:,:,j,:].sum(axis=(0,1,2), dtype=np.int64) for x,_ in groups))
            rates.append(dict(**meta, arm=arm, weight=weight, hit_count25=int(raw[0]), hit_count50=int(raw[1]),
                              initial_pct=initial*100 if valid else None,
                              success25_pct=float(pooled[j,0])*100 if valid else None,
                              success50_pct=float(pooled[j,1])*100 if valid else None,
                              mean_actions=float(pooled[j,2]) if valid else None))
            for k, seed in enumerate(SEEDS):
                seeds.append(dict(**meta, arm=arm, seed=seed, seed_trials=meta["arm_trials"]//3,
                                  success25_pct=float(by_seed[k,j,0])*100 if valid else None,
                                  success50_pct=float(by_seed[k,j,1])*100 if valid else None))
        for lhs,rhs in ARM_PAIRS:
            il,ir = ARMS.index(lhs), ARMS.index(rhs)
            for pos, horizon in enumerate((25,50)):
                primary = (subset == "all" and task == "equal_task" and horizon == 50 and (lhs,rhs) in PRIMARY)
                # Raw paired counts are not weighted estimands when task sizes differ.
                vectors = [x[:,:,:,il,pos]-x[:,:,:,ir,pos] for x,_ in groups]
                plus = sum(int((v>0).sum()) for v in vectors)
                minus = sum(int((v<0).sum()) for v in vectors)
                effects = {f"seed_{s}_pp":float(by_seed[b,il,pos]-by_seed[b,ir,pos])*100 if valid else None
                           for b,s in enumerate(SEEDS)}
                paired.append(dict(**meta, horizon=horizon, lhs=lhs, rhs=rhs, primary=int(primary),
                                   difference_pp=float(pooled[il,pos]-pooled[ir,pos])*100 if valid else None,
                                   lhs_only_unweighted=plus, rhs_only_unweighted=minus,
                                   ties_unweighted=meta["arm_trials"]-plus-minus, **effects))
    return rates, paired, seeds


def inference(blocks):
    """Use the same 300 start draws for all goals, seeds, arms, contrasts within each task."""
    rng = np.random.Generator(np.random.PCG64(BOOT_SEED))
    total = np.zeros((B, len(PRIMARY)), dtype=np.int64)
    observed = np.zeros(len(PRIMARY), dtype=np.int64)
    # Two equal goal slots in each task. Duplicate the single goal's numerator
    # for Reacher and Cube, without drawing additional parents.
    denom = len(TASKS)*N*2*len(SEEDS)
    for task in TASKS:
        x = blocks[task][0][...,1]
        scores = x.sum(axis=(1,2), dtype=np.int64) * (2//len(TASKS[task]))
        deltas = np.column_stack([scores[:,ARMS.index(l)]-scores[:,ARMS.index(r)] for l,r in PRIMARY])
        observed += deltas.sum(axis=0)
        for lo in range(0,B,512):
            hi = min(lo+512,B)
            ix = rng.integers(0,N,size=(hi-lo,N),dtype=np.int64)
            total[lo:hi] += deltas[ix].sum(axis=1)
    bounds = np.quantile(total, [TAIL,1-TAIL], axis=0, method="linear") * (100. / denom)
    observed_pp = observed*(100./denom)
    return [dict(lhs=l,rhs=r,difference_pp=float(observed_pp[k]),lower_pp=float(bounds[0,k]),
                 upper_pp=float(bounds[1,k]), interval_pct=(1-2*TAIL)*100,
                 excludes_zero=bool(bounds[0,k]>0 or bounds[1,k]<0))
            for k,(l,r) in enumerate(PRIMARY)]


def write_csv(path, rows):
    with path.open("x", encoding="utf-8", newline="") as f:
        writer=csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def run(path, out):
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise FileExistsError("Use a new or empty analysis output directory")
    initial_sha=digest(path)
    blocks,weights,aliases=load(path)
    check(initial_sha==digest(path),"Input changed during processing")
    rates, contrasts, seeds = descriptive(blocks,weights)
    primary=inference(blocks)
    unboot=[r for r in contrasts if r["primary"]]
    check(len(unboot)==len(primary)==3,"Incorrect primary family")
    for p,r in zip(primary,unboot):
        check((p["lhs"],p["rhs"])==(r["lhs"],r["rhs"]) and
              abs(p["difference_pp"]-r["difference_pp"])<1e-10,"Primary paired estimator mismatch")
    meta=dict(status="ok", input_sha256=initial_sha, analysis_sha256=digest(Path(__file__)),
              numpy_version=np.__version__, rows=ROWS, zero_alias_rows=aliases,
              executed_rows=ROWS-aliases, parents_by_task={t:N for t in TASKS},
              weights={t:{a:float(weights[t,a]) for a in ARMS} for t in TASKS},
              initial={t:{g:int(blocks[t][1][:,i].sum()) for i,g in enumerate(goals)}
                       for t,goals in TASKS.items()},
              paired_unmet={t:int((~v[1].any(axis=1)).sum()) for t,v in blocks.items()},
              primary_estimand="Any hit after commands 1–50, all starts, equal task weight, paired PushT goals.",
              primary=primary,
              bootstrap=dict(seed=BOOT_SEED,rng="PCG64",draws=B,unit="start within task",
                             task_order=list(TASKS), order="ascending eval_index",
                             paired_seeds=list(SEEDS), familywise_alpha=.05, method="Bonferroni percentile",
                             quantiles=[TAIL,1-TAIL],interpolation="linear"),
              notes=["Raw trial counts include paired seed blocks and both PushT goals. Rates use equal task weight.",
                     "Initially unmet subsets use each goal separately, and the intersection for paired PushT.",
                     "When a subset has no starts in one required task, the estimate is undefined.",
                     "Only the three primary equal-task intervals are inferential. An interval containing zero does not establish equivalence.",
                     "Zero-weight aliases repeat the paired plain outcome and do not add independent observations."])
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        tmp=Path(tmp)
        for name,rows in (("primary.csv",primary),("rates.csv",rates),("paired.csv",contrasts),("seeds.csv",seeds)):
            write_csv(tmp/name,rows)
        meta["outputs"]={p.name:digest(p) for p in tmp.iterdir()}
        (tmp/"summary.json").write_text(json.dumps(meta,sort_keys=True,allow_nan=False,indent=2)+"\n", encoding="utf-8")
        out.mkdir(exist_ok=True)
        for name in (*meta["outputs"], "summary.json"):
            os.replace(tmp/name,out/name)
    return meta


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("flat_csv",type=Path)
    ap.add_argument("output_dir",type=Path)
    args=ap.parse_args()
    print(json.dumps(run(args.flat_csv,args.output_dir),indent=2))

