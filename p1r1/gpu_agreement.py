#!/usr/bin/env python3
"""P1R1-RENDER amendment 1, GPU-model control (descriptive).

Compares dataset-goal episodes rerun on the a6000 partition with the confirmation cohort's records
(RTX A5000) for the same arm, block and start. Standard library only, so it also runs on the
login node.
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path

REMOTE = Path("/lustreFS/data/superworld/ckontzias/thesis")


def load(root):
    rows = []
    for f in sorted(Path(root).glob("p4/pusht/seed-*/shard-*/episodes.jsonl")):
        with f.open() as h:
            rows.extend(json.loads(line) for line in h if line.strip())
    return rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--control-root", type=Path, default=REMOTE / "results/p1r1-render/gpu-control")
    p.add_argument("--p4-root", type=Path, default=REMOTE / "results/p1r1")
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    control = load(a.control_root)
    base = {(r["arm"], r["seed"], r["eval_index"]): r for r in load(a.p4_root)}
    out = defaultdict(lambda: defaultdict(int))
    gpus = set()
    for r in control:
        if "goal_source" in r:
            raise RuntimeError("GPU control must use the dataset goal")
        b = base[(r["arm"], r["seed"], r["eval_index"])]
        if b["seeds"] != r["seeds"]:
            raise RuntimeError("GPU control not paired with the confirmation record")
        gpus.add(r.get("gpu"))
        o = out[r["arm"]]
        o["episodes"] += 1
        o["same_success"] += int(r["success"] == b["success"])
        o["same_actions"] += int(r["actions"] == b["actions"])
        o["same_decisions"] += int(r["decisions"] == b["decisions"])
        o["success_control"] += int(r["success"])
        o["success_confirmation"] += int(b["success"])
    result = {"episodes": len(control), "control_gpus": sorted(g for g in gpus if g),
              "confirmation_gpus": sorted({base[(r["arm"], r["seed"], r["eval_index"])].get("gpu") for r in control} - {None}),
              "per_arm": {k: dict(v) for k, v in sorted(out.items())}}
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, indent=1, sort_keys=True))
    print(json.dumps(result, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
