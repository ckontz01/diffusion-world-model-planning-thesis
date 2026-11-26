# P1R1-E11: the mixture and guidance 1.0 on unfamiliar goals (extension E11)

Status: fixed on 26 November 2026, before any episode of this study exists. This is extension E11 of
`STAGE2-HYPOTHESES.md`; it is unrelated to the historical E11 cohort of the earlier campaign. Code: `p1r1/spec.py` (`E11_ROOT`,
`E11_FD_ROOT`, their smoke roots, `E11_ARMS` and `E11_CELLS`), `p1r1/worker.py` (the E11 guard: the new arms of each
listed cell, with that cell's cohort, goal image and renderer, the three blocks, the study's own roots; the earlier
studies' guards are unchanged outside these roots) and `p1r1/analyze_e11.py` (analysis). The arm `vp_w100_k300` uses
P1R1-E2's guidance code at weight 1.0. The arms `gmm_k300` and `gmm_cal_k300` are the confirmation study's mixture and
P1R1-CONTROLS C2's calibrated mixture, unchanged.

## Questions

1. Model class. On the six unfamiliar PushT goal sets, diffusion at K = 300 leads both the untuned and the tuned
   Gaussian. The mixtures ran on only one unfamiliar set. On P1R1-OOD's unfamiliar PushT cohort with the original
   renders, the untuned mixture succeeded in 53.0% of episodes, against 54.4% for diffusion and 52.3% for the untuned
   Gaussian. The calibrated mixture never ran on unfamiliar goals. Does diffusion lead the mixtures as well?
2. Mixture calibration. Lowering the Gaussian's temperature, chosen on familiar development goals, costs it 6.5 to 10.3
   points on the unfamiliar PushT sets. Does the mixture's calibration, chosen the same way, also cost it points there?
3. Guidance. P1R1-E2 compared guidance 0.5, 1.5 and 3. At 0.5 every denoising step mixes the goal-omitted branch into
   the prediction (half each), so the gain from 0.5 to 1.5 measures diluting the goal, not sharpening. Guidance 1.0
   samples the conditional model itself, as the Gaussian at unit temperature does. Does raising guidance from 1.0 to
   1.5 behave like lowering the Gaussian's temperature?

Seen before this protocol: the numbers in questions 1 and 2; diffusion minus the untuned Gaussian on every cell (post
hoc); and in P1R1-E2, guidance 1.5 to 3 changed success by -1.8 points on familiar goals and -6.8 on cell M16, while
temperature 0.25 to 0.1 changed it by -1.5 and -5.0.

## Arms

- `gmm_k300`: the mixture with M = 8 at unit temperature, no means among the candidates, K = 300.
- `gmm_cal_k300`: the mixture with M = 4, within-component temperature 0.5 and its four component means as the first
  candidates, K = 300 (`GMMCAL-CALIBRATION.json`).
- `vp_w100_k300`: diffusion at guidance 1.0, K = 300.

The three trained instances (blocks 6101 to 6103) and each cell's random streams. The two mixture arms share the
mixture stream, and `vp_w100_k300` shares the velocity stream of `vp_k300` (guidance 1.5), so every new episode pairs
start by start and stream by stream with the arms already run in its cell.

## Cells

| Cell | Cohort | Goal image | Renderer | New arms | Existing arms from |
|---|---|---|---|---|---|
| PushT familiar, dataset frames (F_d) | p4 | dataset frame | corrected | guidance 1.0 | P1R1-OUTLINE, P1R1-E2 |
| PushT familiar (F) | p4 | render | corrected | all three | P1R1-OUTLINE-GOALPROP |
| PushT M16 | gpk | render | corrected | all three | P1R1-OUTLINE-GOALPROP, P1R1-E2 |
| PushT M24 | gp24 | render | corrected | all three | P1R1-OUTLINE-GOALPROP |
| PushT U | indep | render | corrected | all three | P1R1-OUTLINE-OOD |
| PushT P20 | gpp | render | corrected | all three | P1R1-GOALPROP-PUSH |
| PushT StackT | agst | render | corrected | all three | P1R1-E10 |
| PushT Antigoal | agag | render | corrected | all three | P1R1-E10 |
| Cube familiar (F_r) | p4 | render | native | all three | P1R1-E3A |
| Cube pusher (P) | gpc | render | native | all three | P1R1-E3A |
| Cube arm control (A) | gca | render | native | all three | P1R1-CONTROLS C3 |
| Reacher familiar | p4 | dataset frame | native | guidance 1.0 | P1R1 (both mixtures: P1R1, C2), P1R1-E2 |
| Reacher unfamiliar | indep | render | native | calibrated mixture, guidance 1.0 | P1R1-OOD-REACHER |

New episodes: 40,728 (400 starts per cell, 392 for StackT, three blocks), in `results/p1r1-e11` and, for F_d,
`results/p1r1-e11-fd`. DINO-WM is not covered: no mixture was trained on its features.

## Predictions

- Model class (A1, A2): no direction is predicted.
- Mixture calibration (B1): calibrating the mixture lowers its success on unfamiliar PushT goals, as lowering the
  temperature does for the Gaussian.
- Guidance (B2, B3): if guidance acts like a temperature, raising it from 1.0 to 1.5 lowers success on unfamiliar
  PushT goals and raises it on familiar Reacher goals, where lowering the Gaussian's temperature costs 6.5 to 10.3
  points and adds 7.25.
- Ceiling: on unfamiliar Reacher goals (diffusion 99.1% at guidance 1.5) and familiar Cube goals (learned proposers
  near 100%) a contrast can show a drop but hardly a gain. Contrasts there are descriptive and flagged.

## Analysis

`p1r1/analyze_e11.py`. P1R1's estimator: the three blocks averaged within each start, 100,000 bootstrap draws over
starts, seed 2026102002. A pooled contrast weights the six unfamiliar PushT sets (M16, M24, U, P20, StackT, Antigoal)
equally and resamples starts within each set. Before any estimate, every new episode is checked against its cell's
existing episodes for identical seeds, start, goal and reference, and for the cell's goal image and renderer.

Primary family, two-sided, Holm across five:

- A1: diffusion (guidance 1.5) minus the untuned mixture, pooled over the six sets;
- A2: diffusion minus the calibrated mixture, pooled;
- B1: the calibrated minus the untuned mixture, pooled;
- B2: diffusion at guidance 1.5 minus guidance 1.0, pooled;
- B3: diffusion at guidance 1.5 minus guidance 1.0 on familiar Reacher goals.

Secondary family, two-sided, Holm across twelve: A1 and A2 on each of the six sets. Readings: positive or negative if
significant after Holm; practically equivalent if the 90% interval lies inside +-2 points; inconclusive otherwise.
Descriptive: every arm's success in every cell; every contrast and step in every cell where both arms exist,
including the full guidance and temperature curves on P1R1-E2's cells; the best ranked proposer per cell.

## Decisions and how the write-up reports them

- Model class: if A1 and A2 are positive, the write-up says diffusion leads both mixtures on unfamiliar PushT goals,
  and "on every set" only if all twelve secondary contrasts are positive. If A1 or A2 is practically equivalent or
  negative, it says that mixture matches or beats diffusion there and drops the statement that diffusion is the best
  learned proposer. Otherwise it reports the readings and claims no model-class advantage beyond the Gaussians.
- Mixture calibration: if B1 is negative, calibration on familiar goals backfires for the mixture as well; otherwise
  the reading is reported as it falls.
- Guidance: temperature-like if B2 is negative and B3 positive, in which case the write-up reads guidance above 1.0 as
  a sharpening that behaves like the temperature and revises P1R1-E2's interpretation (E2's decision under its own rule
  stands). Not temperature-like if B2 is positive or B3 negative, in which case E2's reading is kept. Partly
  temperature-like or inconclusive otherwise, reported as such.

## Validity

Every new proposal arm must keep fewer than 25% of action coordinates at a bound and positive proposal diversity in
every cell; a failing arm is reported and flagged.

## Hardware and order

The `defq` partition (RTX A5000) for the cells whose existing arms ran on RTX A5000 (PushT F_d, F, M16, M24, U and
Reacher familiar) and `a6000` (RTX 6000 Ada) for the others; every episode records its GPU. A smoke test (two starts
of block 6101, shard 0, in every cell, into the smoke roots) precedes the full run, and the full run starts only if
every smoke episode carries its cell's seeds and start.

## Amendments

Any change after launch is recorded here, with its reason, before the episodes it affects are analyzed.
