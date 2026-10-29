# P1R1-E8: do the Cube results hold with the simulator state cleared at reset? (planned extension E8)

Status: fixed on 29 October 2026, before any episode of this study exists. It implements extension E8 of
`STAGE2-HYPOTHESES.md` (fixed 25 October 2026), run before the Stage 1 submission instead of after it, and adds the
details that document leaves open, all fixed here. Code: `p1r1/cube_cleared.py` (environment), `p1r1/runtime.py` and
`p1r1/worker.py` (`--cube-reset cleared`), `p1r1/slurm/episodes.sbatch` (`CUBE_RESET`), `p1r1/analyze_e8.py`
(analysis).

## Question

Every Cube episode so far (the confirmation cohort, P1R1-E3A, P1R1-CONTROLS C3) sets the recorded state right after the
native reset of `dtv_success_cost_r4.native.environment`. That reset runs two random settling steps, and the MuJoCo
solver's warm start and the actuator controls they leave carry into the episode. The reference builders clear them first
(`mujoco.mj_resetData`, P1R1-E3A amendment 1), so a reference rollout depends only on the declared state and the actions.
If the carried-over state affected the episodes, the Cube changes from familiar goals to the scripted pusher's goals could
depend on it. Do the changes of O1 and O2 from cell F_r to cell P hold when every episode clears the simulation data
before the recorded state is applied?

## Design

- Environment: `p1r1/cube_cleared.py`, the episode environment of every earlier Cube episode with
  `mujoco.mj_resetData(model, data)` called before the recorded state is set, as in `p1r1/goalprop_cube.py`; the wrapper,
  image size, episode limit, observation type and termination at the goal are unchanged. The goal-render path uses the
  same environment, and the start-frame check of P1R1-E3A (amendment 3 tolerance) compares its render of the start state
  with the episode's own start frame. The exact-initialization check (recorded qpos and qvel to 1e-12) is unchanged.
- Cells: P1R1-E3A's F_r (cohort `p4`, the familiar goals as the environment's render of the goal state) and P (cohort
  `gpc`, the cube pusher's state after k = 20 actions), the 400 confirmation Cube starts, the five arms (`vp_k1`,
  `vp_k300`, `gauss_k300`, `gauss_tuned_k300`, `plain_cem`), blocks 6101 to 6103 and the confirmation streams:
  2 x 5 x 3 x 400 = 12,000 episodes into `results/p1r1-e8`. Every episode records `cube_reset: cleared`.
- Hardware: the `a6000` partition (RTX 6000 Ada), as P1R1-E3A, so the comparison with the native reset is on the same GPU
  model.
- Smoke, before the full arrays (which depend on it): array index 48 (Cube, block 6101, shard 0) with one start, cells F_r
  and P, into `results/p1r1-e8-smoke`. It must run, record the cleared reset, pass the initialization and start-frame
  checks, and write one episode per arm and cell. Its outcomes are not analysed.

## Prediction and decision

As fixed in `STAGE2-HYPOTHESES.md`: the changes of O1 (diffusion at K = 300 minus CEM) and O2 (diffusion at K = 300 minus
K = 1) from F_r to P keep their direction and significance. Decision: P1R1-E3A's rule on the rerun cells. Each change,
paired by start, is tested one-sided in the predicted direction (O1 falls, O2 rises), Holm across the two at 0.05, with
the confirmation estimator (blocks averaged within start, 100,000 bootstrap draws over starts, seed 2026102002).
Supported if both hold; not supported otherwise.

## Descriptive

The changes of O4 and S from F_r to P; P1R1-E3A's native-reset changes beside them; for each cell, arm and contrast, the
cleared reset minus the native reset of the same start and block, with the number of identical episode outcomes; the
start-frame check counts; the fraction of starts already successful at the start.

## Reading

Supported: the Cube result does not depend on the carried-over solver state, and the papers say so. Not supported: the
Cube result of P1R1-E3A is reported as depending on the reset, and the papers' Cube statements are revised to the
cleared-reset values. Either way all results are reported.

## Analysis

`python -m p1r1.analyze_e8 --output <file>` (defaults: `--root results/p1r1-e8`, `--native-root results/p1r1-e3a`,
`--build experiments/goalprop-cube/p1r1-e3a-20261024/BUILD.json`). The analysis was run on synthetic episode files with
the real record layout before this protocol was committed; no study data entered it.
