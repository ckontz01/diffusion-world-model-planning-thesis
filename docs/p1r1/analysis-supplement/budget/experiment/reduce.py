"""Reduce a completed PushT run, using only the archived historical baselines for comparison."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
GOALS = ["F", "M16", "P20"]
ARMS = ["vp_k300", "diff9000", "iid9000", "vp_refine", "cem_best", "plain_cem", "rm_mean"]
GPUS = ["NVIDIA RTX A5000", "NVIDIA RTX 6000 Ada Generation"]


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def reduce_run(source, output):
    if not __debug__:
        raise SystemExit("Run with Python assertions enabled.")
    # These are the earlier two baselines. All new arm outcomes come from the supplied run.
    with np.load(HERE.parent / "budget.npz", allow_pickle=False) as base:
        original = base["original"]
    shape = (400, 3, 3, 7)
    success = np.full(shape, -1, np.int8)
    steps = np.zeros(shape, np.int8)
    timing = np.zeros(shape + (2,), np.float64)
    first = np.zeros(shape, np.float64)
    warmup = np.zeros(shape, np.int8)
    init = np.full(shape, -1, np.int8)
    hardware = np.zeros(shape[:3], np.int8)
    states, jobs, scripts, weights = {}, [], set(), set()
    for part in range(144):
        folder = source / "main" / str(part)
        meta = load(folder / "complete.json")
        g, rem = divmod(part, 48)
        s, shard = divmod(rem, 16)
        assert meta["seed"] == 6101 + s
        scripts.add(meta["script"])
        weights.add(meta["wm"])
        rows = [json.loads(line) for line in (folder / "episodes.jsonl").read_text(encoding="utf-8").splitlines()]
        assert len(rows) == 175
        for seq, row in enumerate(rows):
            assert all(row[k] == meta[k] for k in ("job", "script", "seed", "gpu", "wm"))
            assert row["cell"] == GOALS[g] and row["cohort"] == ("p4", "gpk", "gpp")[g]
            assert row["task"] == "pusht" and row["outline"] == "dataset"
            assert (row["goal_source"] == "render" if g == 0 else
                    row.get("goal_source", "dataset") == "dataset" and row["goal_step"] == (0, 16, 20)[g])
            i, j = row["eval_index"], ARMS.index(row["arm"])
            assert i // 25 == shard
            state = (row["episode_id"], row["start_step"])
            assert states.setdefault(i, state) == state
            for field in ("velocity", "planner", "environment"):
                label = f"p1r1|{field}|p4|pusht|{6101+s}|{i}"
                key = int.from_bytes(hashlib.sha256(label.encode()).digest()[:8], "little")
                assert row["seeds"][field] == key % (2**31 - 1)
            where = i, g, s, j
            assert success[where] == -1
            n = row["decisions"]
            assert 1 <= row["actions"] <= 50 and n == 1 + (row["actions"] > 25)
            assert row["success"] or row["actions"] == 50
            assert row["reason"] == ("success" if row["success"] else "budget")
            assert row["candidates_per_decision"] == (300 if j == 0 else 9000)
            assert row["wm_cost_calls"] == n * (1 if j == 0 else 30)
            assert row["proposal_calls"] == n * [1, 30, 0, 1, 0, 0, 0][j]
            costs = row["decision_costs"]
            assert len(costs) == len(row["decision_seconds"]) == n
            assert all(t > 0 for t in row["decision_seconds"])
            assert all(c["selected"] == ("mean" if j in (5, 6) else "best_any") and
                       0 <= c["lowest"] <= min(c["first"], c["last"]) for c in costs)
            hardware[i, g, s] = 1 + GPUS.index(meta["gpu"])
            success[where] = int(row["success"])
            steps[where] = row["actions"]
            first[where] = costs[0]["first"]
            init[where] = row["initial_predicate"]
            timing[where][:n] = row["decision_seconds"]
            warmup[where] = int(seq == 0)
        job = {key: meta[key] for key in ("scores_checked", "max_error", "peak_allocated", "peak_reserved")}
        job.update(shard=part, episodes=len(rows), decisions=sum(r["decisions"] for r in rows))
        jobs.append(job)
    assert len(set(states.values())) == 400
    assert len(scripts) == len(weights) == 1
    assert (success >= 0).all() and (hardware > 0).all() and warmup.sum() == 144
    assert np.ptp(init, axis=3).max() == 0
    for cols in ([0, 1, 3], [2, 4, 5]):
        assert np.ptp(first[..., cols], axis=-1).max() == 0
    pilot = load(source / "pilot" / "0" / "complete.json")
    assert pilot["wm"] in weights
    info = {"world_model_sha256": weights.pop(),
            "pilot": {key: pilot[key] for key in ("scores_checked", "max_error")}, "main": jobs}
    for key in ("peak_allocated", "peak_reserved"):
        info[key] = max(job[key] for job in jobs)
    if output.resolve() == HERE.parent:
        raise ValueError("Choose a separate output directory to preserve the reference data.")
    output.mkdir(parents=True, exist_ok=False)
    np.savez_compressed(output / "budget.npz", success=success, original=original,
                        steps=steps, first_min=first, timing=timing, init=init[..., 0],
                        warmup=warmup, hardware=hardware, goals=GOALS, arms=ARMS)
    (output / "execution.json").write_bytes((json.dumps(info, indent=2) + "\n").encode())
    print(f"Reduced {success.size:,} episodes from {len(jobs)} shards.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="directory containing pilot/0 and main/0 through main/143")
    parser.add_argument("output", type=Path, help="new directory for budget.npz and execution.json")
    args = parser.parse_args()
    reduce_run(args.source, args.output)
