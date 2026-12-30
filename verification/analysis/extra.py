"""Exploratory analysis added after inspection of the B results, not a primary test.

Run from any directory with Python and NumPy. Run next to the supplied data directory. The two active tasks were identified from the development weight lock.
Seed blocks are fixed. The bootstrap resamples starts, including both PushT
goals and all methods together, independently within tasks. The 300-start draws
match the primary bootstrap for the active tasks. Intervals are
descriptive pointwise percentile intervals, without correction for selection or
multiple comparisons. No equivalence margin was chosen.
"""
from pathlib import Path
import numpy as np
import csv, hashlib, json
from collections import defaultdict
root=Path(__file__).resolve().parent
b=root/"data"
f=b/"screen.csv"
assert hashlib.sha256(f.read_bytes()).hexdigest()==json.loads((b/"metadata.json").read_text())["trials_sha256"]
lock=json.loads((b/"metadata.json").read_text())["weights"]
assert {k:v["rdx"] for k,v in lock.items()}=={"pusht":0.25,"cube":0.25,"reacher":0}
active=("pusht","cube")
arms=("rdx","shuffled","plain")
trials=defaultdict(dict)
with f.open() as stream:
    for r in csv.DictReader(stream):
        task=r["task"]
        if task not in active or r["arm"] not in arms: continue
        arm=r["arm"]
        assert float(r["weight"])==lock[task][arm] and r["zero_alias"]=="0"
        key=(int(r["episode"]),r["goal"],int(r["seed"]),arm)
        assert key not in trials[task]
        trials[task][key]=(int(r["success50"]),int(r["t0"]),int(r["index"]))
rng=np.random.default_rng(20261224)
def summarize(task, subset, effects, draws):
    rows=[]
    for j,(left,right) in enumerate(((0,1),(0,2),(1,2))):
        diff=effects[left]-effects[right]
        lo,hi=np.percentile(draws[:,left]-draws[:,right],[2.5,97.5])
        rows.append((task,subset,arms[left],arms[right],round(100*diff,5),round(100*lo,5),round(100*hi,5)))
    return rows
res=[]; effects=[]; samples=[]
for task in active:
    # Match the original bootstrap stream, skipping Reacher's inactive arm.
    if task=="cube":
        for _ in range(100): rng.integers(0,300,(500,300))
    data=trials[task]
    goals=("F","M16") if task=="pusht" else ("F",)
    parents=sorted({v[2]:k[0] for k,v in data.items()}.items())
    assert len(set(e for _,e in parents))==len(parents)==300
    assert len(data)==300*len(goals)*3*3
    x=np.array([[[[data[(e,g,s,a)] for a in arms] for s in (6101,6102,6103)] for g in goals] for _,e in parents])
    assert (x[...,1:]==x[:,:,0:1,0:1,1:]).all()
    for subset in (["all","initially_unmet"] if task=="cube" else ["all"]):
        keep=np.ones(len(x),bool) if subset=="all" else x[:,0,0,0,1]==0
        y=x[keep,...,0].mean(axis=(1,2))
        draws=np.empty((50000,3))
        for lo in range(0,len(draws),500):
            draws[lo:lo+500]=y[rng.integers(0,len(y),(500,len(y)))].mean(axis=1)
        res.extend(summarize(task,subset,y.mean(axis=0),draws))
        if subset=="all":
            effects.append(y.mean(axis=0))
            samples.append(draws)
res.extend(summarize("equal_active_tasks","all",np.mean(effects,axis=0),np.mean(samples,axis=0)))
with (root/"exploratory_paired.csv").open("w",newline="") as stream:
    w=csv.writer(stream)
    w.writerow(["task","subset","left","right","difference_pp","exploratory_low95","exploratory_high95"])
    w.writerows(res)
for row in res:print(*row)
