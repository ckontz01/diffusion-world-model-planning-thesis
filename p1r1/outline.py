"""P1R1-OUTLINE (docs/p1r1/P1R1-OUTLINE-PROTOCOL.md): clean PushT initialization whose
renders draw the target outline where the dataset frames show it.

The fresh initializer (pusht_fresh_initialization) sets the outline pose to the episode's goal pose,
while every dataset frame shows the outline at the pose the environment's variation space gives it.
This subclass draws it there in every render (start, steps and the goal image) and changes nothing
else: physics, the reset path and the success test, which uses goal_state, are the fresh
initializer's. `environment` mirrors the PushT branch of dtv_success_cost_r4.native.environment.
"""
from __future__ import annotations

import numpy as np

ENV_ID = "thesis/PushTFreshDatasetOutline-v0"


def make_env(**kwargs):
    from pusht_fresh_initialization import fresh_type
    from stable_worldmodel.envs.pusht.env import PushT

    base = fresh_type(PushT)

    class DatasetOutlinePushT(base):
        def _render_frame(self, mode):
            episode_pose = self.goal_pose
            v = self.variation_space["goal"]
            self.goal_pose = np.concatenate([np.asarray(v["position"].value, dtype=np.float64),
                                             [float(v["angle"].value)]])
            try:
                return super()._render_frame(mode)
            finally:
                self.goal_pose = episode_pose

    DatasetOutlinePushT.__name__ = "DatasetOutlinePushT"
    return DatasetOutlinePushT(**kwargs)


def register() -> str:
    import gymnasium as gym

    if ENV_ID in gym.registry:
        if gym.registry[ENV_ID].entry_point != "p1r1.outline:make_env":
            raise RuntimeError("outline environment ID already belongs to another implementation")
    else:
        gym.register(ENV_ID, entry_point="p1r1.outline:make_env")
    return ENV_ID


def environment(task, data, target, seed):
    if task != "pusht":
        raise RuntimeError("the outline correction exists for PushT only")
    import pusht_fresh_initialization as fresh
    import stable_worldmodel as swm

    register()
    world = swm.World(env_name=ENV_ID, num_envs=1, image_shape=(224, 224), max_episode_steps=100, verbose=0,
                      correct_velocity_space=True)
    record = dict(state=data["state"], goal_state=target["state"], proprio=data["proprio"])
    return world, lambda: fresh.reset_world(world, [record], seed=seed)
