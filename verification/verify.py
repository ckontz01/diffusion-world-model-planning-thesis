"""Verify the transition-verifier release offline and export the rebuilt figures and tables."""
import argparse
import csv
import hashlib
import followups
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_sources():
    base = ROOT / "analysis"
    with (base / "source-index.csv").open("r", encoding="utf-8", newline="") as stream:
        index = list(csv.DictReader(stream))
    names = {row["path"] for row in index}
    if not names or len(names) != len(index):
        raise ValueError("Check the file index for missing or duplicate paths.")
    for row in index:
        path = base / row["path"]
        if not path.resolve().is_relative_to(base) or digest(path) != row["public_sha256"]:
            raise ValueError(f"Unexpected bytes in {row['path']}")
    if digest(ROOT / "audit/cube_distances.csv") != "67f8c0464a5a43a51712d2a235a7b79d756b0afece067a7826ae8d4f40887d5f":
        raise ValueError("Unexpected Cube eligibility data.")
    if digest(ROOT / "audit/p4-fresh.tsv") != "26a7576a8394463d91a7613a4aae3544e1dcdfdb0101b1a6a48d0e8b784b217f":
        raise ValueError("Unexpected Cube assignment list.")
    print(f"Checked {len(index)} public files and the Cube eligibility and assignment records.", flush=True)
    return sorted(names)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checksums-only", action="store_true", help="Check input integrity without reanalysis.")
    args = parser.parse_args()
    paths = check_sources()
    followups.check_sources()
    if args.checksums_only:
        return
    if not __debug__ or os.environ.get("PYTHONOPTIMIZE", "0") not in ("0", ""):
        raise RuntimeError("Enable assertions (no -O or PYTHONOPTIMIZE).")
    # Earlier analyses write intermediate files. Run them in a clean tree even
    # when the repository contains output from a previous run.
    with tempfile.TemporaryDirectory(prefix="wm-") as directory:
        work = Path(directory)
        for name in paths + ["source-index.csv"]:
            target = work / "analysis" / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / "analysis" / name, target)
        (work / "audit").mkdir()
        shutil.copyfile(ROOT / "audit/cube_distances.csv", work / "audit/cube_distances.csv")
        env = dict(os.environ, PYTHONUTF8="1", MPLBACKEND="Agg",
                   MPLCONFIGDIR=str(work / "mpl"), OPENBLAS_NUM_THREADS="2",
                   MKL_NUM_THREADS="2", OMP_NUM_THREADS="2")
        subprocess.run([sys.executable, "-B", "-u", "-X", "utf8", "analysis/verify.py"],
                       cwd=work, env=env, check=True)
        output = ROOT / "generated"
        built = work / "generated"
        if not all((built / name).is_file() for name in ("factorplus10.tex", "gainsplus10.tex", "commandgains.pdf")):
            raise RuntimeError("Missing table or figure outputs.")
        output.mkdir(exist_ok=True)
        for item in sorted(built.iterdir()):
            shutil.copyfile(item, output / item.name)
        followups.run(output)
        print(f"Verified the analyses. Wrote {len(list(built.iterdir()))} files to {output}.")


if __name__ == "__main__":
    main()
