#!/usr/bin/env python3
"""P1R1-CONTROLS C3 references (docs/p1r1/P1R1-CONTROLS-PROTOCOL.md).

For each confirmation Cube start, a goal state with every robot joint of the familiar goal (the dataset state 24 steps
after the start, cell F_r of P1R1-E3A) and the cube's free joint of the scripted pusher's goal (cell P); the cube's
velocity is zero (velocities are not rendered). The success target, the cube's position, is P's. Reads the P1R1-E3A
references and gpc manifest and the dataset's goal rows; checks each composite in the clean environment; writes one
reference per start and the gca manifest, all read-only. No planner, proposer or world model is loaded. Runs on a GPU
node like the P1R1-E3A build.
"""
from __future__ import annotations

import argparse
import csv
import json

import h5py
import numpy as np

from p1r1 import cohort as cohorts
from p1r1 import spec
from p1r1.goalprop import read_only, sha
from p1r1.goalprop_cube import make_env, state_of

KEYS = ("qpos", "qvel", "privileged_block_0_pos", "privileged_block_0_quat")


def build() -> dict:
    root = spec.CUBEARM_BUILD
    if root.exists():
        raise SystemExit(f"{root} exists")
    e3a = json.loads((spec.E3A_BUILD / "BUILD.json").read_text())
    k = int(e3a["goal_step_k"])
    rows = cohorts.read("gpc", "cube")
    if len(rows) != spec.P4_PER_TASK:
        raise RuntimeError(f"gpc manifest has {len(rows)} rows")
    env = make_env()
    model = env.unwrapped._model
    joint = model.joint("object_joint_0")
    qa, da = int(np.asarray(joint.qposadr).reshape(-1)[0]), int(np.asarray(joint.dofadr).reshape(-1)[0])
    robot = np.ones(model.nq, dtype=bool)
    robot[qa:qa + 7] = False
    refs = root / "references"
    refs.mkdir(parents=True)
    records, arm_gap, cube_gap = [], [], []
    dataset = spec.STABLEWM / spec.e11_task("cube")["dataset_file"]
    with h5py.File(dataset, "r") as h5:
        group = h5["data"] if "data" in h5 and hasattr(h5["data"], "keys") else h5
        for r in rows:
            if r["controller"] != "cube_push" or r["goal_step"] != k:
                raise RuntimeError(f"start {r['eval_index']}: not a P1R1-E3A pusher row at step {k}")
            path = spec.E3A_BUILD / "references" / r["file"]
            if sha(path) != r["sha256"]:
                raise RuntimeError(f"start {r['eval_index']}: E3A reference differs")
            with np.load(path, allow_pickle=False) as f:
                pq, pc, pr = f["qpos"][k].astype(np.float64), f["cube_pos"][k].copy(), f["cube_quat"][k].copy()
            if not (np.array_equal(pq[qa:qa + 3], pc) and np.array_equal(pq[qa + 3:qa + 7], pr)):
                raise RuntimeError(f"start {r['eval_index']}: pusher cube joint differs from its recorded pose")
            fam = {key: np.asarray(group[key][r["goal_global_row"]]) for key in KEYS}
            qpos = fam["qpos"].astype(np.float64).copy()
            qpos[qa:qa + 7] = pq[qa:qa + 7]
            qvel = fam["qvel"].astype(np.float64).copy()
            qvel[da:da + 6] = 0.0
            env.reset(seed=0, options={"state": np.concatenate((qpos, qvel)), "target_pos": pc, "target_quat": pr})
            s = state_of(env)
            if not (np.array_equal(s["qpos"], qpos) and np.array_equal(s["privileged_block_0_pos"], pc)
                    and np.array_equal(s["privileged_block_0_quat"], pr)):
                raise RuntimeError(f"start {r['eval_index']}: the environment does not hold the composite state")
            if not np.array_equal(qpos[robot], fam["qpos"].astype(np.float64)[robot]):
                raise RuntimeError(f"start {r['eval_index']}: robot joints differ from the familiar goal")
            fn = refs / f"reference-{r['eval_index']:04d}.npz"
            np.savez(fn, qpos=qpos[None], qvel=qvel[None], cube_pos=pc[None], cube_quat=pr[None],
                     familiar_goal_row=np.int64(r["goal_global_row"]), pusher_goal_step=np.int64(k))
            read_only(fn)
            records.append({**{f: r[f] for f in ("eval_index", "shard_index", "episode_id", "start_step",
                                                 "source_global_row", "goal_global_row")},
                            "file": fn.name, "sha256": sha(fn), "pusher_reference": r["file"]})
            arm_gap.append(float(np.linalg.norm(qpos[robot] - pq[robot])))
            cube_gap.append(float(np.linalg.norm(fam["privileged_block_0_pos"].astype(np.float64) - pc)))
    (refs / "REFERENCES.json").write_text(json.dumps({"study": "P1R1-CONTROLS C3", "pusher_goal_step": k,
                                                      "cube_qpos_slice": [qa, qa + 7], "cube_qvel_slice": [da, da + 6],
                                                      "models_called": False, "records": records}, indent=1))
    read_only(refs / "REFERENCES.json")

    out = spec.manifest_dir("gca", "cube")
    out.mkdir(parents=True, exist_ok=False)
    tsv = out / spec.manifest_tsv("gca", "cube").name
    fields = ["eval_index", "shard_index", "episode_id", "start_step", "source_global_row", "goal_global_row",
              "goal_step", "attempt", "file", "sha256", "controller"]
    with tsv.open("x", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, delimiter="\t")
        w.writeheader()
        for rec in records:
            w.writerow({**{fl: rec[fl] for fl in fields[:6]}, "goal_step": 0, "attempt": 0, "file": rec["file"],
                        "sha256": rec["sha256"], "controller": "cube_armfam"})
    read_only(tsv)
    q = lambda x: {f"p{p}": round(float(np.percentile(x, p)), 4) for p in (10, 50, 90)}
    summary = {"study": "P1R1-CONTROLS C3 references", "references": len(records), "pusher_goal_step": k,
               "robot_joint_distance_A_to_P_goal": q(arm_gap),
               "cube_distance_familiar_goal_to_A_goal_m": q(cube_gap),
               "checks": "pusher cube joint equals its recorded pose; the clean environment holds every composite "
                         "exactly; robot joints equal the familiar goal's",
               "manifest": {"gca": {"rows": len(records), "tsv_sha256": sha(tsv)}}, "models_called": False}
    (root / "BUILD.json").write_text(json.dumps(summary, indent=1, sort_keys=True))
    read_only(root / "BUILD.json")
    return summary


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("command", choices=("build",))
    p.parse_args()
    print(json.dumps(build(), indent=1))


if __name__ == "__main__":
    main()
