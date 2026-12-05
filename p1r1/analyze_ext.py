#!/usr/bin/env python3
"""P1R1 Extended Experiment Analysis Suite (runs directly on Prometheus raw results).

Supports --only random_k300 | e4_outline | e6 | e6d_terminal | all
Writes clean unrounded JSON summaries to /lustreFS/data/superworld/ckontzias/thesis/results/p1r1-reanalysis/:
  - random-k300-analysis.json       (Matched corrected-renderer unlearned K=300 across all 8 PushT cells + pooled)
  - e4-outline-shifted-analysis.json   (Corrected-renderer E4 PRISM on PushT F_dataset, F_render, M16, P20 + Cube E4)
  - e6-analysis.json         (E6 training-support causal intervention + P3 data control + Amendments 1 & 3)
  - e6d-terminal-replay-analysis.json   (Full 25-step E6D replay: anytime vs terminal, block-only, realized latent cost)
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

SNAP = Path("/lustreFS/data/superworld/ckontzias/thesis/snapshots/p1r1-e11-frozen-9651567a15d9")
sys.path.insert(0, str(SNAP))

from p1r1 import spec
from p1r1.analyze import BOOT_SEED, BOOTSTRAP, load
from p1r1.analyze_e11 import UNFAMILIAR, cell_rows, cell_table
from p1r1.analyze_goalprop import summarize

RESULTS = spec.REMOTE / "results"
OUT_DIR = RESULTS / "p1r1-reanalysis"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def two_sided_p(draws: np.ndarray) -> float:
    lo = float(np.mean(draws <= 0.0))
    hi = float(np.mean(draws >= 0.0))
    return float(min(1.0, 2.0 * min(lo, hi)))


def one_sided_p_gt0(draws: np.ndarray) -> float:
    return float(np.mean(draws <= 0.0))


def one_sided_p_lt0(draws: np.ndarray) -> float:
    return float(np.mean(draws >= 0.0))


def holm_adjust(pvals: dict[str, float]) -> dict[str, float]:
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m = len(items)
    adj = {}
    running = 0.0
    for idx, (k, p) in enumerate(items):
        running = max(running, min(1.0, p * (m - idx)))
        adj[k] = float(running)
    return adj


def boot_indices(n: int, rng: np.random.Generator, B: int = BOOTSTRAP) -> np.ndarray:
    return rng.integers(0, n, size=(B, n), dtype=np.int32)


def summarize_draws(point: float, draws: np.ndarray) -> dict:
    s = summarize(float(point), draws)
    s["p_two_sided"] = two_sided_p(draws)
    s["p_one_sided_pos"] = one_sided_p_gt0(draws)
    s["p_one_sided_neg"] = one_sided_p_lt0(draws)
    s["ci90"] = [float(np.percentile(draws, 5)), float(np.percentile(draws, 95))]
    s["lb95_one_sided"] = float(np.percentile(draws, 5))
    s["ub95_one_sided"] = float(np.percentile(draws, 95))
    return s


def load_episodes_table(root: Path, cohort: str, task: str, arms: list[str] | None = None) -> tuple[dict[str, np.ndarray], dict[str, dict], list[int]]:
    """Load episodes.jsonl under root/cohort/task/seed-*/shard-*/episodes.jsonl -> arm -> (n_starts,) mean over 3 seeds in pp."""
    rows = []
    base = root / cohort / task
    if not base.exists():
        raise FileNotFoundError(f"Missing {base}")
    for p in sorted(base.rglob("episodes.jsonl")):
        with p.open() as f:
            for line in f:
                if line.strip():
                    rows.append(json.loads(line))
    if arms is not None:
        aset = set(arms)
        rows = [r for r in rows if r["arm"] in aset]
    by_arm_seed_idx: dict[str, dict[tuple[int, int], dict]] = defaultdict(dict)
    for r in rows:
        by_arm_seed_idx[r["arm"]][(int(r["seed"]), int(r["eval_index"]))] = r
    found_arms = sorted(by_arm_seed_idx.keys()) if arms is None else list(arms)
    all_starts = sorted({idx for arm in found_arms for (_s, idx) in by_arm_seed_idx[arm].keys()})
    seeds = sorted({s for arm in found_arms for (s, _idx) in by_arm_seed_idx[arm].keys()})
    tbl = {}
    meta = {}
    for arm in found_arms:
        mat = np.zeros((len(seeds), len(all_starts)), dtype=np.float64)
        dec_s, ep_s, bf_s = [], [], []
        cnt = 0
        for si, sd in enumerate(seeds):
            for ii, idx in enumerate(all_starts):
                r = by_arm_seed_idx[arm].get((sd, idx))
                if r is None:
                    raise RuntimeError(f"Missing record arm={arm} seed={sd} idx={idx} in {base}")
                mat[si, ii] = 100.0 if r["success"] else 0.0
                if r.get("decision_seconds"):
                    dec_s.extend(r["decision_seconds"])
                if r.get("episode_seconds") is not None:
                    ep_s.append(float(r["episode_seconds"]))
                if r.get("boundary_fraction_max") is not None:
                    bf_s.append(float(r["boundary_fraction_max"]))
                cnt += 1
        tbl[arm] = mat.mean(axis=0)  # (n_starts,)
        meta[arm] = {
            "episodes": cnt,
            "seeds": seeds,
            "n_starts": len(all_starts),
            "success_pp": float(mat.mean()),
            "per_seed_pp": {str(sd): float(mat[si].mean()) for si, sd in enumerate(seeds)},
            "median_decision_s": float(np.median(dec_s)) if dec_s else None,
            "median_episode_s": float(np.median(ep_s)) if ep_s else None,
            "boundary_fraction_max": max(bf_s) if bf_s else None,
            "boundary_fraction_mean": float(np.mean(bf_s)) if bf_s else None,
        }
    return tbl, meta, all_starts


def load_e11_cell_table(cell_name: str) -> tuple[dict[str, np.ndarray], int]:
    """Load exact E11 cell table (arms -> (n_starts,) in pp [0..100])."""
    roots = {"main": spec.E11_ROOT, "fd": spec.E11_FD_ROOT}
    new, base = cell_rows(cell_name, RESULTS, roots)
    val, n_starts = cell_table(cell_name, new + base)
    # cell_table returns percentages in [0, 100] (verify max <= 100)
    out = {}
    for k, v in val.items():
        arr = np.asarray(v, dtype=np.float64)
        out[k] = arr * 100.0 if float(arr.max()) <= 1.0 + 1e-9 else arr
    return out, n_starts


# =============================================================================
# Matched unlearned K=300: Matched Corrected-Renderer random_k300 across all 8 PushT cells
# =============================================================================
def run_random_k300() -> dict:
    t0 = time.perf_counter()
    specs = [
        ("F_dataset", "p4", None, RESULTS / "p1r1-outline/p4/pusht"),
        ("F_render", "p4", "pusht_F", None),
        ("M16", "gpk", "pusht_M16", None),
        ("M24", "gp24", "pusht_M24", None),
        ("U", "indep", "pusht_U", None),
        ("P20", "gpp", "pusht_P20", None),
        ("StackT", "agst", "pusht_StackT", None),
        ("Antigoal", "agag", "pusht_Antigoal", None),
    ]
    out_cells = {}
    unfam_vecs = {}  # tag -> {arm: (n,)}
    for tag, coh, e11_cell, direct_dir in specs:
        rand_tbl, rand_meta, starts = load_episodes_table(RESULTS / "p1r1-random-k300" / tag, coh, "pusht", ["random_k300"])
        rvec = rand_tbl["random_k300"]
        if e11_cell is not None:
            base_tbl, n_s = load_e11_cell_table(e11_cell)
            assert n_s == len(rvec), f"{tag}: {n_s} vs {len(rvec)}"
        else:
            # F_dataset from p1r1-outline
            base_tbl, _, _ = load_episodes_table(RESULTS / "p1r1-outline", "p4", "pusht",
                ["vp_k1", "vp_k300", "gauss_k300", "gauss_tuned_k300", "gmm_k300", "plain_cem"])
        rng = np.random.default_rng(BOOT_SEED)
        idx = boot_indices(len(rvec), rng)
        r_draws = rvec[idx].mean(axis=1)
        contrasts = {}
        for comp in ("vp_k1", "vp_k300", "gauss_k300", "gauss_tuned_k300", "gmm_k300", "gmm_cal_k300", "plain_cem"):
            if comp not in base_tbl:
                continue
            d = base_tbl[comp] - rvec
            contrasts[f"{comp} - random_k300"] = summarize_draws(float(d.mean()), d[idx].mean(axis=1))
        out_cells[tag] = {
            "cohort": coh,
            "random_k300": {
                **rand_meta["random_k300"],
                "ci95": [float(np.percentile(r_draws, 2.5)), float(np.percentile(r_draws, 97.5))],
            },
            "comparators_pp": {k: float(v.mean()) for k, v in base_tbl.items() if k in ("vp_k1", "vp_k300", "gauss_k300", "gauss_tuned_k300", "gmm_k300", "gmm_cal_k300", "plain_cem")},
            "contrasts": contrasts,
        }
        if tag in ("M16", "M24", "U", "P20", "StackT", "Antigoal"):
            unfam_vecs[tag] = {"random_k300": rvec, **base_tbl}

    # Pooled across 6 unfamiliar PushT cells with shared-start bootstrap (M16/M24/P20 share 400 starts!)
    rng = np.random.default_rng(BOOT_SEED)
    idx_shared = boot_indices(400, rng)
    idx_ind = {t: boot_indices(len(unfam_vecs[t]["random_k300"]), rng) for t in ("U", "StackT", "Antigoal")}
    pooled = {}
    unfam_tags = ("M16", "M24", "U", "P20", "StackT", "Antigoal")
    r_pool_draws = sum(
        unfam_vecs[t]["random_k300"][idx_shared if t in ("M16", "M24", "P20") else idx_ind[t]].mean(axis=1)
        for t in unfam_tags
    ) / 6.0
    r_pool_pt = float(np.mean([unfam_vecs[t]["random_k300"].mean() for t in unfam_tags]))
    pooled["random_k300"] = {
        "mean_pp": r_pool_pt,
        "ci95": [float(np.percentile(r_pool_draws, 2.5)), float(np.percentile(r_pool_draws, 97.5))],
    }
    pooled["contrasts"] = {}
    for comp in ("vp_k1", "vp_k300", "gauss_k300", "gauss_tuned_k300", "gmm_k300", "gmm_cal_k300", "plain_cem"):
        pt = float(np.mean([(unfam_vecs[t][comp] - unfam_vecs[t]["random_k300"]).mean() for t in unfam_tags]))
        draws = sum(
            (unfam_vecs[t][comp] - unfam_vecs[t]["random_k300"])[idx_shared if t in ("M16", "M24", "P20") else idx_ind[t]].mean(axis=1)
            for t in unfam_tags
        ) / 6.0
        pooled["contrasts"][f"{comp} - random_k300"] = summarize_draws(pt, draws)

    res = {
        "study": "P1R1-RANDOM-K300",
        "description": "Matched corrected-renderer random_k300 (unlearned CEM first round ranked once, K=300) across all 8 PushT cells",
        "cells": out_cells,
        "pooled_6_unfamiliar_shared_start": pooled,
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    (OUT_DIR / "random-k300-analysis.json").write_text(json.dumps(res, indent=2, sort_keys=True))
    print("WROTE random-k300-analysis.json", flush=True)
    return res


# =============================================================================
# Corrected-renderer E4 PRISM: Corrected-Renderer E4 PRISM (F_dataset, F_render, M16, P20 + Cube E4)
# =============================================================================
def run_e4_outline() -> dict:
    t0 = time.perf_counter()
    e4_arms = ["prism_h25_k128", "prism_endframe_k128", "mppi_k128", "gauss_tuned_k300"]
    cell_specs = [
        ("F_dataset", "p4", None),
        ("F_render", "p4", "pusht_F"),
        ("M16", "gpk", "pusht_M16"),
        ("P20", "gpp", "pusht_P20"),
    ]
    tbls = {}
    metas = {}
    for tag, coh, e11_cell in cell_specs:
        t, m, _ = load_episodes_table(RESULTS / "p1r1-e4-outline" / tag, coh, "pusht", e4_arms)
        if e11_cell is not None:
            e11_t, _ = load_e11_cell_table(e11_cell)
        else:
            e11_t, _, _ = load_episodes_table(RESULTS / "p1r1-outline", "p4", "pusht", ["vp_k300", "plain_cem", "gauss_tuned_k300"])
        tbls[tag] = {**t, "vp_k300": e11_t["vp_k300"], "plain_cem": e11_t["plain_cem"], "hist_gauss_tuned_k300": e11_t["gauss_tuned_k300"]}
        metas[tag] = m

    # Cube E4 (original MuJoCo renderer unaffected by PushT outline!)
    cube_t, cube_m, _ = load_episodes_table(RESULTS / "p1r1-e4", "p4", "cube", e4_arms)

    rng = np.random.default_rng(BOOT_SEED)
    idx_pt = boot_indices(400, rng)  # F_dataset, F_render, M16, P20 all share the 400 confirmation starts!
    idx_cb = boot_indices(400, rng)

    out_cells = {}
    for tag in ("F_dataset", "F_render", "M16", "P20"):
        t = tbls[tag]
        c_dict = {}
        for a, b in [
            ("prism_h25_k128", "gauss_tuned_k300"),
            ("prism_endframe_k128", "gauss_tuned_k300"),
            ("prism_h25_k128", "mppi_k128"),
            ("prism_endframe_k128", "mppi_k128"),
            ("prism_h25_k128", "vp_k300"),
            ("prism_h25_k128", "plain_cem"),
            ("mppi_k128", "plain_cem"),
            ("gauss_tuned_k300", "hist_gauss_tuned_k300"),
        ]:
            d = t[a] - t[b]
            c_dict[f"{a} - {b}"] = summarize_draws(float(d.mean()), d[idx_pt].mean(axis=1))
        out_cells[tag] = {
            "arms": metas[tag],
            "vp_k300_pp": float(t["vp_k300"].mean()),
            "plain_cem_pp": float(t["plain_cem"].mean()),
            "contrasts": c_dict,
        }

    # Combined corrected-renderer PushT (F_dataset) + Cube E4 equal-task primary
    eq_task = {}
    for a, b in [
        ("prism_h25_k128", "gauss_tuned_k300"),
        ("prism_endframe_k128", "gauss_tuned_k300"),
        ("prism_h25_k128", "mppi_k128"),
    ]:
        d_pt = tbls["F_dataset"][a] - tbls["F_dataset"][b]
        d_cb = cube_t[a] - cube_t[b]
        pt = 0.5 * (float(d_pt.mean()) + float(d_cb.mean()))
        dr = 0.5 * (d_pt[idx_pt].mean(axis=1) + d_cb[idx_cb].mean(axis=1))
        eq_task[f"{a} - {b}"] = {
            **summarize_draws(pt, dr),
            "pusht_corrected_pp": float(d_pt.mean()),
            "cube_pp": float(d_cb.mean()),
        }

    # Shifted-goal shifts from F_render -> M16 and F_render -> P20 (shared starts!)
    shifts = {}
    pvals_family = {}
    for dst in ("M16", "P20"):
        shifts[f"F_render->{dst}"] = {}
        for name, a, b in [
            ("prior_effect_h25", "prism_h25_k128", "mppi_k128"),
            ("prism_h25_minus_tuned_g", "prism_h25_k128", "gauss_tuned_k300"),
            ("prism_h25_minus_vp", "prism_h25_k128", "vp_k300"),
            ("prism_h25_minus_cem", "prism_h25_k128", "plain_cem"),
        ]:
            d0 = tbls["F_render"][a] - tbls["F_render"][b]
            d1 = tbls[dst][a] - tbls[dst][b]
            dd = d1 - d0
            s = summarize_draws(float(dd.mean()), dd[idx_pt].mean(axis=1))
            s["from_F_render"] = float(d0.mean())
            s[f"to_{dst}"] = float(d1.mean())
            shifts[f"F_render->{dst}"][name] = s
            if name in ("prior_effect_h25", "prism_h25_minus_tuned_g"):
                pvals_family[f"{dst}:{name}"] = s["p_two_sided"]
    holm4 = holm_adjust(pvals_family)

    res = {
        "study": "P1R1-E4-OUTLINE",
        "description": "Corrected-renderer E4 PRISM prior-guided MPPI (3,840 evals) vs priorless MPPI (3,840) vs tuned Gaussian (300)",
        "cells": out_cells,
        "cube_e4_arms": cube_m,
        "equal_task_pusht_corrected_and_cube": eq_task,
        "shifts_from_F_render": shifts,
        "holm4_primary_shifts": holm4,
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    (OUT_DIR / "e4-outline-shifted-analysis.json").write_text(json.dumps(res, indent=2, sort_keys=True))
    print("WROTE e4-outline-shifted-analysis.json", flush=True)
    return res


# =============================================================================
# E6 Training-Support Causal Intervention: E6 Training-Support Causal Intervention (STAGE2-HYPOTHESES §E6 + Amends 1 & 3)
# =============================================================================
def summarize_banks_dir(banks_root: Path, cohort: str, arms: list[str]) -> dict | None:
    base = banks_root / cohort / "pusht"
    if not base.exists():
        return None
    files = list(base.rglob("banks.jsonl"))
    if not files:
        return None
    recs = []
    for p in sorted(files):
        for line in p.read_text().splitlines():
            if line.strip():
                recs.append(json.loads(line))
    if len(recs) < 3600:
        return {"incomplete": True, "count": len(recs)}
    by_arm_seed_idx = defaultdict(dict)
    for r in recs:
        by_arm_seed_idx[r["arm"]][(int(r["seed"]), int(r["eval_index"]))] = r
    out = {}
    for arm in arms:
        if arm not in by_arm_seed_idx:
            continue
        R_s = np.zeros((3, 400))
        S_s = np.zeros((3, 400))
        A_s = np.zeros((3, 400))
        A4_s = np.zeros((3, 400))
        S4_s = np.zeros((3, 400))
        for si, sd in enumerate((6101, 6102, 6103)):
            for idx in range(400):
                r = by_arm_seed_idx[arm][(sd, idx)]
                y = (np.asarray(r["hit_step"], dtype=np.int32) > 0).astype(np.float64)
                c = np.asarray(r["costs"], dtype=np.float64)
                R_s[si, idx] = y.mean() * 100.0
                S_s[si, idx] = y[int(r["chosen"])] * 100.0
                A_s[si, idx] = (1.0 if y.any() else 0.0) * 100.0
                A4_s[si, idx] = (1.0 if y[:4].any() else 0.0) * 100.0
                S4_s[si, idx] = y[int(np.argmin(c[:4]))] * 100.0
        R, S, A = float(R_s.mean()), float(S_s.mean()), float(A_s.mean())
        eta = (S - R) / (A - R) if (A - R) > 1e-9 else None
        # Fixed-eligible A(b,4)=1
        elig = A4_s > 0.5
        s4_e = float(S4_s[elig].mean()) if elig.any() else None
        s300_e = float(S_s[elig].mean()) if elig.any() else None
        out[arm] = {
            "R_pp": R, "S_pp": S, "A_pp": A,
            "S_minus_R_pp": S - R, "A_minus_S_pp": A - S,
            "S_over_A_pct": (100.0 * S / A) if A > 0 else None,
            "eta": eta,
            "eligible_k4_banks": int(elig.sum()),
            "fixed_k4_S4_pp": s4_e,
            "fixed_k4_S300_pp": s300_e,
            "fixed_k4_delta_pp": (s300_e - s4_e) if (s4_e is not None and s300_e is not None) else None,
        }
    return out


def run_e6() -> dict:
    t0 = time.perf_counter()
    e6_root = RESULTS / "p1r1-e6"
    e6_arms = ["vp_k1", "vp_k300", "gauss_k300", "gauss_tuned_k300"]

    orig_F, _ = load_e11_cell_table("pusht_F")
    orig_P, _ = load_e11_cell_table("pusht_P20")
    cem_F = orig_F["plain_cem"]
    cem_P = orig_P["plain_cem"]

    variants = {"original": {"F": orig_F, "P": orig_P}}
    var_meta = {}
    for var in ("e6_ctrl", "e6_demo_ctrl"):
        tF, mF, _ = load_episodes_table(e6_root / "eval" / var / "F_render", "p4", "pusht", e6_arms)
        tP, mP, _ = load_episodes_table(e6_root / "eval" / var / "P20", "gpp", "pusht", e6_arms)
        variants[var] = {"F": {**tF, "plain_cem": cem_F}, "P": {**tP, "plain_cem": cem_P}}
        var_meta[var] = {"F_render": mF, "P20": mP}

    rng = np.random.default_rng(BOOT_SEED)
    idx = boot_indices(400, rng)

    def contrasts_for(tbl):
        return {
            "O1": tbl["vp_k300"] - tbl["plain_cem"],
            "O2": tbl["vp_k300"] - tbl["vp_k1"],
            "O4": tbl["vp_k300"] - tbl["gauss_tuned_k300"],
            "S": tbl["gauss_tuned_k300"] - tbl["gauss_k300"],
        }

    summary_by_var = {}
    for vname, vt in variants.items():
        cF = contrasts_for(vt["F"])
        cP = contrasts_for(vt["P"])
        summary_by_var[vname] = {
            "F_rates_pp": {a: float(vt["F"][a].mean()) for a in (*e6_arms, "plain_cem")},
            "P20_rates_pp": {a: float(vt["P"][a].mean()) for a in (*e6_arms, "plain_cem")},
            "F_contrasts": {k: summarize_draws(float(v.mean()), v[idx].mean(axis=1)) for k, v in cF.items()},
            "P20_contrasts": {k: summarize_draws(float(v.mean()), v[idx].mean(axis=1)) for k, v in cP.items()},
            "shift_F_to_P20": {k: summarize_draws(float((cP[k] - cF[k]).mean()), (cP[k] - cF[k])[idx].mean(axis=1)) for k in cF},
        }

    # Pre-registered E6 primary decision rules & Amendment 3 model-class tests
    orig_cF = contrasts_for(variants["original"]["F"])
    orig_cP = contrasts_for(variants["original"]["P"])
    orig_shift_O1 = orig_cP["O1"] - orig_cF["O1"]

    decisions = {}
    for var in ("e6_ctrl", "e6_demo_ctrl"):
        vF, vP = variants[var]["F"], variants[var]["P"]
        vcF, vcP = contrasts_for(vF), contrasts_for(vP)
        shift_O1_diff = (vcP["O1"] - vcF["O1"]) - orig_shift_O1
        fam_ret = vF["vp_k300"] - variants["original"]["F"]["vp_k300"]
        p20_gains = {
            a: summarize_draws(
                float((vP[a] - variants["original"]["P"][a]).mean()),
                (vP[a] - variants["original"]["P"][a])[idx].mean(axis=1),
            )
            for a in e6_arms
        }
        f_gains = {
            a: summarize_draws(
                float((vF[a] - variants["original"]["F"][a]).mean()),
                (vF[a] - variants["original"]["F"][a])[idx].mean(axis=1),
            )
            for a in e6_arms
        }
        # Amendment 3: D_G = (vp_retrained - vp_orig) - (G_retrained - G_orig) on P20
        vp_gain_P = vP["vp_k300"] - variants["original"]["P"]["vp_k300"]
        amend3 = {}
        amend3_p = {}
        for g_arm in ("gauss_k300", "gauss_tuned_k300"):
            g_gain_P = vP[g_arm] - variants["original"]["P"][g_arm]
            dg = vp_gain_P - g_gain_P
            s = summarize_draws(float(dg.mean()), dg[idx].mean(axis=1))
            amend3[f"D_{g_arm}"] = s
            amend3_p[f"D_{g_arm}"] = s["p_one_sided_pos"]
        amend3["holm_one_sided_pos"] = holm_adjust(amend3_p)

        decisions[var] = {
            "primary_O1_shift_recovery": summarize_draws(float(shift_O1_diff.mean()), shift_O1_diff[idx].mean(axis=1)),
            "familiar_retention_vp_k300": summarize_draws(float(fam_ret.mean()), fam_ret[idx].mean(axis=1)),
            "p20_arm_gains_vs_original": p20_gains,
            "f_arm_gains_vs_original": f_gains,
            "amendment3_model_class": amend3,
        }

    # Direct head-to-head: e6_ctrl minus e6_demo_ctrl (isolating DATA KIND at fixed training size!)
    ctrl_vs_demo = {"F_render": {}, "P20": {}}
    for cell_k, label in (("F", "F_render"), ("P", "P20")):
        for a in e6_arms:
            d = variants["e6_ctrl"][cell_k][a] - variants["e6_demo_ctrl"][cell_k][a]
            ctrl_vs_demo[label][a] = summarize_draws(float(d.mean()), d[idx].mean(axis=1))
    # Also O1 shift recovery: ctrl minus demo
    ctrl_shift_O1 = (contrasts_for(variants["e6_ctrl"]["P"])["O1"] - contrasts_for(variants["e6_ctrl"]["F"])["O1"])
    demo_shift_O1 = (contrasts_for(variants["e6_demo_ctrl"]["P"])["O1"] - contrasts_for(variants["e6_demo_ctrl"]["F"])["O1"])
    d_kind = ctrl_shift_O1 - demo_shift_O1
    ctrl_vs_demo["O1_shift_ctrl_minus_demo"] = summarize_draws(float(d_kind.mean()), d_kind[idx].mean(axis=1))

    # Amendment 1(i) banks if present
    banks_diag = {}
    for var in ("e6_ctrl", "e6_demo_ctrl"):
        banks_diag[var] = {
            "F_render": summarize_banks_dir(e6_root / "banks" / var / "F_render", "p4", ["vp_k300", "gauss_tuned_k300", "gauss_k300"]),
            "P20": summarize_banks_dir(e6_root / "banks" / var / "P20", "gpp", ["vp_k300", "gauss_tuned_k300", "gauss_k300"]),
        }

    # Common-action-bound control (optional eval_origbounds: both mixtures evaluated under base P1 clipping bounds)
    cb_root = e6_root / "eval_origbounds"
    common_bounds = None
    if cb_root.exists():
        cb_ok = True
        cb_vars = {}
        cb_clip = {}
        for var in ("e6_ctrl", "e6_demo_ctrl"):
            try:
                tF, mF, _ = load_episodes_table(cb_root / var / "F_render", "p4", "pusht", e6_arms)
                tP, mP, _ = load_episodes_table(cb_root / var / "P20", "gpp", "pusht", e6_arms)
                cb_vars[var] = {"F": {**tF, "plain_cem": cem_F}, "P": {**tP, "plain_cem": cem_P}}
                cb_clip[var] = {
                    "F_render": {a: {"max_boundary_fraction": mF[a]["boundary_fraction_max"], "mean_boundary_fraction": mF[a]["boundary_fraction_mean"]} for a in e6_arms},
                    "P20": {a: {"max_boundary_fraction": mP[a]["boundary_fraction_max"], "mean_boundary_fraction": mP[a]["boundary_fraction_mean"]} for a in e6_arms},
                }
            except Exception as exc:
                cb_ok = False
                common_bounds = {"incomplete": True, "reason": str(exc)}
                break
        if cb_ok:
            cb_summary = {}
            cb_dec = {}
            for var in ("e6_ctrl", "e6_demo_ctrl"):
                vF, vP = cb_vars[var]["F"], cb_vars[var]["P"]
                vcF, vcP = contrasts_for(vF), contrasts_for(vP)
                cb_summary[var] = {
                    "F_rates_pp": {a: float(vF[a].mean()) for a in (*e6_arms, "plain_cem")},
                    "P20_rates_pp": {a: float(vP[a].mean()) for a in (*e6_arms, "plain_cem")},
                    "F_contrasts": {k: summarize_draws(float(v.mean()), v[idx].mean(axis=1)) for k, v in vcF.items()},
                    "P20_contrasts": {k: summarize_draws(float(v.mean()), v[idx].mean(axis=1)) for k, v in vcP.items()},
                    "shift_F_to_P20": {k: summarize_draws(float((vcP[k] - vcF[k]).mean()), (vcP[k] - vcF[k])[idx].mean(axis=1)) for k in vcF},
                }
                shift_O1_diff = (vcP["O1"] - vcF["O1"]) - orig_shift_O1
                fam_ret = vF["vp_k300"] - variants["original"]["F"]["vp_k300"]
                p20_gains = {
                    a: summarize_draws(float((vP[a] - variants["original"]["P"][a]).mean()),
                                       (vP[a] - variants["original"]["P"][a])[idx].mean(axis=1))
                    for a in e6_arms
                }
                f_gains = {
                    a: summarize_draws(float((vF[a] - variants["original"]["F"][a]).mean()),
                                       (vF[a] - variants["original"]["F"][a])[idx].mean(axis=1))
                    for a in e6_arms
                }
                vp_gain_P = vP["vp_k300"] - variants["original"]["P"]["vp_k300"]
                amend3, amend3_p = {}, {}
                for g_arm in ("gauss_k300", "gauss_tuned_k300"):
                    dg = vp_gain_P - (vP[g_arm] - variants["original"]["P"][g_arm])
                    s = summarize_draws(float(dg.mean()), dg[idx].mean(axis=1))
                    amend3[f"D_{g_arm}"] = s
                    amend3_p[f"D_{g_arm}"] = s["p_one_sided_pos"]
                amend3["holm_one_sided_pos"] = holm_adjust(amend3_p)
                cb_dec[var] = {
                    "primary_O1_shift_recovery": summarize_draws(float(shift_O1_diff.mean()), shift_O1_diff[idx].mean(axis=1)),
                    "familiar_retention_vp_k300": summarize_draws(float(fam_ret.mean()), fam_ret[idx].mean(axis=1)),
                    "p20_arm_gains_vs_original": p20_gains,
                    "f_arm_gains_vs_original": f_gains,
                    "amendment3_model_class": amend3,
                }
            cb_vs = {"F_render": {}, "P20": {}}
            for cell_k, label in (("F", "F_render"), ("P", "P20")):
                for a in e6_arms:
                    d = cb_vars["e6_ctrl"][cell_k][a] - cb_vars["e6_demo_ctrl"][cell_k][a]
                    cb_vs[label][a] = summarize_draws(float(d.mean()), d[idx].mean(axis=1))
            c_sh = contrasts_for(cb_vars["e6_ctrl"]["P"])["O1"] - contrasts_for(cb_vars["e6_ctrl"]["F"])["O1"]
            d_sh = contrasts_for(cb_vars["e6_demo_ctrl"]["P"])["O1"] - contrasts_for(cb_vars["e6_demo_ctrl"]["F"])["O1"]
            cb_vs["O1_shift_ctrl_minus_demo"] = summarize_draws(float((c_sh - d_sh).mean()), (c_sh - d_sh)[idx].mean(axis=1))
            # Direct fitted vs original-bounds contrast within e6_ctrl
            ctrl_fit_vs_cb = {"F_render": {}, "P20": {}}
            for cell_k, label in (("F", "F_render"), ("P", "P20")):
                for a in e6_arms:
                    d = cb_vars["e6_ctrl"][cell_k][a] - variants["e6_ctrl"][cell_k][a]
                    ctrl_fit_vs_cb[label][a] = summarize_draws(float(d.mean()), d[idx].mean(axis=1))
            common_bounds = {
                "description": "Common action-clipping bound control: each retrained model keeps its own trained normalization while clipping generated actions to the original P1 0.1st-99.9th percentiles [-3.7397, -3.4675] to [4.2593, 3.6449]",
                "variants": cb_summary,
                "decisions": cb_dec,
                "ctrl_minus_demo_ctrl": cb_vs,
                "e6_ctrl_origbounds_minus_fitted": ctrl_fit_vs_cb,
                "clipping_diagnostics": cb_clip,
            }

    merge_meta = json.loads((e6_root / "cache/merge_manifest.json").read_text()) if (e6_root / "cache/merge_manifest.json").exists() else None
    res = {
        "study": "P1R1-E6",
        "description": "E6 Training-Support Causal Intervention (STAGE2-HYPOTHESES.md §E6 + Amendments 1 & 3)",
        "merge_manifest": merge_meta,
        "variants": summary_by_var,
        "decisions": decisions,
        "ctrl_minus_demo_ctrl": ctrl_vs_demo,
        "banks_amendment1i": banks_diag,
        "common_action_bounds_control": common_bounds,
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    (OUT_DIR / "e6-analysis.json").write_text(json.dumps(res, indent=2, sort_keys=True))
    print("WROTE e6-analysis.json", flush=True)
    return res


# =============================================================================
# Full 25-step E6D Replay: Full 25-step E6D Replay (Anytime vs Terminal, Block-Only, Realized Latent Cost)
# =============================================================================
def run_e6d_terminal() -> dict:
    t0 = time.perf_counter()
    root = RESULTS / "p1r1-e6d-terminal"
    arms = ["vp_k300", "gauss_tuned_k300", "gauss_k300"]
    cohorts_map = [("F", "p4"), ("P20", "gpp")]

    # Compute start-level block displacement from dataset/goalprop so we can also report block-moving subset (>=20px)
    # Wait: we have terminal_blk_dist and also initial goal block displacement from E6D/goalprop manifests
    data_by_cell = {}
    val_summary = {"total_banks": 0, "hit_step_exact_all": True, "chosen_exact_all": True, "max_cost_diff": 0.0, "max_render_parity_diff": 0}
    for clab, coh in cohorts_map:
        base = root / coh / "pusht"
        by_arm = defaultdict(dict)
        for p in sorted(base.rglob("replay_banks.jsonl")):
            for line in p.read_text().splitlines():
                if not line.strip():
                    continue
                r = json.loads(line)
                by_arm[r["arm"]][(int(r["seed"]), int(r["eval_index"]))] = r
                val_summary["total_banks"] += 1
                v = r.get("validation", {})
                if v.get("saved_found"):
                    val_summary["hit_step_exact_all"] &= bool(v.get("hit_step_exact", False))
                    val_summary["chosen_exact_all"] &= bool(v.get("chosen_exact", False))
                    val_summary["max_cost_diff"] = max(val_summary["max_cost_diff"], float(v.get("cost_max_abs_diff", 0.0)))
                val_summary["max_render_parity_diff"] = max(val_summary["max_render_parity_diff"], int(r.get("render_parity_max_diff", 0)))
        data_by_cell[clab] = by_arm

    rng = np.random.default_rng(BOOT_SEED)
    idx_boot = boot_indices(400, rng)

    def analyze_metric_and_scorer(by_arm_dict: dict, arm: str, y_key: str, cost_key: str) -> dict:
        """Compute R, S, A, A-S, S/A, aggregate eta, and fixed-eligible A(b,4)=1 across K in {4,16,64,300}."""
        seeds = sorted({s for (s, _i) in by_arm_dict[arm].keys()})
        starts = sorted({i for (_s, i) in by_arm_dict[arm].keys()})
        ns, ni = len(seeds), len(starts)
        ks = (4, 16, 64, 300)
        R_mat = {k: np.zeros((ns, ni)) for k in ks}
        S_mat = {k: np.zeros((ns, ni)) for k in ks}
        A_mat = {k: np.zeros((ns, ni)) for k in ks}

        for si, sd in enumerate(seeds):
            for ii, idx in enumerate(starts):
                r = by_arm_dict[arm][(sd, idx)]
                if y_key == "anytime_native":
                    y = (np.asarray(r["hit_step"], dtype=np.int32) > 0).astype(np.float64)
                elif y_key == "terminal_native":
                    y = np.asarray(r["terminal_success"], dtype=np.float64)
                elif y_key == "anytime_block":
                    y = (np.asarray(r["block_only_hit_step"], dtype=np.int32) > 0).astype(np.float64)
                elif y_key == "terminal_block":
                    y = np.asarray(r["block_only_terminal_success"], dtype=np.float64)
                else:
                    raise ValueError(y_key)
                c = np.asarray(r[cost_key], dtype=np.float64)
                for k in ks:
                    yk = y[:k]
                    ck = c[:k]
                    ch = int(np.argmin(ck))
                    R_mat[k][si, ii] = yk.mean() * 100.0
                    S_mat[k][si, ii] = yk[ch] * 100.0
                    A_mat[k][si, ii] = (1.0 if yk.any() else 0.0) * 100.0

        # Start-level means over seeds (ni,)
        out_k = {}
        for k in ks:
            Rm = R_mat[k].mean(axis=0)
            Sm = S_mat[k].mean(axis=0)
            Am = A_mat[k].mean(axis=0)
            # Bootstrap on start level (only if ni == 400 use idx_boot)
            ib = idx_boot if ni == 400 else boot_indices(ni, np.random.default_rng(BOOT_SEED))
            Rb, Sb, Ab = Rm[ib].mean(axis=1), Sm[ib].mean(axis=1), Am[ib].mean(axis=1)
            R, S, A = float(Rm.mean()), float(Sm.mean()), float(Am.mean())
            denom = A - R
            eta_pt = float((S - R) / denom) if denom > 1e-9 else None
            eta_b = np.where((Ab - Rb) > 1e-9, (Sb - Rb) / (Ab - Rb), np.nan)
            out_k[str(k)] = {
                "R_pp": R, "S_pp": S, "A_pp": A,
                "S_minus_R_pp": S - R, "A_minus_S_pp": A - S,
                "A_minus_S_ci95": [float(np.percentile(Ab - Sb, 2.5)), float(np.percentile(Ab - Sb, 97.5))],
                "S_over_A_pct": float(100.0 * S / A) if A > 0 else None,
                "eta": eta_pt,
                "eta_ci95": [float(np.nanpercentile(eta_b, 2.5)), float(np.nanpercentile(eta_b, 97.5))] if eta_pt is not None else None,
            }

        # Fixed-eligible A(b,4)=1 switching from K=4 -> K=300
        elig = A_mat[4] > 0.5  # (ns, ni)
        n_elig_banks = int(elig.sum())
        n_elig_starts = int(elig.any(axis=0).sum())
        s4_e = float(S_mat[4][elig].mean()) if n_elig_banks > 0 else None
        s300_e = float(S_mat[300][elig].mean()) if n_elig_banks > 0 else None
        s2f = int(((S_mat[4] > 0.5) & (S_mat[300] < 0.5) & elig).sum())
        f2s = int(((S_mat[4] < 0.5) & (S_mat[300] > 0.5) & elig).sum())
        # Start-clustered bootstrap of fixed-eligible delta (ratio estimator over start-level sums)
        elig_cnt_i = elig.sum(axis=0).astype(np.float64)
        diff_sum_i = ((S_mat[300] - S_mat[4]) * elig).sum(axis=0)
        ib = idx_boot if ni == 400 else boot_indices(ni, np.random.default_rng(BOOT_SEED))
        denom_b = elig_cnt_i[ib].sum(axis=1)
        delta_b = np.where(denom_b > 0, diff_sum_i[ib].sum(axis=1) / denom_b, np.nan)
        fixed = {
            "eligible_banks": n_elig_banks,
            "eligible_starts": n_elig_starts,
            "S4_pp": s4_e,
            "S16_pp": float(S_mat[16][elig].mean()) if n_elig_banks else None,
            "S64_pp": float(S_mat[64][elig].mean()) if n_elig_banks else None,
            "S300_pp": s300_e,
            "s2f": s2f,
            "f2s": f2s,
            "net_delta_pp": (s300_e - s4_e) if n_elig_banks else None,
            "net_delta_ci95": [float(np.nanpercentile(delta_b, 2.5)), float(np.nanpercentile(delta_b, 97.5))] if n_elig_banks else None,
            "p_two_sided": two_sided_p(delta_b[~np.isnan(delta_b)]) if n_elig_banks else None,
        }
        return {"by_K": out_k, "fixed_eligible_k4": fixed, "S300_start_vec": S_mat[300].mean(axis=0)}

    out = {"validation": val_summary, "cells": {}, "dynamics_vs_encoder_decomposition": {}}
    for clab, _coh in cohorts_map:
        out["cells"][clab] = {}
        out["dynamics_vs_encoder_decomposition"][clab] = {}
        for arm in arms:
            arm_res = {}
            for yk in ("anytime_native", "terminal_native", "anytime_block", "terminal_block"):
                arm_res[yk] = {}
                for ck, cname in (("costs_pred", "predicted_cost"), ("costs_real_mean", "realized_latent_cost")):
                    r = analyze_metric_and_scorer(data_by_cell[clab], arm, yk, ck)
                    arm_res[yk][cname] = {"by_K": r["by_K"], "fixed_eligible_k4": r["fixed_eligible_k4"]}
                    if ck == "costs_pred":
                        s_pred_v = r["S300_start_vec"]
                    else:
                        s_real_v = r["S300_start_vec"]
                # Paired gain from eliminating dynamics error ONLY (realized_latent_cost - predicted_cost)
                diff_dyn = s_real_v - s_pred_v
                ib = idx_boot if len(diff_dyn) == 400 else boot_indices(len(diff_dyn), np.random.default_rng(BOOT_SEED))
                arm_res[yk]["dynamics_error_gain_real_minus_pred"] = summarize_draws(float(diff_dyn.mean()), diff_dyn[ib].mean(axis=1))

            # Within-bank Spearman correlations
            rho_pred_real, rho_pred_d4, rho_real_d4, rho_pred_blk, rho_real_blk = [], [], [], [], []
            for r in data_by_cell[clab][arm].values():
                cp = np.asarray(r["costs_pred"], dtype=np.float64)
                cr = np.asarray(r["costs_real_mean"], dtype=np.float64)
                d4 = np.asarray(r["terminal_dist_4d"], dtype=np.float64)
                db = np.asarray(r["terminal_blk_dist"], dtype=np.float64)
                rho_pred_real.append(float(spearmanr(cp, cr).statistic))
                rho_pred_d4.append(float(spearmanr(cp, d4).statistic))
                rho_real_d4.append(float(spearmanr(cr, d4).statistic))
                rho_pred_blk.append(float(spearmanr(cp, db).statistic))
                rho_real_blk.append(float(spearmanr(cr, db).statistic))
            arm_res["spearman_medians"] = {
                "pred_vs_realized_latent": float(np.nanmedian(rho_pred_real)),
                "pred_vs_terminal_dist4d": float(np.nanmedian(rho_pred_d4)),
                "realized_latent_vs_terminal_dist4d": float(np.nanmedian(rho_real_d4)),
                "pred_vs_terminal_blk_dist": float(np.nanmedian(rho_pred_blk)),
                "realized_latent_vs_terminal_blk_dist": float(np.nanmedian(rho_real_blk)),
            }
            out["cells"][clab][arm] = arm_res

            # Compact headline decomposition summary for terminal_native & anytime_native
            for yk in ("terminal_native", "anytime_native"):
                p300 = arm_res[yk]["predicted_cost"]["by_K"]["300"]
                r300 = arm_res[yk]["realized_latent_cost"]["by_K"]["300"]
                total_gap = p300["A_pp"] - p300["S_pp"]
                dyn_share = r300["S_pp"] - p300["S_pp"]
                enc_share = p300["A_pp"] - r300["S_pp"]
                out["dynamics_vs_encoder_decomposition"][clab].setdefault(yk, {})[arm] = {
                    "R_pp": p300["R_pp"],
                    "S_pred_pp": p300["S_pp"],
                    "S_real_latent_pp": r300["S_pp"],
                    "A_oracle_pp": p300["A_pp"],
                    "total_headroom_A_minus_Spred": total_gap,
                    "dynamics_error_pp_Sreal_minus_Spred": dyn_share,
                    "encoder_objective_pp_A_minus_Sreal": enc_share,
                    "dynamics_share_of_headroom_pct": (100.0 * dyn_share / total_gap) if total_gap > 1e-9 else None,
                    "fixed_k4_delta_pred_pp": arm_res[yk]["predicted_cost"]["fixed_eligible_k4"]["net_delta_pp"],
                    "fixed_k4_delta_real_pp": arm_res[yk]["realized_latent_cost"]["fixed_eligible_k4"]["net_delta_pp"],
                }

    out["elapsed_seconds"] = round(time.perf_counter() - t0, 2)
    (OUT_DIR / "e6d-terminal-replay-analysis.json").write_text(json.dumps(out, indent=2, sort_keys=True))
    print("WROTE e6d-terminal-replay-analysis.json", flush=True)
    return out


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--only", choices=("random_k300", "e4_outline", "e6", "e6d_terminal", "all"), default="all")
    a = p.parse_args()
    if a.only in ("random_k300", "all"):
        run_random_k300()
    if a.only in ("e4_outline", "all"):
        run_e4_outline()
    if a.only in ("e6", "all"):
        run_e6()
    if a.only in ("e6d_terminal", "all"):
        run_e6d_terminal()


if __name__ == "__main__":
    main()
