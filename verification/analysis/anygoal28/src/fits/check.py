"""Audit one smoke seed, or all three full seeds, from the archived PushT fits."""
import argparse
from pathlib import Path
import math
import json
from fits.train import ARMS, ENDPOINT, SMOKE, SEEDS, load_factor, base, array_sha


def audit(pusht_dir, *, smoke=False):
    seeds = SEEDS[:1] if smoke else SEEDS
    result = []
    paired = ("initial_state_sha256", "draw_sha256")
    common = ("model_config", "split_sha256", "stats_sha256", "train_rows", "validation_rows",
              "trainer_sha256", "base_trainer_sha256", "parameter_count", "step", "batch_size")
    seen = set()
    for seed in seeds:
        group = []
        for arm in ARMS:
            path = pusht_dir / arm / str(seed) / "final.pt"
            m, p = load_factor(path, task="pusht", condition=arm, seed=seed, device="cpu", allow_smoke=smoke)
            summary = json.loads(path.with_name("summary.json").read_bytes())
            if (p["step"] != (SMOKE if smoke else ENDPOINT)
                    or p["smoke"] != smoke
                    or not math.isfinite(p["validation"]["x0_mse"])
                    or not p["validation"]["absent_channels_checked"]
                    or summary["parameter_count"] != base.count_parameters(m)
                    or summary["batch_size"] != 512
                    or set(p["stats_sha256"]) != {f"{a}_{b}" for a in
                        ("planner_primitive_action", "latent", "residual") for b in ("mean", "std")}
                    or any(digest != array_sha(p[k]) for k, digest in p["stats_sha256"].items())):
                raise ValueError(f"Bad fit {arm} seed {seed}")
            if summary["checkpoint_sha256"] in seen:
                raise ValueError("Repeated checkpoint")
            seen.add(summary["checkpoint_sha256"])
            if group:
                for k in paired:
                    if summary[k] != group[0][k]:
                        raise ValueError(f"Pairing mismatch in {k} for seed {seed}, {arm}")
            if result:
                for k in common:
                    if summary[k] != result[0][k]:
                        raise ValueError(f"Setup mismatch in {k} for seed {seed}, {arm}")
            group.append(summary)
            result.append(summary)
    for k in paired:
        if len(set(json.dumps(row[k], sort_keys=True) for row in result)) != len(seeds):
            raise ValueError(f"Seed streams shared across seeds for {k}")
    return {"ok": True, "seeds": seeds, "conditions": ARMS, "fits": len(result),
            "smoke": smoke, **{k: result[0][k] for k in common}}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pusht_dir", type=Path)
    p.add_argument("--smoke", action="store_true")
    args = p.parse_args()
    print(json.dumps(audit(args.pusht_dir, smoke=args.smoke), sort_keys=True))
