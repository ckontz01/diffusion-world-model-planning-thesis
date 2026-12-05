"""P1R1-E8: the Cube episode environment with MuJoCo's simulation data cleared before the recorded state is applied.

dtv_success_cost_r4.native.environment (the clean-initialization runs' Cube environment, used by every earlier P1R1 Cube
episode) applies the recorded qpos/qvel right after the native reset, so the solver's warm start and the controls left by
the native reset's two random settling steps carry into the episode. The reference builders clear them first
(p1r1/goalprop_cube.py, P1R1-E3A amendment 1). This module is that environment with the same clearing added
(mujoco.mj_resetData before the state is set) and nothing else changed: the same wrapper, image size, episode limit,
observation type and termination at the goal. Docs: docs/p1r1/P1R1-E8-PROTOCOL.md.
"""
from __future__ import annotations

ENV_ID = "p1r1/CubeCleared-v0"


def environment(task, data, target, seed):
    import gymnasium as gym
    import numpy as np
    import stable_worldmodel as swm

    if task != "cube":
        raise RuntimeError("the cleared reset exists for Cube only")
    if ENV_ID not in gym.registry:
        import mujoco
        from stable_worldmodel.envs.ogbench.cube_env import CubeEnv

        class ClearedCube(CubeEnv):
            def reset(self, seed=None, options=None):
                base_result = super().reset(seed=seed, options=options)
                if options is None:
                    return base_result  # native lazy observation-space bootstrap, not an evaluation reset
                mujoco.mj_resetData(self._model, self._data)  # the only difference from the native-reset environment
                state = options["state"]
                self.set_state(state[:self._model.nq], state[self._model.nq:])
                self.pre_step()
                self.set_target_pos(0, options["target_pos"], options["target_quat"])
                self.post_step()
                return self.compute_observation(), self.get_reset_info()

        gym.register(ENV_ID, entry_point=ClearedCube)
    world = swm.World(env_name=ENV_ID, num_envs=1, image_shape=(224, 224), max_episode_steps=100, verbose=0,
                      env_type="single", ob_type="states", multiview=False, width=224, height=224,
                      visualize_info=False, terminate_at_goal=True)
    options = dict(state=np.concatenate((data["qpos"], data["qvel"])), target_pos=target["privileged_block_0_pos"],
                   target_quat=target["privileged_block_0_quat"])
    return world, lambda: world.reset(seed=seed, options=options)
