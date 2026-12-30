"""Compare assignments in two extracted study archives. Python 3.10+, standard library."""
import argparse
import csv
import hashlib
import json
from pathlib import Path


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream, delimiter="\t" if path.suffix == ".tsv" else ",")


def require(ok, label):
    if not ok:
        raise ValueError(label)


def one(root, pattern):
    hits = list(root.glob(pattern))
    require(len(hits) == 1, f"Expected one match for {pattern} in {root}")
    return hits[0]


def start(row):
    return int(row["episode"]), int(row["start"])


def check_starts(rank, data):
    # Compare (episode, step) for reuse and the entire parent episode for exclusion.
    cube = data.parents[1] / "audit/p4-fresh.tsv"
    audit = json.loads((rank / "cube/data/audit.json").read_text(encoding="utf-8"))
    require(hashlib.sha256(cube.read_bytes()).hexdigest() == audit["inputs_sha256"][cube.name],
            "Unexpected Cube assignment manifest")
    original = {
        "pusht": {start(r) for r in rows(rank / "rankings/data/trials.csv")
                  if r["cohort"] in {"original", "fresh"}},
        "reacher": {start(r) for r in rows(rank / "followup/data/trials.csv")
                    if r["study"] == "reacher"},
        "cube": {(int(r["episode_id"]), int(r["start_step"])) for r in rows(cube)},
    }
    tuning = {task: set() for task in original}
    tests = {task: set() for task in original}
    for r in rows(data / "dev.csv"):
        tuning[r["task"]].add(start(r))
    first_push = {start(r) for r in rows(rank / "rankings/data/trials.csv")
                  if r["cohort"] == "original"}
    require(len(first_push) == 400 and tuning["pusht"] <= first_push, "PushT original cohort")
    for file in ("screen.csv", "intervene.csv"):
        for r in rows(data / file):
            tests[r["task"]].add(int(r["episode"]))
    tests["cube"].update(int(r["episode"]) for r in rows(data / "factor26/trials.csv"))
    push = one(data, "inputs26/ivresults-*/trials.csv")
    tests["pusht"].update(int(r["episode"]) for r in rows(push))
    for task, n, m in [("pusht", 800, 900), ("reacher", 400, 300), ("cube", 400, 631)]:
        starts = original[task]
        parents = {episode for episode, step in starts}
        require(len(starts) == len(parents) == n, f"{task}: ranking assignments")
        require(len(tuning[task]) == 50 and tuning[task] <= starts, f"{task}: tuning starts")
        require(len(tests[task]) == m and tests[task].isdisjoint(parents),
                f"{task}: unexpected test count or shared evaluation episode")
        print(f"{task}: 50 tuning starts match. No shared episodes across {n} rankings "
              f"and {m} verifier test episodes.")


def check_windows(rank, data):
    # Original index maps are archived with the verifier. Rankings outcomes expose
    # indices and replay flags for Antigoal/StackT, not raw windows for Cube-Diagonal.
    flags = {(r["goal"], int(r["index"]), int(r["replay_flag"]))
             for r in rows(rank / "rankings/data/anygoal_outcomes.csv")}
    ag = one(data, "transfer27/ag27-results-*/trials.csv")
    cd = one(data, "follow27/cd27-results-*/trials.csv")
    for goal, manifest, trials, total, used in [
        ("Antigoal", data.parent / "transfer27/ag/agag.tsv", ag, 400, 300),
        ("StackT", data.parent / "transfer27/ag/agst.tsv", ag, 392, 300),
        ("Cube-Diagonal", cd.parent / "agcd.tsv", cd, 400, 231),
    ]:
        source = {int(r["eval_index"]): (int(r["episode_id"]), int(r["start_step"]),
                                         int(r["dataset_goal_step"]), int(r["replay_flagged"]))
                  for r in rows(manifest)}
        require(set(source) == set(range(total)), f"{goal}: source index")
        if trials == ag:
            require({(goal, i, v[3]) for i, v in source.items()} ==
                    {item for item in flags if item[0] == goal}, f"{goal}: original replay flags")
        matched = set()
        for r in rows(trials):
            if trials == ag and r["goal"] != goal:
                continue
            idx = int(r["original_index"])
            episode, step = start(r)
            require(source[idx] == (episode, step, step + 24, int(r["replay_flagged"])),
                    f"{goal}: window {idx}")
            matched.add(idx)
        require(len(matched) == used, f"{goal}: number of reused windows")
        print(f"{goal}: {used} of {total} source windows reused.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rankings", type=Path)
    parser.add_argument("verification", type=Path)
    args = parser.parse_args()
    data_dir = args.verification / "analysis/data"
    check_starts(args.rankings, data_dir)
    check_windows(args.rankings, data_dir)
    print("AnyGoal windows use archived source manifests. These checks cover assignment "
          "overlap, not upstream training exposure.")
