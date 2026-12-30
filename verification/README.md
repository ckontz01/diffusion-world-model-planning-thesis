# Testing the Action Input to a Denoising Verifier for World Model Planning

**Christoforos Kontzias · University of Cyprus**

[Trial records](analysis/data/) · [Later trials and analyses](followups/) · [Results and intervals](RESULTS.md) · [Compute and timing](RESULTS.md#compute-and-provenance) · [Data provenance](analysis/RECORDS.md) · [Download ZIP](https://github.com/ckontz01/diffusion-world-model-planning-thesis/releases/download/v1.9.0/transition-verification-v1.9.0.zip)

## Does the verifier need the commands?

LeWorldModel predicts what happens when the robot executes a proposed sequence of commands. A verifier scores each predicted movement, and the planner uses that score when choosing which plans survive the next round of search. We held the world model fixed and trained four verifiers. Each saw the current state. We varied whether it also saw the commands, a noisy copy of the predicted change in state, both or neither.

[![Change in the success rate from showing commands to the verifier, with and without a noisy copy of the predicted movement.](command-gains.svg)](command-gains.csv)

Consider Cube. The robot had to move the cube on all 300 starts. With three fits per condition and the same penalty weight of 0.25, we observed the following counts.

| Information about the predicted change | Trained without commands | Trained with commands | Gain from commands, percentage points |
| --- | ---: | ---: | ---: |
| No copy | 476 / 900 | 723 / 900 | +27.44 |
| Noisy copy | 714 / 900 | 718 / 900 | +0.44 |

Plain search solved 473 trials. When we showed the verifier trained with both inputs another plan’s commands, the count fell to 401. The denoiser trained without commands solved 714. A trained network can rely heavily on an input even when another network learns to do nearly as well without it.

The difference between command gains was **27.00 points** on Cube (paired 95% interval 22.44 to 31.78) and **19.48** on Cube-Diagonal (14.57 to 24.53). On PushT the estimate was **1.61** (adjusted 98.33% interval −1.39 to 4.56). The [plot data](command-gains.csv) give the descriptive 95% intervals. The [planned tests](RESULTS.md#three-previously-planned-comparisons) also report the adjusted intervals. The planned equivalence test applies only to the denoiser on the 300 standard Cube starts at the common weight.

On [scripted goals](followups/goal-state/), the same denoiser trained without commands raised success from 549 to 644 of 900. With commands it solved 703. We also [compared state reconstruction with transition denoising](followups/goal-state/RESULTS.md), and tested [inverse and forward predictors](followups/cube-comparisons/) on the recorded goals.

## Reproduce the analysis

From the directory containing this file, use a fresh 64-bit Python 3.10 virtual environment. Leave assertions enabled.

```sh
python -m pip install -r requirements.txt
python verify.py
python overview.py
```

The first Python script checks the released files, runs the paired analyses and writes the rebuilt figures, CSV files and table rows to `generated/`. The second checks the counts, confidence intervals and chart above against the rebuilt tables. For a standard-library integrity check alone, run `python verify.py --checksums-only`.

After installation, these steps run offline on a CPU. They start from recorded outcomes and, for some diagnostics, saved summaries. They do not train models or execute new simulation trials. Model weights, training caches, third-party trajectories and simulator assets are outside this archive.

## Study plans and records

The dated plans were private when the experiments ran. We are releasing them retrospectively. The plans record which earlier outcomes were known, which starts were reused and how the analysis changed. Public copies omit local machine details. See the [record guide](analysis/RECORDS.md) and [file digests](analysis/source-index.csv).

| Question | Design | Measurements |
| --- | --- | --- |
| Which penalties help planning? | [Initial comparison](analysis/screen.md) | [Development](analysis/data/dev.csv) · [Evaluation](analysis/data/screen.csv) |
| What happens when we mask or swap commands? | [Intervention](analysis/intervene.md) · [Direct prediction](analysis/direct.md) | [Trials](analysis/data/intervene.csv) · [Controls](analysis/data/extensions26/) |
| Does access to the predicted movement change the value of commands? | [Cube](analysis/factor26/PLAN.md) | [Trials](analysis/data/factor26/trials.csv) · [Primary contrast](analysis/data/factor26/analysis/primary.csv) |
| Does this depend on the task or the noise level? | [PushT and Cube](analysis/inputs26/PLAN.md) · [Eligibility amendment](analysis/inputs26/PUSHT-AMENDMENT.md) · [Endpoint checks](analysis/inputs26/PUSHT-ENDPOINTS.md) | [Paired records](analysis/data/inputs26/) |
| Do the same fits work on other starts and tasks? | [PushT replay, Antigoal and StackT](analysis/transfer27/PLAN.md) | [Trials and estimates](analysis/data/transfer27/) |
| What changes with a new grasp or a tuned penalty weight? | [Cube-Diagonal and PushT](analysis/follow27/PLAN.md) | [Weight selection and trials](analysis/data/follow27/) |
| Do smaller weights reduce losses on external goals? | [Sensitivity analysis](analysis/anygoal28/src/PLAN.md) | [Antigoal and StackT](analysis/data/anygoal28/) |
| How does the distance to the target affect the results? | [Exploratory checks](followups/diagnostics/) | [Distance groups](followups/diagnostics/tables/distance.csv) |
| What changes with scripted goals or a state reconstruction penalty? | [Analysis plan](followups/goal-state/PLAN.md) | [Trial records](followups/goal-state/data/trials.csv) · [Results](followups/goal-state/RESULTS.md) |
| How does the copy-only denoiser compare with inverse and forward checks? | [Paired follow-up](followups/cube-comparisons/PLAN.md) | [Trial records](followups/cube-comparisons/trials.csv) · [Contrasts](followups/cube-comparisons/tables/cube.csv) |

A trial ends at the first successful command or after 50 commands. The planner can replan after command 25. We keep the training seeds and paired goals together when resampling starts. Development trials and reused controls are identified in the [analysis notes](RESULTS.md).

## Shared evaluation data

This study shares the evaluation pipeline and goal generators with [How Goals and Planners Shape World Model Rankings](https://github.com/ckontz01/diffusion-world-model-planning-thesis/tree/v1.8.0/docs/p1r1/analysis-supplement). We used 50 evaluation starts per task from that study for tuning, 150 in total. The primary tests excluded those evaluation episodes. For external checks we reused 300 Antigoal, 300 StackT and 231 Cube-Diagonal windows. We had seen the earlier results and ran all five conditions again on those windows. The lower-weight checks reuse controls from those runs.

To check assignments, extract the [rankings ZIP](https://github.com/ckontz01/diffusion-world-model-planning-thesis/releases/download/v1.8.0/world-model-rankings-v1.8.0.zip) and this ZIP into the same directory. From that directory run

```sh
python transition-verification-v1.9.0/check_overlap.py world-model-rankings-v1.8.0 transition-verification-v1.9.0
```

The check compares episode IDs for the primary tests and episode-step pairs for tuning. It checks the [Cube assignment list](audit/p4-fresh.tsv) against the digest in the rankings package. External windows use archived assignment lists in this package. The rankings data also provide the original indices and replay flags for Antigoal and StackT. For Cube-Diagonal the window identities come from a single archived list. These comparisons concern assignment to experiments. They do not measure exposure during pretraining.

## Attribution

The [MIT license](LICENSE) covers original software and documentation. See [sources and notices](SOURCES.md) for the upstream projects. When referring to the measurements, please identify the [v1.9.0 release](https://github.com/ckontz01/diffusion-world-model-planning-thesis/releases/tag/v1.9.0).
