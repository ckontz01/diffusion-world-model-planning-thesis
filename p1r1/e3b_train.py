#!/usr/bin/env python3
"""P1R1-E3B diffusion and Gaussian proposers for seeds 6104 and 6105 (docs/p1r1/P1R1-E3B-PROTOCOL.md).

Runs the E10M training script that trained the confirmation study's seeds 6102 and 6103, imported from its frozen
snapshot together with every module it imports, with its own inputs per task (run_gdp_cem_e10m_train.slurm).
The only change is the script's list of accepted seeds; its derived random streams follow from the seed.

  python -m p1r1.e3b_train --task pusht|reacher|cube --condition vp_true|gaussian_true --seed 6104|6105
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

from p1r1 import spec

# run_gdp_cem_e10m_train.slurm: artifact, latent job, sequence-cache index, sequence-manifest SHA-256.
INPUTS = {
    "pusht": ("lewm-hf-22b330c", 296628, 0, "b98c17f107cbfd5daca8d387d83e034460ff8f2535113a3c05467f68442ef9cb"),
    "reacher": ("lewm", 296647, 1, "e0e202cd5da1d057b0cb6ba423eae1971f15dd38a871ad581c4f683c8eec9479"),
    "cube": ("lewm-hf-b0747c5", 296666, 2, "dede8e8d6941008fbb7c910fa2f07666e8e77c93924c007e244f1a890790a80b"),
}
PROTOCOL = "ACID-ALTERNATIVE-E10M-MULTISEED-PURE-VELOCITY-P1-PROTOCOL-2026-08-17.md"
SOURCE_MANIFEST_SHA256 = "3231a9d92fc7f6ebf333a7a361adafd40c43eb6240fa377710d9eaaa48b12c65"
PROTOCOL_SHA256 = "02606573e4c7e4341814c76974ff2020f35fedcf2e8d1d08e531dd553e9787b9"


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--task", choices=spec.TASKS, required=True)
    p.add_argument("--condition", choices=("vp_true", "gaussian_true"), required=True)
    p.add_argument("--seed", type=int, choices=spec.E3B_SEEDS, required=True)
    a = p.parse_args()
    snap = spec.E10M_SNAPSHOT
    if sha(snap / "SOURCE-MANIFEST.sha256") != SOURCE_MANIFEST_SHA256 or sha(snap / PROTOCOL) != PROTOCOL_SHA256:
        raise RuntimeError("E10M snapshot differs")
    for name in ("train_gdp_cem_e10m_models", "train_gdp_cem_proposal", "train_gdp_cem_vp_proposal", "gdp_cem_models"):
        if name in sys.modules:
            raise RuntimeError(f"{name} was imported before the E10M snapshot")
    sys.path.insert(0, str(snap))
    import gdp_cem_models
    import train_gdp_cem_e10m_models as e10m
    import train_gdp_cem_proposal
    import train_gdp_cem_vp_proposal

    for module in (e10m, train_gdp_cem_proposal, train_gdp_cem_vp_proposal, gdp_cem_models):
        if Path(module.__file__).resolve().parent != snap.resolve():
            raise RuntimeError(f"{module.__name__} not loaded from the E10M snapshot")
    if tuple(e10m.SEEDS) != (6102, 6103) or e10m.PROTOCOL_SHA256 != PROTOCOL_SHA256:
        raise RuntimeError("E10M trainer differs")
    e10m.SEEDS = tuple(e10m.SEEDS) + spec.E3B_SEEDS  # the one change: accept seeds 6104 and 6105

    artifact, latent_job, cache_index, cache_manifest_sha = INPUTS[a.task]
    base = spec.STABLEWM / f"derived/acid-alternative-v1/{a.task}/{artifact}"
    latent = base / f"p1-flat-latents-job-{latent_job}"
    sequence = base / f"gdp-cem-sequence-cache-job-297698-{cache_index}"
    out = spec.proposal_summary(a.task, a.condition, a.seed).parent
    started = time.time()
    sys.argv = ["train_gdp_cem_e10m_models.py", "--task", a.task, "--condition", a.condition, "--seed", str(a.seed),
                "--latent-h5", str(latent / "latents.h5"), "--latent-manifest", str(latent / "manifest.json"),
                "--sequence-h5", str(sequence / "sequences.h5"), "--sequence-manifest", str(sequence / "manifest.json"),
                "--expected-sequence-manifest-sha256", cache_manifest_sha, "--protocol", str(snap / PROTOCOL),
                "--source-manifest", str(snap / "SOURCE-MANIFEST.sha256"), "--output-dir", str(out)]
    e10m.main()
    summary = json.loads((out / "summary.json").read_text())
    record = {"study": "P1R1-E3B", "task": a.task, "condition": a.condition, "seed": a.seed,
              "trainer": "E10M training script from its frozen snapshot, accepted seeds extended to 6104 and 6105",
              "snapshot": str(snap), "snapshot_source_manifest_sha256": SOURCE_MANIFEST_SHA256,
              "wrapper_sha256": sha(Path(__file__)), "summary_sha256": sha(out / "summary.json"),
              "checkpoint_sha256": summary["checkpoint_sha256"], "slurm_job_id": os.environ.get("SLURM_JOB_ID"),
              "elapsed_seconds": time.time() - started}
    (out / "e3b-provenance.json").write_text(json.dumps(record, indent=1, sort_keys=True))
    print(json.dumps(record, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
