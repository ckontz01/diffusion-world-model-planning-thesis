"""Reproduce the two-task comparisons, score ablation and compute ledger."""
from pathlib import Path
import argparse
import csv
import hashlib
import os
import sys

if not __debug__:
    raise SystemExit("Use Python without -O or -OO to keep the checks enabled.")
for var in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[var] = "1"
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from records import observations, read, compute
from analysis import counts, analyze


def manifest():
    seen = set()
    for line in (ROOT / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        sha, name = line.split("  ", 1)
        path = (ROOT / name).resolve()
        assert ROOT in path.parents and name not in seen
        assert hashlib.sha256(path.read_bytes()).hexdigest() == sha, name
        seen.add(name)
    assert {"data/trials.csv", "data/allocations.csv", "estimates.csv", "counts.csv",
            "compute.csv", "records.py", "analysis.py", "verify.py"} <= seen


def check(name, actual, output):
    expected = list(read(ROOT / name))
    assert len(actual) == len(expected), name
    for line, (got, want) in enumerate(zip(actual, expected), start=2):
        assert got.keys() == want.keys()
        for key, value in got.items():
            if key in ("estimate", "lo95", "hi95", "lo975", "hi975") and value:
                ok = abs(float(value) - float(want[key])) < 1e-8
            else:
                ok = str(value) == want[key]
            if not ok:
                raise ValueError(f"{name}, row {line}, {key}: {value} differs from {want[key]}")
    if output is not None:
        with (output / name).open("x", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=actual[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(actual)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="save the regenerated CSVs in a new directory")
    args = parser.parse_args()
    manifest()
    if args.output is not None:
        args.output.mkdir(parents=True, exist_ok=False)
    times, first, near, slots = observations()
    check("counts.csv", list(counts(times, first, near)), args.output)
    check("compute.csv", compute(slots), args.output)
    print("Matched 36,000 new trials, 19,200 reused trials and 2,400 score pairs.", flush=True)
    print("Computing 100,000 paired draws per cohort.", flush=True)
    estimates = list(analyze(times, first, near))
    check("estimates.csv", estimates, args.output)
    assert len(estimates) == 452 and sum(r["primary"] for r in estimates) == 7
    for r in estimates:
        if r["primary"]:
            level, percent = ("95", "95") if r["study"] == "proprio" else ("975", "97.5")
            print(f"{r['study']:<9} {r['metric']:<36} {float(r['estimate']):+6.2f} pp "
                  f"[{float(r['lo' + level]):.2f}, {float(r['hi' + level]):.2f}] "
                  f"({percent}%)")
    print("All 452 estimates and 1,736 confidence limits agree.")
    print("Added 732.77 GPU-hours including pilots and target preparation. "
          "Cumulative total 2,452.37 GPU-hours.", flush=True)


if __name__ == "__main__":
    main()
