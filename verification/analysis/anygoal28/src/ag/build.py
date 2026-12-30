"""Select independent episode IDs from two previously evaluated PushT benchmarks.

The E10 windows are kept intact. Ranking by a new hash of the parent (not of
individual frames) does not give longer episodes more chances to be selected.
Running without --check creates missing outputs and checks existing outputs.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

from control import FIELDS, check, integer, sha

HERE = Path(__file__).resolve().parent
SALT = "p2-transfer27-v1"
SETS = {
    "Antigoal": dict(code="agag", stream="ag27a", base=50000, count=400,
                     flags=[], filename="pusht_antigoal_test.h5",
                     manifest="9d6dcfa9ccbf5aa8245f3912c6f554d1f5c0f6ec68c781e56b956504b7d3c284",
                     h5="c589e6a536af3c7e85e580d383e96f89a99b0f81756fb37368b4953ba438aec0"),
    "StackT": dict(code="agst", stream="ag27s", base=51000, count=392,
                   flags=[122,168,217], filename="stackt_test.h5",
                   manifest="a14dd808b3fef2f97f70ad0a409df49f4d6ddc481111e6d160f78a233e434536",
                   h5="9aa71b759b866cf88f8829f50f559e4f17da67327434b3401ddfea8ee08e625f"),
}
COLUMNS = ("eval_index","episode_id","start_step","dataset_goal_step","declared_goal_offset",
           "source_global_row","goal_global_row","anygoal","replay_flagged","original_index",
           "selection_hash","sampling_hash")


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def select(goal):
    config = SETS[goal]
    code = config["code"]
    path = HERE / (code + ".tsv")
    check(sha(path) == config["manifest"], "E10 input checksum differs")
    rows = []
    with path.open(encoding="utf-8", newline="") as stream:
        for i, raw in enumerate(csv.DictReader(stream, delimiter="\t")):
            r = {k: integer(raw[k]) for k in FIELDS + ("dataset_goal_step", "declared_goal_offset", "replay_flagged")}
            check(r["eval_index"] == i and raw["anygoal"] == code, "unexpected E10 identity")
            check(r["declared_goal_offset"] == 25 and r["dataset_goal_step"] == r["start_step"] + 24
                  and r["goal_global_row"] == r["source_global_row"] + 24, "unexpected E10 offset")
            check(r["replay_flagged"] == int(i in config["flags"]), "E10 replay flag changed")
            e = r["episode_id"]
            s = r["start_step"]
            check(raw["selection_hash"] == digest("\0".join(("p1r1-e10",code,"2026110101",str(e),str(s)))),
                  "E10 window identity changed")
            r.update(original_index=i, anygoal=code, selection_hash=raw["selection_hash"],
                     sampling_hash=digest(f"{SALT}|{goal}|{e}"))
            rows.append(r)
    check(len(rows) == config["count"], "incorrect E10 manifest length")
    for field in ("episode_id","source_global_row","sampling_hash"):
        check(len({r[field] for r in rows}) == len(rows), f"nonunique {field}")
    rows.sort(key=lambda r: (r["sampling_hash"],r["original_index"]))
    for rank, r in enumerate(rows):
        r["eval_index"] = config["base"] + rank
    return {"factor":rows[:300], "pilot":rows[300:302]}


def tsv(rows):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=COLUMNS, delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def validated_rows(path, goal, group):
    rows = select(goal)[group]
    check(Path(path).read_bytes() == tsv(rows), "manifest differs from frozen sampling rule")
    return rows


def persist(path, data, check_only):
    if not check_only and not path.exists():
        with path.open("xb") as f:
            f.write(data)
    check(path.read_bytes() == data, f"changed manifest or audit file: {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify all files without writing")
    a = parser.parse_args()
    audit = {"salt":SALT, "ranking":"sha256 of UTF-8 salt|goal|episode_id, then original index",
             "selection":"first 300 test, next 2 pilot per benchmark", "sources":SETS, "files":{}}
    for goal in SETS:
        split = select(goal)
        check({r["episode_id"] for r in split["factor"]}.isdisjoint(r["episode_id"] for r in split["pilot"]),
              "pilot shares test cases")
        for group, rows in split.items():
            name = goal + ("-pilot" if group=="pilot" else "") + ".tsv"
            path = HERE / name
            persist(path, tsv(rows), a.check)
            validated_rows(path, goal, group)
            audit["files"][name] = dict(rows=len(rows), sha256=sha(path), first=rows[0]["eval_index"],
                last=rows[-1]["eval_index"], replay_flagged=[
                    {"index":r["eval_index"],"original_index":r["original_index"]} for r in rows if r["replay_flagged"]])
    body = (json.dumps(audit, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    persist(HERE / "selection.json", body, a.check)
    print(json.dumps(audit["files"],sort_keys=True))


if __name__ == "__main__":
    main()
