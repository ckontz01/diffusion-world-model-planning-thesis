# Sources and licenses for the planning experiments

The [offline analysis](README.md) uses Python 3.10, NumPy 1.26.4 and the study's reduced outcomes. The [MIT license](LICENSE) covers the project's original software and documentation. The repository and this standalone supplement include [third-party notices](THIRD_PARTY_NOTICES.md) for reused work. The upstream datasets, model weights, simulator assets and Python distributions are obtained separately under their own terms.

## How to check a source

* [Dataset and checkpoint files](asset-sources.csv) lists 18 file hashes across 12 model and dataset repositories. Each row links to the publisher's record at a revision containing the matching file. Compare the SHA-256 digest of the original file before unpacking or conversion. A matching revision identifies the bytes. Several revisions can contain the same file.
* [Environment inventory](runtime-licenses.csv) records the package version, license declaration, evidence and project link for the two experiment environments and the NumPy version used for verification. The two environments have 192 distinct package and version pairs between them. The inventory includes installed packages that individual runs may never import. It excludes the host operating system, drivers and base container. Libraries with bundled components can have additional terms in their distributions.
* [Third-party notices](THIRD_PARTY_NOTICES.md) identifies the affected solver files, keeps the copyright and permission texts and credits the checkpoint and conversion tools. Retain the applicable notices when copying or adapting code. The upstream terms govern any separate redistribution of a dataset or model.

## Models and evaluation data

| Asset | How the study used it | Published terms |
| --- | --- | --- |
| [LeWorldModel](https://github.com/lucas-maes/le-wm/tree/8edfeb336732b5f3ce7b8b210d0ba370a09e2cac) by Maes et al. and [Le-WM data and weights](https://huggingface.co/collections/quentinll/lewm) from Quentin Le Lidec and colleagues | Frozen models and task data for PushT, Reacher and Cube. The file register separates the three data archives from the three weight files. | MIT for the code and all six source files |
| [Hi-LeWM](https://doi.org/10.5281/zenodo.21353240) by Castelli et al. | The checkpoint conversion script changes the serialization of Le-WM parameters. The experiments use the original frozen weights. | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) for the Zenodo release |
| [AnyGoal](https://huggingface.co/datasets/HazelNam/anygoal/tree/1719e7dab2fbeb07a0d5c3cf9cd881bc49510c88) by Nam et al. | Test files for StackT, PushT Antigoal and Cube Diagonal. We use selected windows to evaluate planners and share the resulting measurements. | [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0) |
| [DINO-WM](https://github.com/gaoyuezhou/dino_wm/tree/0a9492fa12044b852ae9e001cc74604b79c8bb0c) by Zhou et al. and [DINOv2](https://github.com/facebookresearch/dinov2/tree/7764ea0f912e53c92e82eb78a2a1631e92725fc8) by Oquab et al. | Implementation and Meta's ViT-S/14 image encoder. The evaluation uses project-specific loading and scoring adapters. | MIT for DINO-WM code and Apache 2.0 for DINOv2 |
| [Point-LeWM](https://github.com/fafraob/point-lewm/tree/d2ba2f7e3a1cacdddb3b2991dcc7bd463b733a48) by Oberweger et al. | Frozen **DINO-WM** checkpoints for [PushT](https://huggingface.co/fafraob/point-cloud-pusht/tree/664278a4c0b4c5f607d0993744986b2d10b4168e/dino-wm) and [Reacher](https://huggingface.co/fafraob/point-cloud-reacher/tree/e49311dece3de2bf86c8f520e5e601e0e2fbb5ba/dino-wm). The Reacher checkpoint enters the saved-candidate diagnostic. The point-cloud models are outside this comparison. | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) for both checkpoint releases. The repository code has an MIT license. |
| [PRISM-JEPA](https://github.com/YuhaiW/prism-jepa/tree/baa0eb95efb812196b68796c258b1f0cf10b7625) by YuhaiW and contributors | Reference implementation for the PRISM comparison. The four PRISM files in the register document an earlier check of the released bundles. The reported reconstructed comparisons use locally trained priors. | MIT for the reference code and both bundles |
| [SAGE](https://github.com/PKU-ML/SAGE/tree/8219029fd52e89157e05aebb998ab26f0ef46966) by Cheng et al. and [CLTRAY/SAGE](https://huggingface.co/CLTRAY/SAGE/tree/1b5afbc8eeb1c8e99d9529099e1aa15f392a6346) | Released implementation, PushT action priors and generator for the SAGE evaluation. | MIT for the code and weight release |

The ACID comparison follows the equations of Seo et al. The study implements the comparison locally without importing an ACID model or software package.

## Planners and simulators

| Component | Source and role | Terms |
| --- | --- | --- |
| [Stable Worldmodel 0.0.6](https://pypi.org/project/stable-worldmodel/0.0.6/) | [Maes et al. (2026)](https://arxiv.org/abs/2605.21800) provide the planning library. The repository adapts parts of the solver routines. The notices retain both the historical and current upstream credits. | MIT |
| PushT | [Diffusion Policy](https://github.com/real-stanford/diffusion_policy) by Chi et al., via Stable Worldmodel, with Pymunk and Pygame. | MIT for Diffusion Policy, Stable Worldmodel and Pymunk. [LGPL](https://www.pygame.org/docs/LGPL.txt) for Pygame. |
| Reacher | [DeepMind Control Suite](https://arxiv.org/abs/1801.00690) by Tassa et al., [dm_control](https://doi.org/10.1016/j.simpa.2020.100022) by Tunyasuvunakool et al. and [MuJoCo](https://doi.org/10.1109/IROS.2012.6386109) by Todorov et al. The study environment uses dm_control 1.0.44 and MuJoCo 3.11.0. | Apache 2.0 |
| Cube | [OGBench 1.2.1](https://pypi.org/project/ogbench/1.2.1/) by Park et al. uses the Universal Robots UR5e and Robotiq 2F-85 descriptions in ManipSpace. See the [two model notices](THIRD_PARTY_NOTICES.md). | MIT for OGBench, BSD-3-Clause for the UR5e and BSD-2-Clause for the gripper |

The study uses Gymnasium 1.3.0 (MIT) and PyTorch 2.5.1 (BSD-3-Clause for the project code). The offline analysis uses [NumPy 1.26.4](https://numpy.org/doc/1.26/license.html) (BSD-3-Clause for the project code). The environment inventory records additional package notices and licenses, including separate versions in the SAGE environment.
