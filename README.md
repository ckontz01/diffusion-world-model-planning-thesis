# World Model Planning and Evaluation

**Christoforos Kontzias · University of Cyprus**

[Releases and downloads](https://github.com/ckontz01/diffusion-world-model-planning-thesis/releases) · [Reproduce the results](#reproduce-the-results) · [Research archive](RESEARCH.md)

## How Goals and Planners Shape World Model Rankings

[Download ZIP](https://github.com/ckontz01/diffusion-world-model-planning-thesis/releases/download/v1.8.0/world-model-rankings-v1.8.0.zip) · [Code](docs/p1r1/analysis-supplement/) · [Trials](docs/p1r1/analysis-supplement/rankings/data/) · [Estimates](docs/p1r1/analysis-supplement/rankings/results/) · [Compute](docs/p1r1/analysis-supplement/rankings/compute/) · [Follow-up studies](docs/p1r1/analysis-supplement/followup/)

On PushT, we gave each planner two goals from the same starting state. One came from a demonstration and the other from a random controller. With the cross-entropy method (CEM), LeWorldModel led on demonstrations and the visual DINO-WM checkpoint of Oberweger et al. led on controller goals. We saw this reversal in two separate groups of 400 starts.

[![PushT success differences between visual DINO-WM and LeWorldModel. On the second cohort the shift across goals was 19.08 points with CEM, 3.67 with continued sampling and 5.25 with refinement.](docs/p1r1/figures/pusht-rankings.svg)](docs/p1r1/analysis-supplement/rankings/results/paired-comparisons.csv)

Each search evaluated 9,000 plans per decision. In the second group, changing goals shifted the relative success rates by **19.08 percentage points** under CEM. When both models used the same diffusion policy to propose plans, the shift fell to **3.67 points** with continued sampling and **5.25** with CEM refinement. With the [official DINO-WM checkpoint](docs/p1r1/analysis-supplement/followup/), even CEM favored DINO-WM on both. Removing the pusher term from the planning cost restored the reversal.

The [PushT distance analysis](docs/p1r1/analysis-supplement/geometry/) examines where LeWorldModel gained on demonstrations. The [replication results](docs/p1r1/analysis-supplement/rankings/) also cover a separate comparison between two planners on LeWorldModel that did not replicate.

## Testing the Action Input to a Denoising Verifier for World Model Planning

[Download ZIP](https://github.com/ckontz01/diffusion-world-model-planning-thesis/releases/download/v1.9.0/transition-verification-v1.9.0.zip) · [Code](verification/) · [Trials](verification/analysis/data/) · [Estimates](verification/command-gains.csv) · [Compute](verification/RESULTS.md#compute-and-provenance) · [Study plans](verification/README.md#study-plans-and-records)

A world model predicts the movement a robot’s commands will produce. Does a second network need the commands to judge that prediction? We varied whether a verifier saw the commands and whether it saw a noisy copy of the predicted movement. The world model always received the intended commands. The verifier scored candidates in every round of CEM.

[![Success gains from showing the verifier the commands. On Cube, the gain fell from 27.44 points to 0.44 with a noisy copy. On PushT, the difference between gains was uncertain.](verification/command-gains.svg)](verification/command-gains.csv)

On 300 Cube starts outside the goal, plain CEM solved 473 of 900 trials. A denoiser trained without commands raised that count to 714. Training with commands as well raised it to 718. When we gave that network another plan’s commands, the count fell to 401.

On Cube-Diagonal, access to the predicted movement again reduced the benefit of commands. On PushT, the benefit depended on the goals and the [difference between the two gains](verification/RESULTS.md#three-previously-planned-comparisons) remained uncertain.

We also ran the same four verifiers with [scripted goals from the same Cube starts](verification/followups/goal-state/). The copy alone still helped, but its advantage over plain search fell from 26.78 to 10.56 points. The [paired comparisons](verification/followups/cube-comparisons/) use the same starting states and opening candidates to compare the denoiser with ACID, round trip and Forward.

## Reproduce the results

Download either ZIP and extract it. Open the directory containing `verify.py`. In a fresh 64-bit Python 3.10 virtual environment, run

```sh
python -m pip install -r requirements.txt
python verify.py
```

Both analyses use recorded outcomes and run offline on a CPU after installation. Use the checksums for [world model rankings](https://github.com/ckontz01/diffusion-world-model-planning-thesis/releases/download/v1.8.0/SHA256SUMS.txt) or [transition verification](https://github.com/ckontz01/diffusion-world-model-planning-thesis/releases/download/v1.9.0/SHA256SUMS.txt) to check the downloaded ZIP. Training and simulator runs need additional code, upstream data, weights and compute.

The [study overlap note](verification/README.md#shared-evaluation-data) identifies the tuning starts and external windows used by both studies. The [research archive](RESEARCH.md) preserves the earlier experiments, [branch index](RESEARCH.md#branches), protocols and unsuccessful replications.

Original software and documentation are available under the [MIT license](LICENSE). See the [third-party notices](THIRD_PARTY_NOTICES.md) and [asset register](docs/p1r1/analysis-supplement/original/ASSETS.md) for upstream sources and terms.
