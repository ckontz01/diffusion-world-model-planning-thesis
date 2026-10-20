#!/usr/bin/env python3
"""P1R1-OOD cohort: PushT goals reached by a different controller (independent references).

The references are the frozen independent PushT collection (6,000 accepted trajectories of a
weak block-near random controller from uniform clean starts; data card
cluster/prometheus/INDEPENDENT-PUSHT-DATA-CARD.md). Indices 0-1599 were evaluated by the
long-horizon study at goals 75 and 150 steps ahead; indices 1600-5999 were never evaluated.
The OOD cohort takes indices 1600-1999 in the collection's canonical order (fixed before any
model output), one start per reference: the exact clean start, with the goal set to the
recorded state after 24 controller actions (the same offset as the main protocol's goal row).
The smoke cohort takes indices 0 and 1, whose outcomes are never analysed.
Selection reads identifiers only.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

from p1r1 import spec

OOD_INDICES = range(1600, 2000)
SMOKE_INDICES = range(0, 2)


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def build(out: Path) -> dict:
    collection = spec.INDEP_COLLECTION / "COLLECTION.json"
    manifest = json.loads(collection.read_text())
    if not manifest["complete"] or not manifest["namespace"].startswith("final") or manifest["comparative_models_called"]:
        raise RuntimeError("unexpected independent collection status")
    records = manifest["records"]
    out.mkdir(parents=True, exist_ok=True)
    provenance = {"collection_json_sha256": sha(collection), "namespace": manifest["namespace"],
                  "goal_state_index": spec.INDEP_GOAL_STEP, "cohorts": {}}
    for cohort, indices in (("indep", OOD_INDICES), ("indep_smoke", SMOKE_INDICES)):
        tsv = out / spec.manifest_tsv(cohort, "pusht").name
        rows = []
        for eval_index, idx in enumerate(indices):
            r = records[idx]
            if r["index"] != idx:
                raise RuntimeError("collection order differs from its index field")
            if sha(spec.INDEP_COLLECTION / r["file"]) != r["sha256"]:
                raise RuntimeError(f"reference {idx} hash differs")
            rows.append({"eval_index": eval_index, "shard_index": eval_index // spec.SHARD_SIZE,
                         "reference_index": idx, "attempt": r["attempt"], "file": r["file"], "sha256": r["sha256"]})
        with tsv.open("x", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter="\t")
            w.writeheader()
            w.writerows(rows)
        provenance["cohorts"][cohort] = {"indices": [indices.start, indices.stop - 1], "rows": len(rows),
                                         "tsv": tsv.name, "tsv_sha256": sha(tsv)}
    (out / "provenance.json").write_text(json.dumps(provenance, indent=1, sort_keys=True))
    return provenance


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, default=spec.manifest_dir("indep", "pusht"))
    print(json.dumps(build(p.parse_args().out), indent=1))


if __name__ == "__main__":
    main()
