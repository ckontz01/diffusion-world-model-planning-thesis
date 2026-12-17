"""Verify the paired comparisons and controls locally. No GPU or network required."""

import argparse
import hashlib
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HOME = Path(__file__).resolve().parent


def check_files():
    seen = set()
    for line in (HOME / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        p = (HOME / name).resolve()
        if not p.is_relative_to(HOME) or name in seen or not p.is_file():
            raise ValueError(f"Bad manifest entry: {name}")
        h = hashlib.sha256()
        with p.open("rb") as f:
            for data in iter(lambda: f.read(1024 * 1024), b""):
                h.update(data)
        if h.hexdigest() != digest:
            raise ValueError(f"SHA-256 mismatch: {name}")
        seen.add(name)
    assert {
        "analysis/model_comparisons.py",
        "data/trials.csv",
        "data/first.npz",
        "data/second.npz",
        "analysis/ledger.py",
        "analysis/paired.py",
        "data/paired.csv",
        "overview.py",
        "compute/summary.csv",
    } <= seen
    print(f"Checked {len(seen)} files in rankings.", flush=True)


def run(script, work, *args, compare=False):
    path = HOME / script
    env = dict(
        os.environ,
        PYTHONUNBUFFERED="1",
        PYTHONDONTWRITEBYTECODE="1",
        PYTHONUTF8="1",
        PYTHONOPTIMIZE="0",
        OPENBLAS_NUM_THREADS="1",
        MKL_NUM_THREADS="1",
        OMP_NUM_THREADS="1",
    )
    print(f"\nChecking {script}", flush=True)
    res = subprocess.run(
        [sys.executable, "-B", "-X", "utf8", str(path), *map(str, args)],
        cwd=path.parent,
        env=env,
        stdout=subprocess.PIPE,
        encoding="utf-8",
        check=True,
    )
    filename = {"cross_task": "cross-task", "paired_extras": "pooled"}.get(
        path.stem, path.stem
    ) + ".txt"
    (work / filename).write_text(res.stdout, encoding="utf-8")
    if compare:
        expected = (HOME / "results" / filename).read_text(encoding="utf-8-sig")
        assert res.stdout.strip() == expected.strip(), filename
    print(res.stdout.rstrip() if not compare else f"Matched {filename}.", flush=True)


def verify(work):
    run("overview.py", work, "--svg", work / "pusht.svg")
    run("analysis/overlap.py", work)
    run("analysis/model_comparisons.py", work, "--output", work / "tables")
    run("analysis/sensitivity.py", work)
    run("analysis/planner_replication.py", work)
    run("analysis/verify_controls.py", work)
    run("analysis/paired.py", work)
    run("analysis/paired_extras.py", work, compare=True)
    run("analysis/geometry.py", work, compare=True)
    run("analysis/components.py", work, compare=True)
    run("analysis/cross_task.py", work, compare=True)
    run("analysis/ledger.py", work)
    print("All ranking, replay, control and compute checks passed.", flush=True)


def main():
    if not __debug__:
        raise SystemExit("Run verification with assertions enabled.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        help="save nine rebuilt tables, the overview figure and numerical summaries in a new directory",
    )
    args = parser.parse_args()
    check_files()
    if args.output is None:
        with tempfile.TemporaryDirectory(prefix="rankings-") as work:
            verify(Path(work))
    else:
        folder = args.output.resolve()
        if folder.is_relative_to(HOME) or folder.exists():
            raise SystemExit(
                "Choose a new directory outside rankings to keep the archived records intact."
            )
        folder.mkdir(parents=True)
        verify(folder)


if __name__ == "__main__":
    main()
