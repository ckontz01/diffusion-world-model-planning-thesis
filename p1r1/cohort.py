"""Identifier-only cohort construction (the E11/E13 rule). Never decodes observations,
actions or outcomes; reads only identifiers, partition labels, episode lengths/offsets.

P4 cohort: one start per eligible P4 episode, 400 per task, after excluding every
episode in R0, D1, D2, D3 and D4, the sealed C1/I1 lists (read only to exclude them;
no C1/I1 outcome exists or is produced) and the hierarchical P4 queries.
Dev cohort: 100 per task from the P2 development partition.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

import h5py
import numpy as np

from p1r1 import spec

R = spec.REMOTE


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def ids(path: Path) -> set[int]:
    with Path(path).open() as f:
        return {int(r["episode_id"]) for r in csv.DictReader(f, delimiter="\t")}


def query_episode_ids() -> set[int]:
    path = R / "data/stablewm/derived/closed-loop-confirmation/pusht-v1/p4-query-artifact-job-295120/queries.h5"
    found: set[int] = set()
    names = []
    with h5py.File(path, "r") as f:
        def visit(name, obj):
            if isinstance(obj, h5py.Dataset):
                names.append(name)
                if "episode" in name.lower() and obj.dtype.kind in "iu":
                    found.update(int(x) for x in np.asarray(obj[()]).reshape(-1))
        f.visititems(visit)
    if not found:
        raise RuntimeError(f"no episode identifiers in hierarchical P4 query artifact; datasets={names}")
    return found


def exclusions(task: str) -> dict[str, set[int]]:
    v1 = R / f"manifests/acid-alternative-v1/{task}"
    ex = {
        "R0": ids(v1 / "r0-official-seed42.tsv"),
        "D1": ids(v1 / "d1-fresh-development.tsv"),
        "C1": ids(v1 / "c1-locked-confirmation.tsv"),
        "I1": ids(v1 / "i1-confirmation-identification-episodes.tsv"),
        "D2": ids(R / f"manifests/acid-alternative-v3-d2/{task}/job-297535/d2-fresh.tsv"),
        "D3": ids(R / f"manifests/gdp-cem-e11-d3/{task}/job-297834/d3-untouched.tsv"),
        "D4": ids(R / f"manifests/gdp-cem-e13-d4/{task}/job-298616/d4-untouched.tsv"),
    }
    if task == "pusht":
        ex["P4_hierarchical_queries"] = query_episode_ids()
    return ex


def build(cohort: str, task: str, out: Path) -> dict:
    part_path = R / f"manifests/partitions/{task}-v1/episodes-seed-20260728.tsv"
    with part_path.open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    partition = {"p4": "P4", "dev": "P2"}[cohort]
    pool = {int(r["episode_id"]): int(r["episode_length"]) for r in rows if r["partition"] == partition}
    ex = exclusions(task)
    excluded = set().union(*ex.values())
    eligible = sorted(e for e, n in pool.items() if e not in excluded and n - spec.GOAL_OFFSET >= 1)
    count = spec.P4_PER_TASK if cohort == "p4" else spec.DEV_PER_TASK
    if len(eligible) < count:
        raise RuntimeError(f"{task}: only {len(eligible)} eligible {partition} episodes")
    salt = {"p4": "p1r1-p4", "dev": "p1r1-p2dev"}[cohort]
    dataset = spec.STABLEWM / spec.e11_task(task)["dataset_file"]
    with h5py.File(dataset, "r") as f:  # identifier metadata only: episode offsets and lengths
        offsets = np.asarray(f["ep_offset"][()], dtype=np.int64)
        lengths = np.asarray(f["ep_len"][()], dtype=np.int64)
    records = []
    for e in eligible:
        if int(lengths[e]) != pool[e]:
            raise RuntimeError("partition length differs from dataset episode length")
        best = min(
            (hashlib.sha256(f"{salt}\0{task}\0{2026102001}\0{e}\0{s}".encode()).hexdigest(), s)
            for s in range(pool[e] - spec.GOAL_OFFSET)
        )
        records.append((best[0], e, best[1]))
    records.sort()
    chosen = records[:count]
    out.mkdir(parents=True, exist_ok=False)
    tsv = out / spec.manifest_tsv(cohort, task).name
    with tsv.open("x", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["eval_index", "shard_index", "episode_id", "start_step", "dataset_goal_step",
                    "declared_goal_offset", "source_global_row", "goal_global_row", "selection_hash"])
        for i, (digest, e, s) in enumerate(chosen):
            row = int(offsets[e]) + s
            w.writerow([i, i // spec.SHARD_SIZE, e, s, s + spec.GOAL_OFFSET - 1, spec.GOAL_OFFSET,
                        row, row + spec.GOAL_OFFSET - 1, digest])
    provenance = {
        "study": spec.STUDY, "cohort": cohort, "task": task, "partition": partition,
        "pool_episodes": len(pool), "eligible_episodes": len(eligible), "selected": len(chosen),
        "exclusion_overlap_with_pool": {k: len(v & pool.keys()) for k, v in ex.items()},
        "exclusion_sizes": {k: len(v) for k, v in ex.items()},
        "selection_rule": f"per episode: start with min SHA256('{salt}' NUL task NUL '2026102001' NUL episode NUL start); "
                          f"sort by (digest, episode, start); first {count}",
        "inputs": {"partition_manifest": str(part_path), "partition_manifest_sha256": sha(part_path)},
        "outcomes_read": False,
        "observations_or_actions_decoded": False,
        "c1_i1_identifiers_read_only_to_exclude": True,
        "tsv_sha256": sha(tsv),
    }
    with (out / "provenance.json").open("x") as f:
        f.write(json.dumps(provenance, indent=1, sort_keys=True))
    return provenance


def read(cohort: str, task: str, shard: int | None = None) -> list[dict]:
    with spec.manifest_tsv(cohort, task).open() as f:
        rows = [dict(r) for r in csv.DictReader(f, delimiter="\t")]
    keys = (("eval_index", "shard_index", "reference_index", "attempt") if cohort.startswith("indep") else
            ("eval_index", "shard_index", "episode_id", "start_step", "source_global_row", "goal_global_row",
             "goal_step", "attempt") if cohort in spec.GOALPROP_COHORTS else
            ("eval_index", "shard_index", "episode_id", "start_step", "source_global_row", "goal_global_row"))
    for r in rows:
        for k in keys:
            r[k] = int(r[k])
    return [r for r in rows if shard is None or r["shard_index"] == shard]


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--cohort", choices=("p4", "dev"), required=True)
    p.add_argument("--count-only", action="store_true")
    a = p.parse_args()
    for task in spec.TASKS:
        if a.count_only:
            print(task, {k: len(v) for k, v in exclusions(task).items()})
            continue
        print(json.dumps(build(a.cohort, task, spec.manifest_dir(a.cohort, task)), indent=1))
