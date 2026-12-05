# Stage 2 hypotheses

Status: fixed on 22 October 2026, before any data of these extensions exists. Each extension gets
its own protocol and analysis code, committed before its episodes run, that implements the design,
prediction and decision rule below without changing them. Unless stated otherwise every test uses
the estimator of the confirmation analysis (blocks averaged within start, 100,000 bootstrap draws
over starts, seed 2026102002), the corrected PushT renderer (P1R1-OUTLINE), and the readings of the
unfamiliar-goal study: "positive" or "negative" if significant after Holm correction within the
extension's family, "practically equivalent" if the 90% interval lies inside (-2, +2) points,
otherwise "inconclusive". Contrasts are named as in the confirmation analysis: O1 diffusion (K = 300) minus CEM,
O2 diffusion at K = 300 minus K = 1 (ranking), O4 diffusion minus the tuned Gaussian, S the tuned
Gaussian minus the unit-temperature Gaussian (sharpening).

Every extension is reported whatever its result; a result against a prediction is reported in the
main text with the claim it bears on.

## E1. A second frozen world model

- Design: DINO-WM (its released PushT checkpoint, frozen) in place of LeWorldModel, with its own
  goal cost; the five arms of the goal-property study (diffusion at K = 1 and 300, the Gaussian at
  unit temperature and tuned, CEM), proposers retrained on DINO-WM's features with the confirmation study's
  recipes, three trained instances; the 400 confirmation PushT starts with familiar goals (cell F)
  and with the random controller's goals at matched distance (cell M16), as in the goal-property
  study.
- Prediction: the motion step (F to M16) changes the four contrasts in the same directions as with
  LeWorldModel: O1 and S down, O2 and O4 up.
- Decision: two-sided tests of the four changes, Holm across four. Supported if all four are
  significant in the predicted direction; partly supported if at least one is and none is
  significant in the opposite direction; not supported otherwise, in which case the write-up
  attributes the PushT changes to LeWorldModel rather than to the goals.
- Status (22 October 2026): protocol `P1R1-E1-PROTOCOL.md` fixed before any DINO feature cache,
  proposer or episode; running.

## E2. Diffusion guidance as a temperature

- Design: diffusion with guidance weight w in {0.5, 1.5 (the confirmation study's), 3} and the Gaussian at
  temperature tau in {1, 0.25 (the confirmation study's), 0.1}, all at K = 300, on familiar PushT and Reacher
  goals and on cell M16 of PushT; three trained instances.
- Prediction: guidance behaves like a lower temperature. Raising sharpness from w = 0.5 to 1.5 and
  from tau = 1 to 0.25 raises equal-task success on familiar goals for both families, and lowers
  success on M16 goals for both families.
- Decision: four one-sided tests (familiar and M16 goals, each family), Holm across four. Supported
  if all four hold; partly supported if the two familiar-goal tests or the two M16 tests hold;
  otherwise not supported, and the write-up drops its reading of guidance as a temperature.
- Status (22 October 2026): run under `P1R1-E2-PROTOCOL.md`
  (14,400 new episodes; `p1r1-outcomes/e2-analysis.json`). Not supported: T2 and T4 hold
  (sharpening the Gaussian adds 3.5 points on familiar goals and costs 10.8 on M16 goals), T1 does
  not (raising w from 0.5 to 1.5 adds 1.3 points on familiar goals, one-sided p = 0.066), and T3
  fails in the opposite direction (raising w adds 13.0 points on M16 goals). The write-up drops the
  reading of guidance as a temperature and reports the result.

## E3. Further goal sources and trained instances

- Design: (a) Cube goals from a scripted controller that moves the cube to random places, from the
  confirmation Cube starts at matched distance, against the familiar Cube goals, same five arms;
  (b) two more trained instances per method (five in total) on the confirmation cohort, with
  intervals that resample instances as well as starts.
- Predictions: (a) on Cube, O1 falls and O2 rises from familiar to scripted goals, as on PushT;
  (b) the readings of H1 to H4 do not change.
- Decision: (a) two one-sided paired tests, Holm across two; supported if both hold. (b) H1 to H4
  read with the confirmation study's rule on the five instances; supported if all four readings equal the
  three-instance readings.
- Status (24 October 2026), part (b): run under `P1R1-E3B-PROTOCOL.md` (two more trained instances of each
  proposer, 12,000 new episodes; `p1r1-outcomes/e3b-analysis.json`). Supported: on five instances, with intervals
  that resample instances as well as starts, all four readings equal the three-instance ones. Diffusion leads the
  unit-temperature Gaussian by 2.8 points, the mixture by 2.2 and its own K = 1 by 2.5 (all superior), and trails
  the tuned Gaussian by 1.1 (inconclusive).
- Status (25 October 2026), part (a): run under `P1R1-E3A-PROTOCOL.md` with a scripted pusher that never grasps
  (12,000 episodes; `p1r1-outcomes/e3a-analysis.json`). Supported: from the familiar Cube goals to the pusher's
  goals at matched distance (k = 20), diffusion's lead over CEM falls by 39.1 points, from +31.9 to -7.2, and the
  value of ranking rises by 11.7, from 0 (one-sided p < 0.001 each). Every learned proposer loses 51 to 66 points
  and CEM 15.6, so on these goals CEM is ahead of every learned proposer (52.5% against 33.7 to 48.4%);
  sharpening the Gaussian costs 3.0 points, and diffusion and the tuned Gaussian stay level.

## E4. PRISM's prior-guided MPPI

- Design: PRISM's planner (a Gaussian prior from the frozen encoder fused with MPPI) on the tasks
  where its prior head passes the training-validity criterion, on the confirmation starts, against
  the tuned Gaussian ranked once.
- Prediction: PRISM's planner does not beat the tuned Gaussian ranked once, and takes longer per
  decision.
- Decision: supported if the upper end of the one-sided 95% interval of PRISM minus the tuned
  Gaussian is below +2 points; refuted if PRISM is superior by the confirmation study's one-sided rule.
- Status (24 October 2026): run under `P1R1-E4-PROTOCOL.md` on PushT and Cube, where E12's prior heads pass
  the training-validity criterion (9,600 episodes; `p1r1-outcomes/e4-analysis.json`). Supported: with the primary
  prior, PRISM's planner trails the tuned Gaussian ranked once by 4.8 points (95% interval -6.5 to -3.3; PushT -7.5,
  Cube -2.2) and takes about twelve times longer per decision (1.67 against 0.14 seconds). The prior adds 37.3
  points over the same MPPI without it; with the published end-frame prior the planner trails the tuned Gaussian
  by 14.0.

## E5. A real robot

- Design: PushT on a real arm (a 3D-printed T, a pusher on the end effector moving in a plane, an
  overhead camera, a tag on the T to score success with thresholds scaled from the simulation);
  a LeWorldModel-style world model and the proposers trained on 3 to 6 hours of teleoperated
  pushing; 100 to 150 starts taken from held-out demonstrations; at each start the demonstration's
  frame 24 steps later (familiar goal) and the state reached by the random controller after k steps
  from the same start, k matched in distance (controller goal); four methods (diffusion at K = 1
  and 300, the tuned Gaussian, CEM), one trained instance, every start-goal pair run once per
  method.
- Prediction: from familiar to controller goals, ranking gains (O2 up) and diffusion's lead over
  CEM shrinks (O1 down), the two largest simulation effects.
- Decision: two one-sided paired tests, Holm across two. Supported if both hold; partly supported
  if one does; otherwise not supported. With 100 starts the 95% interval of a change is about
  plus or minus 15 points, so the test is powered for changes of the simulated size (O2 +21, O1
  -16 points) and not for smaller ones.
- Status (25 October 2026): withdrawn from the Stage 2 plan before any data; left as future work.

## E6. Proposers trained with undemonstrated motions

- Design: diffusion and the Gaussian retrained with the confirmation study's recipes and seeds
  (6101 to 6103) on PushT windows from the demonstrations plus, from the recorded start of every
  training-partition episode, one 50-action rollout of the P1R1-OOD controller (the block-near
  random controller of the goal-property study) in the clean-initialized environment, rendered
  with the corrected renderer and encoded by the frozen LeWorldModel encoder. Windows (a start
  frame, the frame 24 steps later and the 25 actions between) are drawn from both sources as from
  the demonstrations alone. The world model and its cost are unchanged. The five arms of the
  goal-property study (CEM unchanged) on the 400 confirmation PushT starts, with familiar goals
  (cell F) and with the scripted pusher's goals after 20 actions (cell P of P1R1-GOALPROP-PUSH),
  so the added motions come from a different controller than the test goals.
- Prediction: the familiar-to-pusher change in O1 (-12.5 points with the original proposers)
  shrinks, and diffusion's familiar-goal success at K = 300 stays within 2 points of the original
  proposers'.
- Decision: one-sided paired test, by start, of the F-to-P change in O1 with the retrained
  proposers minus the same change with the original proposers (P1R1-OUTLINE-GOALPROP cell F,
  P1R1-GOALPROP-PUSH cell P). Supported if it is positive at the 5% level and the 90% interval of
  diffusion's familiar-goal change at K = 300 (retrained minus original) lies above -2 points;
  supported at a familiar-goal cost if only the first holds; not supported otherwise, in which case
  the write-up attributes the changes to the frozen world model's ranking rather than to the
  proposers' training data. The same comparison for O2, O4 and S is descriptive.
- Status (25 October 2026): fixed before any rollout, retrained proposer or episode of this
  extension; proposed for Stage 2.
- Amendment 1 (25 October 2026, before any data of this extension): two additions and a corrected
  reading.
  (i) Availability and selection. At the first decision of every episode of the original and the
  retrained diffusion and Gaussian proposers in cells F and P, each of the K = 300 candidates is
  executed open-loop in the simulator from that decision's state for its 25 actions; a candidate is
  useful if the success condition holds at any of those steps. Reported per cell and proposer: the
  fraction of decisions whose bank holds a useful candidate (availability), the fraction whose
  world-model-selected candidate is useful (selection), and the same for the candidate a simulator
  oracle would select. These are one-decision quantities and are read beside episode success, not
  in place of it.
  (ii) A data control. A third retraining adds the same number of windows from demonstration
  episodes of the reserved partition P3 (no cell of this extension evaluates them) instead of
  controller rollouts, with the larger of the two additions subsampled to the smaller, so the two
  retrainings add the same amount of data and differ in its kind.
  (iii) Reading. The decision rule above stands, but a result against the prediction no longer
  attributes the changes to the world model's ranking by itself; it is read with (i). If retraining
  raises availability in cell P but not selection, ranking limits the gain; if it does not raise
  availability, the augmentation did not supply the missing candidates and the ranking explanation
  stays untested. If the data control moves the contrasts as much as the controller augmentation,
  the effect is attributed to the amount of data, not its kind.
- Amendment 2 (29 October 2026, before any data of this extension): the diagnostic of amendment 1 (i) runs now for
  the original proposers, before the Stage 1 submission, under `P1R1-E6D-PROTOCOL.md` (diffusion, the tuned Gaussian and
  the unit-temperature Gaussian at K = 300, cells F and P). The retrained proposers, the data control and the decision
  rule above stay in Stage 2 unchanged.
- Status (30 October 2026, result of amendment 2): run under `P1R1-E6D-PROTOCOL.md` (7,200 first-decision banks, 2.16
  million candidate rollouts; `p1r1-outcomes/e6d-analysis.json`). From F to P, the chance that one sample is useful falls
  from 84.6 to 42.1% for diffusion, from 85.2 to 39.2% for the tuned Gaussian and from 74.8 to 23.7% for the
  unit-temperature Gaussian. With 300 samples the bank still holds a useful candidate in 86.3% of P decisions for
  diffusion (97.5% in F), 68.9% for the tuned Gaussian (94.6%) and 91.3% for the unit-temperature Gaussian (98.4%), and
  the world model selects a useful one in 73.7% (90.3%), 73.5% (92.2%) and 61.5% (83.2%) of the banks that hold one.
  Availability and selection both fall; sharpening the Gaussian costs availability on the pusher's goals. The executed
  candidate matched its episode's first 25 actions in all 7,200 banks, and the closed-loop episodes reproduced the
  goal-property studies' episodes in 7,195 of 7,200.
- Amendment 3 (31 October 2026, before any data of this extension): a secondary prediction on the model class, fixed
  now so that either result counts. The design, the decision rule above and amendments 1 and 2 are unchanged; no arm or
  episode is added.
  (i) Prediction: with the controller-augmented retraining, diffusion turns the added behavior into a larger gain on the
  pusher's goals than either Gaussian does. Rationale: an expressive proposer can keep the random controller's motions
  as a separate mode beside the demonstrator's, while a Gaussian can only widen or move its single mode.
  (ii) Quantity: for G each of the unit-temperature and the tuned Gaussian, on cell P at K = 300,
  D_G = (diffusion retrained - diffusion original) - (G retrained - G original), paired by start; the original
  proposers' episodes are P1R1-GOALPROP-PUSH cell P, as in the decision rule above. Every arm keeps the confirmation
  study's inference settings before and after retraining (guidance weight 1.5; temperatures 1 and 0.25, the latter with
  the mean as a candidate) and the retrained proposers are not recalibrated, so D_G isolates the effect of the training
  data; the unit-temperature comparison involves no tuned setting, so the result cannot rest on a mis-set temperature.
  (iii) Test: each D_G one-sided (positive) with the confirmation estimator, Holm across the two at 0.05. Readings as in
  the confirmation study: "superior" after Holm; otherwise "practically equivalent" if the 90% interval lies inside
  (-2, +2) points; otherwise "inconclusive"; "reversed" is flagged when the 95% interval lies entirely below zero. This
  family is separate from the decision rule above, which is not adjusted for it.
  (iv) Decision: supported if both D_G are superior and diffusion's familiar-goal condition of the decision rule above
  holds (the 90% interval of its familiar-goal change above -2 points); supported at a familiar-goal cost if both are
  superior but that condition fails; partly supported if one D_G is superior; not supported otherwise.
  (v) Data control: D_G is computed and tested in the same way for the data-control retraining of amendment 1 (ii).
  Diffusion's larger gain is attributed to the kind of added data only if, for each G whose D_G is superior, the data
  control's D_G is smaller (point estimates) and not itself superior; otherwise the write-up attributes it at least in
  part to the amount of added data.
  (vi) Reading: supported means the model class matters once the training data contains the behavior the goals need,
  reported as a qualification of the earlier finding that calibration matters more than the model class. Not supported means the
  expressive model does not turn the added behavior into a larger gain, consistent with the confirmation study, and is
  reported as such. The availability and selection diagnostic of amendment 1 (i) is read beside it, to show whether a
  gain comes from proposals holding more successes or from the world model choosing them.
- Status (5 December 2026, result of E6, amendments 1 and 3): run under `p1r1/e6_build.py`, `p1r1/e6_train.py`,
  `p1r1/ext_worker.py`, `p1r1/e6_candidates.py` and `p1r1/analyze_ext.py` (12 retrained proposers across seeds
  6101 to 6103, matched 1,363,262 training windows adding 179,748 P1-train controller-rollout windows or 179,748 P3
  demonstration windows, 19,200 closed-loop episodes and 14,400 first-decision banks across cells F and P;
  `p1r1-outcomes/e6-merge-manifest.json`, `p1r1-outcomes/e6-analysis.json`). Primary E6 rule supported: with controller
  rollouts added, the F-to-P change in O1 shrinks by +3.17 points (95% CI +0.42 to +6.00, one-sided p = 0.011; P20
  diffusion K = 300 rises +2.92 from 79.92% to 82.83%, within -1.58 of CEM 84.42%; K = 1 rises +5.42 from 56.58% to
  62.00%) while familiar PushT-F diffusion stays at 94.00% (-0.25, 90% CI -1.42 to +0.92, above -2). The equal-size P3
  demonstration control yields -0.33 points of O1 shift recovery (95% CI -2.83 to +2.17, p = 0.82; direct data-kind
  difference +3.50, 95% CI +0.67 to +6.33, p = 0.015), attributing recovery to the kind of added motion rather than
  training volume; recovery remains partial (+3.17 of -12.50, leaving -9.33). Amendment 3 partly supported: on P20
  with controller rollouts, diffusion gains +9.67 points more than the unit-temperature Gaussian (95% CI +5.83 to
  +13.50, Holm one-sided p < 1e-4; untuned Gaussian drops -6.75 from 74.50% to 67.75%, whereas the P3 demo control
  gives -2.17), while the tuned Gaussian rises +6.75 from 65.58% to 72.33% (flipping sharpening S on P20 from -8.92 to
  +4.58; D_tuned = -3.83, 95% CI -7.67 to +0.08, not superior, still 10.50 points below diffusion). Amendment 1 (i)
  first-decision banks on P20 confirm the mechanism: controller rollouts raise diffusion's random-bank hit rate R from
  41.3% to 46.6%, oracle availability A from 86.3% to 92.7% and selected S from 63.7% to 67.4% (vs. flat A = 86.8%
  under extra demos), whereas untuned Gaussian's A rises from 91.3% to 95.3% while R drops from 24.3% to 20.7%,
  headroom A - S expands from 35.2 to 44.6 points and S falls from 56.2% to 50.7%; tuned Gaussian's A rises from 68.9%
  to 80.7% and S from 50.7% to 54.9%.

## E7. Refinement that executes the best candidate

- Design: the refinement study's three refined arms (diffusion, the tuned Gaussian and the mixture:
  the ranked-once first-round bank, then 29 rounds of the released CEM update) on the confirmation
  cohort and on the unfamiliar PushT references, executing (a) the best final-round candidate by
  predicted cost and (b) the best candidate of any round, instead of the final elite mean. Every
  arm records the predicted cost and the simulator outcome of the plan it executes.
- Prediction: on familiar goals, refinement with either rule is not better than ranking once for
  diffusion and the tuned Gaussian.
- Decision: refined minus ranked-once for diffusion and the tuned Gaussian under each rule, read
  with the confirmation rule, Holm across the four; supported if none is superior. The tuned
  Gaussian's refinement gain on unfamiliar goals (+5.9 points with the elite mean) is reported for
  each rule.
- Status (25 October 2026): proposed for Stage 2.
- Status (29 October 2026): run before the Stage 1 submission under `P1R1-E7-PROTOCOL.md`, fixed before any of its episodes. Its PushT episodes use the corrected renderer, as the header above fixes, and the elite-mean arms of diffusion and the tuned Gaussian and the ranked-once comparators are rerun in the same jobs.
- Status (31 October 2026, result): run under `P1R1-E7-PROTOCOL.md` (52,800 episodes; `p1r1-outcomes/e7-analysis.json`).
  Supported: on familiar goals no refined rule beats ranking once. Executing the best final-round candidate changes
  equal-task success by -0.8 points for diffusion (95% CI -1.9 to +0.4) and -0.5 for the tuned Gaussian (-1.5 to +0.5),
  both practically equivalent; executing the best candidate of any round changes them by -1.2 (-2.3 to -0.1;
  inconclusive, flagged worse) and -0.4 (-1.4 to +0.6; practically equivalent). The three execution rules differ by less
  than 1 point. On PushT every rule lowers diffusion's success by 3 to 4 points while the executed plan's predicted cost
  is about half that of the ranked-once plan (median reduction 50%). On the unfamiliar PushT goals refinement raises the
  tuned Gaussian by 8.5 to 9.8 points with every rule and diffusion by 1.5 to 1.8 (not significant). In 5 of 7,200
  familiar-goal first decisions a proposer's refined arms did not see bitwise identical populations (largest cost
  difference 4.4e-5, GPU rounding).

## E8. Cube with the simulator state cleared at reset

- Design: P1R1-E3A's cells F_r and P rerun with each episode's environment cleared (MuJoCo's
  mj_resetData) before the recorded state is applied, as the reference builder does, so no solver
  state from the native reset's settling steps carries into the episode; the five arms, the three
  trained instances, the confirmation streams. Cell F_r covers the familiar Cube goals.
- Prediction: the changes of O1 and O2 from F_r to P keep their direction and significance.
- Decision: P1R1-E3A's rule on the rerun cells; supported if both changes hold. Descriptive: every
  arm's success with the cleared reset against the native reset, and the agreement of episode
  outcomes between the two.
- Status (25 October 2026): proposed for Stage 2.
- Status (29 October 2026): run before the Stage 1 submission under `P1R1-E8-PROTOCOL.md`, fixed before any of its episodes.
- Status (29 October 2026, result): run under `P1R1-E8-PROTOCOL.md` (12,000 episodes; `p1r1-outcomes/e8-analysis.json`).
  Supported: with the simulation data cleared at reset, all 12,000 episodes end as they did with the native reset (1,200
  of 1,200 for every arm in both cells), so every success rate and contrast equals P1R1-E3A's. From F_r to P, O1 falls
  by 39.1 points (95% CI -44.9 to -33.3) and O2 rises by 11.7 (9.2 to 14.3), one-sided p < 0.001 each.

## E9. A fourth task: TwoRoom navigation

- Design: TwoRoom from the LeWorldModel release, with its pretrained world model and dataset: a point agent steered by
  2D velocity commands in two rooms joined by a door, successful within 16 pixels of the target; the expert drives
  straight to the target, through the door first when the target is in the other room. Episodes split by identifier
  hash as for the other tasks; diffusion and the Gaussian trained with the confirmation study's recipes and seeds (6101
  to 6103); the tuned Gaussian's temperature set on development data by the confirmation study's rule. Cells, on 400
  starts from a reserved partition: F, the familiar goals (the recorded state 24 steps after the start), and W, the
  state of a random walker after k actions from the same start (a uniformly random direction at the agent's speed,
  redrawn every five actions), with k chosen beforehand on state statistics of starts outside the cohort so that W's
  median start-goal distance matches F's; both with the environment's render of the goal state as the goal image. The
  five arms of the goal-property study, three blocks, the confirmation streams.
- Prediction, from the working account of the papers: the demonstrations move the agent straight toward targets and
  doors in every direction, so reaching a walker's position from its start calls for no behavior the demonstrations
  lack, and the changes seen on PushT and Cube do not appear: O1 and O2 change little from F to W.
- Decision: the changes of O1 and O2 from F to W, paired by start. Supported if neither moves significantly in the
  PushT direction (O1 falls, O2 rises; one-sided, Holm across the two at 0.05) and the 90% interval of each change lies
  inside (-5, +5) points (about a third of the smallest PushT controller-step change); contradicted if either moves
  significantly in the PushT direction; inconclusive otherwise. A contradiction is reported as evidence that the goal
  states, not missing behavior, carry the changes. The changes of O4 and S are descriptive.
- Status (29 October 2026): proposed for Stage 2, fixed before any TwoRoom model, reference or episode of this
  extension exists.

## E10. Goals from AnyGoal's goal-shifted test sets

- Design: the start and goal pairs of AnyGoal's StackT, PushT Antigoal and CubeDiagonal test sets (Nam et al., arXiv
  2610.26844; concurrent work), one start per episode with the goal 24 steps later, the goal image the environment's
  render of the goal state; the five arms of the goal-property study, the three trained instances; compared with the
  familiar cells of the same task and settings (P1R1-OUTLINE-GOALPROP's cell F on PushT, P1R1-E3A's cell F_r on Cube).
- Prediction, from the working account: these goals call for behavior the demonstrations lack, so from the familiar cell
  to each AnyGoal cell O1 falls and O2 rises.
- Decision: the six changes, one-sided, the cells' starts resampled independently, Holm across six. Supported if all
  six hold; partly supported if at least one holds and none moves significantly the other way; not supported otherwise.
- Status (1 November 2026): run before the Stage 1 submission under `P1R1-E10-PROTOCOL.md`, fixed before any reference
  or episode of this extension.
- Status (1 November 2026, result): run under `P1R1-E10-PROTOCOL.md` (17,880 episodes; `p1r1-outcomes/e10-analysis.json`).
  Partly supported: four of the six changes hold and none moves the other way. On both PushT sets the familiar-goal
  conclusions change as on the project's own unfamiliar goals. From the familiar cell to StackT and to Antigoal, O1 falls
  by 11.3 and 10.7 points (to -3.3 and -2.7) and O2 rises by 16.4 and 13.3 (to +19.4 and +16.3); descriptively, O4
  rises by 18.0 and 20.7 and S falls by 8.1 and 8.3. On CubeDiagonal neither changes (O1 -1.5, 95% CI -7.3 to +4.3; O2
  +0.2): every learned proposer still succeeds in 98 to 99% of episodes. The CEM arm's success on StackT and Antigoal
  (46.7 and 52.7%) is close to AnyGoal's published LeWorldModel CEM results (46.0 and 56.7%).

## E11. The mixture and guidance 1.0 on unfamiliar goals

- Design: the untuned mixture (M = 8, unit temperature), the mixture as P1R1-CONTROLS C2 calibrated it and diffusion at
  guidance 1.0, on the cells of the earlier studies (familiar and six unfamiliar PushT goal sets with the corrected
  renderer; Cube F_r, P and A; familiar and unfamiliar Reacher), each with its cell's cohort, goal image and renderer, so
  that the new arms pair start by start with the arms already run there.
- Prediction: calibrating the mixture on familiar goals lowers its success on unfamiliar PushT goals, as lowering the
  temperature does for the Gaussian. If guidance acts like a temperature, raising it from 1.0 to 1.5 lowers success on
  unfamiliar PushT goals and raises it on familiar Reacher goals. No direction for diffusion against the mixtures.
- Decision: five two-sided tests, Holm across five, the PushT contrasts pooled over the six unfamiliar sets: diffusion
  minus each mixture, the calibrated minus the untuned mixture, and guidance 1.5 minus 1.0 (pooled PushT and familiar
  Reacher). The readings decide what the write-up may say about the model class, the mixture's calibration and guidance
  (`P1R1-E11-PROTOCOL.md`).
- Status (26 November 2026): run before the Stage 1 submission under `P1R1-E11-PROTOCOL.md`, fixed before any episode of
  this extension.
- Status (26 November 2026, result): run under `P1R1-E11-PROTOCOL.md` (40,728 episodes; `p1r1-outcomes/e11-analysis.json`).
  The calibration prediction is supported and the guidance reading is inconclusive. Pooled over the six unfamiliar PushT
  sets, diffusion leads the untuned mixture by 5.87 points (95% CI 4.59 to 7.13) and the calibrated mixture by 8.84
  (7.53 to 10.15), both positive after Holm. Per set, its lead is significant on four of the six sets against the
  untuned mixture (M24 and P20 inconclusive) and on all six against the calibrated one. Calibration changes the
  mixture's success by -2.97 points (-4.18 to -1.76), negative as predicted. Raising guidance from 1.0 to 1.5 changes
  success by +0.77 on the unfamiliar PushT sets (90% CI -0.10 to +1.63, practically equivalent) and by -0.33 on familiar
  Reacher goals (95% CI -2.83 to +2.17, inconclusive). On M16, P1R1-E2's gain from guidance 0.5 to 1.5 lies almost all
  below 1.0 (55.1, 66.9 and 68.1% at 0.5, 1.0 and 1.5). Descriptively, the untuned mixture is the best learned proposer
  on Cube P and A (50.3 and 27.9%, diffusion 45.3 and 16.4%), and tuning lowers both simple proposers' success there.
