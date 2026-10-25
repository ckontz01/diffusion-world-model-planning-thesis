#!/usr/bin/env python3
"""P1R1-CONTROLS C2 calibration (docs/p1r1/P1R1-CONTROLS-PROTOCOL.md).

Applies the fixed rule to the calibrated mixture's development grid (arms gmmc_*, the P2 development cohort, block 6101)
and writes the selection: the setting with the best development equal-task success among those whose largest per-call
clipped fraction stays below 0.25 on every task; ties go to the larger temperature, then to M = 8. Only development
episodes are read, and it refuses to run once any confirmation episode of the calibrated mixture exists.
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from p1r1 import spec


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=spec.GMMCAL_ROOT)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    if any((a.root / "p4").glob("*/seed-*/shard-*/episodes.jsonl")):
        raise SystemExit("confirmation episodes of the calibrated mixture exist; the calibration must come first")
    if a.output.exists():
        raise SystemExit(f"{a.output} exists")
    rows = []
    for f in sorted((a.root / "dev").glob("*/seed-*/shard-*/episodes.jsonl")):
        rows.extend(json.loads(x) for x in f.read_text().splitlines() if x.strip())
    succ = defaultdict(lambda: defaultdict(list))
    bound = defaultdict(lambda: defaultdict(float))
    for r in rows:
        if r["arm"] not in spec.GMMCAL_DEV_ARMS or r["seed"] != spec.SEEDS[0] or r["cohort"] != "dev":
            raise RuntimeError(f"unexpected development episode: {r['arm']} {r['seed']} {r['cohort']}")
        succ[r["arm"]][r["task"]].append(float(r["success"]))
        if r.get("boundary_fraction_max") is not None:
            bound[r["arm"]][r["task"]] = max(bound[r["arm"]][r["task"]], float(r["boundary_fraction_max"]))
    table = {}
    for arm in spec.GMMCAL_DEV_ARMS:
        n = {t: len(succ[arm][t]) for t in spec.TASKS}
        if any(v != spec.DEV_PER_TASK for v in n.values()):
            raise RuntimeError(f"{arm}: development episodes per task {n}")
        rates = {t: 100.0 * float(np.mean(succ[arm][t])) for t in spec.TASKS}
        s = spec.arm_spec(arm, cal={})
        table[arm] = {"modes": int(s["fixed_modes"]), "temperature": float(s["temperature"]), "rates": rates,
                      "equal_task": float(np.mean([rates[t] for t in spec.TASKS])),
                      "boundary_fraction_max": {t: bound[arm][t] for t in spec.TASKS},
                      "eligible": all(bound[arm][t] < 0.25 for t in spec.TASKS)}
    eligible = [x for x in table if table[x]["eligible"]]
    if not eligible:
        raise RuntimeError("no development setting keeps the clipped fraction below 0.25")
    best = max(eligible, key=lambda x: (round(table[x]["equal_task"], 9), table[x]["temperature"],
                                        table[x]["modes"] == 8))
    out = {"study": "P1R1-CONTROLS C2", "selected_arm": best, "modes": table[best]["modes"],
           "temperature": table[best]["temperature"], "include_means": True,
           "rule": "best development equal-task success among settings with the largest per-call clipped fraction "
                   "below 0.25 on every task; ties to the larger temperature, then to M = 8",
           "development_episodes": len(rows), "development_table": table,
           "development_partition_read": "P2 development cohort, block 6101"}
    a.output.parent.mkdir(parents=True, exist_ok=True)
    with a.output.open("x") as f:
        json.dump(out, f, indent=1, sort_keys=True)
    print(json.dumps({k: out[k] for k in ("selected_arm", "modes", "temperature")}))


if __name__ == "__main__":
    main()
