# P1R1-E2: does diffusion guidance act like a temperature? (Stage 2 hypothesis E2)

Status: fixed on 22 October 2026, before any episode of this study exists. It implements extension
E2 of `STAGE2-HYPOTHESES.md` without changing its design, prediction or decision rule. Code:
`p1r1/spec.py` (arms `vp_w050_k300` and `vp_w300_k300`, diffusion at guidance weight 0.5 and 3),
`p1r1/runtime.py` (the guidance weight read from the arm; every other arm keeps 1.5),
`p1r1/analyze_e2.py` (analysis).

## Question

The write-up reads the diffusion proposer's classifier-free guidance as playing the role of a
temperature: on goals like the demonstrations, the Gaussian closes its gap to diffusion when it is
sampled sharply, and on goals reached by other controllers sharpening the Gaussian hurts. If
guidance is a temperature, raising it should help and hurt in the same places.

## Arms and goal sets

Diffusion at K = 300 with guidance weight w in {0.5, 1.5, 3} (`vp_w050_k300`, `vp_k300`,
`vp_w300_k300`) and the Gaussian at K = 300 with its mean among the candidates at temperature tau in
{1, 0.25, 0.1} (`gauss_t100_k300`, `gauss_tuned_k300`, `gauss_t010_k300`); three trained instances
(the blocks); each family's arms share its random stream, so the arms of a family are paired by
start and stream. Goal sets, with the renderer of the existing episodes they are compared with:

- familiar PushT goals: the confirmation cohort's 400 PushT starts and dataset goal frames, corrected
  renderer (`vp_k300` and `gauss_tuned_k300` from P1R1-OUTLINE);
- familiar Reacher goals: the confirmation cohort's 400 Reacher starts (`vp_k300` and
  `gauss_tuned_k300` from the confirmation cohort);
- PushT cell M16: the confirmation PushT starts with P1R1-GOALPROP's references after 16 actions,
  rendered goals and the corrected renderer (`vp_k300` and `gauss_tuned_k300` from
  P1R1-OUTLINE-GOALPROP).

New episodes: the four other arms on all three sets, 14,400 episodes, `results/p1r1-e2/p4` and
`results/p1r1-e2/gpk`. Every new episode must carry the same seeds and start as the existing
episodes it is compared with.

## Analysis

`p1r1/analyze_e2.py`, P1R1's estimator (blocks averaged within start, 100,000 bootstrap draws over
starts, seed 2026102002; equal task weights over PushT and Reacher on familiar goals). Four
one-sided tests, Holm across four:

- T1, familiar goals, diffusion: equal-task success of `vp_k300` minus `vp_w050_k300` above zero;
- T2, familiar goals, Gaussian: `gauss_tuned_k300` minus `gauss_t100_k300` above zero;
- T3, cell M16, diffusion: `vp_w050_k300` minus `vp_k300` above zero (sharpening lowers success);
- T4, cell M16, Gaussian: `gauss_t100_k300` minus `gauss_tuned_k300` above zero.

Decision (E2): supported if all four hold after Holm correction; partly supported if T1 and T2 hold,
or T3 and T4 hold; otherwise not supported, in which case the write-up drops the reading of guidance
as a temperature.

Descriptive: every arm's success on every goal set and task, and the contrasts of w = 3 against
1.5 and of tau = 0.1 against 0.25.

## Hardware

The `defq` partition (RTX A5000, the GPU model of the existing episodes) if GPUs are free at
launch, otherwise `a6000`; every episode records its GPU.
