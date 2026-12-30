# Sources and study materials

The [MIT license](LICENSE) applies to the author’s original software and documentation. The [project notices](THIRD_PARTY_NOTICES.md) include upstream attributions and license texts. They also cover historical studies in this repository. A notice identifies a source and does not imply that the associated software, model or dataset is in this package.

## Models and environments

| Source | Role |
| --- | --- |
| [LeWorldModel](https://github.com/lucas-maes/le-wm/tree/8edfeb336732b5f3ce7b8b210d0ba370a09e2cac) and [released weights and data](https://huggingface.co/collections/quentinll/lewm) | Frozen predictors for PushT, Reacher and Cube. The four input conditions change the verifier. |
| [Stable Worldmodel](https://pypi.org/project/stable-worldmodel/0.0.6/) | Planning and environment interfaces. The project implements the intervention, penalty and replay logic. |
| [Diffusion Policy](https://github.com/real-stanford/diffusion_policy) · [Control Suite](https://arxiv.org/abs/1801.00690) · [OGBench](https://pypi.org/project/ogbench/1.2.1/) | PushT, Reacher and Cube respectively. |
| [AnyGoal](https://huggingface.co/datasets/HazelNam/anygoal/tree/1719e7dab2fbeb07a0d5c3cf9cd881bc49510c88) | Antigoal, StackT and Cube-Diagonal evaluation windows. |
| [DINO-WM](https://arxiv.org/abs/2411.04983) · [Oberweger et al. PushT checkpoint](https://huggingface.co/fafraob/point-cloud-pusht/tree/664278a4c0b4c5f607d0993744986b2d10b4168e/dino-wm) | Exploratory visual-model tests, with a different design from the main comparison. |

The [shared asset register](https://github.com/ckontz01/diffusion-world-model-planning-thesis/blob/v1.8.0/docs/p1r1/analysis-supplement/original/ASSETS.md) links to model versions, file hashes and upstream licenses. It covers the broader planning project. The [verification records](analysis/RECORDS.md) identify the analyses specific to this study.

## Related methods

The inverse-dynamics controls follow [ACID](https://arxiv.org/abs/2607.02403) and [Round-Trip Check](https://arxiv.org/abs/2611.27124). [Hooker, Mentch and Zhou](https://doi.org/10.1007/s11222-021-10057-z) examine permutation and refitting. [MEND](https://arxiv.org/abs/2609.39182) compares action inputs for detecting model errors. [Singh and Da Vitoria Lobo](https://arxiv.org/abs/2611.24840v1) compare replacing actions in driving forecasts with omitting them during training. Here we vary what a separate verifier sees during iterative search and measure goal attainment after execution.

[WM-VAE](https://arxiv.org/abs/2508.06096) motivates the state-reconstruction comparison. We trained a separate variational autoencoder on the LeWorldModel frame embeddings. The architecture, latent coordinates and per-round penalty scaling belong to this implementation. See [training and scoring details](followups/goal-state/METHODS.md).
