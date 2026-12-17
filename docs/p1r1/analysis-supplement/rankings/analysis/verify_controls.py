"""Verify the comparison keys, action counts, fit and opening records for both controls."""

import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha(p):
    return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()


def get(p):
    with (ROOT / p).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def keyed(rows):
    a = {(int(r["index"]), int(r["block"]), r["goal"]): r for r in rows}
    assert len(a) == len(rows)
    return a


def verify():
    assert __debug__
    split = json.loads((ROOT / "data/split.json").read_text())
    assert (split["excluded"], split["full_episodes"], split["training_episodes"]) == (
        800,
        18685,
        17885,
    )
    assert (split["excluded_rows"], split["scale"]["action_count"]) == (107016, 2229720)
    assert split["removed_windows"] == 82738 and split["training_windows"] == 1700811
    assert (
        split["updates"] == 132870
        and split["steps"] == split["training_windows"] // 128
    )
    # Both training records carry this digest of the local control protocol.
    plan_digest = "59c10c213cf6df8977f2a4d08d8d808108d909f781817b5e6510e53c06d44b0a"
    prior = {int(r["fit"]): r for r in get("data/training.csv")}
    for s in (3073, 3074):
        meta = json.loads((ROOT / "data/epochs" / ("%d-summary.json" % s)).read_text())
        order = [
            json.loads(line)
            for line in (ROOT / "data/epochs" / ("%d-epochs.jsonl" % s))
            .read_text()
            .splitlines()
        ]
        expected = split["orders"][str(s)]
        assert (
            meta["init"] == prior[s]["init_sha256"]
            and meta["final_sha"] != prior[s]["weights_sha256"]
        )
        assert (
            meta["size"] == 4
            and meta["global_batch"] == 128
            and meta["epoch"] == meta["epochs"] == 10
        )
        assert meta["updates"] == 132870 and meta["warmup"] == 1328
        assert (
            meta["seed"] == s
            and meta["split_seed"] == 3072
            and meta["scale"]["mean"] == split["scale"]["mean"]
        )
        assert meta["plan"] == plan_digest and meta["exclusion_sha"] == sha(
            "data/holdout.json"
        )
        assert (
            meta["split_sha"] == split["train_sha"]
            and meta["scale"]["std"] == split["scale"]["std"]
        )
        assert expected["heldout_frames"] == expected["heldout_action_rows"] == 0
        assert [x["epoch"] for x in order] == list(range(1, 11))
        assert [x["order"] for x in order] == expected["hashes"]
    print(
        "Both pairs of initial weights match. All held-out training permutations agree with the split audit."
    )

    old = keyed(get("data/paired.csv"))
    rm = keyed(get("data/rm/trials.csv"))
    proof = keyed(get("data/verified-openings.csv"))
    earlier = keyed(get("data/reference-openings.csv"))
    assert len(old) == 4800 and len(rm) == len(earlier) == len(proof) == 2400
    assert (
        set(rm) == set(proof)
        and not set(rm).intersection(earlier)
        and set(earlier) | set(rm) == set(old)
    )
    for k, t in rm.items():
        p = proof[k]
        assert int(t["fit"]) == 0 and t["opening"] == p["opening"]
        assert abs(float(p["minimum"]) - float(p["saved_minimum"])) <= 1e-4
        assert p["hit"] == old[k]["rm_lewm"]
    held = get("data/heldout/trials.csv")
    assert len(held) == 4800
    for s in ("3073", "3074"):
        new = keyed([r for r in held if r["fit"] == s])
        assert set(new) == set(earlier)
        assert all(
            r["opening"] == earlier[k]["opening"]
            and r["scores"] != earlier[k]["scores"]
            for k, r in new.items()
        )
    print(
        "The reconstructed 2,400 rate-matched initial batches and 4,800 standard-CEM initial batches match."
    )
    for study in ("rm", "heldout"):
        t = get(f"data/{study}/trials.csv")
        m = {r["job"]: r for r in get(f"data/{study}/jobs.csv")}
        assert len(m) == 120
        for r in t:
            i, b, g = int(r["index"]), int(r["block"]), r["goal"]
            j = m[r["job"]]
            assert j["fit"] == r["fit"]
            assert int(j["slot"]) == (
                (i // 10) * 3 + b - 6101
                if study == "rm"
                else ((i - 400) // 20) * 3 + b - 6101
            )
            assert all(old[i, b, g][k] == r[k] for k in ("episode", "start", "initial"))
            assert int(r["success"]) in (0, 1) and 1 <= int(r["actions"]) <= 50
            assert int(r["decisions"]) == 1 + (int(r["actions"]) > 25)
            assert int(r["success"]) or int(r["actions"]) == 50
            assert float(r["seconds"]) > 0
        print(
            study,
            len(t),
            "distinct trial outcomes checked against their jobs and sampling frame.",
        )


if __name__ == "__main__":
    verify()
