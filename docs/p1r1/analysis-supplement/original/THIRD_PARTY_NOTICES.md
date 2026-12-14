# Third-party notices for the planning experiments

The project MIT license covers original software and documentation. These notices identify upstream work used by the experiments. Including a notice does not mean that a package, checkpoint or dataset is distributed here.

## Planning software

The solver routines in `cluster/prometheus/gdp_cem_models.py`, `p1r1/refine.py` and `cluster/prometheus/execute_fixed_subgoal_candidates.py` share parts of the initialization, sampling and elite-selection code with [Stable Worldmodel 0.0.6](https://pypi.org/project/stable-worldmodel/0.0.6/) by Lucas Maes, Quentin Le Lidec and Randall Balestriero. The project includes its own proposal, refinement and selection variants. The solver files `cem.py`, `icem.py` and `mppi.py` from that distribution match the [historical upstream source](https://github.com/galilai-group/stable-worldmodel/tree/2527e5e56cd0c20a1b240ab1aa7f01dcf8efad5f/stable_worldmodel/solver). Both the historical and subsequent upstream notices are retained below.

The PRISM comparison in `cluster/prometheus/gdp_cem_e12_prism_models.py` implements the PRISM prior and search equations with the study's solver interface. See [the reference implementation](https://github.com/YuhaiW/prism-jepa/tree/baa0eb95efb812196b68796c258b1f0cf10b7625). The comparison with PRISM-DP uses a reconstruction. The [SAGE comparison](https://github.com/PKU-ML/SAGE/tree/8219029fd52e89157e05aebb998ab26f0ef46966) uses the released implementation as an external dependency. The model adapters, experiment settings and reported outcomes are specific to this study.

## Separately obtained assets

* Niccolò Castelli, Francesco Massafra, Samuele Punzo, Salvatore Lo Sardo and Ippokratis Pantelidis released the [Hi-LeWM artifact](https://doi.org/10.5281/zenodo.21353240) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The study uses its checkpoint conversion utility with separately acquired Le-WM weights. Conversion changes the storage format. The utility and converted model files are not included in the analysis supplement.
* Fabio F. Oberweger, Michael Schwingshackl and Markus Murschitz released the DINO-WM checkpoints for [PushT](https://huggingface.co/fafraob/point-cloud-pusht/tree/664278a4c0b4c5f607d0993744986b2d10b4168e/dino-wm) and [Reacher](https://huggingface.co/fafraob/point-cloud-reacher/tree/e49311dece3de2bf86c8f520e5e601e0e2fbb5ba/dino-wm) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The study uses frozen weights with its own loading and scoring adapters. No checkpoint is distributed. The [release notices](https://github.com/fafraob/point-lewm/blob/d2ba2f7e3a1cacdddb3b2991dcc7bd463b733a48/THIRD_PARTY_NOTICES.md) distinguish the other models in that repository.
* Meta's [DINOv2 ViT-S/14](https://github.com/facebookresearch/dinov2/tree/7764ea0f912e53c92e82eb78a2a1631e92725fc8) and the [AnyGoal task files](https://huggingface.co/datasets/HazelNam/anygoal/tree/1719e7dab2fbeb07a0d5c3cf9cd881bc49510c88) from Nam and colleagues use [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0). The studies report outcomes from selected windows. No encoder or task file is redistributed.
* The original [Le-WM data and trained weights](https://huggingface.co/collections/quentinll/lewm) provided by Quentin Le Lidec and colleagues, [SAGE weights](https://huggingface.co/CLTRAY/SAGE/tree/1b5afbc8eeb1c8e99d9529099e1aa15f392a6346) and [PRISM reference bundles](https://huggingface.co/YuhaiW/prism-jepa-pusht/tree/40461a2269da322c24738835880a3aef768828e8) have MIT metadata. The experiment code expects external assets where applicable. The analysis supplement contains reduced observations of experimental performance, without the underlying datasets and weights.

Third-party terms remain with each component. Keep the relevant copyright, permission and disclaimer texts with copies of the corresponding code. Check the original terms before distributing any additional external assets. The notices below are reproduced from the identified sources.

## Stable Worldmodel, historical solver sources

[Source notice](https://github.com/galilai-group/stable-worldmodel/blob/2527e5e56cd0c20a1b240ab1aa7f01dcf8efad5f/LICENSE)

```text
MIT License

Copyright (c) 2025 AI.QED Group @ Brown

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Stable Worldmodel, subsequent project notice

[Source notice](https://github.com/galilai-group/stable-worldmodel/blob/main/LICENSE)

```text
MIT License

Copyright (c) 2026 GalilAI-group

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## LeWorldModel

[Source notice](https://github.com/lucas-maes/le-wm/blob/8edfeb336732b5f3ce7b8b210d0ba370a09e2cac/LICENSE)

```text
MIT License

Copyright (c) 2026 Lucas Maes

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Point-LeWM release and its reference implementation

[Source notice](https://github.com/fafraob/point-lewm/blob/d2ba2f7e3a1cacdddb3b2991dcc7bd463b733a48/LICENSE)

```text
This repository is a fork of LeWorldModel (https://github.com/lucas-maes/le-wm),
released under the MIT license reproduced below. Modifications and additions made
for the paper "Does Latent Planning Survive Point Clouds?" are Copyright (c) 2026
its anonymous authors and are released under the same MIT license.

MIT License

Copyright (c) 2026 Lucas Maes

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## DINO-WM

[Source notice](https://github.com/gaoyuezhou/dino_wm/blob/0a9492fa12044b852ae9e001cc74604b79c8bb0c/LICENSE)

```text
MIT License

Copyright (c) 2025 gaoyuezhou

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## PRISM-JEPA

[Source notice](https://github.com/YuhaiW/prism-jepa/blob/baa0eb95efb812196b68796c258b1f0cf10b7625/LICENSE)

```text
MIT License

Copyright (c) 2026 Lucas Maes (upstream LeWM / stable-worldmodel)
Copyright (c) 2026 Yuhai Wang (PRISM additions: prism_mppi, prism_cem,
    prism_head_policy, oracle_policy, eval_oracle, eval_prism_head,
    train_prior_head, and patches to vendored LeWM files)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## SAGE

[Source notice](https://github.com/PKU-ML/SAGE/blob/8219029fd52e89157e05aebb998ab26f0ef46966/LICENSE)

```text
MIT License

Copyright (c) 2026 SAGE Authors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Diffusion Policy and PushT

[Source notice](https://github.com/real-stanford/diffusion_policy/blob/main/LICENSE)

```text
MIT License

Copyright (c) 2023 Columbia Artificial Intelligence and Robotics Lab

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## OGBench

[Source notice](https://github.com/seohongpark/ogbench/blob/master/LICENSE)

```text
The MIT License (MIT)

Copyright (c) 2024 OGBench Authors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
```

## ROS Industrial Consortium, UR5e description

[Source notice](https://github.com/seohongpark/ogbench/blob/master/ogbench/manipspace/descriptions/universal_robots_ur5e/LICENSE)

```text
Copyright 2018 ROS Industrial Consortium

Redistribution and use in source and binary forms, with or without modification,
are permitted provided that the following conditions are met:

1. Redistributions of source code must retain the above copyright notice, this
list of conditions and the following disclaimer.

2. Redistributions in binary form must reproduce the above copyright notice,
this list of conditions and the following disclaimer in the documentation and/or
other materials provided with the distribution.

3. Neither the name of the copyright holder nor the names of its contributors
may be used to endorse or promote products derived from this software without
specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND
ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE FOR
ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES
(INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON
ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
(INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
```

## ROS-Industrial, Robotiq 2F-85 description

[Source notice](https://github.com/seohongpark/ogbench/blob/master/ogbench/manipspace/descriptions/robotiq_2f85/LICENSE)

```text
Copyright (c) 2013, ROS-Industrial
All rights reserved.

Redistribution and use in source and binary forms, with or without modification,
are permitted provided that the following conditions are met:

  Redistributions of source code must retain the above copyright notice, this
  list of conditions and the following disclaimer.

  Redistributions in binary form must reproduce the above copyright notice, this
  list of conditions and the following disclaimer in the documentation and/or
  other materials provided with the distribution.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND
ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE FOR
ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES
(INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON
ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
(INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
```
