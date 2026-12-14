"""Recreate the numerical inputs to the DINO-WM and Cube appendix."""
from pathlib import Path
import json
import numpy as np

ROOT = Path(__file__).resolve().parent
TRIALS = 1200


def load_study(folder):
    base = ROOT / folder / "data"
    with np.load(base/"paired.npz", allow_pickle=False) as archive:
        fields = {k:archive[k] for k in archive.files}
    return fields, json.loads((base/"results.json").read_bytes())


def fmt(x, signed=False):
    if signed and abs(x) > 1e-8:
        return f"{x:+.2f}"
    return f"{x:.2f}"


def row(*fields):
    return " & ".join(map(str, fields)) + r" \\"


def mean_ci(summary):
    lo, hi = summary["ci95"]
    return "$"+fmt(summary["pp"],True)+r"~["+fmt(lo)+r",\,"+fmt(hi)+"]$"


def check_latencies(a, r):
    names = a["arms"].tolist()
    for j, arm in enumerate(names):
        used = a["timing"][...,j,:]
        # The first decision of an episode always runs.
        assert (used[...,0] > 0).all()
        include = used > 0
        include[...,0] &= ~a["warmup"][...,j].astype(bool)
        t = r["timing"][arm]
        assert int(include.sum()) == t["eligible"]
        assert np.isclose(np.median(used[include]),t["median_seconds"])
        assert int((used > 0).sum()) == t["decisions"]


def exact(k):
    # Independent convolution of the empirical start distribution.
    n = 400
    assert len(k) == 7 and sum(k) == n
    p = np.array([1.0])
    for _ in range(n):
        p = np.convolve(p, k/n)
    lo,hi = np.searchsorted(np.cumsum(p),[.025,.975])-3*n
    return np.array([k @ np.arange(-3,4),lo,hi])*100/(3*n)


def make():
    hits, changes, hist, alternatives = [], [], [], []
    for folder, prefix, label in [("dino","DINO","DINO-WM"),("cube","Cube","Cube")]:
        a,r = load_study(folder)
        y = a["success"].astype(int)
        arms = a["arms"].tolist()
        goals = a["goals"].tolist()
        assert a["blocks"].tolist() == [6101,6102,6103]
        assert arms[:3] == ["vp_k300","diff9000","vp_refine"]
        assert y.shape == (400,2,3,len(arms))
        assert np.isin(y,[0,1]).all()
        assert np.all((a["steps"]>0)&(a["steps"]<=50))
        assert (a["steps"][y==0] == 50).all()
        for key in ["bank_hash","score_hash"]:
            assert np.all(a[key][...,:3]==a[key][...,0:1])
        check_latencies(a, r)
        for table in [hits,changes,hist,alternatives]:
            if table:table.append(r"\midrule")
        gnames = [r"$\mathrm{F}_r$" if g=="Fr" else g for g in goals]
        for end in (50,25):
            z = y*(a["steps"] <= end)
            for i,g in enumerate(goals):
                totals = z[:,i].sum(axis=(0,1))
                first,second = z[:,i,:,1],z[:,i,:,2]
                both = int((first*second).sum())
                donly = int(totals[1]-both)
                conly = int(totals[2]-both)
                neither = TRIALS-both-donly-conly
                assert r["goals"][g][f"paired_{end}"] == {
                    "both":both,"more_only":donly,"switch_only":conly,"neither":neither}
                cells = [f"{v:,}" for v in totals]
                if len(cells)==3:cells+=["--"]
                hits.append(row(label if end==50 and i==0 else "", end,
                                gnames[i],*cells,donly,conly))
            group = prefix+("25" if end==25 else "")+"_"
            eff = z[:,:,:,2] - z[:,:,:,1]
            for i,name in enumerate(goals+["shift"]):
                v = eff[:,i] if i<2 else eff[:,1]-eff[:,0]
                s = v.sum(axis=1)
                result = r["contrasts"][group+name]
                assert np.allclose(v.mean(axis=0)*100,result["block_pp"])
                assert np.isclose(100*v.mean(),result["pp"])
                title = gnames[i] if i<2 else "Change"
                if end==50:
                    k = np.bincount(s+3,minlength=7)
                    assert np.allclose(exact(k),[result["pp"],*result["ci95"]])
                    hist.append(row(label if i==0 else "",title,*k))
                changes.append(row(label if end==50 and i==0 else "",end,title,mean_ci(result),
                                       *["$"+fmt(x,True)+"$" for x in result["block_pp"]]))
        pairs = [(1,0,"D9k","D300"),(2,0,"hybrid","D300")]
        if folder=="cube":pairs.extend([(1,3,"D9k","CEMbest"),(2,3,"hybrid","CEMbest")])
        for j,(left,right,ln,rn) in enumerate(pairs):
            estimates = []
            for i,g in enumerate(goals):
                s=r["contrasts"][prefix+"_"+g+"_"+ln+"_minus_"+rn]
                assert np.isclose(100*(y[:,i,:,left]-y[:,i,:,right]).mean(),s["pp"])
                estimates.append(mean_ci(s))
            text = ln.replace("hybrid","D+CEM")+" $-$ "+rn.replace("CEMbest","CEM best")
            alternatives.append(row(label if j==0 else "",text,*estimates))
    return {f"{t}-rows.tex":"\n".join(rows+[r"\bottomrule",""])
            for t,rows in [("paired",hits),("effects",changes),("frequencies",hist),
                           ("alternatives",alternatives)]}


if __name__=="__main__":
    for name,value in make().items():
        print(name)
        print(value,end="")
