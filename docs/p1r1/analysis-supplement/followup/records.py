"""Link the five follow-ups to the original starts, controls and resource ledger."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import json
import re

import numpy as np


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
PREVIOUS = ROOT.parent / "rankings" / "data"
PLANNERS = ("CEM", "D9k", "D+CEM")
CAPS = (50, 25)
FITS = ("held3073", "held3074")
BLOCKS = range(6101, 6104)
PRODUCTION = dict(one=2400, held=9600, upstream=7200, reacher=14400, proprio=2400)
CONDITIONS = {
    "one": (("policy",), ("K1",)),
    "held": (FITS, PLANNERS[1:]),
    "upstream": (("upstream",), PLANNERS),
    "reacher": (("dino", "lewm"), PLANNERS),
    "proprio": (("upstream",), ("CEM",)),
}


def read(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        yield from csv.DictReader(f)


def key(r):
    return int(r["index"]), int(r["block"]), r["goal"]


def identity(r):
    return int(r["episode"]), int(r["start"])


def digest(x):
    assert re.fullmatch("[0-9a-f]{64}", x)
    return x


def targets():
    """Match both tasks by episode and start step. Derive cohorts from the older data."""
    original = {(int(r["index"]), r["goal"]): r for r in read(PREVIOUS / "reacher_goals.csv")
                if r["goal"] in ("F", "H4")}
    first = sorted({i for i, g in original})
    draw = np.random.default_rng(2026121421).permutation(400)[:200]
    assert first == sorted(draw) and len(original) == 400
    starts, initial, positions, state = {}, {}, {}, {}
    for r in read(DATA / "reacher-goals.csv"):
        i, g = int(r["index"]), r["goal"]
        assert i in range(400) and g in ("F", "H4") and (i, g) not in initial
        if i in first:
            assert r.items() <= original[i, g].items()
        assert starts.setdefault(i, identity(r)) == identity(r)
        x = tuple(float(r[k]) for k in ("q0", "q1", "v0", "v1"))
        assert state.setdefault(i, (x, r["torque_seed"])) == (x, r["torque_seed"])
        initial[i, g] = int(max(abs(x[j] - float(r[f"target{j}"])) for j in (0, 1)) < .05)
    assert len({x for x, seed in state.values()}) == 400
    for r in read(PREVIOUS / "displacements.csv"):
        i, g = int(r["index"]), r["goal"]
        if i not in range(400, 800) or g not in ("F", "M16"):
            continue
        assert starts.setdefault(i, identity(r)) == identity(r)
        assert (i, g) not in initial
        initial[i, g] = int(float(r["joint_px"]) < 20 and float(r["angle_deg"]) < 20)
        if g == "F":
            positions[i] = float(r["block_px"])
    assert len(initial) == 1600
    for base in (0, 400):
        assert len({starts[i][0] for i in range(base, base + 400)}) == 400
    near = np.array([positions[i] < 20 for i in range(400, 800)])
    return starts, initial, first, near


def openings():
    """Check comparable first batches and recorded score fingerprints."""
    banks, probes = {}, set()
    for path, bank in [(PREVIOUS / "reference-openings.csv", "cem"),
                       (DATA / "shared-banks.csv", "diff")]:
        for r in read(path):
            k = key(r), bank
            assert k not in banks
            banks[k] = digest(r["opening"])
    for r in read(DATA / "score-pairs.csv"):
        k = key(r)
        assert k not in probes and (k, "cem") in banks
        probes.add(k)
        assert digest(r["score_a1"]) == r["recomputed_a1"]
        assert digest(r["score_a0"]) == r["visual"]
        assert r["score_a1"] != r["score_a0"]
        digest(r["proprio"])
    assert len(probes) == 2400 and len(banks) == 4800
    meta = json.loads((DATA / "scorers.json").read_text(encoding="utf-8"))
    assert meta["upstream"]["alpha"] == 1 and meta["upstream"]["epoch"] == 2
    assert meta["upstream"]["encoder"] == meta["reacher"]["dino_encoder_sha256"]
    assert meta[FITS[0]]["score_sha"] != meta[FITS[1]]["score_sha"]
    return banks


def observations():
    """Return one first-hit array per condition. A miss is encoded as 51."""
    starts, initial, first, near = targets()
    banks = openings()
    times = defaultdict(lambda: np.zeros((400, 3), dtype=np.int16))
    slots, totals = Counter(), Counter()

    def add(r, system, planner):
        i, block, goal = key(r)
        assert starts[i] == identity(r) and int(r["initial"]) == initial[i, goal]
        hit, step = int(r["success"]), int(r["actions"])
        assert hit in (0, 1) and 1 <= step <= 50 and (step == 50 or hit)
        task = "Reacher" if i < 400 else "PushT"
        y = times[task, system, planner, goal]
        cell = i % 400, BLOCKS.index(block)
        assert y[cell] == 0, (i, block, goal, system, planner)
        y[cell] = step if hit else 51

    for r in read(PREVIOUS / "trials.csv"):
        if (r["cohort"] == "fresh" and r["device"] == "A5000" and
                r["system"] in ("lewm", "dino") and r["planner"] in PLANNERS and
                r["goal"] in ("F", "M16") and
                r["proposer"] == ("none" if r["planner"] == "CEM" else "lewm")):
            assert 400 <= int(r["index"]) < 800
            add(r, r["system"], r["planner"])
    for r in read(PREVIOUS / "heldout" / "trials.csv"):
        assert "held" + r["fit"] in FITS
        assert r["opening"] == banks[key(r), "cem"]
        add(r, "held" + r["fit"], "CEM")
    assert len(times) == 16 and all(t.all() for t in times.values())

    for r in read(DATA / "trials.csv"):
        study, system, planner = r["study"], r["system"], r["planner"]
        systems, plans = CONDITIONS[study]
        assert system in systems and planner in plans
        i, block, goal = key(r)
        assert (i < 400) == (study == "reacher")
        opening = digest(r["opening"])
        if planner != "K1":
            k = key(r), "cem" if planner == "CEM" else "diff"
            if i < 400:
                banks.setdefault(k, opening)
            assert opening == banks[k]
        totals[study] += 1
        slots[study, r["slot"], block] += 1
        add(r, "alpha0" if study == "proprio" else system, planner)
    assert totals == PRODUCTION and len(banks) == 9600
    assert len(times) == 46 and all(t.all() for t in times.values())
    return dict(times), first, near, slots


def compute(slots):
    """Sum allocated GPU seconds. Worker times and peak bytes describe the runs."""
    groups = defaultdict(list)
    unique = set()
    for r in read(DATA / "allocations.csv"):
        s, stage, slot = r["study"], r["stage"], r["slot"]
        assert s in PRODUCTION and (s, stage, slot) not in unique
        unique.add((s, stage, slot))
        assert int(r["gpu_seconds"]) > 0
        if stage == "targets":
            assert s == "reacher" and not slot and int(r["episodes"]) == 0
        else:
            assert stage in ("pilot", "production") and int(r["block"]) in BLOCKS
            assert 0 < float(r["worker_seconds"]) <= int(r["gpu_seconds"]) + 2
            assert 0 < int(r["peak_bytes"]) < 24 * 2**30
            if stage == "production":
                assert slots.pop((s, slot, int(r["block"]))) == int(r["episodes"])
        groups[s].append(r)
    assert not slots and len(unique) == 1051
    result = []
    for study, n in PRODUCTION.items():
        def total(stage, field):
            return sum(int(r[field]) for r in groups[study] if r["stage"] == stage)

        assert total("production", "episodes") == n
        seconds = sum(int(r["gpu_seconds"]) for r in groups[study])
        result.append(dict(
            study=study, trials=n, pilots=total("pilot", "episodes"),
            production_s=total("production", "gpu_seconds"),
            pilot_s=total("pilot", "gpu_seconds"), target_s=total("targets", "gpu_seconds"),
            total_s=seconds, gpu_hours=f"{seconds / 3600:.6f}",
            peak_bytes=max(int(r["peak_bytes"] or 0) for r in groups[study])))
    assert sum(r["pilots"] for r in result) == 30
    added = sum(r["total_s"] for r in result)
    prior = sum(int(r["completed_gpu_s"]) + int(r["other_gpu_s"])
                for r in read(PREVIOUS.parent / "compute" / "summary.csv"))
    assert (added, prior + added) == (2_637_958, 8_828_531)
    return result
