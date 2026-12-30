# State VAE implementation

[model.py](model.py) defines the network, native-coordinate reconstruction score and checkpoint checks. [train.py](train.py) implements the original optimizer, sampling, validation and final-step checkpointing. This is the study's vector adaptation of the state-reconstruction penalty proposed by [Jing and Boularias](https://arxiv.org/abs/2508.06096). No external model code or weights are bundled.

These files are for inspecting the training and scoring procedure. The CPU analysis does not import them. Training requires PyTorch, h5py, NumPy, CUDA and the original hash-matched caches. The supplied records contain cache digests and training summaries, not the cache contents. The study used PyTorch 2.5.1 with CUDA 12.1.

The public path adapter accepts an explicit `--data-root` with a `cube/` or `pusht/` subdirectory. Inside the task directory the trainer expects `frames/latents.h5`, `frames/manifest.json`, `transitions/transitions.h5` and `transitions/manifest.json`. Cache integrity checks are unchanged.

The code records hashes of its own model and trainer files. The [training records](../data/training.json) retain the hashes at execution time. Paths and batch identifiers were removed for publication, so new runs with these files have different source hashes. Checkpoints from the earlier installation cannot be loaded with this copy's identity check. The public verification program reconstructs the statistics directly from trial rows.
