"""Verify the paired analyses and equal-budget follow-up offline, from any working directory."""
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
            "results.json", "budget/results.json", "counts.npz", "budget/budget.npz"} <= files:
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
                          ("Equal-budget follow-up", BUDGET / "verify.py")]:
        print(label, flush=True)
        subprocess.run([sys.executable, "-B", str(script)], cwd=script.parent, check=True)
    print("Both sets of analyses passed.")
    show_results()
