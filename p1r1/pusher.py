"""P1R1-GOALPROP-PUSH: a purposeful scripted pusher for PushT (docs/p1r1/P1R1-GOALPROP-PUSH-PROTOCOL.md).

At the start it draws a target for the T's centre: a direction within 60 degrees either side of the
line from the pusher through the T's centre, and a distance of 100 to 200 units, kept inside the
arena. Each action then moves the pusher toward a contact point behind the T as seen from the target,
going around the T first when the pusher is on the wrong side, and once there pushes straight toward
the target. The demonstrator always pushes the T toward one fixed pose; this controller pushes it
somewhere different in every episode and never aims at an orientation. Actions use the native relative convention of the P1R1-OOD
controller: the commanded displacement divided by 100, clipped to [-1, 1]. No model is used, and the
only randomness is the target, drawn once from the episode's generator.
"""
from __future__ import annotations

import numpy as np

TEE_CENTRE = 45.0   # the T's centre in its body frame: the mean of the bar and stem centroids (scale 30)
R_CONTACT = 75.0    # contact point: this far behind the T's centre, as seen from the target
R_AROUND = 110.0    # radius at which the pusher goes around the T
ALIGN = 0.45        # radians: the pusher counts as behind the T within this angle
MAX_TURN = 0.6      # radians per action while going around
ARRIVE = 15.0       # margin behind the contact point within which pushing starts
MOVE = 30.0         # largest commanded displacement per action
PUSH = 12.0         # commanded advance along the push line per action while pushing
DONE = 10.0         # the T's centre counts as at the target within this distance
SPREAD = np.pi / 3  # push direction: within this angle of the line from the pusher through the T's centre
DISTANCE = (100.0, 200.0)
LOW, HIGH = 90.0, 422.0  # the target is kept this far inside the 512-unit arena
INSIDE = (25.0, 487.0)   # commanded pusher positions stay inside the walls (amendment 1)


def centre(state) -> np.ndarray:
    th = float(state[4])
    return np.asarray(state[2:4], dtype=np.float64) + TEE_CENTRE * np.array([-np.sin(th), np.cos(th)])


def plan(state, rng) -> dict:
    ahead = centre(state) - np.asarray(state[:2], dtype=np.float64)
    psi = float(np.arctan2(ahead[1], ahead[0])) + rng.uniform(-SPREAD, SPREAD)
    d = rng.uniform(*DISTANCE)
    return {"target": np.clip(centre(state) + d * np.array([np.cos(psi), np.sin(psi)]), LOW, HIGH)}


def _limit(step: np.ndarray, n_max: float) -> np.ndarray:
    n = float(np.linalg.norm(step))
    return step * (n_max / n) if n > n_max else step


def action(state, p: dict) -> np.ndarray:
    pusher = np.asarray(state[:2], dtype=np.float64)
    c = centre(state)
    to_target = p["target"] - c
    dist = float(np.linalg.norm(to_target))
    if dist < DONE:
        return np.zeros(2, dtype=np.float32)
    u = to_target / dist
    rel = pusher - c
    behind = np.arctan2(-u[1], -u[0])
    now = np.arctan2(rel[1], rel[0])
    diff = (behind - now + np.pi) % (2 * np.pi) - np.pi
    if abs(diff) > ALIGN:  # go around the T toward the side opposite the target
        a = now + float(np.clip(diff, -MAX_TURN, MAX_TURN))
        step = _limit(c + R_AROUND * np.array([np.cos(a), np.sin(a)]) - pusher, MOVE)
    else:
        along = float((pusher - c) @ u)  # negative: behind the T's centre
        if along < -(R_CONTACT + ARRIVE):  # still well behind the contact point: close in
            step = _limit(c - R_CONTACT * u - pusher, MOVE)
        else:  # advance along the push line through the T's centre; contact happens wherever the T's face is
            lateral = (c - pusher) - float((c - pusher) @ u) * u
            step = _limit(PUSH * u + lateral, MOVE)
    step = np.clip(pusher + step, *INSIDE) - pusher  # amendment 1: never command the pusher outside the arena
    return np.clip(step / 100.0, -1.0, 1.0).astype(np.float32)
