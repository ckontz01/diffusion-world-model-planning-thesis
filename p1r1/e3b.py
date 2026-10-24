#!/usr/bin/env python3
"""P1R1-E3B training record and model loading (docs/p1r1/P1R1-E3B-PROTOCOL.md).

  python -m p1r1.e3b --freeze   checks the eighteen trained models and writes results/p1r1-e3b/train/TRAINED.json

Episodes load only models listed in TRAINED.json: the diffusion and Gaussian proposers through the E10M loader the
confirmation study used for seeds 6102 and 6103 (evaluate_gdp_cem_e10m_p1.load_new_checkpoint), the mixtures
through the runtime's own identity checks plus the recorded hash.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path

from p1r1 import spec

TRAINED = spec.E3B_ROOT / "train/TRAINED.json"
SOURCE_MANIFEST_SHA256 = "3231a9d92fc7f6ebf333a7a361adafd40c43eb6240fa377710d9eaaa48b12c65"
PROTOCOL_SHA256 = "02606573e4c7e4341814c76974ff2020f35fedcf2e8d1d08e531dd553e9787b9"
GMM_MODES = 8


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def key(task: str, kind: str, seed: int) -> str:
    return f"{task}/{kind}/{seed}"


def freeze() -> None:
    import torch

    if TRAINED.exists():
        raise SystemExit("the E3B training record is already frozen")
    models = {}
    for task in spec.TASKS:
        for seed in spec.E3B_SEEDS:
            for condition in ("vp_true", "gaussian_true"):
                path = spec.proposal_summary(task, condition, seed)
                s = json.loads(path.read_text())
                checkpoint = Path(s["checkpoint"])
                if (s.get("status") != "ok" or s.get("task") != task or s.get("condition") != condition
                        or s.get("seed") != seed or s.get("protocol_sha256") != PROTOCOL_SHA256
                        or s.get("source_manifest_sha256") != SOURCE_MANIFEST_SHA256
                        or checkpoint.parent != path.parent or sha(checkpoint) != s["checkpoint_sha256"]):
                    raise RuntimeError(f"E3B model {task}/{condition}/{seed} is incomplete or differs")
                models[key(task, condition, seed)] = {
                    "summary_sha256": sha(path), "checkpoint_sha256": s["checkpoint_sha256"],
                    "best_step": s.get("best_step"), "best_validation": s.get("best_validation"),
                    "elapsed_seconds": s.get("elapsed_seconds")}
            path = spec.gmm_checkpoint(task, seed, GMM_MODES)
            payload = torch.load(path, map_location="cpu", weights_only=False)
            summary = json.loads((path.parent / "summary.json").read_text())
            if (payload.get("kind") != "p1r1_gmm_checkpoint" or payload["task"] != task or payload["seed"] != seed
                    or payload["modes"] != GMM_MODES or summary.get("status") != "ok"):
                raise RuntimeError(f"E3B mixture {task}/{seed} is incomplete or differs")
            models[key(task, f"gmm_m{GMM_MODES}", seed)] = {
                "checkpoint_sha256": sha(path), "summary_sha256": sha(path.parent / "summary.json"),
                "best_validation": summary.get("best_validation"), "best_step": summary.get("best_step")}
    record = {"study": "P1R1-E3B", "seeds": list(spec.E3B_SEEDS), "models": models, "frozen_at": time.time(),
              "e10m_source_manifest_sha256": SOURCE_MANIFEST_SHA256, "e10m_protocol_sha256": PROTOCOL_SHA256}
    TRAINED.write_text(json.dumps(record, indent=1, sort_keys=True))
    print(json.dumps({"models": len(models), "record": str(TRAINED), "sha256": sha(TRAINED)}, indent=1))


def record() -> dict:
    return json.loads(TRAINED.read_text())["models"]


def load_proposer(task: str, condition: str, seed: int, device):
    """A diffusion or Gaussian proposer of seed 6104 or 6105, through the E10M loader."""
    import evaluate_gdp_cem_e10m_p1 as e10m

    entry = record()[key(task, condition, seed)]
    path = spec.proposal_summary(task, condition, seed)
    if sha(path) != entry["summary_sha256"]:
        raise RuntimeError("E3B proposal summary differs from the frozen record")
    model, payload, loaded = e10m.load_new_checkpoint(path, task=task, condition=condition, seed=seed,
                                                     source_manifest_sha256=SOURCE_MANIFEST_SHA256, device=device)
    if loaded.get("checkpoint_sha256") != entry["checkpoint_sha256"]:
        raise RuntimeError("E3B proposal checkpoint differs from the frozen record")
    return model, payload, loaded


def gmm_sha256(task: str, seed: int, modes: int) -> str:
    return record()[key(task, f"gmm_m{modes}", seed)]["checkpoint_sha256"]


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--freeze", action="store_true", required=True)
    p.parse_args()
    freeze()
