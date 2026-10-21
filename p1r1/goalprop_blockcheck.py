#!/usr/bin/env python3
"""P1R1-GOALPROP block-displacement check (descriptive; specified after the results).

From the confirmation starts the P1R1-OOD controller moves the block farther than the
demonstrator does (median 41 against 22 units after 16 actions), so the motion step (F to Mk)
also changes how far the block moves. This check restricts the paired F-Mk comparison to the
starts where the controller moved the block no more than the demonstrator's median (and its
75th percentile), and reports the contrasts of F by tercile of the demonstrator's own block
displacement. No new episodes; 10,000 bootstrap draws over starts.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import h5py
import numpy as np

from p1r1 import cohort as cohorts
from p1r1 import spec
from p1r1.analyze import load
from p1r1.analyze_goalprop import CONTRASTS, cell


def boot(d: np.ndarray, rng, draws: int = 10_000) -> dict:
    b = d[rng.integers(0, len(d), size=(draws, len(d)))].mean(axis=1)
    return {"difference_pp": float(d.mean()), "ci95": [float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    root = spec.REMOTE / "results"
    build = json.loads((spec.GOALPROP_ROOT / "BUILD.json").read_text())
    k = build["goal_step_k"]
    f_cell = cell(load(root / "p1r1-render", "p4") + load(root / "p1r1-goalprop", "p4"), "F")
    m_cell = cell(load(root / "p1r1-goalprop", "gpk"), "Mk")
    rows = cohorts.read("p4", "pusht")
    if f_cell[1] != m_cell[1] or f_cell[1] != [r["eval_index"] for r in rows]:
        raise RuntimeError("start order differs")
    with h5py.File(spec.STABLEWM / spec.e11_task("pusht")["dataset_file"], "r") as h5:
        g = h5["data"] if "data" in h5 and hasattr(h5["data"], "keys") else h5
        state = np.asarray(g["state"][()], dtype=np.float64)
    f_disp = np.linalg.norm(state[[r["goal_global_row"] for r in rows], 2:4]
                            - state[[r["source_global_row"] for r in rows], 2:4], axis=1)
    m_disp = []
    for r in cohorts.read("gpk", "pusht"):
        with np.load(spec.GOALPROP_ROOT / "references" / r["file"], allow_pickle=False) as z:
            s = z["states"]
            m_disp.append(float(np.linalg.norm(s[k, 2:4] - s[0, 2:4])))
    m_disp = np.asarray(m_disp)
    value = {c: {n: arms[x] - arms[y] for n, (x, y) in CONTRASTS.items()}
             for c, arms in (("F", f_cell[0]), ("Mk", m_cell[0]))}
    rng = np.random.default_rng(2026102103)
    out = {"goal_step_k": k, "block_displacement_median": {"F": float(np.median(f_disp)), "Mk": float(np.median(m_disp))},
           "subsets": {}, "F_by_own_displacement_tercile": {}}
    for label, cap in (("Mk block moved <= F median", np.median(f_disp)), ("Mk block moved <= F p75", np.percentile(f_disp, 75))):
        mask = m_disp <= cap
        res = {"cap_units": float(cap), "starts": int(mask.sum()),
               "Mk_block_displacement_median": float(np.median(m_disp[mask])),
               "F_block_displacement_median": float(np.median(f_disp[mask]))}
        for n in CONTRASTS:
            res[n] = {"F": float(value["F"][n][mask].mean()), "Mk": float(value["Mk"][n][mask].mean()),
                      "motion_change": boot(value["Mk"][n][mask] - value["F"][n][mask], rng)}
        out["subsets"][label] = res
    edges = np.percentile(f_disp, [100 / 3, 200 / 3])
    for i, (lo, hi) in enumerate(((-np.inf, edges[0]), (edges[0], edges[1]), (edges[1], np.inf))):
        mask = (f_disp > lo) & (f_disp <= hi)
        out["F_by_own_displacement_tercile"][str(i + 1)] = {
            "starts": int(mask.sum()), "F_block_displacement_median": float(np.median(f_disp[mask])),
            **{n: boot(value["F"][n][mask], rng) for n in CONTRASTS}}
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(out, indent=1, sort_keys=True))
    print(json.dumps(out, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
