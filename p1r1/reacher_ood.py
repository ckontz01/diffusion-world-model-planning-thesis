#!/usr/bin/env python3
"""P1R1-OOD-REACHER references (docs/p1r1/P1R1-OOD-REACHER-PROTOCOL.md).

`build` runs, on state data only and in this order: the hold-length pilot, the collection of 402
references from a piecewise-constant random-torque controller, exact replay validation in a fresh
environment, the state-only difficulty comparison with the confirmation cohort's Reacher starts,
and the cohort manifests. No planner, proposer or world model is loaded, nothing is overwritten,
and every output is made read-only.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
from pathlib import Path

import h5py
import numpy as np

from p1r1 import cohort as cohorts
from p1r1 import spec

HOLDS = (1, 2, 4, 8, 24)
PILOT_ROLLOUTS = 200
REFERENCES = 402  # 0-1 smoke, 2-401 cohort
SMOKE = range(0, 2)
COHORT = range(2, 402)
ACTIONS = 50
GOAL = spec.INDEP_GOAL_STEP  # state after 24 actions
WRIST_LIMIT = float(np.deg2rad(160.0))
SOLVED = 0.05  # native qpos_match tolerance per joint


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def read_only(path: Path) -> None:
    os.chmod(path, 0o444)


def make_env():
    """The evaluator's Reacher environment class with its defaults (dtv_success_cost_r4.native)."""
    from stable_worldmodel.envs.dmcontrol.reacher import ReacherDMControlWrapper

    return ReacherDMControlWrapper(task="qpos_match")


def start_state(rng: np.random.Generator):
    return np.array([rng.uniform(-np.pi, np.pi), rng.uniform(-WRIST_LIMIT, WRIST_LIMIT)]), np.zeros(2)


def torques(rng: np.random.Generator, hold: int, n: int = ACTIONS) -> np.ndarray:
    held = rng.uniform(-1.0, 1.0, size=(-(-n // hold), 2))
    return np.repeat(held, hold, axis=0)[:n]


def rollout(env, qpos, qvel, actions, seed):
    """Reset through the evaluator's state path, then step the actions and record every state."""
    env.reset(seed=int(seed), options={"state": np.concatenate([qpos, qvel])})
    data = env.env.physics.data
    if not (np.array_equal(data.qpos, qpos) and np.array_equal(data.qvel, qvel)):
        raise RuntimeError("start state not set exactly")
    qs, vs = [data.qpos.copy()], [data.qvel.copy()]
    for a in actions:
        _, _, terminated, truncated, _ = env.step(np.asarray(a, dtype=np.float64))
        if terminated or truncated:
            raise RuntimeError("collection episode ended early")
        qs.append(data.qpos.copy())
        vs.append(data.qvel.copy())
    return np.stack(qs), np.stack(vs)


def percentiles(x) -> dict:
    x = np.asarray(x, dtype=np.float64)
    return {f"p{q}": round(float(np.percentile(x, q)), 4) for q in (10, 25, 50, 75, 90)}


def describe(start_q, goal_q) -> dict:
    d = np.asarray(goal_q) - np.asarray(start_q)
    return {"n": int(len(d)), "shoulder_abs": percentiles(np.abs(d[:, 0])), "wrist_abs": percentiles(np.abs(d[:, 1])),
            "joint_distance": percentiles(np.linalg.norm(d, axis=1)),
            "already_solved_fraction": float(np.mean(np.all(np.abs(d) < SOLVED, axis=1)))}


def familiar():
    """Dataset joint positions at the confirmation cohort's Reacher start and goal rows."""
    path = spec.STABLEWM / spec.e11_task("reacher")["dataset_file"]
    rows = cohorts.read("p4", "reacher")
    with h5py.File(path, "r") as f:
        g = f["data"] if "data" in f and hasattr(f["data"], "keys") else f
        qpos = np.asarray(g["qpos"][()])
    return qpos[[r["source_global_row"] for r in rows]], qpos[[r["goal_global_row"] for r in rows]]


def build(root: Path) -> dict:
    root.mkdir(parents=True, exist_ok=False)
    env = make_env()
    fam_start, fam_goal = familiar()
    target = float(np.median(np.linalg.norm(fam_goal - fam_start, axis=1)))

    # 1. Hold length from state statistics only.
    pilot = {}
    for h in HOLDS:
        dist = []
        for j in range(PILOT_ROLLOUTS):
            s = spec.derived(f"p1r1-ood-reacher|pilot|{h}|{j}")
            rng = np.random.default_rng(s)
            q0, v0 = start_state(rng)
            qs, _ = rollout(env, q0, v0, torques(rng, h, GOAL), s)
            dist.append(float(np.linalg.norm(qs[GOAL] - qs[0])))
        pilot[h] = {"median_joint_distance": float(np.median(dist)), **percentiles(dist)}
    hold = min(HOLDS, key=lambda h: (abs(pilot[h]["median_joint_distance"] - target), h))

    # 2. Collection.
    coll = root / "collection"
    coll.mkdir()
    records = []
    for i in range(REFERENCES):
        s = spec.derived(f"p1r1-ood-reacher|reference|{i}")
        rng = np.random.default_rng(s)
        q0, v0 = start_state(rng)
        actions = torques(rng, hold)
        qs, vs = rollout(env, q0, v0, actions, s)
        f = coll / f"reference-{i:04d}.npz"
        np.savez(f, qpos=qs, qvel=vs, actions=actions, seed=np.int64(s), hold=np.int64(hold))
        read_only(f)
        records.append({"index": i, "file": f.name, "sha256": sha(f), "seed": int(s)})
    collection = {"study": "P1R1-OOD-REACHER", "complete": True, "models_called": False, "hold": hold,
                  "actions": ACTIONS, "goal_step": GOAL, "references": REFERENCES, "records": records}
    (coll / "COLLECTION.json").write_text(json.dumps(collection, indent=1, sort_keys=True))
    read_only(coll / "COLLECTION.json")

    # 3. Replay validation in a fresh environment, with a different reset seed.
    fresh = make_env()
    failures = []
    starts, goals = [], []
    for r in records:
        f = coll / r["file"]
        if sha(f) != r["sha256"]:
            raise RuntimeError(f"reference {r['index']} hash differs")
        with np.load(f, allow_pickle=False) as z:
            qs, vs, actions = z["qpos"].copy(), z["qvel"].copy(), z["actions"].copy()
        rq, rv = rollout(fresh, qs[0], vs[0], actions, r["seed"] + 1)
        ok = (np.array_equal(rq, qs) and np.array_equal(rv, vs) and np.isfinite(qs).all() and np.isfinite(vs).all()
              and np.all(np.abs(actions) <= 1.0) and abs(qs[0, 1]) <= WRIST_LIMIT and np.all(vs[0] == 0.0))
        if not ok:
            failures.append(r["index"])
        if r["index"] in COHORT:
            starts.append(qs[0])
            goals.append(qs[GOAL])
    if failures:
        raise RuntimeError(f"replay validation failed for references {failures[:10]}")

    # 4. State-only difficulty comparison.
    difficulty = {"familiar_p4_reacher": describe(fam_start, fam_goal), "unfamiliar_references": describe(starts, goals)}

    # 5. Manifests (the cohort reads identifiers only).
    out = spec.manifest_dir("indep", "reacher")
    out.mkdir(parents=True, exist_ok=False)
    provenance = {"collection_json_sha256": sha(coll / "COLLECTION.json"), "goal_state_index": GOAL, "cohorts": {}}
    for cohort, indices in (("indep", COHORT), ("indep_smoke", SMOKE)):
        tsv = out / spec.manifest_tsv(cohort, "reacher").name
        rows = [{"eval_index": e, "shard_index": e // spec.SHARD_SIZE, "reference_index": idx, "attempt": 0,
                 "file": records[idx]["file"], "sha256": records[idx]["sha256"]} for e, idx in enumerate(indices)]
        with tsv.open("x", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]), delimiter="\t")
            w.writeheader()
            w.writerows(rows)
        read_only(tsv)
        provenance["cohorts"][cohort] = {"references": [indices.start, indices.stop - 1], "rows": len(rows),
                                         "tsv": tsv.name, "tsv_sha256": sha(tsv)}
    (out / "provenance.json").write_text(json.dumps(provenance, indent=1, sort_keys=True))
    read_only(out / "provenance.json")

    summary = {"study": "P1R1-OOD-REACHER references", "familiar_median_joint_distance": target,
               "pilot": {str(h): v for h, v in pilot.items()}, "chosen_hold": hold,
               "references": REFERENCES, "replay_validated": len(records), "replay_failures": failures,
               "difficulty": difficulty, "manifests": provenance, "models_called": False}
    (root / "BUILD.json").write_text(json.dumps(summary, indent=1, sort_keys=True))
    read_only(root / "BUILD.json")
    return summary


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("command", choices=("build",))
    p.add_argument("--root", type=Path, default=spec.INDEP_ROOT_REACHER)
    print(json.dumps(build(p.parse_args().root), indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
