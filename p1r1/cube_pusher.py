"""P1R1-E3A: a scripted cube pusher for Cube (docs/p1r1/P1R1-E3A-PROTOCOL.md).

The Cube demonstrations come from OGBench's pick-and-place oracle, which always grasps the cube, lifts it and carries
it to a target. This controller never grasps. If the cube is held or in the air it opens the gripper, rises and lets
the cube fall and settle; then, with the gripper closed and the cube resting on the table, it moves over the cube until
it is wholly behind it as seen from a target drawn once per episode, goes straight to a contact point behind the cube at
the cube's centre height and pushes the cube along the table toward the target. Free moves
follow the oracle's convention (OGBench's MarkovOracle: the commanded position difference raised to a minimum norm of
0.4, times a gain of 5, clipped to [-1, 1]); pushing uses the same gain without the minimum norm and at most PUSH_MAX,
so the cube is pushed rather than struck. Actions: 5 numbers in [-1, 1] (effector displacement x, y, z, yaw, gripper).
No model is used; the only randomness is the target.
"""
from __future__ import annotations

import numpy as np

HALF = 0.02           # the cube's half-size (m)
HALF_DIAG = 0.029     # the cube's largest horizontal half-extent at any yaw, rounded up
BEHIND = 0.06         # contact point: this far behind the cube's centre along the push line
CLEAR = 0.01          # clearance kept from the cube when moving at push height
Z_PUSH = 0.02         # effector height while pushing (the cube's centre height on the table; the workspace floor)
Z_SAFE = 0.065        # effector height while moving over the cube (its top is at 0.04)
NEAR_Z = 0.01         # within this of a height the effector counts as at it
AHEAD = 0.10          # while pushing, the effector aims this far ahead of the cube's centre on the push line
GAIN = 5.0            # as the oracle
MIN_NORM = 0.4        # as the oracle, free moves only
PUSH_MAX = 0.6        # largest action component while pushing
DONE = 0.015          # the cube counts as at its target within this distance (xy)
REST_Z = 0.03         # the cube rests on the table below this height ...
REST_MOVE = 0.003     # ... and moved less than this since the previous action
SPREAD = np.pi / 3    # push direction: within this angle of the line from the effector through the cube, if possible
DISTANCE = (0.08, 0.16)
MARGIN = 0.03         # the target is kept this far inside the object sampling bounds
REACH = 0.01          # the contact point is kept this far inside the workspace bounds
DRAWS = 100           # target draws within SPREAD, then as many over all directions


def _info(info: dict) -> dict:
    return {"eff": np.asarray(info["proprio/effector_pos"], dtype=np.float64),
            "cube": np.asarray(info["privileged/block_0_pos"], dtype=np.float64)}


def plan(info: dict, rng, bounds, workspace) -> dict:
    """Draw the target once: a distance in DISTANCE and a direction within SPREAD of the line from the effector
    through the cube, redrawn until the target lies inside the object bounds less MARGIN and the contact point inside
    the workspace less REACH; after DRAWS failures the direction is drawn over the full circle (DRAWS more draws),
    and if those fail too the first draw is clipped into the bounds."""
    s = _info(info)
    cube = s["cube"][:2]
    ahead = cube - s["eff"][:2]
    base = float(np.arctan2(ahead[1], ahead[0]))
    low, high = np.asarray(bounds[0], dtype=np.float64) + MARGIN, np.asarray(bounds[1], dtype=np.float64) - MARGIN
    w_low = np.asarray(workspace[0], dtype=np.float64)[:2] + REACH
    w_high = np.asarray(workspace[1], dtype=np.float64)[:2] - REACH
    first = None
    for draw in range(2 * DRAWS):
        psi = base + rng.uniform(-SPREAD, SPREAD) if draw < DRAWS else rng.uniform(-np.pi, np.pi)
        u = np.array([np.cos(psi), np.sin(psi)])
        target = cube + rng.uniform(*DISTANCE) * u
        first = target if first is None else first
        contact = cube - BEHIND * u
        if np.all(target >= low) and np.all(target <= high) and np.all(contact >= w_low) and np.all(contact <= w_high):
            return {"target": target, "draws": draw + 1, "free": False, "last_cube": None}
    return {"target": np.clip(first, low, high), "draws": 2 * DRAWS + 1, "free": False, "last_cube": None}


def _move(goal, eff) -> np.ndarray:
    diff = goal - eff
    n = float(np.linalg.norm(diff))
    if n < MIN_NORM:
        diff = diff / (n + 1e-6) * MIN_NORM
    return np.clip(diff * GAIN, -1, 1)


def action(info: dict, p: dict) -> np.ndarray:
    """One action; records the phase in p["phase"]."""
    s = _info(info)
    eff, cube = s["eff"], s["cube"]
    moved = np.inf if p["last_cube"] is None else float(np.linalg.norm(cube - p["last_cube"]))
    p["last_cube"] = cube.copy()
    a = np.zeros(5)
    if cube[2] > REST_Z:
        p["free"] = False
    if not p["free"]:
        if cube[2] <= REST_Z and moved < REST_MOVE and eff[2] >= Z_SAFE - NEAR_Z:
            p["free"] = True
        else:  # release: open, rise straight up, let the cube fall and settle
            p["phase"] = "release"
            a[:3] = _move(np.array([eff[0], eff[1], Z_SAFE]), eff)
            a[4] = -1.0
            return a
    a[4] = 1.0  # closed from here on: the gripper is a paddle and cannot grasp
    to_target = p["target"] - cube[:2]
    dist = float(np.linalg.norm(to_target))
    if dist < DONE:
        p["phase"] = "hold"
        return a
    u = to_target / dist
    contact = cube[:2] - BEHIND * u
    along = float((eff[:2] - cube[:2]) @ u)  # negative: behind the cube's centre
    lateral = float(np.linalg.norm((eff[:2] - cube[:2]) - along * u))
    low = eff[2] <= Z_PUSH + NEAR_Z
    if low and along <= -(HALF - 0.005) and lateral <= HALF:
        p["phase"] = "push"  # slowly, through the cube's centre
        a[:3] = np.clip((np.array([*(cube[:2] + AHEAD * u), Z_PUSH]) - eff) * GAIN, -PUSH_MAX, PUSH_MAX)
        return a
    if along <= -(HALF_DIAG + CLEAR):
        p["phase"] = "approach"  # wholly behind the cube: straight to the contact point at push height
        goal = np.array([*contact, Z_PUSH])
    elif eff[2] < Z_SAFE - NEAR_Z:
        p["phase"] = "rise"  # beside or ahead of the cube: rise before moving over it
        goal = np.array([eff[0], eff[1], Z_SAFE])
    else:
        p["phase"] = "over"
        goal = np.array([*contact, Z_SAFE])
    a[:3] = _move(goal, eff)
    return a
