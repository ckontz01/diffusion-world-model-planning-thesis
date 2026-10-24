#!/usr/bin/env python3
"""P1R1-E3A references for Cube (docs/p1r1/P1R1-E3A-PROTOCOL.md).

`calibrate`: state statistics of the cube pusher (p1r1/cube_pusher.py) from 200 starts of Cube episodes outside the
confirmation cohort, used only to check the controller before the protocol is fixed. No confirmation start is read,
no model is loaded.
`build`: P1R1-GOALPROP-PUSH's build for Cube, in this order: the goal-step pilot on the confirmation starts, one
reference per start (24 actions), exact replay validation, the check that each reference starts in the confirmation
episode's own initial state, state statistics, and the gpc manifest. No planner, proposer or world model is loaded,
nothing is overwritten, and every output is made read-only. It runs on a GPU node: the initial-state check builds the
confirmation episodes' environment, which renders through EGL.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from pathlib import Path

import h5py
import numpy as np

from p1r1 import cohort as cohorts
from p1r1 import cube_pusher, spec
from p1r1.goalprop import MAX_ATTEMPTS, read_only, sha

ACTIONS = 24
CANDIDATES = (4, 8, 12, 16, 20, 24)
KEYS = ("qpos", "qvel", "privileged_block_0_pos", "privileged_block_0_quat")
ENV_ID = "p1r1/CubeFresh-v0"


def make_env():
    """The Cube environment of the clean-initialization runs (dtv_success_cost_r4.native.environment's FreshCube),
    without rendering and without termination at the goal: reset applies the declared qpos/qvel exactly. Unlike the
    native reset it first clears MuJoCo's simulation data (mj_resetData), so the solver's warm start and the controls
    left by the native reset's two random settling steps do not carry into the rollout: a rollout depends only on the
    declared state and the actions (P1R1-E3A amendment 1)."""
    import gymnasium as gym

    if ENV_ID not in gym.registry:
        import mujoco
        from stable_worldmodel.envs.ogbench.cube_env import CubeEnv

        class FreshCube(CubeEnv):
            def reset(self, seed=None, options=None):
                base = super().reset(seed=seed, options=options)
                if options is None:
                    return base
                mujoco.mj_resetData(self._model, self._data)
                state = options["state"]
                self.set_state(state[:self._model.nq], state[self._model.nq:])
                self.pre_step()
                self.set_target_pos(0, options["target_pos"], options["target_quat"])
                self.post_step()
                return self.compute_observation(), self.get_reset_info()

        gym.register(ENV_ID, entry_point=FreshCube)
    env = gym.make(ENV_ID, env_type="single", ob_type="states", multiview=False, width=224, height=224,
                   visualize_info=False, terminate_at_goal=False)
    env.reset()  # the native lazy observation-space bootstrap
    return env


def state_of(env) -> dict:
    d = env.unwrapped._data
    j = d.joint("object_joint_0").qpos
    return {"qpos": d.qpos.copy(), "qvel": d.qvel.copy(), "privileged_block_0_pos": j[:3].copy(),
            "privileged_block_0_quat": j[3:7].copy()}


def rollout(env, start: dict, seed: int, actions=None):
    """Clean start, then the cube pusher (target drawn from the seeded generator) or the given actions.
    Returns states (start and after each action), actions, the plan and the pusher's phase at each action."""
    options = {"state": np.concatenate((start["qpos"], start["qvel"])), "target_pos": start["privileged_block_0_pos"],
               "target_quat": start["privileged_block_0_quat"]}
    _, info = env.reset(seed=int(seed), options=options)
    rng = np.random.default_rng(seed)
    n = env.unwrapped
    p = cube_pusher.plan(info, rng, n._object_sampling_bounds, n._workspace_bounds)
    states, taken, phases = [state_of(env)], [], []
    for t in range(ACTIONS):
        a = cube_pusher.action(info, p) if actions is None else actions[t]
        phases.append(p.get("phase") if actions is None else None)
        _, _, _, _, info = env.step(np.asarray(a, dtype=np.float64))
        s = state_of(env)
        if not all(np.isfinite(v).all() for v in s.values()):
            return None, None, None, None, "nonfinite_reference"
        s["effector_pos"] = np.asarray(info["proprio/effector_pos"], dtype=np.float64).copy()
        s["gripper_opening"] = float(np.asarray(info["proprio/gripper_opening"]).reshape(-1)[0])
        s["gripper_contact"] = float(np.asarray(info["proprio/gripper_contact"]).reshape(-1)[0])
        states.append(s)
        taken.append(np.asarray(a, dtype=np.float64))
    states[0]["effector_pos"] = None
    return states, np.stack(taken), p, phases, None


def tilt(quat) -> float:
    """Angle in degrees between the cube's vertical axis and the world's (quaternion w, x, y, z)."""
    w, x, y, z = (float(v) for v in quat)
    return float(np.degrees(np.arccos(np.clip(1 - 2 * (x * x + y * y), -1.0, 1.0))))


def dataset():
    path = spec.STABLEWM / spec.e11_task("cube")["dataset_file"]
    f = h5py.File(path, "r")
    return f, np.asarray(f["ep_offset"][()]), np.asarray(f["ep_len"][()])


def calibrate(out: Path, n: int = 200) -> dict:
    if "mujoco" not in sys.modules:  # state only: no OpenGL, so this runs on CPU nodes without EGL
        os.environ["MUJOCO_GL"] = "disable"
    f, offset, length = dataset()
    p4 = {r["episode_id"] for r in cohorts.read("p4", "cube")}
    episodes = [e for e in range(len(offset)) if e not in p4 and length[e] > spec.GOAL_OFFSET][:n]
    pick = np.random.default_rng(spec.derived("p1r1-e3a|calibration-starts"))
    rows = [int(offset[e]) + int(pick.integers(0, length[e] - spec.GOAL_OFFSET + 1)) for e in episodes]
    cube = np.asarray(f["privileged_block_0_pos"][()])
    fam = np.linalg.norm(cube[[r + spec.GOAL_OFFSET - 1 for r in rows]] - cube[rows], axis=1)
    env = make_env()
    disp = {k: [] for k in CANDIDATES}
    prog = {k: [] for k in CANDIDATES}
    phase_count, free_at, lifted, final_left, speeds, draws, rejected = {}, [], 0, [], [], [], 0
    traces, held, tilts = [], [], []
    for i, r in enumerate(rows):
        start = {k: np.asarray(f[k][r]) for k in KEYS}
        states, _, p, phases, reason = rollout(env, start, spec.derived(f"p1r1-e3a|calibration|{i}"))
        if reason is not None:
            rejected += 1
            continue
        for ph in phases:
            phase_count[ph] = phase_count.get(ph, 0) + 1
        traces.append({"phases": phases, "target": p["target"].tolist(), "draws": p["draws"],
                       "eff": [None if s["effector_pos"] is None else s["effector_pos"].tolist() for s in states],
                       "cube": [s["privileged_block_0_pos"].tolist() for s in states],
                       "quat": [s["privileged_block_0_quat"].tolist() for s in states],
                       "opening": [s.get("gripper_opening") for s in states],
                       "contact": [s.get("gripper_contact") for s in states]})
        free = next((t for t, ph in enumerate(phases) if ph != "release"), len(phases))
        free_at.append(free)
        lifted += any(s["privileged_block_0_pos"][2] > cube_pusher.REST_Z + 0.005 for s in states[free + 1:])
        draws.append(p["draws"])
        c0 = states[0]["privileged_block_0_pos"]
        held.append(float(c0[2]))
        tilts.append((tilt(states[0]["privileged_block_0_quat"]), tilt(states[ACTIONS]["privileged_block_0_quat"])))
        target = p["target"]
        final_left.append(float(np.linalg.norm(states[ACTIONS]["privileged_block_0_pos"][:2] - target)))
        e = [s["effector_pos"] for s in states[1:]]
        speeds.extend(float(np.linalg.norm(b - a)) for a, b in zip(e[:-1], e[1:]))
        u = (target - c0[:2]) / max(float(np.linalg.norm(target - c0[:2])), 1e-9)
        for k in CANDIDATES:
            ck = states[k]["privileged_block_0_pos"]
            disp[k].append(float(np.linalg.norm(ck - c0)))
            prog[k].append(float((ck[:2] - c0[:2]) @ u))
    q = lambda x: {f"p{p}": round(float(np.percentile(x, p)), 4) for p in (10, 25, 50, 75, 90)}
    by_k = {str(k): {"cube_displacement_m": q(disp[k]), "progress_toward_target_m": q(prog[k]),
                     "fraction_progress_at_least_2cm": round(float(np.mean(np.asarray(prog[k]) >= 0.02)), 4),
                     "fraction_displacement_below_1cm": round(float(np.mean(np.asarray(disp[k]) < 0.01)), 4)}
            for k in CANDIDATES}
    medians = {k: float(np.median(disp[k])) for k in CANDIDATES}
    rule_k = min(CANDIDATES, key=lambda c: (abs(medians[c] - float(np.median(fam))), -c))
    total = sum(phase_count.values())
    summary = {"study": "P1R1-E3A calibration (Cube starts outside the confirmation cohort, state statistics only)",
               "controller": {k: getattr(cube_pusher, k) for k in (
                   "HALF", "HALF_DIAG", "BEHIND", "CLEAR", "Z_PUSH", "Z_SAFE", "NEAR_Z", "AHEAD", "GAIN",
                   "MIN_NORM", "PUSH_MAX", "DONE", "REST_Z", "REST_MOVE", "SPREAD", "DISTANCE", "MARGIN", "REACH",
                   "DRAWS")},
               "starts": len(rows), "rejected": rejected,
               "familiar_cube_displacement_m": q(fam),
               "familiar_fraction_displacement_below_1cm": round(float(np.mean(fam < 0.01)), 4),
               "by_k": by_k, "goal_step_rule_on_these_starts": rule_k,
               "phase_fraction": {k: round(v / total, 4) for k, v in sorted(phase_count.items())},
               "actions_before_free": q(free_at), "runs_lifting_the_cube_after_release": int(lifted),
               "cube_to_target_after_24_m": q(final_left), "effector_step_m": q(speeds),
               "target_draws": q(draws),
               "target_full_circle": int(sum(cube_pusher.DRAWS < d <= 2 * cube_pusher.DRAWS for d in draws)),
               "target_fallbacks": int(sum(d > 2 * cube_pusher.DRAWS for d in draws)),
               "starts_with_cube_off_table": int(sum(z > cube_pusher.REST_Z for z in held)),
               "runs_cube_on_table_at_start_tilted_over_10_degrees_after_24": int(sum(
                   z <= cube_pusher.REST_Z and abs(t24 - t0) > 10 for z, (t0, t24) in zip(held, tilts))),
               "median_displacement_by_k_cube_on_table_at_start": {
                   str(k): round(float(np.median([d for d, z in zip(disp[k], held) if z <= cube_pusher.REST_Z])), 4)
                   for k in CANDIDATES},
               "models_called": False}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, indent=1, sort_keys=True, default=lambda x: list(x) if isinstance(x, tuple) else x))
    out.with_suffix(".traces.json").write_text(json.dumps(traces))
    return summary


def arrays(states) -> dict:
    return {"qpos": np.stack([s["qpos"] for s in states]), "qvel": np.stack([s["qvel"] for s in states]),
            "cube_pos": np.stack([s["privileged_block_0_pos"] for s in states]),
            "cube_quat": np.stack([s["privileged_block_0_quat"] for s in states])}


def cell_stats(start_pos: np.ndarray, goal_pos: np.ndarray) -> dict:
    d = np.linalg.norm(goal_pos - start_pos, axis=1)
    q = lambda x: {f"p{p}": round(float(np.percentile(x, p)), 4) for p in (10, 25, 50, 75, 90)}
    return {"cube_displacement_m": q(d), "fraction_within_success_threshold": round(float(np.mean(d <= 0.04)), 4),
            "fraction_displacement_below_1cm": round(float(np.mean(d < 0.01)), 4),
            "goal_cube_height_m": q(goal_pos[:, 2])}


def build(root: Path) -> dict:
    from dtv_success_cost_r4.native import environment

    root.mkdir(parents=True, exist_ok=False)
    rows = cohorts.read("p4", "cube")
    f, offset, length = dataset()
    starts = [{k: np.asarray(f[k][r["source_global_row"]]) for k in KEYS} for r in rows]
    goals = [{k: np.asarray(f[k][r["goal_global_row"]]) for k in KEYS} for r in rows]
    fam_start = np.stack([s["privileged_block_0_pos"] for s in starts]).astype(np.float64)
    fam_goal = np.stack([g["privileged_block_0_pos"] for g in goals]).astype(np.float64)
    target = float(np.median(np.linalg.norm(fam_goal - fam_start, axis=1)))

    # 1. Goal step from state statistics only (P1R1-GOALPROP's rule, the cube's displacement in the success space).
    env = make_env()
    pilot = {k: [] for k in CANDIDATES}
    for i in range(len(rows)):
        states, _, _, _, reason = rollout(env, starts[i], spec.derived(f"p1r1-e3a|pilot|{i}"))
        if reason is not None:
            continue
        for k in CANDIDATES:
            pilot[k].append(float(np.linalg.norm(states[k]["privileged_block_0_pos"]
                                                  - states[0]["privileged_block_0_pos"])))
    pilot_median = {k: float(np.median(v)) for k, v in pilot.items()}
    k = min(CANDIDATES, key=lambda c: (abs(pilot_median[c] - target), -c))

    # 2. References: one per confirmation start, the cube pusher for 24 actions.
    refs = root / "references"
    refs.mkdir()
    records, plans, phase_count = [], [], {}
    for i, r in enumerate(rows):
        for attempt in range(MAX_ATTEMPTS):
            seed = spec.derived(f"p1r1-e3a|reference|{i}|{attempt}")
            states, actions, p, phases, reason = rollout(env, starts[i], seed)
            if reason is None:
                break
        else:
            raise RuntimeError(f"start {i}: no valid reference in {MAX_ATTEMPTS} attempts (last: {reason})")
        fn = refs / f"reference-{i:04d}.npz"
        np.savez(fn, **arrays(states), actions=actions, target=p["target"], phases=np.asarray(phases),
                 seed=np.int64(seed), attempt=np.int64(attempt))
        read_only(fn)
        records.append({"eval_index": r["eval_index"], "file": fn.name, "sha256": sha(fn), "seed": int(seed),
                        "attempt": attempt, "target_draws": p["draws"]})
        plans.append(p["target"])
        for ph in phases:
            phase_count[ph] = phase_count.get(ph, 0) + 1
    (refs / "REFERENCES.json").write_text(json.dumps({"study": "P1R1-E3A", "actions": ACTIONS, "goal_step": k,
                                                      "controller": "p1r1.cube_pusher", "models_called": False,
                                                      "records": records}, indent=1))
    read_only(refs / "REFERENCES.json")

    # 3. Exact replay in a fresh environment, and the confirmation episode's own initial state.
    fresh = make_env()
    trajectories = []
    for i, (r, rec) in enumerate(zip(rows, records)):
        with np.load(refs / rec["file"], allow_pickle=False) as z:
            ref = {key: z[key].copy() for key in ("qpos", "qvel", "cube_pos", "cube_quat", "actions")}
        states, _, _, _, reason = rollout(fresh, starts[i], rec["seed"], actions=ref["actions"])
        replay = arrays(states) if reason is None else None
        if replay is None or any(not np.array_equal(replay[key], ref[key]) for key in replay):
            raise RuntimeError(f"start {i}: replay differs")
        seeds = spec.episode_seeds("cube", spec.SEEDS[0], r["eval_index"], "p4")
        goal = {"qpos": ref["qpos"][k], "qvel": ref["qvel"][k], "privileged_block_0_pos": ref["cube_pos"][k],
                "privileged_block_0_quat": ref["cube_quat"][k]}
        world, reset = environment("cube", starts[i], goal, seeds["environment"])
        try:
            reset()
            n = world.envs.unwrapped.envs[0].unwrapped
            initial_qpos, initial_qvel = n._data.qpos.copy(), n._data.qvel.copy()
        finally:
            world.close()
        if not (np.array_equal(initial_qpos, ref["qpos"][0]) and np.array_equal(initial_qvel, ref["qvel"][0])):
            raise RuntimeError(f"start {i}: reference does not start in the confirmation episode's initial state")
        trajectories.append(ref)

    # 4. State statistics: F (familiar goals), P (the pusher at step k) and the pusher after 24 actions.
    s0 = np.stack([t["cube_pos"][0] for t in trajectories])
    total = sum(phase_count.values())
    cells = {"F": cell_stats(fam_start, fam_goal),
             "P": cell_stats(s0, np.stack([t["cube_pos"][k] for t in trajectories])),
             "P24": cell_stats(s0, np.stack([t["cube_pos"][ACTIONS] for t in trajectories]))}
    for c, step in (("P", k), ("P24", ACTIONS)):
        prog = []
        for t, tgt in zip(trajectories, plans):
            u = (tgt - t["cube_pos"][0][:2]) / max(float(np.linalg.norm(tgt - t["cube_pos"][0][:2])), 1e-9)
            prog.append(float((t["cube_pos"][step][:2] - t["cube_pos"][0][:2]) @ u))
        cells[c]["fraction_progress_toward_target_at_least_2cm"] = round(float(np.mean(np.asarray(prog) >= 0.02)), 4)

    # 5. Manifest.
    out = spec.manifest_dir("gpc", "cube")
    out.mkdir(parents=True, exist_ok=False)
    tsv = out / spec.manifest_tsv("gpc", "cube").name
    fields = ["eval_index", "shard_index", "episode_id", "start_step", "source_global_row", "goal_global_row",
              "goal_step", "attempt", "file", "sha256", "controller"]
    with tsv.open("x", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, delimiter="\t")
        w.writeheader()
        for r, rec in zip(rows, records):
            w.writerow({**{fl: r[fl] for fl in fields[:6]}, "goal_step": k, "attempt": rec["attempt"],
                        "file": rec["file"], "sha256": rec["sha256"], "controller": "cube_push"})
    read_only(tsv)
    provenance = {"references_json_sha256": sha(refs / "REFERENCES.json"), "goal_step_k": k,
                  "cohorts": {"gpc": {"goal_step": k, "rows": len(records), "tsv_sha256": sha(tsv)}}}
    (out / "provenance.json").write_text(json.dumps(provenance, indent=1, sort_keys=True))
    read_only(out / "provenance.json")

    summary = {"study": "P1R1-E3A references", "familiar_median_cube_displacement_m": target,
               "pilot_median_by_k": {str(c): v for c, v in pilot_median.items()}, "pilot_rollouts": len(pilot[ACTIONS]),
               "goal_step_k": k, "references": len(records),
               "rejected_attempts": sum(rec["attempt"] for rec in records), "replay_validated": len(records),
               "starts_match_confirmation": len(trajectories), "cells": cells,
               "phase_fraction": {ph: round(v / total, 4) for ph, v in sorted(phase_count.items())},
               "target_full_circle": sum(cube_pusher.DRAWS < rec["target_draws"] <= 2 * cube_pusher.DRAWS
                                         for rec in records),
               "target_fallbacks": sum(rec["target_draws"] > 2 * cube_pusher.DRAWS for rec in records),
               "manifests": provenance, "models_called": False}
    (root / "BUILD.json").write_text(json.dumps(summary, indent=1, sort_keys=True))
    read_only(root / "BUILD.json")
    return summary


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("command", choices=("calibrate", "build"))
    p.add_argument("--output", type=Path, default=None, help="calibrate: the summary file")
    p.add_argument("--root", type=Path, default=spec.E3A_BUILD, help="build: the new build directory")
    a = p.parse_args()
    out = calibrate(a.output) if a.command == "calibrate" else build(a.root)
    print(json.dumps(out, indent=1, sort_keys=True, default=lambda x: list(x) if isinstance(x, tuple) else x))


if __name__ == "__main__":
    main()
