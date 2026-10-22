# P1R1-OUTLINE-D3: how much of the clean-initialization PushT drop is the target outline

Status: fixed on 22 October 2026, before any episode of this study exists. Code: `p1r1/outline.py`
(the corrected environment of P1R1-OUTLINE, unchanged), `p1r1/worker.py` (`--outline dataset` now
also on cohort `d3`), `p1r1/analyze_outline_d3.py` (analysis).

## Question

Re-evaluating the main cohort's 400 PushT starts with clean initialization lowered PushT success by
6.2 points for diffusion and 4.9 for the unit-temperature Gaussian against the native evaluator's
recorded outcomes (P1R1, `d3-compare.json`). The clean pipeline differs from the native one in more
than the state setter. In particular its renders draw the target outline at the episode's goal
pose, which cost every arm 2.7 to 7.4 points on the confirmation cohort (P1R1-OUTLINE). This study
measures the outline's share of the drop on the main cohort's own starts.

## Episodes

The main cohort's 400 PushT starts (cohort `d3`), the three blocks, the D3 random streams (seed key
`d3`), dataset goal frames and the two D3 arms (`vp_k300`, `gauss_k300`), with the corrected
environment: 2,400 episodes, `results/p1r1-outline-d3/d3`. Every episode must carry the same seeds,
episode and start as its D3 counterpart (`results/p1r1/d3`); any mismatch stops the analysis.

## Analysis (descriptive)

P1R1's estimator (blocks averaged within start, 100,000 bootstrap draws over starts, seed
2026102002), PushT only, paired by start, with 95% intervals:

- for each arm, three differences between the pipelines: corrected minus original clean
  initialization (the outline's effect), corrected clean initialization minus the native evaluator
  (what remains of the drop), and original clean initialization minus the native evaluator (the
  reported drop, recomputed as a check);
- the diffusion-Gaussian contrast under each pipeline.

The write-up reports the outline's share of each arm's drop, the first difference divided by the
third with its sign, as a point estimate.

## Hardware

The `defq` partition (RTX A5000, the GPU model of D3) if a GPU is free at launch, otherwise `a6000`
(RTX 6000 Ada); every episode records its GPU.
