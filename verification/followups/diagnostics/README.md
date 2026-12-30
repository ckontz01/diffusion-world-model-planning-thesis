# Distance, planning time and an aggregate check

From the verification directory, run the following command after installing the pinned requirements.

    python followups/diagnostics/diagnostics.py . --output generated/diagnostics

The analysis uses six samples from the earlier records. It groups the two recorded Cube samples by initial distance to the target, with an equal number of starts per third. It also checks the development tie among initially unmet goals and the median first solve time per verifier. The pooled difference compares both inputs to commands only across 6,993 trials. It weights individual trials equally and keeps paired PushT goals together when resampling. Scripted goals are outside this earlier analysis.

[Distances](tables/distance.csv) · [Task and goal estimates](tables/by_goal.csv) · [Pooled result](tables/pooled.csv) · [First decision](tables/first_decision.csv)
