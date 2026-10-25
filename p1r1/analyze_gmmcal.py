#!/usr/bin/env python3
"""P1R1-CONTROLS C2 analysis (docs/p1r1/P1R1-CONTROLS-PROTOCOL.md), fixed before any confirmation episode of it exists.

Primary: H3c, diffusion (vp_k300, rerun in the same jobs) minus the calibrated mixture (gmm_cal_k300) on the
confirmation cohort, read with the confirmation rule: superior if the one-sided bootstrap p is below 0.05; otherwise
practically equivalent if the 90% interval lies inside (-2, +2); otherwise inconclusive. The vp_k300 rerun must
reproduce at least 99% of its confirmation outcomes. Descriptive: the calibrated mixture against the unit-temperature
mixture and the tuned Gaussian (their confirmation episodes), and clipping.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from p1r1 import spec
from p1r1.analyze import EQUIVALENCE_MARGIN, boot_contrast, load, table, validity


def reading(c: dict) -> str:
    if c["bootstrap_p_one_sided"] < 0.05:
        return "superior"
    lo, hi = c["ci90"]
    return "practically_equivalent" if -EQUIVALENCE_MARGIN < lo and hi < EQUIVALENCE_MARGIN else "inconclusive"


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=spec.GMMCAL_ROOT)
    p.add_argument("--confirmation-root", type=Path, default=spec.REMOTE / "results/p1r1")
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    cal = json.loads(spec.GMMCAL_CALIBRATION.read_text())
    new = [r for r in load(a.root, "p4") if r["seed"] in spec.SEEDS]
    old = [r for r in load(a.confirmation_root, "p4")
           if r["arm"] in ("vp_k300", "gmm_k300", "gauss_tuned_k300") and r["seed"] in spec.SEEDS]
    expected = len(spec.GMMCAL_ARMS) * len(spec.TASKS) * len(spec.SEEDS) * spec.P4_PER_TASK
    if len(new) != expected or {r["arm"] for r in new} != set(spec.GMMCAL_ARMS):
        raise RuntimeError(f"calibrated-mixture run incomplete: {len(new)} of {expected}")
    tab_new, starts_new = table(new)
    tab_old, starts_old = table(old)
    for t in spec.TASKS:
        if starts_new[("vp_k300", t)] != starts_new[("gmm_cal_k300", t)] or \
                starts_new[("vp_k300", t)] != starts_old[("vp_k300", t)]:
            raise RuntimeError(f"{t}: starts differ")
    # Reproduction of the confirmation's vp_k300 by the rerun.
    ref = {(r["task"], r["seed"], r["eval_index"]): r["success"] for r in old if r["arm"] == "vp_k300"}
    rerun = [r for r in new if r["arm"] == "vp_k300"]
    same = sum(ref[(r["task"], r["seed"], r["eval_index"])] == r["success"] for r in rerun)
    agreement = same / len(rerun)
    if agreement < 0.99:
        raise RuntimeError(f"vp_k300 rerun reproduces {agreement:.4f} of its confirmation outcomes (< 0.99)")

    h3c = boot_contrast(tab_new["vp_k300"], tab_new["gmm_cal_k300"], spec.TASKS)
    h3c["reading"] = reading(h3c)
    descriptive = {
        "gmm_cal_k300 - gmm_k300": boot_contrast(tab_new["gmm_cal_k300"], tab_old["gmm_k300"], spec.TASKS),
        "gmm_cal_k300 - gauss_tuned_k300": boot_contrast(tab_new["gmm_cal_k300"], tab_old["gauss_tuned_k300"],
                                                         spec.TASKS),
        "vp_k300 (confirmation) - gmm_cal_k300": boot_contrast(tab_old["vp_k300"], tab_new["gmm_cal_k300"],
                                                               spec.TASKS),
    }
    success = {arm: {t: float(tab[arm][t].mean() * 100.0) for t in spec.TASKS}
               for tab, arm in ((tab_new, "gmm_cal_k300"), (tab_new, "vp_k300"), (tab_old, "gmm_k300"),
                                (tab_old, "gauss_tuned_k300"))}
    for arm in success:
        success[arm]["equal_task"] = sum(success[arm][t] for t in spec.TASKS) / len(spec.TASKS)
    out = {"study": "P1R1-CONTROLS C2", "calibration": {k: cal[k] for k in ("selected_arm", "modes", "temperature")},
           "episodes": len(new), "vp_k300_rerun_agreement": agreement, "H3c": h3c,
           "descriptive": descriptive, "success_percent": success, "validity": validity(new)}
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(out, indent=1, sort_keys=True))
    print(json.dumps({"H3c": {k: h3c[k] for k in ("difference_pp", "ci95", "ci90", "reading")},
                      "agreement": agreement}))


if __name__ == "__main__":
    main()
