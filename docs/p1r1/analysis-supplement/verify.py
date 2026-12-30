"""Verify the bundled analysis, links between studies, printed tables and ledger."""
from pathlib import Path
import argparse
import ast
import hashlib
import json
import os
import subprocess
import sys

if not __debug__:
    raise SystemExit("Run verification with assertions enabled. Omit -O and -OO.")
for var in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[var]="1"
os.environ.update(PYTHONOPTIMIZE="0",PYTHONDONTWRITEBYTECODE="1",PYTHONUTF8="1")
sys.dont_write_bytecode=True
import numpy as np

ROOT = Path(__file__).resolve().parent
OLD = ROOT / "original"
ORIGINAL_MANIFEST = "97b5c9e6b0ab5578a419281ec685ef63e35240460fd6e2cf284acdc110d209ef"


def checksum(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def manifest():
    entries = (ROOT/"SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
    seen = set()
    for entry in entries:
        digest, name = entry.split("  ",1)
        p = (ROOT/name).resolve()
        if ROOT not in p.parents or name in seen or not p.is_file():
            raise ValueError(f"Bad manifest entry {name}")
        if checksum(p)!=digest:
            raise ValueError(f"Failed hash check for {name}")
        seen.add(name)
    for folder in ("original","dino","cube","rankings","followup"):
        assert folder+"/verify.py" in seen and folder+"/SHA256SUMS.txt" in seen
    assert {"verify.py","table_rows.py","appendix_rows.py","ledger.py","compute.csv",
            "switch-rows.tex","paired.py","README.md","requirements.txt",
            "geometry/verify.py","geometry/results.txt","geometry/figure5.csv",
            "geometry/plot_geometry.py","geometry/README.md","geometry/requirements-plot.txt"} <= seen
    assert checksum(OLD/"SHA256SUMS.txt")==ORIGINAL_MANIFEST
    # Four public records travel with the standalone archive so the earlier
    # verifier always performs the 30 block and 406 control comparisons.
    records = {"e6-analysis.json", "e4-outline-shifted-analysis.json",
               "random-k300-analysis.json", "reanalysis-crossed-instance.json"}
    for record in records:
        name = "p1r1-outcomes/" + record
        assert name in seen
        archive = ROOT.parent / name
        if archive.is_file():
            # The full repo can use Git's CRLF conversion for files outside
            # this directory. Only that external copy may change line endings.
            external = archive.read_bytes().replace(b"\r\n", b"\n")
            assert (ROOT / name).read_bytes() == external, record
    print(f"Checked {len(seen)} SHA-256 digests and the earlier analysis manifest.", flush=True)


def overlap():
    total=0
    with np.load(OLD/"outcomes.npz",allow_pickle=False) as archive:
        for folder in ["dino","cube"]:
            base=ROOT/folder
            assert checksum(base/"code"/"reference_loop.py")==checksum(OLD/"budget"/"experiment"/"evaluate.py")
            with np.load(base/"data"/"paired.npz",allow_pickle=False) as d:
                for i,goal in enumerate(d["goals"]):
                    key=("dino_pusht_" if folder=="dino" else "cube_")+("F" if goal=="Fr" else goal)
                    for j,arm in enumerate(d["historical_arms"]):
                        truth=archive[key+"__"+arm]
                        np.testing.assert_array_equal(d["historical"][:,i,:,j,0],truth)
                        total+=truth.size
                if folder=="dino":
                    with np.load(OLD/"budget"/"budget.npz",allow_pickle=False) as le:
                        np.testing.assert_array_equal(le["goals"][:2],d["goals"])
                        idx=[le["arms"].tolist().index(x) for x in d["lewm_arms"]]
                        for j,k in enumerate(["success","steps"]):
                            np.testing.assert_array_equal(d["lewm"][...,j],le[k][:,:2][...,idx])
    assert total==9600
    print("Matched 9,600 historical flags and 9,600 Le-WM outcome and length pairs to the tagged data.",flush=True)


def goal_comparisons():
    """Reconstruct the pooled counts and distinguish the two CEM comparisons."""
    with np.load(OLD / "budget" / "budget.npz", allow_pickle=False) as data:
        goals = data["goals"].tolist()
        arms = data["arms"].tolist()
        columns = [arms.index(a) for a in ("diff9000", "vp_refine", "plain_cem")]
        outcome = data["success"][:, :, :, columns].astype(int)
    assert goals == ["F", "M16", "P20"] and outcome.shape == (400, 3, 3, 3)
    trials = outcome.shape[0] * outcome.shape[2]
    totals = outcome.sum(axis=(0, 2))
    np.testing.assert_array_equal(totals, [[1137, 1085, 1035],
                                           [880, 933, 910],
                                           [1003, 1020, 1014]])
    # Include exactly the two equally sized sets F and M16, with P20 separate.
    pooled = totals[:2, :2].sum(axis=0)
    assert pooled.tolist() == [2017, 2018] and 2 * trials == 2400
    print("Le-WM PushT successes through action 50")
    print("Goal    Trials per policy     D9k    D+CEM    Standard CEM")
    for goal, (d, switch, standard) in zip(goals, totals):
        print(f"{goal:<6} {trials:>17,} {d:>7,} {switch:>8,} {standard:>15,}")
    print(f"F and M16 combined, {2*trials:,} trials per policy. "
          f"D9k {pooled[0]:,}, D+CEM {pooled[1]:,}.")
    # The earlier verifier independently recomputes these paired intervals.
    results = json.loads((OLD / "budget" / "results.json").read_bytes())
    contrasts = results["followup"]["contrasts"]
    plain = np.array(contrasts["diff9000 - plain_cem"][:3])
    switch = np.array(contrasts["vp_refine - diff9000"][:3])
    np.testing.assert_allclose(plain[:, 0], (totals[:, 0] - totals[:, 2]) * 100 / trials)
    np.testing.assert_allclose(switch[:, 0], (totals[:, 1] - totals[:, 0]) * 100 / trials)
    assert np.all(plain[1:, 1] < 0) and np.all(plain[1:, 2] > 0)
    assert switch[0, 2] < 0 < switch[1, 1]
    print("D9k minus standard CEM spans zero on M16 and P20. "
          "D+CEM minus D9k changes sign from F to M16.", flush=True)


def main_text():
    """Cross-check the quantities linking the original experiments to the two extensions."""
    with np.load(OLD/"counts.npz",allow_pickle=False) as t:
        f,m = [t[k].sum(axis=0) for k in ["pusht_F","pusht_M16"]]
        df,dm = [t[k].sum(axis=0) for k in ["dino_pusht_F","dino_pusht_M16"]]
        # Counts per 1,200. Divide each signed count by 12 for percentage points.
        assert [f[1]-f[0],m[1]-m[0],f[1]-f[2],m[1]-m[2]] == [36,287,96,-93]
        assert [df[2]-f[2],dm[2]-m[2],df[1]-f[1],dm[1]-m[1]] == [-79,129,17,-26]
        net = (dm-m)-(df-f)
        assert [net[2],net[1],net[1]-net[2]] == [208,-43,-251]
    with np.load(OLD/"outcomes.npz",allow_pickle=False) as y:
        f,m = [y["replay_"+key+"__vp_k300"].astype(int) for key in ["F","P20"]]
        s,l,a = m[:,:,0,1:].sum(axis=(0,1))
        assert (s,l,a)==(659,887,943)
        change = m[:,:,0,2]-m[:,:,0,1]
        assert ((change>0).sum(),(change<0).sum()) == (235,7)
        loss = (f-m).sum(axis=(0,1))
        np.testing.assert_array_equal(np.rint(loss[:,3]*100/loss[:,1]),[58,46])
        assert round(100*(l-s)/(a-s),1)==80.3
    with np.load(OLD/"budget"/"budget.npz",allow_pickle=False) as le:
        arms=le["arms"].tolist()
        s=le["success"].sum(axis=(0,2))
        u = s[:,arms.index("cem_best")]-s[:,arms.index("iid9000")]
        assert u[:2].tolist()==[260,127]
        v = s[:,arms.index("vp_refine")]-s[:,arms.index("diff9000")]
        assert v.tolist()==[-52,53,17]
    for folder in ["dino","cube"]:
        with np.load(ROOT/folder/"data"/"paired.npz",allow_pickle=False) as t:
            y=t["success"].astype(int)
            first=y*(t["steps"]<=25)
            effect=(y[...,2]-y[...,1]).sum(axis=(0,2))
            by25=(first[...,2]-first[...,1]).sum(axis=(0,2))
            old=t["historical"][...,0,:]
            changed=[np.count_nonzero(old[...,j]!=t[k][...,0]) for j,k in enumerate(["success","steps"])]
            if folder=="dino":
                assert effect.tolist()==[10,83] and by25.tolist()==[32,169]
                assert np.diff(effect)[0]-np.diff(v)[0]==-32 and changed==[146,781]
            else:
                assert effect.tolist()==[0,29] and by25.tolist()==[0,102]
                assert (y-first)[:,1,:,1:3].sum(axis=(0,1)).tolist()==[94,21] and changed==[0,0]
    print("Original gaps, model comparisons, replay denominators and follow-up counts agree.",flush=True)


def tables():
    sys.path.insert(0,str(ROOT))
    import table_rows
    import appendix_rows
    generated = {"switch-rows.tex":table_rows.rows(), **appendix_rows.make()}
    for name,value in generated.items():
        assert value==(ROOT/name).read_text(encoding="utf-8"),name
    # Compare the code printed in the paper with both sets of reference intervals.
    wanted=[]
    for group,prefix,goals in [("dino","DINO",["F","M16"]),("cube","Cube",["Fr","P"])]:
        r = json.loads((ROOT/group/"data"/"results.json").read_bytes())["contrasts"]
        for key in goals+["shift"]:
            item = r[prefix+"_"+key]
            wanted.append([item["pp"],*item["ci95"]])
    p=(ROOT/"paired.py").read_text(encoding="utf-8")
    assignments=[line for line in ast.parse(p).body if isinstance(line,ast.Assign)]
    hist=ast.literal_eval(assignments[0].value.args[0])
    rows = [list(map(int,q.split("&")[2:])) for q in
            (line.removesuffix(r"\\").strip() for line in generated["frequencies-rows.tex"].splitlines() if "&" in line)]
    assert hist==rows
    out=subprocess.check_output([sys.executable,"-I","-B",str(ROOT/"paired.py")],text=True)
    actual=np.fromstring(out.replace("["," ").replace("]"," "),sep=" ").reshape(6,3)
    np.testing.assert_allclose(actual,np.round(wanted,2),rtol=0,atol=1.e-10)
    print("All five generated table inputs match. Independent estimates and 95% limits in paper order (pp)",flush=True)
    print(out,flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--rankings-only", action="store_true",
                       help="verify the v1.6.0 comparisons and their supporting controls")
    group.add_argument("--followup-only", action="store_true",
                       help="verify the v1.7.0 comparisons, ablation and ledger")
    group.add_argument("--geometry-only", action="store_true",
                       help="verify the paired PushT geometry, reset and relative error analyses")
    args = parser.parse_args()
    print(f"Python {sys.version.split()[0]}, NumPy {np.__version__}",flush=True)
    manifest()
    if not (args.rankings_only or args.followup_only):
        print("Checking the post hoc PushT comparisons and Figure 5.", flush=True)
        subprocess.run([sys.executable, "-I", "-B", str(ROOT / "geometry" / "verify.py")],
                       cwd=ROOT / "geometry", check=True)
    if args.geometry_only:
        return
    if not args.rankings_only:
        print("Checking the two-task comparisons and terminal cost ablation.", flush=True)
        subprocess.run([sys.executable, "-I", "-B", str(ROOT / "followup" / "verify.py")],
                       cwd=ROOT / "followup", check=True)
    if args.followup_only:
        return
    print("Checking comparisons through v1.6.0.", flush=True)
    subprocess.run([sys.executable,"-I","-B",str(ROOT/"rankings"/"verify.py")],
                   cwd=ROOT/"rankings",check=True)
    if args.rankings_only:
        return
    print("\nChecking studies through v1.5.1. The next ledger is the earlier subtotal.",flush=True)
    for name in ("original","dino","cube"):
        folder=ROOT/name
        print(f"\nChecking {name}",flush=True)
        subprocess.run([sys.executable,"-I","-B",str(folder/"verify.py")],cwd=folder,check=True)
    overlap()
    goal_comparisons()
    main_text()
    tables()
    subprocess.run([sys.executable,"-I","-B",str(ROOT/"ledger.py")],cwd=ROOT,check=True)
    print("Cumulative GPU-hours across all releases: 2,452.37. See rankings/compute/summary.csv and followup/compute.csv.",flush=True)
    print("All analysis, table and compute checks passed.",flush=True)


if __name__=="__main__":
    main()
