# DINO-WM on PushT | Switching to CEM helps more on M16

**The benefit of switching after the first 300 diffusion proposals increased by 6.08 percentage points from F to M16** (95% paired interval +3.33 to +8.83). The increase was positive in every training block. D+CEM had the higher point estimate on both goal sets, with a clear advantage on M16 and an uncertain difference on F. The sign reversal seen with Le-WM did not repeat.

| Goal set | D300 | D9k | D+CEM | D+CEM minus D9k, percentage points [95% CI] |
| :--- | ---: | ---: | ---: | ---: |
| F, demonstration | 95.25% | 96.75% | 97.58% | +0.83 [−0.25, +1.92] |
| M16, random controller | 67.17% | 77.50% | 84.42% | +6.92 [+4.42, +9.50] |

Each percentage uses 1,200 episodes through action 50. Both continuations score 9,000 sequences per decision, beginning with the same 300 diffusion proposals. D9k draws 8,700 more diffusion samples. D+CEM uses 29 rounds of CEM. Each returns the best scored sequence across all 30 rounds. D300 stops after ranking the first 300 and serves as a lower-budget control.

## What the paired results show

On M16, 136 trials succeeded only with D+CEM and 53 only with D9k. On F the corresponding counts were 22 and 12. The net benefit rose from 10 to 83 successes per 1,200 trials. The 73-success difference yields the 6.08-point shift. All differences use unrounded counts.

- The three blocks gave changes of +6.75, +7.25 and +4.25 points. The Bonferroni interval for the primary change was +2.75 to +9.50 points across the three planned comparisons.
- Among the 397 starts that initially met neither target, the change was +6.21 points (95% interval +3.44 to +8.98).
- Through action 25, D+CEM led by +2.67 points on F and +14.08 points on M16. Their difference was +11.42 points (+8.33 to +14.50). After replanning, D9k added 220 M16 successes and D+CEM added 134. Those gains describe different sets of remaining failures, so they cannot isolate a causal effect of replanning.
- On M16, D9k gained 10.33 points over D300 and D+CEM gained 17.25. Part of the gain over D300 is available simply by drawing more diffusion samples. The matched continuation comparison captures the combined effect of changing the proposal family, inserting means and refitting the distribution.

![Paired differences on DINO-WM and Le-WM](continuation.png)

## How this changes the evidence on PushT

The earlier matched Le-WM experiment on these starts gave −4.33 points on F and +4.42 on M16, a change of +8.75 points. The positive change is common to both model configurations. Only Le-WM favored continued diffusion on F. The direct paired comparison of the two changes, DINO-WM minus Le-WM, was −2.67 points (95% interval −6.83 to +1.50). This leaves their relative magnitudes uncertain.

In a secondary comparison on F alone, the continuation effect differed by +5.17 points between DINO-WM and Le-WM (+3.00 to +7.42). The models have different costs and fitted proposers. The comparison does not isolate a single component.

## Design and verification

The [dated plan](code/PROTOCOL.md) was written before running these continuations, with the original DINO-WM results and earlier Le-WM comparison already known. The study reuses the 400 physical starts under both goals. Paired bootstrap intervals use 100,000 draws over starts while holding the three fitted blocks fixed. The 25-action, cross-model and subset checks are secondary.

- All 7,200 main episodes and 8,876 decisions passed two record checks. For each of the 2,400 start, goal and block combinations, D300, D9k and D+CEM had identical initial observations, targets, first candidate batches and scores. The reference pilot also matched all 36,600 candidate and score entries across its two goals.
- Solver calls took a median 109.009 seconds for D9k and 108.198 seconds for D+CEM, with tracing and excluding the first call of each job. Equal evaluations per decision allow different total costs when success stops an episode early.
- The 240 main jobs used 177.698 GPU-hours on RTX A5000 GPUs. The pilot and reference checks brought this to 177.967 GPU-hours before the separate D300 replay.

## Why D300 differs from the original study

The original E1 evaluation ran on RTX 6000 Ada. The new comparison used A5000 GPUs throughout. The new D300 control had five fewer F successes and 15 more M16 successes than the archived controls. In paired terms, 23 F episodes and 123 M16 episodes changed success status. The net differences conceal changes in both directions.

A [separate replay](replay/code/REPLAY.md) used the same D300 evaluator on the original GPU family. **All 2,400 Ada episodes reproduced the archived success flags and action counts.** Thirty-six A5000 repeats also reproduced the paired study’s corresponding candidate hashes, scores, outcomes and lengths. Across devices the start and goal images matched for all 2,400 cases, but the ordered first batches and scores differed at the byte level. The winning index differed in 1,025 cases. In the 36 detailed checks, reconstructed first-draw noise matched across devices while the normalized current and goal embeddings differed.

The evidence points to sensitivity to the execution setup. These checks do not isolate the numerical operation responsible. Both continuation policies were compared on the same A5000 for each pair, and all 7,200 main episodes remain unchanged. The two 9,000-evaluation policies were not repeated on Ada. The main effect’s robustness across devices therefore remains open.

The extra checks used 2.416 GPU-hours, giving **180.383 GPU-hours** for DINO-WM including the pilot, reference checks and control replays. All job time is accounted for separately in the [main compute summary](data/compute.json) and [control replay summary](data/control_replay.json).

See the [numerical tables](Tables.md), [analysis and replay instructions](README.md), [checked estimates](data/results.json) and [main job ledger](data/audit.json).
