"""Verify the December 29 weight sensitivity runs on Antigoal and StackT offline."""
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import numpy as np

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "anygoal28"
FROZEN = SOURCE / "src"
DATA = ROOT / "data" / "anygoal28"
NEW = DATA / "ag28-results-9001811"
OLD = ROOT / "data/transfer27/ag27-results-9001285"
DEV = ROOT / "data/follow27/pt27-results-9001635"
GOALS = ("Antigoal", "StackT")
ARMS = ("d_act", "d_free")
MANIFEST = "688927bfa3d8c3bace30d26d5c433b5ae510af1f92bffb3123584604723aa7c2"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def rows(path, delimiter=","):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter=delimiter))


def sources():
    submitted = read(DATA / "submitted.json")
    assert submitted == dict(collect=9001811, factor=9001810, release="ag28-"+MANIFEST[:12],
                             source_sha256=MANIFEST)
    assert digest(SOURCE / "source.sha256") == MANIFEST
    manifest = (SOURCE / "source.sha256").read_text(encoding="utf-8").splitlines()
    assert len(manifest) == 19
    for line in manifest:
        h, name = line.split("  ", 1)
        assert digest(FROZEN / name) == h, name
    assert digest(SOURCE / "analyze.py") == "4b7a4a4fc50077e43cacc099c3328b83208dbe77156f6ce1cddf37f3f2266f08"
    for line in (ROOT / "data.sha256").read_text(encoding="utf-8").splitlines():
        h, name = line.split("  ", 1)
        if name.startswith(("anygoal28/", "follow27/", "transfer27/ag27-results-9001285/")):
            assert digest(ROOT / "data" / name) == h, name

    # Reconstruct the sampling order and flags from the two original manifests.
    subprocess.run([sys.executable, "-B", str(FROZEN / "ag/build.py"), "--check"],
                   check=True, stdout=subprocess.DEVNULL)
    prior = read(OLD / "verification.json")
    assert prior == read(FROZEN / "reference.json")
    now = read(NEW / "verification.json")
    for folder, record in ((OLD, prior), (NEW, now)):
        for name, h in record["sha256"].items():
            assert digest(folder / name) == h, name
    assert now["plan_sha256"] == digest(FROZEN / "PLAN.md")
    assert now["manifest_sha256"] == prior["manifest_sha256"]
    assert now["trials"] == 3600 and now["paired"] == 1800 and now["parents"] == 600
    assert now["degenerate_calls"] == 0
    fits = read(NEW / "validation.json")
    older = read(OLD / "validation.json")
    expected = {f"{arm}_{s}" for arm in ARMS for s in (6101, 6102, 6103)}
    assert set(fits) == expected
    assert set(now["models"]) == expected | {"world_model"}
    for k, h in now["models"].items():
        assert prior["models"][k] == h
    for k, fit in fits.items():
        assert fit == older[k] and fit["checkpoint_sha256"] == now["models"][k]
        assert fit["trainer_sha256"] == digest(FROZEN / "fits/train.py")
        assert fit["base_trainer_sha256"] == digest(FROZEN / "fits/train_residual_diffusion_pilot_20260816.py")
    choice = read(DEV / "choice.json")
    for arm, weight in (("d_free", .10), ("d_act", .25)):
        scores = {float(w): n for w, n in choice["counts"][arm].items()}
        assert choice["weights"][arm] == min(w for w,n in scores.items() if n == max(scores.values())) == weight
    print("Source, plan, models, manifests and weight choices match the archived records.")


def trial_grid():
    manifests = {}
    for goal in GOALS:
        path = NEW / (goal + ".tsv")
        assert digest(path) == digest(FROZEN / "ag" / path.name)
        windows = rows(path, "\t")
        assert len(windows) == len({w["episode_id"] for w in windows}) == 300
        manifests[goal] = windows
    jobs = rows(NEW / "jobs.csv")
    assert len(jobs) == 72 and {int(j["slot"]) for j in jobs} == set(range(72))
    slots = {int(j["slot"]): j for j in jobs}
    seen = set()
    for r in rows(NEW / "trials.csv"):
        i = int(r["slot"])
        g, seed, arm = GOALS[(i // 2) % 2], 6101 + (i // 4) % 3, ARMS[i % 2]
        j = slots[i]
        assert (r["goal"], int(r["seed"]), r["arm"]) == (g, seed, arm)
        assert (j["goal"], int(j["seed"]), j["arm"]) == (g, seed, arm)
        assert j["device"] == "NVIDIA RTX A5000" and int(j["trials"]) == 50
        offset = int(r["index"]) - (50000 if g == GOALS[0] else 51000)
        assert offset // 50 == i // 12 and (i, offset) not in seen
        seen.add((i, offset))
        w = manifests[g][offset]
        for col, field in (("index", "eval_index"), ("episode", "episode_id"), ("start", "start_step"),
                           ("original_index", "original_index"), ("replay_flagged", "replay_flagged")):
            assert r[col] == w[field]
    assert len(seen) == 3600
    ledger = rows(DATA / "slurm.psv", "|")
    assert len(ledger) == 73 and all(j["State"] == "COMPLETED" and j["ExitCode"] == "0:0" for j in ledger)
    gpu = [j for j in ledger if "gres/gpu=1" in j["AllocTRES"]]
    assert len(gpu) == 72 and {j["JobID"] for j in gpu} == {f"9001810_{i}" for i in slots}
    assert [j["JobID"] for j in ledger if "gres/gpu" not in j["AllocTRES"]] == ["9001811"]
    seconds = sum(int(j["ElapsedRaw"]) for j in gpu)
    assert seconds == 42452
    print(f"Verified the 3,600 new assignments and {seconds / 3600:.4f} allocated GPU-hours.")


def estimates():
    # The archived analysis validates all matched starts, renders, RNG streams,
    # first candidate populations and goal costs before resampling.
    cmd = [sys.executable, "-B", str(SOURCE / "analyze.py"), str(NEW / "trials.csv"),
           "--prior", str(OLD / "trials.csv")]
    result = json.loads(subprocess.check_output(cmd))
    assert result == read(DATA / "statistics.json")
    assert result["draws"] == 50000 and result["seed"] == 20261228
    for goal in GOALS:
        report = result["all_starts"][goal]
        assert report["starts"] == 300
        for key in ("d_free_0.10 - plain", "d_act_0.10 - d_free_0.10", "d_act_0.25 - d_free_0.10"):
            v = report["contrasts50"][key]
            print(f"{goal}  {key}  {v['pp']:+.2f}  {v['ci95_pp']}")
    assert result["excluding_flagged"]["StackT"]["starts"] == 297


def related_contrasts():
    """Recalculate three related 95% intervals directly from December 27 counts."""
    follow = DEV.parent
    push = read(follow / "pt27-stats-9001809/analysis.json")["endpoints"]
    cube = follow / "cd27-results-9001648"
    diagonal = read(cube / "analysis.json")["all"]["command50"]
    for label, saved in (("F", push["F50"]), ("M16", push["M1650"]), ("Cube-Diagonal", diagonal)):
        is_cube = label == "Cube-Diagonal"
        units = {}
        for r in rows((cube if is_cube else DEV) / "trials.csv"):
            if r["arm"] not in ARMS or (not is_cube and r["goal"] != label):
                continue
            assert float(r["weight"]) == (.25 if is_cube or r["arm"] == "d_act" else .10)
            i = int(r["original_index" if is_cube else "index"])
            cell = units.setdefault(i, {})
            key = (int(r["seed"]), r["arm"])
            assert key not in cell
            cell[key] = int(r["success50"])
        n = len(units)
        assert n == (231 if is_cube else 300)
        delta = np.array([sum(units[i][s, "d_act"] - units[i][s, "d_free"]
                          for s in (6101, 6102, 6103)) for i in sorted(units)])
        rng = np.random.default_rng(20261227)
        draws = np.concatenate([delta[rng.integers(n, size=(500, n))].sum(axis=1)
                                for _ in range(100)])
        limits = np.percentile(draws, (2.5, 97.5)) * (100 / (3*n))
        point = delta.sum() * 100 / (3*n)
        archived = saved["contrasts"]["commands_with_copy"]
        expected = [archived["points"], *archived["95pct"]] if is_cube else [archived["pp"], *archived["ci95"]]
        np.testing.assert_allclose([point, *limits], expected, atol=1e-10, rtol=0)
        print(f"{label}  Both minus Copy only  {point:+.2f} [{limits[0]:.2f}, {limits[1]:.2f}]")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    sources()
    trial_grid()
    estimates()
    related_contrasts()
