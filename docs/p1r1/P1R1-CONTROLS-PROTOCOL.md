# P1R1-CONTROLS: three controls on earlier readings

Status: fixed on 25 October 2026, before any coefficient, development episode, reference or confirmation episode of
these controls exists. Code: `p1r1/preproc_check.py` (C1); `p1r1/models.py` (`TemperedGMMSampler`),
`p1r1/calibrate_gmmcal.py`, `p1r1/analyze_gmmcal.py` (C2); `p1r1/goalprop_cube_arm.py`, `p1r1/analyze_cubearm.py`
(C3); `p1r1/spec.py`, `p1r1/runtime.py` and `p1r1/worker.py` (arms `gmmc_*` and `gmm_cal_k300`, cohort `gca`, the two
results roots). Each control tests a reading of an earlier result; every result is reported whatever its direction.
Unless stated otherwise the confirmation study's estimator applies: blocks averaged within start, equal task weights,
100,000 bootstrap draws over starts within task, seed 2026102002.

## C1. Action preprocessing fitted on training episodes only

The planner's action scaler follows the E11 recipe: one StandardScaler fitted on every non-missing row of the
dataset's action column, so it also uses rows of the episodes that are later evaluated (no outcome is involved). The
check fits, for each task, (a) the scaler exactly as `p1r1/runtime.py` does, which must reproduce the coefficients the
episodes recorded, and (b) the same scaler on the rows of training-partition (P1) episodes only. It reports both and
the largest absolute difference of any mean or scale coefficient divided by that coordinate's full-data scale.

Rule: if that largest relative difference is below 1% on every task, the check stops and the paper reports the
numbers. Otherwise the confirmation arms vp_k300, gauss_k300, gauss_tuned_k300 and plain_cem are rerun on the
confirmation cohort with the training-only scaler (block 6101), and their success and contrasts are compared with the
confirmation episodes of that block; that rerun gets its own amendment before it runs.

## C2. A calibrated mixture

H3 compared diffusion with the mixture sampled at unit temperature, while the Gaussian that matched diffusion was
sampled at temperature 0.25 with its mean among the candidates. C2 asks whether diffusion still leads a mixture
calibrated the same way.

Sampler (`TemperedGMMSampler`): the component is drawn from the mixture weights exactly as before; within it the
sample is the component mean plus tau times its standard deviation times standard normal noise. With means included,
the M component means, ordered by mixture weight, replace the first M of the K candidates. At tau = 1 without means it
reproduces the unit-temperature mixture's draw.

Calibration, on development data only (the P2 development cohort, 100 starts per task, block 6101, as for the
Gaussian): eight settings, M in {4, 8} (the two trained checkpoints the confirmation study chose between) and tau in
{0.25, 0.5, 0.75, 1.0}, means included, K = 300 (arms `gmmc_m{M}_t{100 tau}_k300`, 2,400 episodes). Rule, as for the
Gaussian, with the development objective in place of validation likelihood: the setting with the best development
equal-task success among those whose largest per-call clipped fraction stays below 0.25 on every task; ties go to the
larger tau, then to M = 8. `p1r1/calibrate_gmmcal.py` writes `p1r1/GMMCAL-CALIBRATION.json`, which is committed
before any confirmation episode of the calibrated mixture exists.

Confirmation run: the selected setting (arm `gmm_cal_k300`) and diffusion (vp_k300, rerun in the same jobs so the two
are paired on the same GPU) on the confirmation cohort, 400 starts per task, the three trained instances and the
confirmation streams: 7,200 episodes into `results/p1r1-gmmcal`. The vp_k300 rerun must reproduce at least 99% of its
confirmation outcomes; otherwise the cause is found before any analysis.

Primary: H3c, diffusion (the rerun) minus the calibrated mixture, read with the confirmation rule: superior if the
one-sided bootstrap p is below 0.05; otherwise practically equivalent if the 90% interval lies inside (-2, +2) points;
otherwise inconclusive. Prediction, by analogy with the Gaussian: calibration raises the mixture, and diffusion is no
longer superior. Descriptive: the calibrated mixture against the unit-temperature mixture and against the tuned
Gaussian (their confirmation episodes), per task and equal-task; clipping per arm, task and instance.

Write-up rule: if H3c is not superior, the paper states that a calibrated mixture, like a calibrated Gaussian, is not
beaten by diffusion on familiar goals, and reports H3 as a comparison with the unit-temperature mixture. If H3c is
superior, the paper reports that diffusion's lead over the mixture survives calibration.

## C3. The arm in Cube goal images

From the familiar Cube goals (cell F_r of P1R1-E3A) to the scripted pusher's goals (cell P), diffusion's lead over CEM
fell by 39.1 points and ranking's value rose by 11.7. Cube success counts only the cube's position (within 4 cm), but
every planner scores the whole goal image, and the pusher ends with the arm low behind the cube and the gripper
closed, a pose the demonstrator does not end in. So the change could come from where the cube is or from the arm the
goal image shows.

Cell A (cohort `gca`): for each confirmation Cube start, a goal state with every robot joint of the familiar goal (the
dataset state 24 steps after the start, as in F_r) and the cube's free joint of P's goal state (position and
orientation); the cube's velocity is zero and is not rendered. Its success target is P's cube position, so A and P
differ only in the arm and gripper shown in the goal image. `p1r1/goalprop_cube_arm.py` builds it: it reads the
P1R1-E3A references and manifest and the dataset's familiar goal rows, checks that the composite's cube pose equals
P's and its robot joints equal the familiar goal's, writes one reference per start and the `gca` manifest, and makes
them read-only. No planner, proposer or world model is loaded.

Episodes: the five arms of P1R1-E3A, the three trained instances, the confirmation streams (seed cohort p4, so A pairs
start by start with F_r and P), the environment's render of the goal state with P1R1-E3A's start-frame check, on the
same partition as F_r and P: 6,000 episodes into `results/p1r1-cubearm`.

Primary: the change of O1 (diffusion minus CEM) and of O2 (ranking) from P to A, paired by start, one-sided in the
direction the arm reading predicts (O1 rises, O2 falls), Holm across the two. Readings: "the goal image's arm carries
the change" if both hold, "in part" if one holds, "not supported" otherwise, in which case the Cube change is
attributed to where the cube is placed. No direction is predicted; the tests point the way that would change the
paper's account. Descriptive: the share of each contrast's F_r-to-P change that A recovers, (A - P) / (F_r - P), with
a bootstrap interval; every arm's success in A; the changes on the starts whose goal is not met at the start in any of
the three cells.

## Cost

C1 runs on CPU. C2: about 9,600 episodes of fast arms, roughly 3 GPU-hours. C3: 6,000 episodes, roughly 4 GPU-hours.
