"""Reconcile per-allocation costs with the reported episode and replay counts."""

import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    with (ROOT / path).open(newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def total(records, column):
    return sum(int(r[column]) for r in records)


def costs(records, seconds, status=None, count=None):
    """Report completed and unsuccessful GPU seconds separately, including startup."""
    amounts = [0, 0]
    for r in records:
        n = int(r[count]) if count is not None else 1
        elapsed = int(r[seconds])
        state = r[status] if status else "COMPLETED"
        assert n in (0, 1, 4) and elapsed >= 0
        assert state in ("COMPLETED", "FAILED", "CANCELLED", "TIMEOUT")
        amounts[int(state != "COMPLETED")] += n * elapsed
    return amounts


def check_subtotals(records, control):
    name = "control" if control else "refit"
    ref = read(f"results/{name}-compute.csv")
    sec, state, n = (
        ("elapsed_s", "state", "gpu_count")
        if control
        else ("elapsed_seconds", "status", "gpus")
    )
    assert set(r["study"] for r in ref) == set(r["study"] for r in records)
    for row in ref:
        group = [r for r in records if r["study"] == row["study"]]
        assert len(group) == int(row["jobs" if control else "allocations"])
        assert costs(group, sec, state, n) == [
            int(row[k]) for k in ("completed_gpu_s", "other_gpu_s")
        ]
        cpu = [r for r in group if int(r[n]) == 0]
        assert total(cpu, sec) == int(row["cpu_only_elapsed_s"])
        if control:
            elapsed = [int(r[sec]) for r in group]
            assert min(elapsed) == int(row["min_s"]) and max(elapsed) == int(
                row["max_s"]
            )
        else:
            assert sum(r[state] == "COMPLETED" for r in group) == int(row["successful"])
    return costs(records, sec, state, n)


def control_counts(records):
    by_id = {r["job"]: r for r in records}
    assert len(by_id) == len(records) == 255
    n = 0
    for study, description in (("rm", "rate-matched CEM"), ("heldout", "held-out CEM")):
        jobs = read(f"data/{study}/jobs.csv")
        trials = read(f"data/{study}/trials.csv")
        assert len(jobs) == 120
        assert {j["job"] for j in jobs} == {
            r["job"] for r in records if r["study"] == description
        }
        assert Counter(t["job"] for t in trials) == {
            j["job"]: int(j["trials"]) for j in jobs
        }
        for j in jobs:
            x = by_id[j["job"]]
            assert j["slot"] == x["slot"] and j["fit"] == x["fit"]
            assert int(j["trials"]) == (20 if study == "rm" else 40)
            assert 0 < float(j["seconds"]) < int(x["elapsed_s"]) + 2
            assert 0 < int(j["peak"]) < 24 * 2**30
        n += len(trials)
    return n


def results():
    # Earlier records are already grouped by device, state and study.
    prior = [r for r in read("../compute.csv") if r["gpu"] != "CPU only"]
    fresh = read("compute/second-cohort.csv")
    variants = read("compute/variants.csv")
    models = read("compute/model-comparisons.csv")
    extra = read("compute/additional-comparisons.csv")
    fits = read("compute/refits.csv")
    controls = read("compute/controls.csv")
    assert sorted(int(r["slot"]) for r in fresh if r["phase"] == "main") == list(
        range(96)
    )
    assert len(fresh) == 97 and total(fresh, "reported_decisions") == 6216
    assert len(variants) == 51 and total(variants, "trials") == 7164
    for records, count in ((models, 802), (extra, 420), (fits, 175)):
        assert len(records) == len({r["work_unit"] for r in records}) == count
    sources = Counter(t["source"] for t in read("data/trials.csv"))
    assert sum(sources.values()) == 73200
    reused = {
        "prior-lewm",
        "prior-dino",
        "prior-ada",
        "outline-goalprop",
        "goalprop-push",
    }
    assert sum(sources[k] for k in reused) == 24000
    new_second = total(fresh, "reported_trials")
    new_variants = total([r for r in variants if r["phase"] == "main"], "trials")
    new_models = total(models, "episodes")
    new_extra = total(extra, "new_planning_trials")
    assert new_second == sources["prior-fresh"] == 4800
    assert new_variants == 3 * len(read("data/anygoal_outcomes.csv")) == 7128
    assert (
        new_models
        == sum(sources[k] for k in ("new-main", "new-third", "new-reach"))
        == 36000
    )
    assert (
        new_extra == sum(sources[k] for k in ("shared", "goals", "p20_device")) == 8400
    )
    assert (
        total(extra, "replay_cases") == len(read("data/second-identities.csv")) == 419
    )
    assert total(models, "sequences") == 1200 * 1201
    assert total(extra, "replayed_sequences") == 419 * 1201

    def row(study, amounts, episodes=0, sequences=0):
        return dict(
            study=study,
            completed_gpu_s=amounts[0],
            other_gpu_s=amounts[1],
            new_evaluation_episodes=episodes,
            decision_replay_sequences=sequences,
        )

    out = [
        row("through v1.5.1", costs(prior, "total_seconds", "state")),
        row("second-cohort", costs(fresh, "seconds"), new_second),
        row("variants", costs(variants, "seconds"), new_variants),
        row(
            "model-comparisons",
            costs(models, "seconds", "state"),
            new_models,
            total(models, "sequences"),
        ),
        row(
            "additional-comparisons",
            costs(extra, "elapsed_s", "state"),
            new_extra,
            total(extra, "replayed_sequences"),
        ),
        row("refits", check_subtotals(fits, False), len(read("data/fit-trials.csv"))),
        row("controls", check_subtotals(controls, True), control_counts(controls)),
    ]
    completed = total(out, "completed_gpu_s")
    other = total(out, "other_gpu_s")
    assert [completed, other] == [6180425, 10148]
    assert (
        total(out, "new_evaluation_episodes") == 68328
        and total(out, "decision_replay_sequences") == 1944419
    )
    new_s = completed + other - out[0]["completed_gpu_s"] - out[0]["other_gpu_s"]
    print(
        f"GPU hours: new {new_s / 3600:,.2f}, cumulative {(completed + other) / 3600:,.2f} including {other / 3600:.2f} unsuccessful."
    )
    print(
        "New evaluation episodes: 68,328. Candidate sequences in the two decision replays: 1,944,419."
    )
    return out


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    ref = read("compute/summary.csv")
    assert ref == [{k: str(v) for k, v in row.items()} for row in results()]
