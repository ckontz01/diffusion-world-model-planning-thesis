# Le-WM Cube | matched continuation experiment

Dated 13 December 2026 before running the new Cube planners. This follow-up was proposed after seeing the unequal-budget Cube comparison and the matched Le-WM PushT analysis. It uses the original Cube starts and proposers. The DINO-WM follow-up is separate and still running. This plan is a dated local record, not a public preregistration.

## Question

For Cube, does the relative benefit of switching to CEM after 300 diffusion proposals increase from rendered demonstration goals (Fr) to scripted pusher targets (P)? The sign of the change, the winner within each goal set and the comparison with CEM started from an unlearned distribution are distinct questions. Ceiling performance on demonstration goals could yield a tie there.

## Episodes and methods

Use the P1R1-E8 cleared Cube reset, the original P4 physical starts, E3A goal references at 20 actions for P, the rendered demonstration state 24 actions ahead for Fr, Le-WM Cube weights and the fitted diffusion models for seeds 6101, 6102 and 6103. Keep the P4 random streams, image transform, diffusion settings and action scaling. Use the existing native position-only success predicate after any action through action 50. A hit stops execution. Replan at action 25 if necessary. Record initial success separately.

Each of the 400 starts appears with both goals, all three blocks and the following four policies, for 9,600 episodes. The three 9,000-evaluation policies always return the lowest-cost candidate encountered. Keep an earlier candidate on an exact tie between rounds. Use the same frozen predicted endpoint cost on all arms.

- D300 ranks a single batch of 300 diffusion samples.
- D9k scores 30 independent batches of 300 diffusion samples.
- D+CEM starts with the D300 batch and continues with CEM for 29 further rounds.
- CEM best starts from a standard Gaussian with the mean inserted, then continues with CEM. It returns a scored candidate rather than the unscored final elite mean of the earlier standard CEM baseline.

CEM updates use the previous 30 elites to refit a diagonal Gaussian, with its current mean inserted as the first of each 300 candidates. There are five model steps, each grouping five primitive actions of dimension five. The ranked-only control receives 300 evaluations per decision. Counts of evaluations per episode can differ due to early success.

## Validation and timing

Use the independent Cube output directory and prefer the RTX 6000 Ada partition used in E8. Every start/block gets both goals and all arms on the same GPU. Generate the same target image for all planners in each cell. Apply E8's existing reset and rendering checks. Within each start/goal/block, give all arms the first rendered initial observation after verifying any tiny image differences are within the E3A tolerance (2 intensity levels, 50 pixels). Log any such differences. No sharing after the first decision. Hash the entire ordered first batch and its scores to verify equality among the three diffusion-start policies. Rotate arm order. Compare D300 to the archived E8 outcomes. The prior plain CEM reference is descriptive and uses a different execution rule.

Pilot seed 6101 at start 0 with direct cost checks throughout. Use starts 1, 2 and 327 for timing, including a historical renderer discrepancy at 327. Compare the cached implementation with the unmodified cost and require a maximum absolute error of at most 0.0001 and identical ordered top 30. Check the first 300 scores of each main job directly as well. Re-evaluate the pilot starts in the main experiment. Keep successful records of every planned start and block, with no exclusions based on outcomes. Exclude pilots from estimates. Log failed tasks, technical changes and compute separately.

## Estimation

The primary contrast is (D+CEM minus D9k on P) minus (D+CEM minus D9k on Fr), in percentage points. For each physical start average the three block differences. Use the mean over the 400 starts and two-sided 95% percentile bootstrap intervals from 100,000 paired start resamples with NumPy default_rng seed 2026121308. Keep all goals, policies and blocks together in every draw. Condition on the fitted blocks. Report the two within-goal effects, their change and a Bonferroni sensitivity for those three comparisons. A positive primary interval supports a positive shift. A point reversal requires a negative Fr effect and a positive P effect. Call both signs individually resolved only when both respective intervals exclude zero in those directions. A positive shift alone or a tie on Fr does not establish a reversal.

For secondary analyses report success through action 25, each training block, D9k versus CEM best, D+CEM versus CEM best, changes from D300, discordant pairs, latencies, and the 246 paired starts initially meeting neither target in the archived E8 experiment. Verify subset membership against both new predicates and the archive. Report the original and new D300 results separately. An empirical interval at a ceiling is conditional on the observed support and does not prove equivalence. Distinguish the effect of switching policies from that of continued distribution refitting in isolation.
