#!/usr/bin/env python3
"""P1R1-GOALPROP-PUSH references (docs/p1r1/P1R1-GOALPROP-PUSH-PROTOCOL.md).

`calibrate`: state statistics of the scripted pusher (p1r1/pusher.py) from 200 starts of episodes
outside the confirmation cohort, used only to check the controller before the protocol is fixed. No
confirmation start is read.
`build`: P1R1-GOALPROP's build with the scripted pusher in place of the P1R1-OOD controller, in this
order: the goal-step pilot on the confirmation starts, one reference per start (24 actions), exact
replay validation, the check that each reference starts in the confirmation episode's own initial
state, state statistics, and the gpp manifest. No planner, proposer or world model is loaded,
nothing is overwritten, and every output is made read-only.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import h5py
import numpy as np

from p1r1 import cohort as cohorts
from p1r1 import pusher, spec
from p1r1.goalprop import ACTIONS, CANDIDATES, MAX_ATTEMPTS, make_env, read_only, record, sha, stats


def rollout(env, start, seed: int, actions=None):
    """Fresh start, then either the scripted pusher (target drawn from the seeded generator) or the given actions."""
    from pusht_fresh_initialization import OPTION

    env.reset(seed=int(seed), options={OPTION: record(start)})
    rng = np.random.default_rng(seed)
    states, taken = [env._get_obs().copy()], []
    p = pusher.plan(states[0], rng)
    for t in range(ACTIONS):
        a = pusher.action(states[-1], p) if actions is None else actions[t]
        obs, _, _, _, _ = env.step(a)
        s = obs["state"].copy()
        if not np.isfinite(s).all():
            return None, None, None, "nonfinite_reference"
        if np.any(s[:4] < 0) or np.any(s[:4] > 512):
            return None, None, None, "position_outside_arena"
        states.append(s)
        taken.append(np.asarray(a, dtype=np.float32))
    return np.stack(states), np.stack(taken), p["target"], None


def progress(trajectories, targets, k: int) -> dict:
    """How far the T's centre moved toward the controller's target by step k."""
    q = lambda x: {f"p{p}": round(float(np.percentile(x, p)), 2) for p in (10, 25, 50, 75, 90)}
    prog = []
    for st, tg in zip(trajectories, targets):
        c0, ck = pusher.centre(st[0]), pusher.centre(st[k])
        u = (tg - c0) / max(float(np.linalg.norm(tg - c0)), 1e-9)
        prog.append(float((ck - c0) @ u))
    prog = np.asarray(prog)
    return {"progress_toward_target": q(prog), "fraction_progress_at_least_20": float(np.mean(prog >= 20))}


def dataset():
    path = spec.STABLEWM / spec.e11_task("pusht")["dataset_file"]
    with h5py.File(path, "r") as f:
        g = f["data"] if "data" in f and hasattr(f["data"], "keys") else f
        return np.asarray(f["ep_offset"][()]), np.asarray(f["ep_len"][()]), np.asarray(g["state"][()])


def calibrate(out: Path, n: int = 200) -> dict:
    offset, length, state = dataset()
    p4 = {r["episode_id"] for r in cohorts.read("p4", "pusht")}
    episodes = [e for e in range(len(offset)) if e not in p4 and length[e] > spec.GOAL_OFFSET][:n]
    pick = np.random.default_rng(spec.derived("p1r1-goalprop-push|calibration-starts"))
    rows = [int(offset[e]) + int(pick.integers(0, length[e] - spec.GOAL_OFFSET + 1)) for e in episodes]
    fam = np.linalg.norm(state[[r + spec.GOAL_OFFSET - 1 for r in rows], :4].astype(np.float64)
                         - state[rows, :4].astype(np.float64), axis=1)
    env = make_env()
    trajectories, targets, rejected = [], [], 0
    for i, r in enumerate(rows):
        states, _, target, reason = rollout(env, state[r], spec.derived(f"p1r1-goalprop-push|calibration|{i}"))
        if reason is not None:
            rejected += 1
            continue
        trajectories.append(states)
        targets.append(target)
    starts = np.stack([t[0] for t in trajectories])
    by_k = {str(k): {**stats(starts, np.stack([t[k] for t in trajectories])), **progress(trajectories, targets, k)}
            for k in CANDIDATES}
    medians = {k: by_k[str(k)]["success_metric_distance"]["p50"] for k in CANDIDATES}
    rule_k = min(CANDIDATES, key=lambda c: (abs(medians[c] - float(np.median(fam))), -c))
    summary = {"study": "P1R1-GOALPROP-PUSH calibration (training-set starts, state statistics only)",
               "controller": {k: getattr(pusher, k) for k in ("TEE_CENTRE", "R_CONTACT", "R_AROUND", "ALIGN", "MAX_TURN",
                                                              "ARRIVE", "MOVE", "PUSH", "DONE", "SPREAD", "DISTANCE",
                                                              "LOW", "HIGH", "INSIDE")},
               "starts": len(rows), "rejected": rejected, "familiar_median_success_metric_distance": float(np.median(fam)),
               "by_k": by_k, "goal_step_rule_on_these_starts": rule_k, "models_called": False}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, indent=1, sort_keys=True, default=lambda x: list(x) if isinstance(x, tuple) else x))
    return summary


def build(root: Path) -> dict:
    from dtv_success_cost_r4.native import environment

    root.mkdir(parents=True, exist_ok=False)
    rows = cohorts.read("p4", "pusht")
    _, _, state = dataset()
    fam_start = state[[r["source_global_row"] for r in rows]]
    fam_goal = state[[r["goal_global_row"] for r in rows]]
    target = float(np.median(np.linalg.norm(fam_goal[:, :4].astype(np.float64) - fam_start[:, :4], axis=1)))

    # 1. Goal step from state statistics only (P1R1-GOALPROP's rule).
    env = make_env()
    pilot = {k: [] for k in CANDIDATES}
    for i in range(len(rows)):
        states, _, _, reason = rollout(env, fam_start[i], spec.derived(f"p1r1-goalprop-push|pilot|{i}"))
        if reason is not None:
            continue
        for k in CANDIDATES:
            pilot[k].append(float(np.linalg.norm(states[k, :4] - states[0, :4])))
    pilot_median = {k: float(np.median(v)) for k, v in pilot.items()}
    k = min(CANDIDATES, key=lambda c: (abs(pilot_median[c] - target), -c))

    # 2. References: one per confirmation start, the scripted pusher for 24 actions.
    refs = root / "references"
    refs.mkdir()
    records, goal_targets = [], []
    for i, r in enumerate(rows):
        for attempt in range(MAX_ATTEMPTS):
            seed = spec.derived(f"p1r1-goalprop-push|reference|{i}|{attempt}")
            states, actions, tgt, reason = rollout(env, fam_start[i], seed)
            if reason is None:
                break
        else:
            raise RuntimeError(f"start {i}: no valid reference in {MAX_ATTEMPTS} attempts (last: {reason})")
        f = refs / f"reference-{i:04d}.npz"
        np.savez(f, states=states, actions=actions, target=tgt, seed=np.int64(seed), attempt=np.int64(attempt))
        read_only(f)
        records.append({"eval_index": r["eval_index"], "file": f.name, "sha256": sha(f), "seed": int(seed),
                        "attempt": attempt})
        goal_targets.append(tgt)
    (refs / "REFERENCES.json").write_text(json.dumps({"study": "P1R1-GOALPROP-PUSH", "actions": ACTIONS, "goal_step": k,
                                                      "controller": "p1r1.pusher", "models_called": False,
                                                      "records": records}, indent=1))
    read_only(refs / "REFERENCES.json")

    # 3. Exact replay in a fresh environment, and the confirmation episode's own initial state.
    fresh = make_env()
    trajectories = []
    for i, (r, rec) in enumerate(zip(rows, records)):
        with np.load(refs / rec["file"], allow_pickle=False) as z:
            states, actions = z["states"].copy(), z["actions"].copy()
        replay, _, _, reason = rollout(fresh, fam_start[i], rec["seed"], actions=actions)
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
        trajectories.append(states)

    # 4. State statistics: F, the pusher's cell P (step k), the pusher after 24 actions, and the random
    #    controller's cell Mk from P1R1-GOALPROP's build.
    starts = np.stack([t[0] for t in trajectories])
    cells = {"F": stats(fam_start, fam_goal),
             "P": {**stats(starts, np.stack([t[k] for t in trajectories])), **progress(trajectories, goal_targets, k)},
             "P24": {**stats(starts, np.stack([t[ACTIONS] for t in trajectories])),
                     **progress(trajectories, goal_targets, ACTIONS)}}
    random_build = json.loads((spec.GOALPROP_ROOT / "BUILD.json").read_text())
    cells["Mk_random_controller"] = random_build["cells"]["Mk"]

    # 5. Manifest.
    out = spec.manifest_dir("gpp", "pusht")
    out.mkdir(parents=True, exist_ok=False)
    tsv = out / spec.manifest_tsv("gpp", "pusht").name
    fields = ["eval_index", "shard_index", "episode_id", "start_step", "source_global_row", "goal_global_row",
              "goal_step", "attempt", "file", "sha256", "controller"]
    with tsv.open("x", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, delimiter="\t")
        w.writeheader()
        for r, rec in zip(rows, records):
            w.writerow({**{f: r[f] for f in fields[:6]}, "goal_step": k, "attempt": rec["attempt"],
                        "file": rec["file"], "sha256": rec["sha256"], "controller": "push"})
    read_only(tsv)
    provenance = {"references_json_sha256": sha(refs / "REFERENCES.json"), "goal_step_k": k,
                  "cohorts": {"gpp": {"goal_step": k, "rows": len(records), "tsv_sha256": sha(tsv)}}}
    (out / "provenance.json").write_text(json.dumps(provenance, indent=1, sort_keys=True))
    read_only(out / "provenance.json")

    summary = {"study": "P1R1-GOALPROP-PUSH references", "familiar_median_success_metric_distance": target,
               "pilot_median_by_k": {str(c): v for c, v in pilot_median.items()}, "pilot_rollouts": len(pilot[ACTIONS]),
               "goal_step_k": k, "references": len(records),
               "rejected_attempts": sum(rec["attempt"] for rec in records), "replay_validated": len(records),
               "starts_match_confirmation": len(trajectories), "cells": cells, "manifests": provenance,
               "models_called": False}
    (root / "BUILD.json").write_text(json.dumps(summary, indent=1, sort_keys=True))
    read_only(root / "BUILD.json")
    return summary


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("command", choices=("calibrate", "build"))
    p.add_argument("--root", type=Path, default=spec.GOALPROP_PUSH_ROOT)
    p.add_argument("--output", type=Path, default=None, help="calibration output (calibrate only)")
    a = p.parse_args()
    if a.command == "calibrate":
        if a.output is None:
            raise SystemExit("--output is required for calibrate")
        print(json.dumps(calibrate(a.output), indent=1, sort_keys=True, default=lambda x: list(x) if isinstance(x, tuple) else x))
    else:
        print(json.dumps(build(a.root), indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
