#!/usr/bin/env python3
"""P1R1-RENDER step 1 (docs/p1r1/P1R1-RENDER-PROTOCOL.md).

For every PushT confirmation start, compare the environment's render of the goal state (the
unfamiliar-goal cohort's goal path) with the dataset goal frame the planners were given, and the
rendered start with the dataset start frame. No planning is run and no outcome is read.

With --outline dataset this is P1R1-OUTLINE step 1 (docs/p1r1/P1R1-OUTLINE-PROTOCOL.md):
the same comparison with the corrected renderer, and the rule that gates step 2. The job exits
with status 3 when the rule fails, so step 2 jobs submitted with afterok never start.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import torch

from p1r1 import cohort as cohorts
from p1r1 import spec

# P1R1-RENDER step 1 (docs/p1r1/p1r1-outcomes/render-check.json): median latent distance
# between the original start renders and the dataset start frames.
ORIGINAL_START_MEDIAN = 14.153427271806656


def pixel_stats(a: np.ndarray, b: np.ndarray) -> dict:
    if a.shape != b.shape:
        return {"same_shape": False}
    d = np.abs(a.astype(np.int16) - b.astype(np.int16))
    per_pixel = d.max(axis=-1)
    return {"same_shape": True, "identical": bool(d.max() == 0), "mean_abs": float(d.mean()),
            "frac_pixels_differ": float((per_pixel > 0).mean()), "frac_pixels_differ_gt16": float((per_pixel > 16).mean()),
            "max_abs": int(d.max())}


def summary(values) -> dict:
    x = np.asarray(values, dtype=np.float64)
    return {"mean": float(x.mean()), **{f"p{q}": float(np.percentile(x, q)) for q in (0, 10, 50, 90, 100)}}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--examples", type=int, default=6)
    p.add_argument("--task", choices=("pusht", "reacher"), default="pusht")
    p.add_argument("--device", default="cpu", help="Reacher renders through EGL, so it runs as a GPU job")
    p.add_argument("--outline", choices=("native", "dataset"), default="native",
                   help="P1R1-OUTLINE step 1: render with the target outline where the dataset frames show it")
    p.add_argument("--limit", type=int, default=None, help="development smoke: first N starts only")
    a = p.parse_args()
    from PIL import Image
    from torchvision import tv_tensors

    from dtv_success_cost_r4.native import environment
    from p1r1.runtime import Runner
    if a.outline == "dataset":
        if a.task != "pusht":
            raise SystemExit("P1R1-OUTLINE covers PushT only")
        from p1r1.outline import environment

    seed = spec.SEEDS[0]
    runner = Runner(a.task, seed, [], device=a.device)
    transform = runner.transform["goal"]

    def embed(image: np.ndarray) -> torch.Tensor:
        # WorldModelPolicy._prepare_info for one image, then the cost model's encoder.
        x = np.transpose(image[None], (0, 3, 1, 2))
        x = torch.stack([transform(tv_tensors.Image(v)) for v in x])
        x = x.reshape(1, 1, *x.shape[1:]).to(runner.device)
        return runner.wm.encode({"pixels": x})["emb"][0, -1].double().cpu()

    def dist(u: torch.Tensor, v: torch.Tensor) -> float:
        return float(((u - v) ** 2).sum())

    rows = cohorts.read("p4", a.task)
    if len(rows) != spec.P4_PER_TASK:
        raise RuntimeError("confirmation cohort size differs")
    if a.limit is not None:
        rows = rows[: a.limit]
    a.output.mkdir(parents=True, exist_ok=False)
    records, shapes = [], set()
    with torch.inference_mode():
        for row in rows:
            data, target, goal_data = runner.source(row)
            seeds = spec.episode_seeds(a.task, seed, row["eval_index"], "p4")
            np.random.seed(seeds["environment"])
            world, reset = environment(a.task, data, target, seeds["environment"])
            try:
                reset()
                goal_render = runner.rendered_goal(world, row, target, seeds)[0, 0].copy()
                start_render = np.asarray(world.infos["pixels"])[0, 0].copy()
            finally:
                world.close()
            start_data = np.asarray(runner.group["pixels"][row["source_global_row"]])
            before_goal = np.asarray(runner.group["pixels"][row["goal_global_row"] - 1])
            shapes.add((str(goal_data.dtype), goal_data.shape, str(goal_render.dtype), goal_render.shape))
            e = {k: embed(v) for k, v in (("goal_render", goal_render), ("goal_data", goal_data),
                                          ("start_render", start_render), ("start_data", start_data),
                                          ("before_goal", before_goal))}
            records.append({
                "eval_index": row["eval_index"], "episode_id": row["episode_id"], "start_step": row["start_step"],
                "goal_pixels": pixel_stats(goal_render, goal_data), "start_pixels": pixel_stats(start_render, start_data),
                "latent_goal_render_vs_data": dist(e["goal_render"], e["goal_data"]),
                "latent_start_vs_goal_data": dist(e["start_render"], e["goal_data"]),
                "latent_start_vs_goal_render": dist(e["start_render"], e["goal_render"]),
                "latent_goal_vs_one_step_earlier": dist(e["goal_data"], e["before_goal"]),
                "latent_start_render_vs_data": dist(e["start_render"], e["start_data"]),
            })
            if len(records) <= a.examples:
                size = goal_render.shape[:2][::-1]
                for name, render, frame in (("goal", goal_render, goal_data), ("start", start_render, start_data)):
                    if name == "start" and a.outline == "native":
                        continue  # P1R1-RENDER saved goal panels only
                    frame = np.asarray(Image.fromarray(frame).resize(size))
                    panels = [frame, render, np.clip(np.abs(render.astype(np.int16) - frame.astype(np.int16)) * 4,
                                                     0, 255).astype(np.uint8)]
                    Image.fromarray(np.concatenate(panels, axis=1)).save(a.output / f"{name}-{row['eval_index']:03d}.png")
    with (a.output / "per-start.jsonl").open("x") as f:
        for r in records:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    gp = [r["goal_pixels"] for r in records]
    sp = [r["start_pixels"] for r in records]
    lat = lambda k: [r[k] for r in records]
    ratio = [r["latent_goal_render_vs_data"] / r["latent_start_vs_goal_data"] for r in records]
    out = {
        "study": "P1R1-RENDER step 1" if a.task == "pusht" else "P1R1-OOD-REACHER goal-image step 1", "task": a.task, "starts": len(records), "environment_seed_block": seed,
        "image_interfaces": [list(map(str, s)) for s in sorted(shapes)],
        "goal_identical": sum(bool(g.get("identical")) for g in gp),
        "goal_same_shape": sum(bool(g["same_shape"]) for g in gp),
        "goal_mean_abs": summary([g["mean_abs"] for g in gp if g["same_shape"]]) if any(g["same_shape"] for g in gp) else None,
        "goal_frac_pixels_differ": summary([g["frac_pixels_differ"] for g in gp if g["same_shape"]]) if any(g["same_shape"] for g in gp) else None,
        "start_identical": sum(bool(s.get("identical")) for s in sp),
        "start_mean_abs": summary([s["mean_abs"] for s in sp if s["same_shape"]]) if any(s["same_shape"] for s in sp) else None,
        "latent": {k: summary(lat(k)) for k in ("latent_goal_render_vs_data", "latent_start_vs_goal_data",
                                                "latent_start_vs_goal_render", "latent_goal_vs_one_step_earlier",
                                                "latent_start_render_vs_data")},
        "latent_ratio_goal_render_vs_data_over_start_vs_goal": summary(ratio),
        "fraction_render_gap_below_one_step": float(np.mean([r["latent_goal_render_vs_data"] < r["latent_goal_vs_one_step_earlier"]
                                                             for r in records])),
    }
    out["step2_required"] = out["goal_identical"] != len(records)
    passes = True
    if a.outline == "dataset":
        # P1R1-OUTLINE step 1 rule: the corrected start renders' median latent distance to the dataset
        # start frames is at most a quarter of the original renders' (P1R1-RENDER step 1).
        reference = ORIGINAL_START_MEDIAN
        median = out["latent"]["latent_start_render_vs_data"]["p50"]
        passes = median <= reference / 4
        out.update(study="P1R1-OUTLINE step 1", outline="dataset", step2_required=None,
                   outline_rule={"median_latent_start_render_vs_data": median, "original_median": reference,
                                 "threshold": reference / 4, "passes": bool(passes)})
    (a.output / "render-check.json").write_text(json.dumps(out, indent=1, sort_keys=True))
    print(json.dumps(out, indent=1, sort_keys=True))
    runner.close()
    if not passes:
        sys.exit(3)


if __name__ == "__main__":
    main()
