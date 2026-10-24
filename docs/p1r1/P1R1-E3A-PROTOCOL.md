# P1R1-E3A: do goals from an undemonstrated Cube controller change the Cube conclusions? (planned extension E3, part a)

Status: fixed on 24 October 2026, before any reference or pilot rollout on the confirmation starts and before any
episode of this study exists. It implements part (a) of extension E3 of `STAGE2-HYPOTHESES.md` and adds the details
that document leaves open, all fixed here. Code: `p1r1/cube_pusher.py` (controller), `p1r1/goalprop_cube.py`
(calibration, references, validation, manifest), `p1r1/runtime.py` and `p1r1/worker.py` (cohort `gpc`, rendered Cube
goals), `p1r1/analyze_e3a.py` (analysis).

## Question

On PushT, goals reached by controllers whose motion the demonstrations lack changed the conclusions: from familiar
goals to such goals at matched distance, diffusion's lead over CEM shrank (O1 fell) and ranking gained (O2 rose),
with a random controller (P1R1-GOALPROP) and with a purposeful scripted pusher (P1R1-GOALPROP-PUSH). Does the same
happen on Cube, from the familiar Cube goals to goals reached by a scripted controller that moves the cube to random
places, from the same starts and at matched distance?

## Why the controller pushes

The Cube demonstrations come from OGBench's pick-and-place oracle, which grasps the cube, lifts it and carries it to
a target drawn at random. A scripted controller that grasps the cube and carries it to random places would reproduce
the demonstrations' own motion. This controller moves the cube to random places without that motion: it never grasps
and pushes the cube along the table with the closed gripper. It plays the role the scripted pusher played on PushT,
purposeful but not the demonstrator's.

## Controller

`p1r1/cube_pusher.py`. At the start it draws a target for the cube's centre once, from the reference's seed: a
distance of 8 to 16 cm and a direction within 60 degrees either side of the line from the gripper through the cube,
redrawn until the target lies at least 3 cm inside the area where OGBench places cubes and the contact point (6 cm
behind the cube's centre as seen from the target) lies inside the arm's workspace; after 100 failed draws the
direction is drawn over the full circle (100 more draws), and after those the first draw is clipped into the area.
If the cube is held or above the table, the controller opens the gripper and rises until the cube rests on the table.
Then, with the gripper closed, it moves over the cube until it is wholly behind it, goes straight to the contact point
at the cube's centre height and pushes along the line through the cube's centre toward the target, and holds still
once the cube is within 1.5 cm of the target. Free moves follow the oracle's action convention (the commanded position
difference raised to a minimum norm of 0.4, times a gain of 5, clipped to [-1, 1]); pushes use the same gain without
the minimum norm and at most 0.6 per action component, aiming 10 cm ahead of the cube's centre. Actions are the
oracle's 5 numbers (gripper displacement x, y, z, yaw, gripper). Its only randomness is the target.

Calibration, before this protocol and on state statistics only: 200 starts drawn like the confirmation starts from
Cube episodes outside the confirmation cohort, 24 actions each, no model (`p1r1-outcomes/e3a-calibration.json`, from
`python -m p1r1.goalprop_cube calibrate`). The first version used the oracle's convention for every move, including
pushes, and descended 4.5 cm behind the cube: pushes struck the cube, which left the table in 74 of 200 runs, and in
some runs the gripper came down on the cube's edge. The second pushed slowly (at most 0.5, aiming 3 cm ahead),
descended 6 cm behind the cube and waited for a dropped cube to settle: no cube left the table, but the cube moved a
median 7.4 cm in 24 actions, short of the familiar goals' 8.7 cm on these starts. The fixed version, above, goes
straight to the contact point once it is behind the cube and pushes faster. With it, in the reference environment of
amendment 1, no cube leaves the table after the release; the cube moves a median 7.7 cm by 16 actions and 9.7 cm by
20; 86% of runs push it at least 2 cm toward the target by 16 actions and 97% by 20; and the goal-step rule below
picks k = 16 on these starts. In 79 of the 200 starts the cube is off the table, in the demonstrator's gripper, and
the controller drops it first. The push acts at the cube's centre height and sometimes tips the cube: of the 121 runs
that start with the cube on the table, 40 end the 24 actions tilted by more than 10 degrees, 7 of them turned onto
another face and most of the rest leaning on the gripper mid-push. Nothing about planners or outcomes entered the
calibration.

## References and cells

- For each of the 400 confirmation Cube starts, the clean start is the dataset state at its start row (joint
  positions and velocities, cube position and orientation), set as in the confirmation episodes; the pusher runs 24
  actions with the generator seeded by `derived("p1r1-e3a|reference|i|a")`, a = 0 first, and every state is recorded.
  An attempt is rejected only if a state is not finite, up to 10 attempts.
- Every reference is replayed from its start with its recorded actions in a fresh environment and must reproduce every
  recorded state exactly, and its first state must equal the initial state of the confirmation episode's own
  environment. A failure stops the study. References, pilot rollouts and the calibration use the reference
  environment of amendment 1; the episodes use the confirmation's.
- The goal step k is chosen before any model output, on the confirmation starts and state statistics only, by
  P1R1-GOALPROP's rule: one pilot rollout per start (seed `derived("p1r1-e3a|pilot|i")`), and k in
  {4, 8, 12, 16, 20, 24} whose median distance from the start in the success metric's space (the cube's position) is
  closest to the familiar goals' median, ties to the larger k.
- Goal images: in both cells the environment's render of the goal state, drawn by the renderer of the episodes' own
  observations (no target marker), so that the two cells differ only in the goal. On every start the start state
  rendered the same way must equal the episode's own start frame, or the episode stops.
- Cell F_r: the confirmation starts with the familiar goal (the dataset state 24 steps after the start; success when
  the cube is within 4 cm of that state's cube position, as in the confirmation), the confirmation cohort's random
  streams (seed key `p4`), three blocks (model seeds 6101 to 6103) and the five arms of P1R1-GOALPROP (`vp_k1`,
  `vp_k300`, `gauss_k300`, `gauss_tuned_k300`, `plain_cem`): 6,000 episodes, `results/p1r1-e3a/p4`.
- Cell P: the same starts with the pusher's state after k actions as the goal (cohort `gpc`; success when the cube is
  within 4 cm of the pusher's cube position at step k), everything else as in F_r: 6,000 episodes,
  `results/p1r1-e3a/gpc`. Every episode of P is checked against F_r for identical seeds and start.
- Build: `experiments/goalprop-cube/p1r1-e3a-20261024` (references, `BUILD.json`); manifest
  `manifests/p1r1-e3a/cube/gpc.tsv`.

## Analysis

`p1r1/analyze_e3a.py`, with P1R1-GOALPROP's estimator: blocks averaged within start, 100,000 bootstrap draws over
starts, seed 2026102002.

- Contrasts in every cell: O1 `vp_k300 - plain_cem`, O2 `vp_k300 - vp_k1`, O4 `vp_k300 - gauss_tuned_k300`,
  S `gauss_tuned_k300 - gauss_k300`.
- Primary family: the change of O1 and of O2 from F_r to P, paired by start, each tested one-sided in the predicted
  direction (O1 falls, O2 rises; p is the share of draws on the wrong side of zero, plus one, over the draws, plus
  one), Holm across the two at 0.05.
- Decision, as fixed in `STAGE2-HYPOTHESES.md`: supported if both changes hold after Holm; otherwise not supported,
  and the write-up reports which held.
- Descriptive: the changes of O4 and S; every arm's success in each cell and its change from F_r to P; the same
  changes on the starts whose goal is not met at the start in either cell (many familiar goals leave the cube where
  it is); F_r against the confirmation episodes with the dataset goal frames (cell F, `results/p1r1/p4`: same starts,
  seeds and streams) per arm and contrast, as a check of the rendered goal images; the build's state statistics.

Noted in advance, not a decision rule: in the confirmation every proposer arm succeeded in every familiar-goal Cube
episode and CEM in 67.7%, so O2 starts at zero and rises only if K = 1 falls below K = 300 on the pusher's goals. A
goal the pusher reaches can also be reached by picking the cube up and placing it, which the proposers have learned,
so the prediction can fail for that reason.

## Checks before any episode

The build passes (replay and initial states); a smoke run of one start per cell and seed completes, including the
start-frame check, and is set aside.

## Reporting

The write-up reports the result whatever it is, beside P1R1-GOALPROP-PUSH and E1.

## Hardware and compute

The build runs on one GPU of the `a6000` partition, because the initial-state check builds the confirmation
episodes' environment, which renders through EGL. Both cells run on the `a6000` partition (RTX 6000 Ada), so F_r and
P share a GPU model; the confirmation's cell F ran on RTX A5000, which enters only the descriptive check of the
rendered goal images. About 7 GPU-hours: plain CEM takes about 5 seconds per Cube episode and the other arms about 1.

## Amendment 1 (24 October 2026, before the build ran and before any reference)

The first build (Slurm job 320686) was cancelled while still queued, before it started. Running the calibration code
twice had given figures that differed in the third digit, and a check on 30 calibration starts showed why: a pusher
rollout was not a function of its start and actions alone. Repeated in the same environment, 9 of the 30 rollouts
ended in a different state. The native reset steps the simulation twice with random actions before the declared state
is set, and simulation data that setting positions and velocities does not overwrite, such as the contact solver's
warm start, carries into the rollout, where pushing, a contact-rich motion, amplifies the difference. The exact-replay
check above would have failed on valid references.

The reference environment (`p1r1/goalprop_cube.py`, `make_env`) now clears MuJoCo's simulation data
(`mj_resetData`) before it sets the declared state. With this change every rollout depends only on its start and
actions: the 30 rollouts were identical when repeated in the same environment, in a fresh one and in another process,
and two runs of the calibration gave identical files. The calibration figures above are those of the rerun with the
change (`p1r1-outcomes/e3a-calibration.json`); before it, 86.5% of runs (now 86%) pushed the cube at least 2 cm by
16 actions and the other figures were the same to the stated precision. The episodes keep the confirmation's
environment and its native reset, so Cube episodes, here as in the confirmation, are not exactly reproducible; this
affects cells F_r and P alike. The initial-state check compares joint positions and velocities, which the change does
not touch. Nothing else changed.

## Amendment 2 (24 October 2026, during cell F_r, before any analysis)

The start-frame check stopped one job of cell F_r (Slurm job 320769, task 51: block 6101, shard 3) at start 170,
after 220 starts of block 6101 had passed it; no episode of that start had run, because the check comes before the
first action. The same start rendered identically every time afterwards: alone (job 320780), in a replay of the job's
rendering pattern over its 50 starts with five environments per start (job 320784), and in a rerun of the job with the
planners, writing to the smoke directory and saving any mismatching frames (job 320786). The mismatch was therefore
transient, and the frames were not kept. The remaining jobs were held while this was checked. Stopped jobs are
resubmitted from the same snapshot; the worker resumes at the stopped start and reruns its episodes with their own
seeds, so no episode is selected on its outcome. Every stop and resubmission is recorded in
`p1r1-outcomes/e3a-records/`. Nothing else changed.

## Amendment 3 (25 October 2026, before any analysis, with all but 105 episodes of cell F_r run)

After amendment 2 the check stopped twelve more jobs, all in shards 5 and 6, and the job of block 6103's shard 5 in
cell F_r stopped four times in a row at start 279, so that shard could not finish under an exact check. A rerun of that
shard which saved the frames on a mismatch (job 321135, writing to the smoke directory) stopped at start 273: the goal
path's render of the start differed from the episode's own start frame in 3 of 50,176 pixels, each by one intensity
level of 255, and a second render through the goal path equalled the episode's frame exactly. The mismatches are
therefore rounding differences of the GPU renderer, and an exact check is stricter than its purpose, which is to show
that goal images and observations come from the same renderer and state; a wrong state, camera or colour, or a visible
target, would change thousands of pixels by far more. The check now stops an episode only if the frames differ by more
than two intensity levels or in more than 50 pixels (`spec.E3A_RENDER_TOLERANCE`), and every episode records the
difference it measured. The analysis accepts an episode that passed the exact check or, from this amendment on, the
tolerance, and reports how many did each (`p1r1/analyze_e3a.py`). The episodes already run passed the exact check and
are kept; the remaining shard resumes at its stopped start with the amended code. Every stop is listed in
`p1r1-outcomes/e3a-records/`. Nothing else changed.
