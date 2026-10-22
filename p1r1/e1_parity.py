#!/usr/bin/env python3
"""P1R1-E1 check before any episode: the wrapper (p1r1.dino) against the diagnostics study's loader.

On fixed inputs (four PushT dataset frames, 300 release-normalised action sequences from a fixed
generator), compares with WM-DIAG's Adapter (wm_diag0_campaign_v4.models, backbone dinowm_noprop):
  1. patch tokens of the frames (expected identical);
  2. the final predicted tokens for identical release actions (expected identical);
  3. the planning cost of 300 candidates given in the planner's coordinates, which the wrapper converts
     to the release's normalisation (expected equal within bfloat16 tolerance).
Also times one 300-candidate cost call. Exit code 3 if a check fails.
"""
from __future__ import annotations

import argparse
import json
import sys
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

TOLERANCE = 2.0 ** -8  # relative, on costs: one bfloat16 step (8 significand bits)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    torch.backends.cudnn.deterministic = True
    torch.use_deterministic_algorithms(True)
    from sklearn import preprocessing

    sys.path.insert(0, str(spec.DINO_CAMPAIGN))
    from wm_diag0_campaign_v4.models import Adapter

    contract = json.loads((spec.DINO_CAMPAIGN / "CONTRACT.json").read_text())
    adapter = Adapter("pusht", "dinowm_noprop", str(spec.DINO_CAMPAIGN), contract, device="cuda")
    model = dino.DinoWM(device="cuda")
    tf = dino.transform()

    lm = json.loads((spec.P1_LATENTS / "manifest.json").read_text())
    with h5py.File(spec.P1_LATENTS / "latents.h5", "r") as f:
        rows = f["row_index"][()]
    picks = np.sort(rows[[0, 1000, 500_000, 1_500_000]])
    with h5py.File(lm["dataset"], "r") as f:
        g = f["data"] if "data" in f and hasattr(f["data"], "keys") else f
        frames = np.stack([g["pixels"][int(r)] for r in picks])
        values = np.asarray(g["action"][()])
    values = values[~np.isnan(values).any(axis=1)]
    scaler = preprocessing.StandardScaler().fit(values)
    model.set_planner_scaler(scaler.mean_, scaler.scale_)

    out = {"rows": picks.tolist(), "planner_mean": scaler.mean_.tolist(), "planner_scale": scaler.scale_.tolist(),
           "release_mean": model.release_mean.tolist(), "release_std": model.release_std.tolist(),
           "gpu": torch.cuda.get_device_name(0)}
    with torch.inference_mode():
        # 1. tokens
        pixels = torch.stack([tf(x) for x in torch.from_numpy(frames).permute(0, 3, 1, 2)]).to("cuda")
        mine = model.tokens(pixels[:, None])[:, 0]
        theirs = adapter.encode_tensor(frames)
        out["tokens_max_abs"] = float((mine - theirs).abs().max())

        # 2. rollout with identical inputs: frame 0 encoded alone, as the adapter's forecast and the planner do
        gen = torch.Generator().manual_seed(spec.derived("p1r1-e1|parity-actions"))
        release = torch.randn(300, 5, 10, generator=gen).clamp(-3, 3)
        hist = model.tokens(pixels[:1][:, None])  # (1, 1, 196, 384)
        m2 = model.rollout(hist.expand(100, -1, -1, -1), release[:100].cuda())
        t2 = adapter.forecast_tensor(frames[:1], release[:100])[:, -1]
        out["rollout_max_abs"] = float((m2 - t2).abs().max())
        # Diagnostic: bfloat16 tokens depend on the encoding batch; the difference grows through the rollout.
        out["tokens_batch1_vs_batch4_max_abs"] = float((hist[:, 0] - mine[:1]).abs().max())
        m4 = model.rollout(mine[:1][:, None].expand(100, -1, -1, -1), release[:100].cuda())
        out["rollout_batch1_vs_batch4_max_abs"] = float((m2 - m4).abs().max())
        out["rollout_batch1_vs_batch4_relative_mse"] = float((m2 - m4).pow(2).mean() / m2.pow(2).mean())

        # 3. costs: release actions -> planner coordinates for the wrapper
        r = release.double().reshape(300, 5, 5, 2)
        physical = r * torch.as_tensor(model.release_std) + torch.as_tensor(model.release_mean)
        planner = ((physical - torch.as_tensor(scaler.mean_)) / torch.as_tensor(scaler.scale_)).float().reshape(300, 5, 10)
        roundtrip = model.release_actions(planner[None].cuda())[0].cpu()
        out["action_roundtrip_max_abs"] = float((roundtrip - release).abs().max())
        info = {"pixels": pixels[:1][None, None].expand(1, 300, 1, 3, 224, 224),
                "goal": pixels[3:4][None, None].expand(1, 300, 1, 3, 224, 224),
                "action": torch.zeros(1, 300, 1, 10, device="cuda")}
        torch.cuda.synchronize()
        t0 = time.perf_counter()
        c_mine = model.get_cost(dict(info), planner[None].cuda())
        torch.cuda.synchronize()
        out["cost_seconds_300"] = time.perf_counter() - t0
        c_theirs = adapter.costs({k: info[k] for k in ("pixels", "goal", "action")}, release[None].cuda())
        rel = ((c_mine - c_theirs).abs() / c_theirs.abs().clamp_min(1e-12)).max()
        out["cost_max_relative"] = float(rel)
        out["cost_rank_agreement_top30"] = float(len(set(torch.topk(c_mine[0], 30, largest=False).indices.tolist())
                                                     & set(torch.topk(c_theirs[0], 30, largest=False).indices.tolist())) / 30)
        out["cost_range"] = [float(c_theirs.min()), float(c_theirs.max())]
    out["checks"] = {"tokens_identical": out["tokens_max_abs"] == 0.0,
                     "rollout_identical": out["rollout_max_abs"] == 0.0,
                     "costs_within_tolerance": out["cost_max_relative"] <= TOLERANCE}
    out["passed"] = all(out["checks"].values())
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(out, indent=1, sort_keys=True))
    print(json.dumps(out, indent=1, sort_keys=True))
    if not out["passed"]:
        raise SystemExit(3)


if __name__ == "__main__":
    main()
