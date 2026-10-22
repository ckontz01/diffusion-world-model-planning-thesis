#!/usr/bin/env python3
"""P1R1-E1 DINO-WM latent caches (docs/p1r1/P1R1-E1-PROTOCOL.md).

Rows: exactly the confirmation study's PushT latent cache (P1_LATENTS/latents.h5: the P1 training and validation
episodes, same rows in the same order), so the confirmation study's sequence cache indexes the new latents
unchanged. For every frame, the frozen DINO-WM encoder (p1r1.dino) gives 196 x 384 patch tokens,
which are average-pooled to G x G for G in E1_GRIDS and projected onto the first 192 principal
components of the pooled features of 100,000 training-partition frames drawn with a fixed seed.
Latent statistics are recomputed on the rows the confirmation study's statistics used: the unique training rows
of the one-step transition cache behind the sequence cache (checked by reproducing the confirmation study's
statistics from its own latents first).

Pass 1 reads every frame and encodes the PCA frames; pass 2 encodes every frame. Output per grid:
E1_ROOT/cache/pool{G}/latents.h5 (row_index, episode_idx, step_idx, latent, stats/, pca/) and
manifest.json.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import time
from pathlib import Path

import h5py
try:
    import hdf5plugin  # noqa: F401 - registers the dataset's pixel compression filter
except ImportError:  # stable_worldmodel registers it otherwise
    import stable_worldmodel  # noqa: F401
import numpy as np
import torch

from p1r1 import dino, spec

BLOCK = 1000  # frames per read (ten dataset chunks of 100 frames)
ENCODE_BATCH = 250


def runs(rows: np.ndarray):
    """Contiguous runs of sorted dataset rows as (start, stop) slices."""
    breaks = np.flatnonzero(np.diff(rows) != 1) + 1
    for part in np.split(rows, breaks):
        yield int(part[0]), int(part[-1]) + 1


class Frames(torch.utils.data.Dataset):
    """Blocks of cache rows read as contiguous slices of the dataset's pixel array (uint8)."""

    def __init__(self, dataset: Path, rows: np.ndarray, keep: np.ndarray | None = None):
        self.dataset, self.rows, self.keep, self.h5 = dataset, rows, keep, None
        self.blocks = [(s, min(s + BLOCK, len(rows))) for s in range(0, len(rows), BLOCK)]

    def __len__(self):
        return len(self.blocks)

    def __getitem__(self, i):
        if self.h5 is None:
            self.h5 = h5py.File(self.dataset, "r", rdcc_nbytes=256 * 1024 * 1024)
            g = self.h5["data"] if "data" in self.h5 and hasattr(self.h5["data"], "keys") else self.h5
            self.pixels = g["pixels"]
        a, b = self.blocks[i]
        rows = self.rows[a:b]
        frames = np.concatenate([self.pixels[s:e] for s, e in runs(rows)])
        positions = np.arange(a, b)
        if self.keep is not None:
            mask = self.keep[a:b]
            frames, positions = frames[mask], positions[mask]
        if frames.dtype != np.uint8 or frames.shape[1:] != (224, 224, 3):
            raise RuntimeError(f"frame interface differs: {frames.dtype} {frames.shape}")
        return torch.from_numpy(positions), torch.from_numpy(np.ascontiguousarray(frames))


def loader(dataset: Path, rows: np.ndarray, keep=None, workers: int = 5):
    return torch.utils.data.DataLoader(Frames(dataset, rows, keep), batch_size=None, shuffle=False,
                                       num_workers=workers, prefetch_factor=2, persistent_workers=False)


def gpu_transform(frames: torch.Tensor, tf, device) -> torch.Tensor:
    """(n, 224, 224, 3) uint8 -> (n, 3, 224, 224) float32, the release transform on the batch."""
    from torchvision import tv_tensors

    x = frames.to(device, non_blocking=True).permute(0, 3, 1, 2)
    return tf(tv_tensors.Image(x)).as_subclass(torch.Tensor).contiguous()


def policy_transform(frames: torch.Tensor, tf) -> torch.Tensor:
    """The planner policy's path: the transform per frame on the CPU (stable_worldmodel WorldModelPolicy)."""
    from torchvision import tv_tensors

    return torch.stack([tf(tv_tensors.Image(x)) for x in frames.permute(0, 3, 1, 2)])


def train_rows(sequence_manifest: dict) -> tuple[np.ndarray, Path]:
    """Unique training latent rows of the transition cache (build_transition_cache's statistics rows)."""
    path = Path(sequence_manifest["transition_h5"])
    with h5py.File(path, "r") as f:
        source, target, role = f["source_index"][()], f["target_index"][()], f["role"][()]
    train = role == 0
    return np.unique(np.concatenate((source[train], target[train]))).astype(np.int64), path


def stats(latents: np.ndarray, rows: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    x = latents[rows].astype(np.float64)
    return x.mean(axis=0).astype(np.float32), x.std(axis=0).astype(np.float32)


def fit_pca(dataset, row_index, keep, model, tf, device, workers):
    """Pass 1: float64 moments of the pooled features of the PCA frames, then the top 192 components."""
    dims = {g: dino.FEATURES * g * g for g in spec.E1_GRIDS}
    total = {g: torch.zeros(dims[g], dtype=torch.float64, device=device) for g in spec.E1_GRIDS}
    outer = {g: torch.zeros(dims[g], dims[g], dtype=torch.float64, device=device) for g in spec.E1_GRIDS}
    seen, check = 0, None
    for _, frames in loader(dataset, row_index, keep, workers):
        for s in range(0, len(frames), ENCODE_BATCH):
            x = gpu_transform(frames[s:s + ENCODE_BATCH], tf, device)
            if check is None:
                ref = policy_transform(frames[s:s + 8], tf).to(device)
                check = float((x[:8] - ref).abs().max())
                if check != 0.0:
                    raise RuntimeError(f"batched transform differs from the policy's: {check}")
            tokens = model.tokens(x[:, None])[:, 0]
            for g in spec.E1_GRIDS:
                f = dino.pool(tokens, g).double()
                total[g] += f.sum(0)
                outer[g].addmm_(f.T, f)
            seen += len(x)
    pca = {}
    for g in spec.E1_GRIDS:
        mean = total[g] / seen
        cov = outer.pop(g)
        cov.div_(seen).addr_(mean, mean, alpha=-1.0)  # in place; eigh reads the lower triangle only
        values, vectors = torch.linalg.eigh(cov)
        del cov
        order = torch.argsort(values, descending=True)[: spec.E1_LATENT_DIM]
        top, comp = values[order], vectors[:, order]
        sign = torch.sign(comp[comp.abs().argmax(0), torch.arange(comp.shape[1], device=device)])
        pca[g] = {"mean": mean.float(), "components": (comp * sign).float(), "eigenvalues": top.cpu().numpy(),
                  "explained_fraction": float(top.sum() / values.clamp_min(0).sum()), "dim": dims[g]}
        del values, vectors
        torch.cuda.empty_cache()
    return pca, seen, check


def encode_all(dataset, row_index, pca, model, tf, device, workers):
    """Pass 2: every frame -> pooled -> projected, for each grid."""
    n = len(row_index)
    latents = {g: np.empty((n, spec.E1_LATENT_DIM), dtype=np.float32) for g in spec.E1_GRIDS}
    written = np.zeros(n, dtype=bool)
    repeat, began = None, time.time()
    for positions, frames in loader(dataset, row_index, None, workers):
        pos = positions.numpy()
        for s in range(0, len(frames), ENCODE_BATCH):
            x = gpu_transform(frames[s:s + ENCODE_BATCH], tf, device)
            tokens = model.tokens(x[:, None])[:, 0]
            if repeat is None:
                repeat = float((model.tokens(x[:, None])[:, 0] - tokens).abs().max())
                if repeat != 0.0:
                    raise RuntimeError("frozen DINO-WM encoder is not exactly repeatable")
            for g in spec.E1_GRIDS:
                z = (dino.pool(tokens, g) - pca[g]["mean"]) @ pca[g]["components"]
                if not torch.isfinite(z).all():
                    raise RuntimeError("non-finite latent")
                latents[g][pos[s:s + len(x)]] = z.cpu().numpy()
            written[pos[s:s + len(x)]] = True
        if (pos[-1] + 1) // 100_000 != (pos[0]) // 100_000:
            print(f"encoded_rows={pos[-1] + 1}/{n} seconds={time.time() - began:.0f}", flush=True)
    if not written.all():
        raise RuntimeError("some cache rows were not encoded")
    return latents, repeat


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--output-root", type=Path, default=spec.E1_ROOT / "cache")
    p.add_argument("--workers", type=int, default=5)
    p.add_argument("--limit-blocks", type=int, default=None, help="development smoke only: first N blocks")
    a = p.parse_args()
    started = time.time()
    outputs = {g: a.output_root / f"pool{g}" for g in spec.E1_GRIDS}
    if any((d / "manifest.json").exists() for d in outputs.values()):
        raise SystemExit("refusing to overwrite an E1 latent cache")
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    torch.use_deterministic_algorithms(True)
    device = torch.device("cuda")

    # The confirmation study's caches: rows, and the statistics rows (reproduced from its own latents).
    latent_h5, latent_manifest = spec.P1_LATENTS / "latents.h5", spec.P1_LATENTS / "manifest.json"
    sequence_h5, sequence_manifest = spec.P1_SEQUENCES / "sequences.h5", spec.P1_SEQUENCES / "manifest.json"
    lm = json.loads(latent_manifest.read_text())
    sm = json.loads(sequence_manifest.read_text())
    latent_sha = dino.sha(latent_h5)
    if lm.get("status") != "ok" or lm["output_h5_sha256"] != latent_sha or sm.get("latent_h5_sha256") != latent_sha:
        raise RuntimeError("confirmation latent cache lineage differs")
    with h5py.File(latent_h5, "r") as f:
        row_index, episode_idx, step_idx = f["row_index"][()], f["episode_idx"][()], f["step_idx"][()]
        lewm = f["latent"][()]
    with h5py.File(sequence_h5, "r") as f:
        paper_mean, paper_std = f["stats/latent_mean"][()], f["stats/latent_std"][()]
    stat_rows, transition_h5 = train_rows(sm)
    m, s = stats(lewm, stat_rows)
    reproduced = float(max(np.abs(m - paper_mean).max(), np.abs(s - paper_std).max()))
    if not (np.allclose(m, paper_mean, rtol=1e-6, atol=1e-7) and np.allclose(s, paper_std, rtol=1e-6, atol=1e-7)):
        raise RuntimeError(f"the statistics rows do not reproduce the confirmation study's latent statistics ({reproduced})")
    del lewm
    dataset = Path(lm["dataset"])  # hashed by the confirmation study's cache job (dataset_sha256)
    n = len(row_index)
    if a.limit_blocks is not None:
        n = min(n, a.limit_blocks * BLOCK)
        row_index, stat_rows = row_index[:n], stat_rows[stat_rows < n]
    rng = np.random.default_rng(spec.derived("p1r1-e1|pca-frames"))
    pca_rows = np.sort(rng.choice(stat_rows, size=min(spec.E1_PCA_FRAMES, len(stat_rows)), replace=False))
    keep = np.zeros(n, dtype=bool)
    keep[pca_rows] = True
    print(json.dumps({"rows": n, "statistics_rows": len(stat_rows), "pca_frames": len(pca_rows),
                      "paper_statistics_max_abs": reproduced, "dataset": str(dataset)}), flush=True)

    model = dino.DinoWM(device=device)
    tf = dino.transform()
    with torch.inference_mode():
        t1 = time.time()
        pca, seen, transform_check = fit_pca(dataset, row_index, keep, model, tf, device, a.workers)
        if seen != len(pca_rows):
            raise RuntimeError(f"PCA frames read {seen} != {len(pca_rows)}")
        pass1, t2 = time.time() - t1, time.time()
        print(json.dumps({"pass1_seconds": pass1, "explained": {g: pca[g]["explained_fraction"] for g in pca}}),
              flush=True)
        latents, repeat = encode_all(dataset, row_index, pca, model, tf, device, a.workers)
        pass2 = time.time() - t2

    for g in spec.E1_GRIDS:
        out = outputs[g]
        out.mkdir(parents=True, exist_ok=True)
        path = out / "latents.h5"
        partial = out / f".latents.h5.partial-{os.getpid()}"
        mean, std = stats(latents[g], stat_rows)
        if np.any(std < 1e-6):
            raise RuntimeError("near-constant latent dimension")
        with h5py.File(partial, "x") as f:
            f.create_dataset("row_index", data=row_index)
            f.create_dataset("episode_idx", data=episode_idx[:n])
            f.create_dataset("step_idx", data=step_idx[:n])
            f.create_dataset("latent", data=latents[g], chunks=(min(4096, n), spec.E1_LATENT_DIM), compression="lzf")
            st = f.create_group("stats")
            st.create_dataset("latent_mean", data=mean)
            st.create_dataset("latent_std", data=std)
            st.create_dataset("statistics_rows", data=stat_rows)
            pc = f.create_group("pca")
            pc.create_dataset("mean", data=pca[g]["mean"].cpu().numpy())
            pc.create_dataset("components", data=pca[g]["components"].cpu().numpy())
            pc.create_dataset("eigenvalues", data=pca[g]["eigenvalues"])
            pc.create_dataset("rows", data=pca_rows)
            f.attrs["grid"] = g
            f.attrs["paper_latent_h5_sha256"] = latent_sha
        os.replace(partial, path)
        manifest = {
            "status": "ok", "study": "P1R1-E1", "kind": "p1r1_e1_dino_latent_cache", "grid": g,
            "rows": int(n), "complete": a.limit_blocks is None, "latent_dim": spec.E1_LATENT_DIM,
            "pooled_dim": pca[g]["dim"], "pca_frames": int(len(pca_rows)),
            "pca_explained_fraction": pca[g]["explained_fraction"],
            "statistics_rows": int(len(stat_rows)), "paper_statistics_max_abs": reproduced,
            "paper_latent_h5": str(latent_h5), "paper_latent_h5_sha256": latent_sha,
            "paper_sequence_h5": str(sequence_h5), "transition_h5": str(transition_h5),
            "dataset": str(dataset), "dataset_sha256": lm.get("dataset_sha256"),
            "world_model": model.record, "transform": str(tf), "batched_transform_max_abs": transform_check,
            "first_repeat_max_abs": repeat, "row_index_sha256": hashlib.sha256(row_index.tobytes()).hexdigest(),
            "output_h5": str(path), "output_h5_sha256": dino.sha(path),
            "pass1_seconds": pass1, "pass2_seconds": pass2, "elapsed_seconds": time.time() - started,
            "gpu": torch.cuda.get_device_name(0), "host": platform.node(), "torch": torch.__version__,
            "slurm_job_id": os.environ.get("SLURM_JOB_ID"),
        }
        (out / "manifest.json").write_text(json.dumps(manifest, indent=1, sort_keys=True))
        print(json.dumps({k: manifest[k] for k in ("grid", "rows", "pca_explained_fraction", "output_h5_sha256")}),
              flush=True)



if __name__ == "__main__":
    main()
