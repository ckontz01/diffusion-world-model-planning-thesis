"""Verify all three sets of analyses offline, from any working directory."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys

if not __debug__:
    raise SystemExit("Run verification with Python assertions enabled (omit -O and -OO).")
for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"

import numpy as np

ROOT = Path(__file__).resolve().parent
BUDGET = ROOT / "budget"


def check_files():
    files = set()
    for entry in (ROOT / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        expected, name = entry.split("  ", 1)
        path = (ROOT / name).resolve()
        if ROOT not in path.parents or name in files or not path.is_file():
            raise ValueError(f"Invalid, duplicate or missing file: {name}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"SHA256 mismatch: {name}")
        files.add(name)
    if not {"verify.py", "verify_paired.py", "reproduce.py", "budget/verify.py",
            "results.json", "budget/results.json", "counts.npz", "budget/budget.npz",
            "controls.py", "controls.json", "compute.csv", "outcomes.npz"} <= files:
        raise ValueError("Incomplete manifest")
    print(f"Verified the SHA256 checksums of {len(files)} files.", flush=True)


def check_overlap():
    with (np.load(ROOT / "counts.npz", allow_pickle=False) as counts,
          np.load(BUDGET / "legacy.npz", allow_pickle=False) as legacy,
          np.load(BUDGET / "budget.npz", allow_pickle=False) as followup):
        assert len(legacy.files) == 7
        for key in legacy.files:
            np.testing.assert_array_equal(legacy[key], counts[key], err_msg=key)
        for i, goal in enumerate(followup["goals"]):
            np.testing.assert_array_equal(followup["original"][:, i].sum(axis=1),
                                          counts["pusht_" + goal][:, 1:], err_msg=str(goal))
    print("Matched all seven PushT count arrays and both earlier baselines for F, M16 and P20.", flush=True)
    # The complete repository additionally has the independent, earlier block-level source file.
    source = ROOT.parent / "p1r1-outcomes" / "reanalysis-crossed-instance.json"
    if source.is_file():
        source_values = json.loads(source.read_text(encoding="utf-8"))
        blocks = json.loads((BUDGET / "seed-estimates.json").read_text(encoding="utf-8"))
        n = 0
        for group, rows in blocks.items():
            for label, expected in rows.items():
                reference = source_values[group][label]["per_instance_pp"]
                assert [reference[str(seed)] for seed in range(6101, 6104)] == expected
                n += len(expected)
        assert n == 30
        print("Matched all 30 block estimates to the earlier study record.", flush=True)


def check_controls():
    """Compare with independent study records when run inside the full tag."""
    import csv
    with (ROOT / "compute.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    totals = {}
    seen = set()
    for r in rows:
        key = tuple(r[k] for k in ("scope", "activity", "gpu", "cpu_count", "host_memory_G", "state"))
        assert key not in seen
        seen.add(key)
        n, lo, hi, seconds = [int(r[k]) for k in ("jobs", "shortest_seconds", "longest_seconds", "total_seconds")]
        assert n > 0 and n*lo <= seconds <= n*hi
        if r["gpu"] != "CPU only":
            state = "complete" if r["state"] == "COMPLETED" else "other"
            totals[state] = totals.get(state, 0) + seconds
    assert totals == {"complete": 2248462, "other": 9904}
    print(f"Recorded GPU allocations: {sum(totals.values())/3600:.2f} h, "
          f"including {totals['other']/3600:.2f} h in unsuccessful jobs.", flush=True)

    def read_json(path):
        return json.loads(path.read_text(encoding="utf-8"))

    results = read_json(ROOT / "controls.json")
    ref = ROOT.parent / "p1r1-outcomes"
    main = read_json(BUDGET / "results.json")["followup"]
    np.testing.assert_allclose(results["exploratory"]["success_by_50"]["paired_pp"],
                               main["contrasts"]["vp_refine - diff9000"], rtol=0., atol=1e-8)
    if not ref.is_dir():
        return

    count = 0

    def compare(observed, expected):
        nonlocal count
        np.testing.assert_allclose(observed, expected, rtol=0., atol=1e-8)
        count += np.size(observed)

    def contrast(x):
        return [x["difference_pp"], *x["ci95"]]

    for bounds in ("fitted", "common"):
        study = read_json(ref / "e6-analysis.json")
        if bounds == "common":
            study = study["common_action_bounds_control"]
        actual = results[bounds]
        for label, key in [("controller", "e6_ctrl"), ("demo", "e6_demo_ctrl")]:
            r = study["decisions"][key]
            for what, name in [("recovery", "primary_O1_shift_recovery"), ("retention", "familiar_retention_vp_k300")]:
                compare(actual["contrasts"][label+"_"+what], contrast(r[name]))
            compare(actual["one_sided"][label+"_recovery"], r["primary_O1_shift_recovery"]["p_one_sided_pos"])
            for arm in ("gauss_k300", "gauss_tuned_k300"):
                compare(actual["contrasts"][label+"_versus_"+arm], contrast(r["amendment3_model_class"]["D_"+arm]))
            for i, arm in enumerate(("vp_k1", "vp_k300", "gauss_k300", "gauss_tuned_k300")):
                compare(actual["contrasts"][label+"_gain_"+arm], contrast(r["p20_arm_gains_vs_original"][arm]))
                for g, goal in enumerate(["F_rates_pp", "P20_rates_pp"]):
                    compare(actual["rates"][label][g][i], study["variants"][key][goal][arm])
            if bounds == "fitted":
                for goal in ["F_render", "P20"]:
                    for arm in ("vp_k300", "gauss_k300", "gauss_tuned_k300"):
                        b = study["banks_amendment1i"][key][goal][arm]
                        compare(results["banks"][f"mixture_banks_{label}_{goal}__{arm}__anytime"],
                                [b["R_pp"], b["S_pp"], b["A_pp"], 100*b["eta"]])
        d = study["ctrl_minus_demo_ctrl"]
        compare(actual["contrasts"]["difference_in_recovery"], contrast(d["O1_shift_ctrl_minus_demo"]))
        compare(actual["contrasts"]["difference_on_P20"], contrast(d["P20"]["vp_k300"]))

    study = read_json(ref / "random-k300-analysis.json")
    for g, vec in results["unlearned"].items():
        r = study["pooled_6_unfamiliar_shared_start"] if g == "six_sets" else study["cells"][g]
        m = r["random_k300"]
        compare(vec[0], [m["mean_pp" if g == "six_sets" else "success_pp"], *m["ci95"]])
        for i, arm in enumerate(["vp_k300", "gauss_k300", "gauss_tuned_k300", "plain_cem", "vp_k1"], 1):
            compare(vec[i], contrast(r["contrasts"][arm+" - random_k300"]))

    study = read_json(ref / "e4-outline-shifted-analysis.json")
    for g, vec in results["prism"].items():
        r = study["cells"][g]
        for i, arm in enumerate(["mppi_k128", "vp_k300", "plain_cem"], 6):
            compare(vec[i], contrast(r["contrasts"]["prism_h25_k128 - "+arm]))
        for i, arm in enumerate(["prism_h25_k128", "prism_endframe_k128", "mppi_k128", "gauss_tuned_k300"]):
            compare(vec[i][0], r["arms"][arm]["success_pp"])
    assert count == 406
    print(f"Matched {count} control values to the three earlier study records.", flush=True)


def show_results():
    """Present validated estimates in the same units as the reported tables."""
    paired = json.loads((ROOT / "results.json").read_text(encoding="utf-8"))
    data = json.loads((BUDGET / "results.json").read_text(encoding="utf-8"))["followup"]
    print("\nOriginal PushT comparison (success %, then ranking gain in pp)")
    print("Goal    One draw   Rank 300   CEM 9000       Gain")
    for goal in ("F", "M16", "P20"):
        one, rank, cem = paired["survey_one_ranked_cem_pct"]["pusht_" + goal]
        print(f"{goal:<6} {one:9.2f} {rank:10.2f} {cem:10.2f} {rank-one:+10.2f}")
    print("\nMatched rerun (success %, with median solver seconds per decision)")
    print("Planner            F      M16      P20  Seconds")
    rates = np.asarray(data["success_percent"]).T
    for i, name in enumerate(data["arms"]):
        med = data["decision_seconds"]["1"][i][1]
        print(f"{name:<12}" + "".join(f"{r:9.2f}" for r in rates[i]) + f"{med:9.3f}")
    print("\nPaired differences in pp [unadjusted 95% intervals, fixed blocks]")
    for contrast in ("diff9000 - plain_cem", "vp_refine - diff9000"):
        print(contrast)
        for label, (point, lo, hi) in zip(("F", "M16", "P20", "M16 minus F", "P20 minus F"),
                                          data["contrasts"][contrast]):
            print(f"  {label:<12} {point:+6.2f} [{lo:+6.2f}, {hi:+6.2f}]")


if __name__ == "__main__":
    check_files()
    check_overlap()
    for label, script in [("Paired analyses", ROOT / "verify_paired.py"),
                          ("Equal-budget follow-up", BUDGET / "verify.py"),
                          ("Controls and sensitivity checks", ROOT / "controls.py")]:
        print(label, flush=True)
        subprocess.run([sys.executable, "-B", str(script)], cwd=script.parent, check=True)
    check_controls()
    print("All three sets of analyses passed.")
    show_results()
