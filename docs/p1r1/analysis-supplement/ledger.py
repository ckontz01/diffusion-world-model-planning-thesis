"""Rebuild compute.csv from the tagged ledger and the disjoint later allocations."""
import csv
import io
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent


def readj(p):
    return json.loads(p.read_bytes())


def make():
    old = (ROOT / "original" / "compute.csv").read_text(encoding="utf-8")
    fields = old.splitlines()[0].split(",")
    earlier = list(csv.DictReader(io.StringIO(old)))
    new = []

    def add(name, gpu, host, seconds):
        assert len(seconds) > 0 and min(seconds) > 0
        new.append(dict(zip(fields, ["Follow-ups",name,gpu,4,host,"COMPLETED",len(seconds),
                                     min(seconds),max(seconds),sum(seconds)])))

    for folder,label,gpu,host in [("dino","DINO-WM","A5000",24),("cube","Cube","6000 Ada",32)]:
        base = ROOT / folder / "data"
        tasks = readj(base/"audit.json")["tasks"]
        costs = readj(base/"compute.json")
        assert len(set((x["phase"],x["slot"]) for x in tasks)) == len(tasks)
        assert all(x["state"]=="COMPLETED" for x in tasks)
        assert {x["phase"] for x in tasks} == set(costs)-{"all_gpu_hours"}
        for phase in ("pilot","parity","main"):
            if phase not in costs:
                continue
            t = [x["elapsed_s"] for x in tasks if x["phase"]==phase]
            r = costs[phase]
            assert gpu in r["gpu"] and r["requested_host_GiB"]==host
            assert r["cpu_per_job"]==4 and r["gpus_per_job"]==1
            assert (len(t),min(t),max(t),sum(t))==(r["jobs"],r["min_s"],r["max_s"],r["total_s"])
            add(label+" "+phase, gpu, host, t)
        if folder=="dino":
            with np.load(base/"control_replay.npz",allow_pickle=False) as z:
                controls = json.loads(z["allocations"].item())
            detail = readj(base/"control_replay.json")["diagnostic_allocations"]
            assert len(controls)==15 and len(set((q["mode"],q["slot"]) for q in controls))==15
            for key,device in [("a5000","A5000"),("ada","6000 Ada")]:
                jobs = [q for q in controls if q["mode"]==key]
                assert all(device in q["device"] for q in jobs)
                t = [q["seconds"] for q in jobs]
                assert len(t)==detail[key]["allocations"] and sum(t)==detail[key]["elapsed_s"]
                add("DINO-WM D300 replay", device, host, t)

    assert len(new)==7 and sum(r["jobs"] for r in new)==308
    assert sum(r["total_seconds"] for r in new)==670744
    assert sum(r["total_seconds"] for r in new if r["activity"].startswith("DINO-WM"))==649378
    stats = {}
    out = io.StringIO()
    writer = csv.DictWriter(out,fieldnames=fields,lineterminator="\n")
    writer.writeheader()
    for r in earlier + new:
        writer.writerow(r)
        if r["gpu"] == "CPU only":
            continue
        slot = 0 if r["state"]=="COMPLETED" else 1
        stats.setdefault(r["scope"],[0,0])[slot]+=int(r["total_seconds"])
    tot = np.sum(list(stats.values()),axis=0)
    assert tot.tolist()==[2919206,9904], tot
    assert round(tot.sum()/3600,2)==813.64
    return out.getvalue(),stats


if __name__=="__main__":
    text,summary = make()
    assert text == (ROOT/"compute.csv").read_text(encoding="utf-8")
    print("Group                              Completed       Other      Total (GPU-h)")
    for name,pair in list(summary.items())+[("All",np.sum(list(summary.values()),axis=0))]:
        # A hundredth of a GPU-hour is 36 seconds. Round exact half units up.
        done,other,total = [(int(v)+18)//36/100 for v in [*pair,sum(pair)]]
        print(f"{name:<34} {done:9.2f} {other:11.2f} {total:10.2f}")
