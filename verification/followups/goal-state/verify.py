#!/usr/bin/env python3
"""Check the bundle and reconstruct both analyses on a CPU."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"


def integrity():
    lines = (ROOT / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
    for line in lines:
        digest, name = line.split("  ", 1)
        path = (ROOT / name).resolve()
        if not path.is_relative_to(ROOT) or not path.is_file():
            raise ValueError(f"Missing file: {name}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Checksum mismatch: {name}")
    print(f"Verified {len(lines)} file digests.")


def report(doc, tables, horizontal, peaks):
    from analyze import markdown

    effects = tables["contrasts"]
    def contrast(exp, goal, name, mode):
        return effects[(effects.experiment == exp) & (effects.task == "cube") &
                       (effects.goals == goal) & (effects.contrast == name) &
                       (effects.weights == mode) & effects.subset.isin(["all", "eligible"])].iloc[0]

    movement = contrast("controller", "P24-F", "copy_gain", "fixed")
    comparison = contrast("reconstruction", "F", "copy_minus_vae", "tuned")
    def fit_values(row):
        return ", ".join(f"{row[f'pp_{seed}']:+.2f}" for seed in (6101, 6102, 6103))

    lines = [markdown(doc).strip(), "", "## Paired outcomes and sensitivity to height", "",
             "For the three fits (6101, 6102, 6103), the scripted-minus-recorded changes in the copy-only "
             f"gain were {fit_values(movement)} points. On recorded Cube the tuned copy-only verifier "
             f"solved {comparison.positive} trials the tuned VAE missed and missed {comparison.negative} "
             f"the VAE solved. Its leads by fit were {fit_values(comparison)} points.", "",
             "We chose the height split after seeing the results. The screen measures the change in "
             f"the cube center. Horizontal displacement exceeded 4 cm on {horizontal} starts. "
             "All intervals in this table are descriptive 95% intervals.", "",
             "| Scripted target height | Starts | Contrast | Estimate and interval |",
             "|---|---:|---|---:|"]
    for row in tables["exploratory_height"].itertuples():
        lines.append(f"| {row.height} | {row.starts} | {row.contrast} | "
                     f"{row.pp:+.2f} [{row.low:+.2f}, {row.high:+.2f}] |")
    lines += ["", "## Weight selection", "",
              "Each row uses the same development starts at every weight. PushT combines both goals. "
              "We kept the lowest weight tied for the most successes.", "",
              "| Task | Method | Trials per weight | " +
              " | ".join(f"{w:g}" for w in sorted(tables["development"].weight.unique())) + " | Selected |",
              "|---|---|---:|" + "---:|" * 10]
    for (task, name), part in tables["development"].groupby(["task", "method"]):
        best = part.loc[part.selected, "weight"].iloc[0]
        counts = " | ".join(str(x) for x in part.successes)
        lines.append(f"| {task} | {name} | {part.trials.iloc[0]} | {counts} | {best:g} |")
    lines += ["", "## Compute", "",
              "| Stage | GPU seconds | GPU hours |", "|---|---:|---:|"]
    for row in tables["compute"].itertuples():
        lines.append(f"| {row.stage} | {row.gpu_seconds:,} | {row.gpu_hours:.2f} |")
    lines += ["", "The total covers these follow-ups only, including the pilots and failed GPU starts. "
              f"Peak tensor allocations were {peaks['training']:.2f} GiB during VAE training and "
              f"{peaks['testing']:.2f} GiB during evaluation. Timing depends on shared cluster load.", "",
              "| Task | VAE weight | Tuned | Trials | Median first solve (s) |", "|---|---:|---|---:|---:|"]
    for row in tables["first_solve"].itertuples():
        lines.append(f"| {row.study} | {row.weight:g} | {'yes' if row.tuned else 'no'} | "
                     f"{row.trials} | {row.median_seconds:.2f} |")
    return "\n".join(lines) + "\n"


def reconstruct():
    from analyze import analyze
    from checks import run_checks

    doc = analyze(DATA)
    tables, horizontal, peaks = run_checks(DATA, doc)
    doc.update(horizontal_above_4cm=horizontal, peak_GiB=peaks)
    return doc, tables, report(doc, tables, horizontal, peaks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checksums-only", action="store_true", help="Check bytes only, using the standard library.")
    parser.add_argument("--out", type=Path, help="Output directory (default: generated/ alongside this script).")
    args = parser.parse_args()
    integrity()
    if args.checksums_only:
        return
    import pandas as pd

    doc, tables, text = reconstruct()
    for name, actual in tables.items():
        expected = pd.read_csv(ROOT / "tables" / f"{name}.csv")
        pd.testing.assert_frame_equal(actual, expected, check_dtype=False, check_exact=False,
                                      rtol=1e-10, atol=1e-10)
    if text != (ROOT / "RESULTS.md").read_text(encoding="utf-8"):
        raise ValueError("Reconstructed report differs from RESULTS.md")
    out = (args.out or ROOT / "generated").resolve()
    if out in (ROOT, DATA, ROOT / "tables", ROOT / "implementation"):
        raise ValueError("Choose a separate output directory.")
    out.mkdir(parents=True, exist_ok=True)
    for name, frame in tables.items():
        frame.to_csv(out / f"{name}.csv", index=False, lineterminator="\n")
    (out / "RESULTS.md").write_bytes(text.encode("utf-8"))
    (out / "results.json").write_text(json.dumps(doc, allow_nan=False, indent=2) + "\n", encoding="utf-8")
    print(f"Validated {doc['trial_rows']:,} trial records. All tables and the report match.")
    for row in doc["contrasts"]:
        if row["primary"]:
            print(f"{row['experiment']}: {row['pp']:+.2f} [{row['low']:+.2f}, {row['high']:+.2f}]")
    print("Output:", out)


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    main()
