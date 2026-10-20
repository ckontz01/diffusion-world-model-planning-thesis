### One decision: these fixed data do not support advancing MIN

Do not advance this identical five-position trajectory-minimum rule to prospective planner evaluation on the strength of this analysis. It provides no full-budget success change in either Le-WM setting, only a small uncertain Reacher/DINO increase, and an adverse PushT/DINO change. This is the stopping decision for this assignment—not an arbitrary percentage gate or a rejection of all possible first-chunk-success learning. No prospective evaluation, learned correction or replacement scoring family is selected or launched.

### Primary comparison and complete four-setting result

The same-arithmetic F25 control and historical P0 choose the same candidate for all128 parent/backbone evaluations, with identical outcomes. Their costs are not bit-identical: maximum absolute candidate differences are0.000030517578125 for PushT/Le-WM,0.00006103515625 for Reacher/Le-WM,0.0000002384185791015625 for PushT/DINO and0.000000476837158203125 for Reacher/DINO. Every residual, exact tie group and historical choice is retained. There are no historical or CPU endpoint minimum-tie parents. No precision/tie convention was changed to obtain this agreement.

| Setting | F25 / historical P0 success | MIN success | MIN-F25 and MIN-P0, percentage points [descriptive95% interval] | Parent gains/losses/ties |
|---|---:|---:|---|---:|
| PushT / Le-WM |50.000%|50.000%|0.000 [0.000,0.000]|0/0/32|
| PushT / DINO |76.5625%|64.0625%|-12.500 [-26.5625,-1.5625]|1/5/26|
| Reacher / Le-WM |71.875%|71.875%|0.000 [0.000,0.000]|0/0/32|
| Reacher / DINO |73.4375%|76.5625%|+3.125 [-3.125,+10.9375]|2/1/29|

The degenerate Le-WM intervals result from all32 observed within-parent full-budget differences being exactly zero. They describe this empirical cohort and do not prove a population effect of exactly zero. The intervals are outcome-informed descriptive paired bootstraps, not confirmatory or multiplicity-controlled tests; backbones share physical parents and do not supply independent training seeds.

### Fixed-time controls do not establish a MIN-specific advantage

Success percentages for every prespecified control are:

| Setting |F5|F10|F15|F20|F25|MIN|
|---|---:|---:|---:|---:|---:|---:|
|PushT / Le-WM|46.875|48.4375|43.750|50.000|50.000|50.000|
|PushT / DINO|48.4375|42.1875|53.125|71.875|76.5625|64.0625|
|Reacher / Le-WM|65.625|64.0625|68.750|59.375|71.875|71.875|
|Reacher / DINO|64.0625|70.3125|73.4375|75.000|73.4375|76.5625|

All MIN-minus-fixed-time intervals are in the full report; none supports a clear positive MIN-specific advantage for Reacher/DINO. Its difference versus F20 is+1.5625 points [-14.0625,+15.625], versus F15+3.125 [-15.625,+21.875], versus F10+6.25 [-10.9375,+23.4375], and versus F5+12.5 [-6.25,+29.6875]. These controls leave a generic horizon effect unresolved; they do not demonstrate equivalence or prove that one shorter horizon explains the result. No best time is nominated or substituted for MIN. Beating an adverse short-horizon control in PushT/DINO would not undo MIN's deterioration versus the primary endpoint.

### Changed choices, full-budget outcomes and actual clocks

MIN agrees with historical P0 on30/32 PushT/Le-WM,28/32 Reacher/Le-WM,18/32 PushT/DINO and27/32 Reacher/DINO parents. The two PushT/Le-WM and four Reacher/Le-WM choice changes all have tied mean full-budget outcomes. In Reacher/Le-WM, four recorded tail-success draws become prefix-success draws: prefix counts26→30, tail20→16, failures18→18. Earlier successes alone are not new full-budget successes.

For Reacher/DINO, MIN changes only five choices. Parent11 gains1.0 mean success, parent22 gains0.5, parent17 loses0.5; all other29 parent differences are zero. Across64 recorded draws there are3 failure→prefix-success transitions,1 tail→prefix and1 tail→failure. Prefix successes26→30, tail21→19, failures17→15. The resulting two additional successful draws yield the uncertain+3.125-point mean change. This does not reproduce the original O0 benefit or justify selecting only this system to advance the same general rule.

For PushT/DINO, the one gain (parent29,+0.5) is outweighed by losses at parents4,16,24,31 (-1.0 each) and30 (-0.5). There is1 failure→tail-success transition, but5 prefix-success→failure and4 tail-success→failure transitions. Prefix counts32→28, tail17→13 and failures15→23. Other phase changes include2 tail→prefix and1 prefix→tail, neither of which alone changes full-budget success. Low predicted intermediate distance therefore does not reliably identify a better complete candidate under these saved outcomes.

MIN's earliest attaining-time counts at5/10/15/20/25 are respectively2/0/0/1/29 for PushT/Le-WM,3/1/1/1/26 for Reacher/Le-WM,9/3/3/1/16 for PushT/DINO and4/1/0/0/27 for Reacher/DINO. These are predicted-distance minima, not native hit clocks or instructions to stop/replan early. Every joined outcome remains the original complete25-action chunk with native early termination and original tail to50 actions.

Selected MIN oracle terminal features are post-stop absorbed in9,15,14,13 parents respectively in that same setting order; absorption at the selected candidate's predicted-minimum time occurs in8,11,13,12. Actual success/termination can occur between the five samples. The flags and clocks are retained for interpretation and never enter the selector. No absorbed case is excluded, and this comparison does not isolate a stopping/absorption cause.

### Bounded conclusion

Existing intermediate predicted features do not, under this one uncalibrated native-S0 trajectory-minimum rule, deliver a sufficiently consistent fixed-bank selection benefit to support advancing it. This is not proof that intermediate information is useless, dynamics are correct, all first-chunk-success learning is impossible, or some fitted/hybrid scoring method would fail. Costs may systematically differ by prediction horizon, but no normalization, threshold, horizon tuning or new search is justified or performed here. No repaired-dynamics, architectural-superiority, novelty or state-of-the-art claim is made. All cohorts are exposed discovery; PushT is not held-out validation. Any later proposal remains separate work requiring independent new-parent evaluation and its own review.
