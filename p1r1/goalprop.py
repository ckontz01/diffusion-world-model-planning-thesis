#!/usr/bin/env python3
"""P1R1-GOALPROP references (docs/p1r1/P1R1-GOALPROP-PROTOCOL.md).

`build`, on state data only and in this order: the goal-step pilot, one reference per confirmation
PushT start from the P1R1-OOD controller (24 actions), exact replay validation, a check that each
reference starts in the confirmation episode's own initial state, state statistics for the cells
F, Mk, M24 and U, and the gpk and gp24 manifests. No planner, proposer or world model is loaded,
nothing is overwritten, and every output is made read-only.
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

CANDIDATES = (4, 8, 12, 16, 20, 24)
ACTIONS = 24
MAX_ATTEMPTS = 10
TWO_PI = 2 * np.pi


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def read_only(path: Path) -> None:
    os.chmod(path, 0o444)


def make_env():
    """The fresh-initialization PushT environment used by the confirmation episodes and P1R1-OOD."""
    from pusht_fresh_initialization import fresh_type
    from stable_worldmodel.envs.pusht.env import PushT

    return fresh_type(PushT)(correct_velocity_space=True)


def record(state: np.ndarray) -> dict:
    s = np.asarray(state, dtype=np.float64)
    return {"state": s, "goal_state": s.copy(), "proprio": s[[0, 1, 5, 6]]}


def rollout(env, start, seed: int, actions=None):
    """Fresh start, then either the P1R1-OOD controller (seeded) or the given actions."""
    from independent_pusht_collect import weak_action
    from pusht_fresh_initialization import OPTION

    env.reset(seed=int(seed), options={OPTION: record(start)})
    rng = np.random.default_rng(seed)
    states, taken = [env._get_obs().copy()], []
    for t in range(ACTIONS):
        a = weak_action(states[-1], rng) if actions is None else actions[t]
        obs, _, _, _, _ = env.step(a)
        s = obs["state"].copy()
        if not np.isfinite(s).all():
            return None, None, "nonfinite_reference"
        if np.any(s[:4] < 0) or np.any(s[:4] > 512):
            return None, None, "position_outside_arena"
        states.append(s)
        taken.append(np.asarray(a, dtype=np.float32))
    return np.stack(states), np.stack(taken), None


def angle(a, b):
    d = np.abs(np.asarray(a) - np.asarray(b))
    return np.minimum(d, TWO_PI - d)


def stats(start: np.ndarray, goal: np.ndarray) -> dict:
    start, goal = np.asarray(start, dtype=np.float64), np.asarray(goal, dtype=np.float64)
    q = lambda x: {f"p{p}": round(float(np.percentile(x, p)), 2) for p in (10, 25, 50, 75, 90)}
    metric = np.linalg.norm(goal[:, :4] - start[:, :4], axis=1)
    rotation = angle(goal[:, 4], start[:, 4])
    return {"n": int(len(start)), "success_metric_distance": q(metric),
            "block_displacement": q(np.linalg.norm(goal[:, 2:4] - start[:, 2:4], axis=1)),
            "block_rotation_deg": q(np.degrees(rotation)),
            "pusher_displacement": q(np.linalg.norm(goal[:, :2] - start[:, :2], axis=1)),
            "already_solved_fraction": float(np.mean((metric < 20) & (rotation < np.pi / 9)))}


def build(root: Path) -> dict:
    from dtv_success_cost_r4.native import environment

    root.mkdir(parents=True, exist_ok=False)
    rows = cohorts.read("p4", "pusht")
    path = spec.STABLEWM / spec.e11_task("pusht")["dataset_file"]
    with h5py.File(path, "r") as f:
        g = f["data"] if "data" in f and hasattr(f["data"], "keys") else f
        state = np.asarray(g["state"][()])
    fam_start = state[[r["source_global_row"] for r in rows]]
    fam_goal = state[[r["goal_global_row"] for r in rows]]
    target = float(np.median(np.linalg.norm(fam_goal[:, :4].astype(np.float64) - fam_start[:, :4], axis=1)))

    # 1. Goal step from state statistics only.
    env = make_env()
    pilot = {k: [] for k in CANDIDATES}
    for i, r in enumerate(rows):
        states, _, reason = rollout(env, fam_start[i], spec.derived(f"p1r1-goalprop|pilot|{i}"))
        if reason is not None:
            continue
        for k in CANDIDATES:
            pilot[k].append(float(np.linalg.norm(states[k, :4] - states[0, :4])))
    pilot_median = {k: float(np.median(v)) for k, v in pilot.items()}
    k = min(CANDIDATES, key=lambda c: (abs(pilot_median[c] - target), -c))

    # 2. References: one per confirmation start, the P1R1-OOD controller for 24 actions.
    refs = root / "references"
    refs.mkdir()
    records = []
    for i, r in enumerate(rows):
        for attempt in range(MAX_ATTEMPTS):
            seed = spec.derived(f"p1r1-goalprop|reference|{i}|{attempt}")
            states, actions, reason = rollout(env, fam_start[i], seed)
            if reason is None:
                break
        else:
            raise RuntimeError(f"start {i}: no valid reference in {MAX_ATTEMPTS} attempts")
        f = refs / f"reference-{i:04d}.npz"
        np.savez(f, states=states, actions=actions, seed=np.int64(seed), attempt=np.int64(attempt))
        read_only(f)
        records.append({"eval_index": r["eval_index"], "file": f.name, "sha256": sha(f), "seed": int(seed),
                        "attempt": attempt})
    (refs / "REFERENCES.json").write_text(json.dumps({"study": "P1R1-GOALPROP", "actions": ACTIONS, "goal_step": k,
                                                      "models_called": False, "records": records}, indent=1))
    read_only(refs / "REFERENCES.json")

    # 3. Exact replay in a fresh environment, and the confirmation episode's own initial state.
    fresh = make_env()
    starts, goals_k, goals_24 = [], [], []
    for i, (r, rec) in enumerate(zip(rows, records)):
        with np.load(refs / rec["file"], allow_pickle=False) as z:
            states, actions = z["states"].copy(), z["actions"].copy()
        replay, _, reason = rollout(fresh, fam_start[i], rec["seed"], actions=actions)
        if reason is not None or not np.array_equal(replay, states):
            raise RuntimeError(f"start {i}: replay differs")
        data = {"state": fam_start[i], "proprio": np.asarray(state[r["source_global_row"]])[[0, 1, 5, 6]]}
        seeds = spec.episode_seeds("pusht", spec.SEEDS[0], r["eval_index"], "p4")
        world, reset = environment("pusht", data, {"state": states[k], "proprio": states[k][[0, 1, 5, 6]]},
                                   seeds["environment"])
        try:
            reset()
            initial = world.envs.unwrapped.envs[0].unwrapped._get_obs().copy()
        finally:
            world.close()
        if not np.array_equal(initial, states[0]):
            raise RuntimeError(f"start {i}: reference does not start in the confirmation episode's initial state")
        starts.append(states[0])
        goals_k.append(states[k])
        goals_24.append(states[ACTIONS])

    # 4. State statistics for every cell.
    u_start, u_goal = [], []
    for r in cohorts.read("indep", "pusht"):
        with np.load(spec.indep_collection("pusht") / r["file"], allow_pickle=False) as z:
            u_start.append(z["states"][0].copy())
            u_goal.append(z["states"][spec.INDEP_GOAL_STEP].copy())
    cells = {"F": stats(fam_start, fam_goal), "Mk": stats(starts, goals_k), "M24": stats(starts, goals_24),
             "U": stats(u_start, u_goal)}

    # 5. Manifests.
    out = spec.manifest_dir("gp24", "pusht")
    out.mkdir(parents=True, exist_ok=False)
    provenance = {"references_json_sha256": sha(refs / "REFERENCES.json"), "goal_step_k": k, "cohorts": {}}
    for cohort, step in (("gpk", k), ("gp24", ACTIONS)):
        if cohort == "gpk" and k == ACTIONS:
            continue  # Mk equals M24 and is not run
        tsv = out / spec.manifest_tsv(cohort, "pusht").name
        fields = ["eval_index", "shard_index", "episode_id", "start_step", "source_global_row", "goal_global_row",
                  "goal_step", "attempt", "file", "sha256"]
        with tsv.open("x", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=fields, delimiter="\t")
            w.writeheader()
            for r, rec in zip(rows, records):
                w.writerow({**{f: r[f] for f in fields[:6]}, "goal_step": step, "attempt": rec["attempt"],
                            "file": rec["file"], "sha256": rec["sha256"]})
        read_only(tsv)
        provenance["cohorts"][cohort] = {"goal_step": step, "rows": len(records), "tsv_sha256": sha(tsv)}
    (out / "provenance.json").write_text(json.dumps(provenance, indent=1, sort_keys=True))
    read_only(out / "provenance.json")

    summary = {"study": "P1R1-GOALPROP references", "familiar_median_success_metric_distance": target,
               "pilot_median_by_k": {str(c): v for c, v in pilot_median.items()}, "pilot_rollouts": len(pilot[24]),
               "goal_step_k": k, "references": len(records),
               "rejected_attempts": sum(rec["attempt"] for rec in records), "replay_validated": len(records),
               "starts_match_confirmation": len(starts), "cells": cells, "manifests": provenance,
               "models_called": False}
    (root / "BUILD.json").write_text(json.dumps(summary, indent=1, sort_keys=True))
    read_only(root / "BUILD.json")
    return summary


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("command", choices=("build",))
    p.add_argument("--root", type=Path, default=spec.GOALPROP_ROOT)
    print(json.dumps(build(p.parse_args().root), indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
