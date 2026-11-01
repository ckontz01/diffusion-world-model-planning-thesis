#!/usr/bin/env python3
"""P1R1-E10 references from AnyGoal's goal-shifted test sets (docs/p1r1/P1R1-E10-PROTOCOL.md).

`build`: for each AnyGoal cohort (agst StackT, agag PushT Antigoal: PushT; agcd CubeDiagonal: Cube), in this order: the
test set's SHA-256 against the published one; one start per episode, chosen by the confirmation cohort's hash rule with
this study's salt among the starts whose goal row (start + 24) lies inside the episode; the replay of the 24 recorded
actions from the recorded start in the P1R1 clean-start environment (PushT: the goal-property builders' fresh
initialization; Cube: P1R1-E3A's cleared reset), compared with the recorded goal state; state statistics of the starts
and goals beside the familiar cell's; the cohort manifest. No planner, proposer or world model is loaded, no outcome is
read, nothing is overwritten, and every output is made read-only.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

import h5py
import numpy as np

from p1r1 import cohort as cohorts
from p1r1 import spec
from p1r1.goalprop import read_only, sha

SALT = "p1r1-e10"
SELECTION_SEED = 2026110101
STEPS = spec.GOAL_OFFSET - 1  # 24 actions: goal row = start + 24, as in the familiar cells
# Replay agreement bounds (PushT: pixels and radians; Cube: metres). A reference whose replay disagrees by more is kept and
# counted; the protocol reports the counts and the analysis repeats the primary changes without those starts.
REPLAY_BOUND = {"pusht": {"position": 1.0, "angle": 0.02}, "cube": {"cube_position": 0.005}}


def angle(a, b):
    """Smallest absolute difference between angles, wrapped to [0, pi] (block angles need not lie in [0, 2 pi))."""
    d = np.abs(np.asarray(a, dtype=np.float64) - np.asarray(b, dtype=np.float64)) % (2 * np.pi)
    return np.minimum(d, 2 * np.pi - d)


def group(f):
    return f["data"] if "data" in f and hasattr(f["data"], "keys") else f


def select(f, cohort: str) -> list[tuple[str, int, int]]:
    """One start per episode with at least spec.GOAL_OFFSET + 1 rows: the start with the smallest digest."""
    lengths = np.asarray(f["ep_len"][()], dtype=np.int64)
    records = []
    for e, n in enumerate(lengths):
        if n - spec.GOAL_OFFSET < 1:
            continue
        best = min((hashlib.sha256(f"{SALT}\0{cohort}\0{SELECTION_SEED}\0{e}\0{s}".encode()).hexdigest(), s)
                   for s in range(int(n) - spec.GOAL_OFFSET))
        records.append((best[0], e, best[1]))
    records.sort()
    return records[:spec.P4_PER_TASK]


def pusht_replay(env, start: np.ndarray, actions: np.ndarray) -> np.ndarray:
    from pusht_fresh_initialization import OPTION
    from p1r1.goalprop import record

    env.reset(seed=0, options={OPTION: record(start)})
    obs = None
    for a in actions:
        obs, *_ = env.step(np.asarray(a, dtype=np.float64))
    return np.asarray(obs["state"], dtype=np.float64)


def pusht_stats(start: np.ndarray, goal: np.ndarray) -> dict:
    start, goal = np.asarray(start, np.float64), np.asarray(goal, np.float64)
    q = lambda x: {f"p{p}": round(float(np.percentile(x, p)), 2) for p in (10, 25, 50, 75, 90)}
    metric = np.linalg.norm(goal[:, :4] - start[:, :4], axis=1)
    rotation = angle(goal[:, 4], start[:, 4])
    return {"n": int(len(start)), "success_metric_distance": q(metric),
            "block_displacement": q(np.linalg.norm(goal[:, 2:4] - start[:, 2:4], axis=1)),
            "block_rotation_deg": q(np.degrees(rotation)),
            "pusher_displacement": q(np.linalg.norm(goal[:, :2] - start[:, :2], axis=1)),
            "already_solved_fraction": float(np.mean((metric < 20) & (rotation < np.pi / 9)))}


def cube_stats(start_pos: np.ndarray, goal_pos: np.ndarray) -> dict:
    q = lambda x: {f"p{p}": round(float(np.percentile(x, p)), 4) for p in (10, 25, 50, 75, 90)}
    d = np.linalg.norm(np.asarray(goal_pos, np.float64) - np.asarray(start_pos, np.float64), axis=1)
    return {"n": int(len(d)), "cube_displacement_m": q(d), "cube_moved_less_than_4cm_fraction": float(np.mean(d < 0.04))}


def familiar_stats(task: str) -> dict:
    """The same statistics for the familiar cell's starts and goals (the confirmation manifest; dataset states only)."""
    rows = cohorts.read("p4", task)
    path = spec.STABLEWM / spec.e11_task(task)["dataset_file"]
    with h5py.File(path, "r") as f:
        g = group(f)
        if task == "pusht":
            st = g["state"]
            return pusht_stats(np.stack([st[r["source_global_row"]] for r in rows]),
                               np.stack([st[r["goal_global_row"]] for r in rows]))
        pos = g["privileged_block_0_pos"]
        return cube_stats(np.stack([pos[r["source_global_row"]] for r in rows]),
                          np.stack([pos[r["goal_global_row"]] for r in rows]))


def build_cohort(cohort: str, root: Path) -> dict:
    task, name, digest = spec.E10_VARIANTS[cohort]
    path = spec.E10_DATA / name
    if sha(path) != digest:
        raise RuntimeError(f"{name}: SHA-256 differs from the published one")
    with h5py.File(path, "r") as f:
        g = group(f)
        offsets = np.asarray(f["ep_offset"][()], dtype=np.int64)
        lengths = np.asarray(f["ep_len"][()], dtype=np.int64)
        chosen = select(f, cohort)
        rows = [(digest_, e, s, int(offsets[e]) + s) for digest_, e, s in chosen]
        replay, flagged = [], []
        if task == "pusht":
            from p1r1.goalprop import make_env

            env = make_env()
            starts = np.stack([np.asarray(g["state"][r], np.float64) for *_, r in rows])
            goals = np.stack([np.asarray(g["state"][r + STEPS], np.float64) for *_, r in rows])
            for i, (*_, r) in enumerate(rows):
                acts = np.asarray(g["action"][r:r + STEPS], np.float64)
                if not np.isfinite(acts).all():
                    raise RuntimeError(f"{name}: non-finite recorded action in a selected window")
                got = pusht_replay(env, starts[i], acts)
                pos, ang = float(np.abs(got[:4] - goals[i, :4]).max()), float(angle(got[4], goals[i, 4]))
                replay.append({"position": pos, "angle": ang})
                b = REPLAY_BOUND["pusht"]
                if pos > b["position"] or ang > b["angle"]:
                    flagged.append(i)
            stats = pusht_stats(starts, goals)
        else:
            import p1r1.goalprop_cube as gc

            env = gc.make_env()
            keys = gc.KEYS
            for i, (*_, r) in enumerate(rows):
                start = {k: np.asarray(g[k][r], np.float64) for k in keys}
                acts = np.asarray(g["action"][r:r + STEPS], np.float64)
                if not np.isfinite(acts).all():
                    raise RuntimeError(f"{name}: non-finite recorded action in a selected window")
                states, _, _, _, reason = gc.rollout(env, start, 0, actions=acts)
                if reason is not None:
                    raise RuntimeError(f"{name}: replay failed ({reason})")
                want = np.asarray(g["privileged_block_0_pos"][r + STEPS], np.float64)
                err = float(np.abs(states[-1]["privileged_block_0_pos"] - want).max())
                replay.append({"cube_position": err,
                               "qpos": float(np.abs(states[-1]["qpos"] - np.asarray(g["qpos"][r + STEPS], np.float64)).max())})
                if err > REPLAY_BOUND["cube"]["cube_position"]:
                    flagged.append(i)
            pos = g["privileged_block_0_pos"]
            stats = cube_stats(np.stack([pos[r] for *_, r in rows]), np.stack([pos[r + STEPS] for *_, r in rows]))
    manifest = spec.manifest_tsv(cohort, task)
    manifest.parent.mkdir(parents=True, exist_ok=True)
    with manifest.open("x", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["eval_index", "shard_index", "episode_id", "start_step", "dataset_goal_step", "declared_goal_offset",
                    "source_global_row", "goal_global_row", "anygoal", "replay_flagged", "selection_hash"])
        for i, (dg, e, s, r) in enumerate(rows):
            w.writerow([i, i // spec.SHARD_SIZE, e, s, s + STEPS, spec.GOAL_OFFSET, r, r + STEPS, cohort,
                        int(i in flagged), dg])
    read_only(manifest)
    q = lambda xs: {f"p{p}": float(np.percentile(xs, p)) for p in (50, 90, 99, 100)}
    return {"cohort": cohort, "task": task, "file": name, "sha256": digest, "episodes": int(len(lengths)),
            "eligible_episodes": int(np.sum(lengths - spec.GOAL_OFFSET >= 1)), "selected": len(rows),
            "replay": {k: q([x[k] for x in replay]) for k in replay[0]}, "replay_bound": REPLAY_BOUND[task],
            "replay_flagged": len(flagged), "state_statistics": stats,
            "manifest": str(manifest), "manifest_sha256": sha(manifest)}


def build(root: Path) -> dict:
    root.mkdir(parents=True, exist_ok=False)
    out = {"study": "P1R1-E10 build", "selection_rule":
           f"per episode with at least {spec.GOAL_OFFSET + 1} rows: start with min SHA256('{SALT}' NUL cohort NUL "
           f"'{SELECTION_SEED}' NUL episode NUL start) over start < length - {spec.GOAL_OFFSET}; sort by digest; first "
           f"{spec.P4_PER_TASK}", "goal": f"recorded state {STEPS} rows after the start (the familiar cells' offset)",
           "cohorts": {}, "familiar": {}, "models_called": False, "outcomes_read": False}
    for cohort in spec.E10_VARIANTS:
        out["cohorts"][cohort] = build_cohort(cohort, root)
        print(cohort, "built", flush=True)
    for task in ("pusht", "cube"):
        out["familiar"][task] = familiar_stats(task)
    path = root / "BUILD.json"
    path.write_text(json.dumps(out, indent=1, sort_keys=True))
    read_only(path)
    return out


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("command", choices=("build",))
    p.add_argument("--root", type=Path, required=True)
    a = p.parse_args()
    print(json.dumps(build(a.root), indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
