"""State-only difficulty comparison (no outcomes): displacement over the 24-step goal offset,
OOD references 1600-1999 versus the confirmation cohort's PushT starts."""
import csv
import json
from pathlib import Path

import h5py
import numpy as np

R = Path("/lustreFS/data/superworld/ckontzias/thesis")
COL = R / "experiments/independent-pusht/final-20260906-4a608e5/collection"


def wrap(a):
    return np.abs((a + np.pi) % (2 * np.pi) - np.pi)


def stats(name, s0, s24):
    s0, s24 = np.asarray(s0, float), np.asarray(s24, float)
    block = np.linalg.norm(s24[:, 2:4] - s0[:, 2:4], axis=1)
    agent = np.linalg.norm(s24[:, 0:2] - s0[:, 0:2], axis=1)
    ang = wrap(s24[:, 4] - s0[:, 4])
    q = lambda x: [round(float(np.percentile(x, p)), 1) for p in (10, 25, 50, 75, 90)]
    print(json.dumps({"set": name, "n": len(s0), "block_disp_pct10_25_50_75_90": q(block),
                      "agent_disp_pct": q(agent), "angle_change_deg_pct": q(np.degrees(ang)),
                      "block_moved_lt_5": float(np.mean(block < 5)), "block_moved_lt_20": float(np.mean(block < 20)),
                      "angle_lt_10deg": float(np.mean(np.degrees(ang) < 10))}))


rows = list(csv.DictReader(open(R / "manifests/p1r1-indep/pusht/indep-fresh.tsv"), delimiter="\t"))
s0, s24 = [], []
for r in rows:
    with np.load(COL / r["file"], allow_pickle=False) as f:
        s0.append(f["states"][0]); s24.append(f["states"][24])
stats("ood_refs_1600_1999", s0, s24)

p4 = list(csv.DictReader(open(R / "manifests/p1r1-p4/pusht/p4-fresh.tsv"), delimiter="\t"))
spec = json.loads(open(R / "snapshots/p1r1-dev-c38d6b5632a9/p1r1/FROZEN-CALIBRATION.json").read()) if False else None
import sys
sys.path.insert(0, str(R / "snapshots/gdp-cem-e11-1c52b60488373719"))
import gdp_cem_e11_specs as e11
h5 = h5py.File(R / "data/stablewm" / e11.TASK_SPEC["pusht"]["dataset_file"], "r")
g = h5["data"] if "data" in h5 and hasattr(h5["data"], "keys") else h5
st = g["state"]
a0 = np.stack([st[int(r["source_global_row"])] for r in p4])
a24 = np.stack([st[int(r["goal_global_row"])] for r in p4])
stats("p4_confirmation_pusht", a0, a24)
