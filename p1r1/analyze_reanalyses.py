#!/usr/bin/env python3
"""P1R1 Post-hoc / Sensitivity Reanalysis Suite (P0 & P1 of analysis plan).

Fixed analysis plan executed directly against frozen P1R1 raw records on Prometheus:
  R1 (P0 §6.1): Shared-start E11 pooled bootstrap (preserving M16/M24/P20 start identity)
                + corrected-renderer familiar calibrated GMM comparison.
  R2 (P1 §5.1-5.2): E6D actual bank-based random baseline R(b,K), S, A, S-R, A-S, S/A,
                aggregate eta=(S-R)/(A-R), failure identity 1-S=(1-A)+(A-S), and
                fixed-eligible A(b,4)=1 switching analysis across K in {4,16,64,300}.
  R3 (P1 §6.2): Direct start-paired DINO-WM vs Le-WM interaction I with Holm across 4 tests.
  R4 (P1 §6.3): Crossed instance x start sensitivity bootstrap + per-instance effects.
  R5 (P1 §6.4): Corrected-renderer block-displacement subsets & goal-coverage split + interaction.
  R6 (P1 §6.5-6.6): E7 paired 95% CIs, Table 14 raw & Holm p-values (6-set & 13-cell families),
                Cube t=0 unsatisfied subset, and budget/latency audit.
"""
from __future__ import annotations

import csv
import json
import math
import sys
import time
from collections import defaultdict
from pathlib import Path

import h5py
import numpy as np
from scipy.spatial import cKDTree

SNAP = Path("/lustreFS/data/superworld/ckontzias/thesis/snapshots/p1r1-e11-frozen-9651567a15d9")
sys.path.insert(0, str(SNAP))

from p1r1 import cohort as cohorts
from p1r1 import spec
from p1r1.analyze import BOOT_SEED, BOOTSTRAP, EQUIVALENCE_MARGIN, load, table
from p1r1.analyze_e11 import UNFAMILIAR, cell_rows, cell_table
from p1r1.analyze_goalprop import CONTRASTS, draws_paired, holm, summarize

RESULTS = spec.REMOTE / "results"
OUT_DIR = RESULTS / "p1r1-reanalysis"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def two_sided_p(draws: np.ndarray, obs: float) -> float:
    # Centered bootstrap or sign-inversion p-value matching analyze_goalprop.summarize convention
    # Check analyze_goalprop.summarize convention: p_two = 2 * min(P(b <= 0), P(b >= 0))
    lo = float(np.mean(draws <= 0.0))
    hi = float(np.mean(draws >= 0.0))
    return float(min(1.0, 2.0 * min(lo, hi)))


def holm_adjust(pvals: dict[str, float]) -> dict[str, float]:
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m = len(items)
    adj = {}
    running = 0.0
    for idx, (k, p) in enumerate(items):
        val = min(1.0, p * (m - idx))
        running = max(running, val)
        adj[k] = float(running)
    return adj


def summarize_ext(point: float, draws: np.ndarray) -> dict:
    s = summarize(float(point), draws)
    s["p_two_sided"] = two_sided_p(draws, float(point))
    return s


# =============================================================================
# R1: P0 §6.1 Shared-Start E11 Bootstrap + Corrected Familiar Calibrated GMM
# =============================================================================
def run_r1() -> dict:
    t0 = time.perf_counter()
    roots = {"main": spec.E11_ROOT, "fd": spec.E11_FD_ROOT}
    raw_by_cell = {}
    values = {}
    start_ids = {}
    for name in spec.E11_CELLS:
        new, base = cell_rows(name, RESULTS, roots)
        all_rows = new + base
        raw_by_cell[name] = all_rows
        values[name], n_starts = cell_table(name, all_rows)
        # Extract underlying identity key for each eval_index in sorted order
        by_idx = {}
        for r in all_rows:
            ei = r["eval_index"]
            if ei not in by_idx:
                by_idx[ei] = r
        keys = []
        for ei in sorted(by_idx):
            r = by_idx[ei]
            if r.get("episode_id") is not None and r.get("start_step") is not None:
                keys.append(("ep_step", int(r["episode_id"]), int(r["start_step"])))
            elif r.get("reference_index") is not None:
                keys.append((name + "_ref", int(r["reference_index"])))
            else:
                keys.append((name + "_idx", int(ei)))
        start_ids[name] = keys

    # Verify exact overlap matrix across UNFAMILIAR cells
    overlap = {}
    for c1 in UNFAMILIAR:
        s1 = set(start_ids[c1])
        overlap[c1] = {c2: len(s1 & set(start_ids[c2])) for c2 in UNFAMILIAR}

    # Build shared cluster groups across UNFAMILIAR cells
    # M16, M24, P20 share exact ("ep_step", episode_id, start_step) keys in identical order? Check explicitly!
    shared_cells = [c for c in UNFAMILIAR if len(set(start_ids[c]) & set(start_ids["pusht_M16"])) > 0]
    indep_cells = [c for c in UNFAMILIAR if c not in shared_cells]

    # Align shared_cells by canonical sorted shared key list
    shared_keys = sorted(set().union(*(set(start_ids[c]) for c in shared_cells)))
    pos_map = {c: {k: i for i, k in enumerate(start_ids[c])} for c in shared_cells}
    # Verify all shared_cells have the exact same 400 keys
    same_keys = all(set(start_ids[c]) == set(shared_keys) for c in shared_cells)
    if not same_keys:
        raise RuntimeError(f"Partial overlap among shared_cells {shared_cells} needs general cluster handler")
    perm = {c: np.array([pos_map[c][k] for k in shared_keys], dtype=np.int64) for c in shared_cells}

    def draws_pooled_shared(arm_x: str, arm_y: str, rng: np.random.Generator) -> tuple[float, np.ndarray]:
        n_sh = len(shared_keys)
        sh_vecs = [values[c][arm_x][perm[c]] - values[c][arm_y][perm[c]] for c in shared_cells]
        in_vecs = [values[c][arm_x] - values[c][arm_y] for c in indep_cells]
        point = float(np.mean([v.mean() for v in sh_vecs + in_vecs]))
        out = np.empty(BOOTSTRAP, dtype=np.float64)
        k_tot = len(UNFAMILIAR)
        # Jointly resample the n_sh shared starts ONCE per draw across all shared_cells,
        # and resample each independent cell independently.
        for s in range(0, BOOTSTRAP, 10_000):
            n = min(10_000, BOOTSTRAP - s)
            idx_sh = rng.integers(0, n_sh, size=(n, n_sh))
            acc = np.zeros(n, dtype=np.float64)
            for v in sh_vecs:
                acc += v[idx_sh].mean(axis=1)
            for v in in_vecs:
                idx_in = rng.integers(0, len(v), size=(n, len(v)))
                acc += v[idx_in].mean(axis=1)
            out[s:s + n] = acc / k_tot
        return point, out

    rng = np.random.default_rng(BOOT_SEED)
    primary = {}
    for label, x, y, is_pooled in [
        ("A1 diffusion - untuned mixture, unfamiliar PushT (pooled)", "vp_k300", "gmm_k300", True),
        ("A2 diffusion - calibrated mixture, unfamiliar PushT (pooled)", "vp_k300", "gmm_cal_k300", True),
        ("B1 mixture calibration, unfamiliar PushT (pooled)", "gmm_cal_k300", "gmm_k300", True),
        ("B2 guidance 1.0 to 1.5, unfamiliar PushT (pooled)", "vp_k300", "vp_w100_k300", True),
        ("B3 guidance 1.0 to 1.5, familiar Reacher", "vp_k300", "vp_w100_k300", False),
    ]:
        if is_pooled:
            pt, dr = draws_pooled_shared(x, y, rng)
        else:
            d = values["reacher_F"][x] - values["reacher_F"][y]
            pt, dr = float(d.mean()), draws_paired(d, rng)
        primary[label] = {**summarize_ext(pt, dr), "treatment": x, "control": y}
    holm(primary)
    # Add explicit Holm-adjusted p-values
    p_adj = holm_adjust({k: v["p_two_sided"] for k, v in primary.items()})
    for k, v in primary.items():
        v["p_holm"] = p_adj[k]
        v["equiv_90_inside_pm2"] = bool(v["ci90"][0] > -EQUIVALENCE_MARGIN and v["ci90"][1] < EQUIVALENCE_MARGIN)

    pooled_desc = {}
    for x, y in [
        ("vp_k300", "gmm_k300"),
        ("vp_k300", "gmm_cal_k300"),
        ("gmm_cal_k300", "gmm_k300"),
        ("vp_k300", "vp_w100_k300"),
        ("gauss_tuned_k300", "gauss_k300"),
        ("vp_k300", "gauss_k300"),
        ("vp_k300", "gauss_tuned_k300"),
        ("gmm_k300", "gauss_k300"),
    ]:
        pt, dr = draws_pooled_shared(x, y, rng)
        pooled_desc[f"{x} - {y}"] = summarize_ext(pt, dr)

    # Also compute exact per-cell contrasts for gmm_cal_k300 - gmm_k300 and vp_k300 - gmm_cal_k300
    # INCLUDING familiar corrected-renderer PushT (pusht_F rendered), Cube F_r, Reacher F, and 3-task equal-task!
    familiar_gmmcal = {}
    for c in ("pusht_F", "cube_F", "reacher_F"):
        familiar_gmmcal[c] = {}
        for x, y in [("vp_k300", "gmm_cal_k300"), ("gmm_cal_k300", "gmm_k300"), ("vp_k300", "gmm_k300")]:
            if x in values[c] and y in values[c]:
                d = values[c][x] - values[c][y]
                familiar_gmmcal[c][f"{x} - {y}"] = summarize_ext(d.mean(), draws_paired(d, rng))
    # 3-task equal-task familiar calibrated GMM (corrected PushT rendered + Reacher dataset + Cube rendered)
    eq_fam = {}
    for x, y in [("vp_k300", "gmm_cal_k300"), ("gmm_cal_k300", "gmm_k300")]:
        ds = [values[c][x] - values[c][y] for c in ("pusht_F", "reacher_F", "cube_F")]
        pt = float(np.mean([d.mean() for d in ds]))
        dr = np.empty(BOOTSTRAP, dtype=np.float64)
        for s in range(0, BOOTSTRAP, 10_000):
            n = min(10_000, BOOTSTRAP - s)
            acc = np.zeros(n)
            for d in ds:
                acc += d[rng.integers(0, len(d), size=(n, len(d)))].mean(axis=1)
            dr[s:s + n] = acc / 3.0
        eq_fam[f"{x} - {y}"] = summarize_ext(pt, dr)

    per_cell_gmmcal = {}
    for c in UNFAMILIAR:
        d = values[c]["gmm_cal_k300"] - values[c]["gmm_k300"]
        per_cell_gmmcal[c] = summarize_ext(d.mean(), draws_paired(d, rng))

    return {
        "elapsed_s": round(time.perf_counter() - t0, 2),
        "overlap_matrix": overlap,
        "shared_cells": shared_cells,
        "independent_cells": indep_cells,
        "shared_start_count": len(shared_keys),
        "primary_shared_start": primary,
        "pooled_descriptive_shared_start": pooled_desc,
        "per_cell_gmm_calibration_unfamiliar": per_cell_gmmcal,
        "familiar_gmm_cal_corrected_pusht_rendered_cube_rendered": familiar_gmmcal,
        "equal_task_familiar_gmm_cal_corrected": eq_fam,
    }


# =============================================================================
# R2: P1 §5.1-5.2 E6D Actual Bank Random Baseline + Fixed-Eligible K=4..300
# =============================================================================
def run_r2() -> dict:
    t0 = time.perf_counter()
    from p1r1.analyze_e6d import BUDGETS, CELLS, load as load_e6d

    rows = {c: load_e6d(spec.E6D_ROOT, co) for c, co in CELLS.items()}
    per = {}
    starts = None
    tie_stats = {}
    for c, rr in rows.items():
        by = defaultdict(lambda: defaultdict(list))
        ties = 0
        chosen_diff_argmin = 0
        for r in rr:
            by[r["arm"]][r["eval_index"]].append(r)
            if r.get("chosen_ties", 1) > 1:
                ties += 1
            if int(np.argmin(np.asarray(r["costs"]))) != int(r["chosen"]):
                chosen_diff_argmin += 1
        tie_stats[c] = {"banks": len(rr), "chosen_ties_gt1": ties, "chosen_ne_np_argmin": chosen_diff_argmin}
        for arm, d in by.items():
            idx = sorted(d)
            if starts is None:
                starts = idx
            elif idx != starts:
                raise RuntimeError(f"E6D starts mismatch in {c}/{arm}")
            per[(c, arm)] = d

    # Verify underlying episode_id / start_step pairing between F and P20
    pair_ok = True
    for arm in spec.E6D_ARMS:
        for i in starts:
            f0 = per[("F", arm)][i][0]
            p0 = per[("P", arm)][i][0]
            if f0.get("episode_id") != p0.get("episode_id") or f0.get("start_step") != p0.get("start_step"):
                pair_ok = False

    def eval_bank(b: dict, k: int) -> tuple[float, float, float]:
        hits = (np.asarray(b["hit_step"][:k]) > 0).astype(np.float64)
        R = float(hits.mean())
        A = float(hits.any())
        i = int(b["chosen"]) if k == len(b["costs"]) else int(np.argmin(np.asarray(b["costs"][:k])))
        S = float(hits[i])
        return R, S, A

    rng = np.random.default_rng(BOOT_SEED)
    # Precompute start-level arrays (length 400, averaged over 3 blocks) in % (0..100)
    arrs = {}
    for (c, arm), d in per.items():
        for k in BUDGETS:
            R = np.array([np.mean([eval_bank(b, k)[0] for b in d[i]]) for i in starts]) * 100.0
            S = np.array([np.mean([eval_bank(b, k)[1] for b in d[i]]) for i in starts]) * 100.0
            A = np.array([np.mean([eval_bank(b, k)[2] for b in d[i]]) for i in starts]) * 100.0
            arrs[(c, arm, k)] = (R, S, A)

    def boot_metrics(R: np.ndarray, S: np.ndarray, A: np.ndarray, rng_l) -> dict:
        n_s = len(R)
        r_m, s_m, a_m = float(R.mean()), float(S.mean()), float(A.mean())
        sr_m = s_m - r_m
        as_m = a_m - s_m
        sa_m = (s_m / a_m * 100.0) if a_m > 0 else float("nan")
        eta_m = ((s_m - r_m) / (a_m - r_m)) if (a_m - r_m) > 1e-9 else float("nan")

        # Draw shared indices across metrics
        r_b = np.empty(BOOTSTRAP); s_b = np.empty(BOOTSTRAP); a_b = np.empty(BOOTSTRAP)
        sr_b = np.empty(BOOTSTRAP); as_b = np.empty(BOOTSTRAP); sa_b = np.empty(BOOTSTRAP); eta_b = np.empty(BOOTSTRAP)
        for st in range(0, BOOTSTRAP, 10_000):
            m = min(10_000, BOOTSTRAP - st)
            idx = rng_l.integers(0, n_s, size=(m, n_s))
            Rb = R[idx].mean(axis=1)
            Sb = S[idx].mean(axis=1)
            Ab = A[idx].mean(axis=1)
            r_b[st:st+m] = Rb; s_b[st:st+m] = Sb; a_b[st:st+m] = Ab
            sr_b[st:st+m] = Sb - Rb
            as_b[st:st+m] = Ab - Sb
            sa_b[st:st+m] = np.where(Ab > 1e-12, Sb / Ab * 100.0, np.nan)
            denom = Ab - Rb
            eta_b[st:st+m] = np.where(denom > 1e-9, (Sb - Rb) / denom, np.nan)

        def ci(arr):
            return [float(np.nanpercentile(arr, 2.5)), float(np.nanpercentile(arr, 97.5))]

        return {
            "R_random_pct": {"value": r_m, "ci95": ci(r_b)},
            "S_selected_pct": {"value": s_m, "ci95": ci(s_b)},
            "A_available_pct": {"value": a_m, "ci95": ci(a_b)},
            "S_minus_R_pp": {"value": sr_m, "ci95": ci(sr_b)},
            "A_minus_S_headroom_pp": {"value": as_m, "ci95": ci(as_b)},
            "S_over_A_cond_pct": {"value": sa_m, "ci95": ci(sa_b)},
            "eta_normalized": {"value": eta_m, "ci95": ci(eta_b), "denom_A_minus_R_pp": float(a_m - r_m)},
            "failure_identity_pct": {
                "total_failure_1_minus_S": float(100.0 - s_m),
                "unavailability_1_minus_A": float(100.0 - a_m),
                "selection_miss_A_minus_S": float(as_m),
            },
        }

    cells_out = {}
    for c in ("F", "P"):
        cells_out[c] = {}
        for arm in spec.E6D_ARMS:
            cells_out[c][arm] = {}
            for k in BUDGETS:
                cells_out[c][arm][str(k)] = boot_metrics(*arrs[(c, arm, k)], rng)

    # Paired F -> P20 changes for K=300 (all metrics including eta!)
    changes_f_to_p = {}
    for arm in spec.E6D_ARMS:
        Rf, Sf, Af = arrs[("F", arm, 300)]
        Rp, Sp, Ap = arrs[("P", arm, 300)]
        n_s = len(Rf)
        pts = {
            "R_random_pp": float(Rp.mean() - Rf.mean()),
            "S_selected_pp": float(Sp.mean() - Sf.mean()),
            "A_available_pp": float(Ap.mean() - Af.mean()),
            "S_minus_R_pp": float((Sp.mean() - Rp.mean()) - (Sf.mean() - Rf.mean())),
            "A_minus_S_headroom_pp": float((Ap.mean() - Sp.mean()) - (Af.mean() - Sf.mean())),
            "S_over_A_cond_pp": float((Sp.mean() / Ap.mean() - Sf.mean() / Af.mean()) * 100.0),
            "eta_normalized": float(((Sp.mean() - Rp.mean()) / (Ap.mean() - Rp.mean()))
                                    - ((Sf.mean() - Rf.mean()) / (Af.mean() - Rf.mean()))),
        }
        bufs = {k: np.empty(BOOTSTRAP) for k in pts}
        for st in range(0, BOOTSTRAP, 10_000):
            m = min(10_000, BOOTSTRAP - st)
            idx = rng.integers(0, n_s, size=(m, n_s))
            Rfb, Sfb, Afb = Rf[idx].mean(axis=1), Sf[idx].mean(axis=1), Af[idx].mean(axis=1)
            Rpb, Spb, Apb = Rp[idx].mean(axis=1), Sp[idx].mean(axis=1), Ap[idx].mean(axis=1)
            bufs["R_random_pp"][st:st+m] = Rpb - Rfb
            bufs["S_selected_pp"][st:st+m] = Spb - Sfb
            bufs["A_available_pp"][st:st+m] = Apb - Afb
            bufs["S_minus_R_pp"][st:st+m] = (Spb - Rpb) - (Sfb - Rfb)
            bufs["A_minus_S_headroom_pp"][st:st+m] = (Apb - Spb) - (Afb - Sfb)
            bufs["S_over_A_cond_pp"][st:st+m] = (Spb / Apb - Sfb / Afb) * 100.0
            bufs["eta_normalized"][st:st+m] = ((Spb - Rpb) / (Apb - Rpb)) - ((Sfb - Rfb) / (Afb - Rfb))
        changes_f_to_p[arm] = {
            k: {
                "delta": pts[k],
                "ci95": [float(np.nanpercentile(bufs[k], 2.5)), float(np.nanpercentile(bufs[k], 97.5))],
                "p_two_sided": two_sided_p(bufs[k], pts[k]),
            }
            for k in pts
        }

    # §5.2 Fixed-eligible A(b,4) = 1 analysis across K in (4, 16, 64, 300)
    fixed_elig = {}
    principal_pvals = {}
    for c in ("F", "P"):
        fixed_elig[c] = {}
        for arm in spec.E6D_ARMS:
            d = per[(c, arm)]
            # Group eligible banks by start (each start has 0..3 eligible banks)
            by_start = {}
            total_elig_banks = 0
            for i in starts:
                elig_b = [b for b in d[i] if any(h > 0 for h in b["hit_step"][:4])]
                if elig_b:
                    by_start[i] = elig_b
                    total_elig_banks += len(elig_b)
            elig_starts = sorted(by_start)
            n_es = len(elig_starts)
            # For each start, compute count of eligible banks w_i and sums of S(b,K), s2f(K), f2s(K)
            w = np.array([len(by_start[i]) for i in elig_starts], dtype=np.float64)
            # Also track equal-weight-per-bank estimator (exact ratio sum_i sum_{b in i} metric / sum_i w_i)
            ks = (4, 16, 64, 300)
            s_sum = {k: np.zeros(n_es) for k in ks}
            s2f_sum = {k: np.zeros(n_es) for k in ks}
            f2s_sum = {k: np.zeros(n_es) for k in ks}
            for si, i in enumerate(elig_starts):
                for b in by_start[i]:
                    s4 = eval_bank(b, 4)[1]
                    for k in ks:
                        sk = eval_bank(b, k)[1]
                        s_sum[k][si] += sk
                        if s4 > 0.5 and sk < 0.5:
                            s2f_sum[k][si] += 1.0
                        elif s4 < 0.5 and sk > 0.5:
                            f2s_sum[k][si] += 1.0

            k_out = {}
            for k in ks:
                s_rate = float(s_sum[k].sum() / w.sum() * 100.0)
                s2f_n = int(s2f_sum[k].sum())
                f2s_n = int(f2s_sum[k].sum())
                s2f_pct = float(s2f_sum[k].sum() / w.sum() * 100.0)
                f2s_pct = float(f2s_sum[k].sum() / w.sum() * 100.0)
                net_pp = float((s_sum[k].sum() - s_sum[4].sum()) / w.sum() * 100.0)
                # Start-clustered bootstrap (resampling the n_es retained starts with replacement)
                net_draws = np.empty(BOOTSTRAP)
                s_draws = np.empty(BOOTSTRAP)
                diff_vec = s_sum[k] - s_sum[4]
                for st in range(0, BOOTSTRAP, 10_000):
                    m = min(10_000, BOOTSTRAP - st)
                    idx = rng.integers(0, n_es, size=(m, n_es))
                    wb = w[idx].sum(axis=1)
                    s_draws[st:st+m] = s_sum[k][idx].sum(axis=1) / wb * 100.0
                    net_draws[st:st+m] = diff_vec[idx].sum(axis=1) / wb * 100.0
                k_out[str(k)] = {
                    "selected_success_pct": s_rate,
                    "selected_ci95": [float(np.percentile(s_draws, 2.5)), float(np.percentile(s_draws, 97.5))],
                    "s2f_switches_count": s2f_n,
                    "f2s_switches_count": f2s_n,
                    "s2f_switches_pct": s2f_pct,
                    "f2s_switches_pct": f2s_pct,
                    "net_diff_from_K4_pp": net_pp,
                    "net_diff_ci95": [float(np.percentile(net_draws, 2.5)), float(np.percentile(net_draws, 97.5))],
                    "p_two_sided": two_sided_p(net_draws, net_pp) if k != 4 else 1.0,
                }
                if k == 300:
                    principal_pvals[f"{c}:{arm}"] = k_out["300"]["p_two_sided"]

            fixed_elig[c][arm] = {
                "retained_banks": int(total_elig_banks),
                "total_banks": 1200,
                "retained_starts": int(n_es),
                "total_starts": 400,
                "by_K": k_out,
            }

    p_adj = holm_adjust(principal_pvals)
    for key, padj in p_adj.items():
        c, arm = key.split(":")
        fixed_elig[c][arm]["by_K"]["300"]["p_holm_6family"] = padj

    return {
        "elapsed_s": round(time.perf_counter() - t0, 2),
        "tie_checks": tie_stats,
        "F_P_start_identity_exact_match": pair_ok,
        "bank_metrics": cells_out,
        "changes_F_to_P_K300": changes_f_to_p,
        "fixed_eligible_A4_eq_1": fixed_elig,
    }


# =============================================================================
# R3: P1 §6.2 Direct Paired DINO-WM vs Le-WM Interaction I
# =============================================================================
def run_r3() -> dict:
    t0 = time.perf_counter()
    dino_f_rows = [r for r in load(spec.E1_ROOT, "p4") if r["task"] == "pusht"]
    dino_m_rows = [r for r in load(spec.E1_ROOT, "gpk") if r["task"] == "pusht"]
    lewm_f_rows = [r for r in load(RESULTS / "p1r1-outline-goalprop", "p4") if r["task"] == "pusht" and r.get("goal_source") == "render"]
    lewm_m_rows = [r for r in load(RESULTS / "p1r1-outline-goalprop", "gpk") if r["task"] == "pusht"]

    def to_arrs(rows):
        tab, starts = table(rows)
        arms = sorted(tab)
        order = starts[(arms[0], "pusht")]
        for arm in arms:
            if starts[(arm, "pusht")] != order:
                raise RuntimeError("start order mismatch in R3")
        # Also return episode_id/start_step identity check
        id_map = {}
        for r in rows:
            id_map.setdefault(r["eval_index"], (r.get("episode_id"), r.get("start_step"), r.get("outline"), r.get("goal_source")))
        return {arm: tab[arm]["pusht"].mean(axis=1) * 100.0 for arm in arms}, order, id_map

    df, of1, id_df = to_arrs(dino_f_rows)
    dm, om1, id_dm = to_arrs(dino_m_rows)
    lf, of2, id_lf = to_arrs(lewm_f_rows)
    lm, om2, id_lm = to_arrs(lewm_m_rows)
    assert of1 == om1 == of2 == om2 and len(of1) == 400
    f_ep_match = all(id_df[i][:2] == id_lf[i][:2] for i in of1)
    m_ep_match = all(id_dm[i][:2] == id_lm[i][:2] for i in of1)

    rng = np.random.default_rng(BOOT_SEED)
    interactions = {}
    pvals = {}
    for cname, (x, y) in CONTRASTS.items():
        d_dino = (dm[x] - dm[y]) - (df[x] - df[y])
        d_lewm = (lm[x] - lm[y]) - (lf[x] - lf[y])
        inter = d_dino - d_lewm
        res = summarize_ext(inter.mean(), draws_paired(inter, rng))
        res["dino_F"] = float((df[x] - df[y]).mean())
        res["dino_M16"] = float((dm[x] - dm[y]).mean())
        res["dino_change"] = float(d_dino.mean())
        res["lewm_F"] = float((lf[x] - lf[y]).mean())
        res["lewm_M16"] = float((lm[x] - lm[y]).mean())
        res["lewm_change"] = float(d_lewm.mean())
        interactions[cname] = res
        pvals[cname] = res["p_two_sided"]
    padj = holm_adjust(pvals)
    for cname in interactions:
        interactions[cname]["p_holm_4family"] = padj[cname]

    arm_interactions = {}
    for arm in ("plain_cem", "vp_k1", "vp_k300", "gauss_k300", "gauss_tuned_k300"):
        dd = dm[arm] - df[arm]
        dl = lm[arm] - lf[arm]
        inter = dd - dl
        res = summarize_ext(inter.mean(), draws_paired(inter, rng))
        res["dino_F"] = float(df[arm].mean())
        res["dino_M16"] = float(dm[arm].mean())
        res["dino_change"] = float(dd.mean())
        res["lewm_F"] = float(lf[arm].mean())
        res["lewm_M16"] = float(lm[arm].mean())
        res["lewm_change"] = float(dl.mean())
        arm_interactions[arm] = res

    return {
        "elapsed_s": round(time.perf_counter() - t0, 2),
        "starts": 400,
        "F_episode_identity_match": f_ep_match,
        "M16_episode_identity_match": m_ep_match,
        "contrast_interactions_DINO_minus_LeWM": interactions,
        "arm_change_interactions_DINO_minus_LeWM": arm_interactions,
    }


# =============================================================================
# R4: P1 §6.3 Crossed Instance x Start Sensitivity Bootstrap
# =============================================================================
def run_r4() -> dict:
    t0 = time.perf_counter()
    B_SENS = 50_000  # crossed rectangular submatrix bootstrap
    rng = np.random.default_rng(BOOT_SEED + 63)

    def load_mat(rows: list[dict], task: str) -> dict[str, np.ndarray]:
        # returns arm -> (N_starts, 3) array in 0..100
        tab, starts = table(rows)
        arms = sorted(tab)
        order = starts[(arms[0], task)]
        for a in arms:
            if starts[(a, task)] != order or tab[a][task].shape[1] != 3:
                raise RuntimeError(f"R4 shape/order mismatch for {a}/{task}")
        return {a: tab[a][task].astype(np.float64) * 100.0 for a in arms}

    def crossed_single(D: np.ndarray) -> dict:
        # D is (N_starts, 3) paired difference matrix
        n_s, n_i = D.shape
        per_inst = [float(D[:, j].mean()) for j in range(n_i)]
        point = float(D.mean())
        draws = np.empty(B_SENS)
        for st in range(0, B_SENS, 5_000):
            m = min(5_000, B_SENS - st)
            s_idx = rng.integers(0, n_s, size=(m, n_s))
            i_idx = rng.integers(0, n_i, size=(m, n_i))
            # Rectangular submatrix mean: D[s_idx[:, :, None], i_idx[:, None, :]]
            # Equivalent faster algebraic form: mean over s_idx of (mean over i_idx of columns)
            # First average per start across sampled instance weights!
            counts = np.zeros((m, n_i), dtype=np.float64)
            for j in range(n_i):
                counts[:, j] = (i_idx == j).sum(axis=1) / float(n_i)
            # Per-instance sampled start means: shape (m, n_i)
            col_means = np.empty((m, n_i), dtype=np.float64)
            for j in range(n_i):
                col_means[:, j] = D[:, j][s_idx].mean(axis=1)
            draws[st:st+m] = (col_means * counts).sum(axis=1)
        return {
            "point_pp": point,
            "per_instance_pp": {str(spec.SEEDS[j]): per_inst[j] for j in range(n_i)},
            "crossed_ci95": [float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5))],
            "crossed_ci90": [float(np.percentile(draws, 5.0)), float(np.percentile(draws, 95.0))],
        }

    # 1) Confirmation cohort (corrected PushT + native Reacher + native Cube), equal-task
    pusht_c = load_mat([r for r in load(RESULTS / "p1r1-outline", "p4") if r["task"] == "pusht"], "pusht")
    reach_c = load_mat([r for r in load(RESULTS / "p1r1", "p4") if r["task"] == "reacher"], "reacher")
    cube_c = load_mat([r for r in load(RESULTS / "p1r1", "p4") if r["task"] == "cube"], "cube")

    confirm_crossed = {}
    for label, x, y in [
        ("H1 vp_k300 - gauss_k300", "vp_k300", "gauss_k300"),
        ("H2 vp_k300 - gauss_tuned_k300", "vp_k300", "gauss_tuned_k300"),
        ("H3 vp_k300 - gmm_k300", "vp_k300", "gmm_k300"),
        ("H4 vp_k300 - vp_k1", "vp_k300", "vp_k1"),
        ("Sharpening gauss_tuned - gauss_k300", "gauss_tuned_k300", "gauss_k300"),
    ]:
        Ds = [pusht_c[x] - pusht_c[y], reach_c[x] - reach_c[y], cube_c[x] - cube_c[y]]
        per_inst = [float(np.mean([D[:, j].mean() for D in Ds])) for j in range(3)]
        point = float(np.mean(per_inst))
        draws = np.empty(B_SENS)
        for st in range(0, B_SENS, 5_000):
            m = min(5_000, B_SENS - st)
            i_idx = rng.integers(0, 3, size=(m, 3))
            counts = np.stack([(i_idx == j).sum(axis=1) / 3.0 for j in range(3)], axis=1)
            acc = np.zeros(m)
            for D in Ds:
                s_idx = rng.integers(0, len(D), size=(m, len(D)))
                cm = np.stack([D[:, j][s_idx].mean(axis=1) for j in range(3)], axis=1)
                acc += (cm * counts).sum(axis=1)
            draws[st:st+m] = acc / 3.0
        confirm_crossed[label] = {
            "point_pp": point,
            "per_instance_pp": {str(spec.SEEDS[j]): per_inst[j] for j in range(3)},
            "crossed_ci95": [float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5))],
        }

    # 2) E11 pooled unfamiliar PushT (preserving shared starts across M16/M24/P20 AND crossed instances!)
    roots = {"main": spec.E11_ROOT, "fd": spec.E11_FD_ROOT}
    mats = {}
    skeys = {}
    for c in UNFAMILIAR:
        new, base = cell_rows(c, RESULTS, roots)
        all_r = new + base
        mats[c] = load_mat(all_r, "pusht")
        by_idx = {}
        for r in all_r:
            by_idx.setdefault(r["eval_index"], r)
        skeys[c] = [
            ("ep_step", int(by_idx[ei]["episode_id"]), int(by_idx[ei]["start_step"]))
            if by_idx[ei].get("episode_id") is not None else (c, int(ei))
            for ei in sorted(by_idx)
        ]
    sh_cells = ["pusht_M16", "pusht_M24", "pusht_P20"]
    in_cells = ["pusht_U", "pusht_StackT", "pusht_Antigoal"]
    sh_keys = sorted(set(skeys["pusht_M16"]))
    perm = {c: np.array([{k: i for i, k in enumerate(skeys[c])}[k] for k in sh_keys]) for c in sh_cells}

    e11_crossed = {}
    for label, x, y in [
        ("A1 vp_k300 - gmm_k300", "vp_k300", "gmm_k300"),
        ("A2 vp_k300 - gmm_cal_k300", "vp_k300", "gmm_cal_k300"),
        ("B1 gmm_cal_k300 - gmm_k300", "gmm_cal_k300", "gmm_k300"),
        ("B2 vp_k300 - vp_w100_k300", "vp_k300", "vp_w100_k300"),
        ("Posthoc vp_k300 - gauss_k300", "vp_k300", "gauss_k300"),
        ("Sharpening gauss_tuned - gauss_k300", "gauss_tuned_k300", "gauss_k300"),
    ]:
        sh_D = [mats[c][x][perm[c]] - mats[c][y][perm[c]] for c in sh_cells]
        in_D = [mats[c][x] - mats[c][y] for c in in_cells]
        all_D = sh_D + in_D
        per_inst = [float(np.mean([D[:, j].mean() for D in all_D])) for j in range(3)]
        point = float(np.mean(per_inst))
        draws = np.empty(B_SENS)
        for st in range(0, B_SENS, 5_000):
            m = min(5_000, B_SENS - st)
            i_idx = rng.integers(0, 3, size=(m, 3))
            counts = np.stack([(i_idx == j).sum(axis=1) / 3.0 for j in range(3)], axis=1)
            s_sh = rng.integers(0, len(sh_keys), size=(m, len(sh_keys)))
            acc = np.zeros(m)
            for D in sh_D:
                cm = np.stack([D[:, j][s_sh].mean(axis=1) for j in range(3)], axis=1)
                acc += (cm * counts).sum(axis=1)
            for D in in_D:
                s_in = rng.integers(0, len(D), size=(m, len(D)))
                cm = np.stack([D[:, j][s_in].mean(axis=1) for j in range(3)], axis=1)
                acc += (cm * counts).sum(axis=1)
            draws[st:st+m] = acc / 6.0
        e11_crossed[label] = {
            "point_pp": point,
            "per_instance_pp": {str(spec.SEEDS[j]): per_inst[j] for j in range(3)},
            "crossed_ci95": [float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5))],
            "crossed_ci90": [float(np.percentile(draws, 5.0)), float(np.percentile(draws, 95.0))],
        }

    # 3) PushT F -> M16 controller step (corrected renders)
    pf = load_mat([r for r in load(RESULTS / "p1r1-outline-goalprop", "p4") if r["task"] == "pusht" and r.get("goal_source") == "render"], "pusht")
    pm = load_mat([r for r in load(RESULTS / "p1r1-outline-goalprop", "gpk") if r["task"] == "pusht"], "pusht")
    pusht_step_crossed = {}
    for cname, (x, y) in CONTRASTS.items():
        D = (pm[x] - pm[y]) - (pf[x] - pf[y])
        pusht_step_crossed[cname] = crossed_single(D)

    # 4) Cube F_r -> P controller step
    cf = load_mat([r for r in load(RESULTS / "p1r1-e3a", "p4") if r["task"] == "cube"], "cube")
    cp = load_mat([r for r in load(RESULTS / "p1r1-e3a", "gpc") if r["task"] == "cube"], "cube")
    cube_step_crossed = {}
    for cname, (x, y) in CONTRASTS.items():
        D = (cp[x] - cp[y]) - (cf[x] - cf[y])
        cube_step_crossed[cname] = crossed_single(D)

    return {
        "elapsed_s": round(time.perf_counter() - t0, 2),
        "draws": B_SENS,
        "confirm_equal_task_corrected": confirm_crossed,
        "e11_pooled_unfamiliar_pusht_shared_starts": e11_crossed,
        "pusht_F_to_M16_corrected": pusht_step_crossed,
        "cube_Fr_to_P": cube_step_crossed,
    }


# =============================================================================
# R5: P1 §6.4 Corrected-Renderer Geometry & Goal-Coverage Controls
# =============================================================================
def run_r5() -> dict:
    t0 = time.perf_counter()
    # 5a) Block displacement & combined distance on corrected-renderer F and M16
    build = json.loads((spec.GOALPROP_ROOT / "BUILD.json").read_text())
    k = build["goal_step_k"]
    f_rows = [r for r in load(RESULTS / "p1r1-outline-goalprop", "p4") if r["task"] == "pusht" and r.get("goal_source") == "render"]
    m_rows = [r for r in load(RESULTS / "p1r1-outline-goalprop", "gpk") if r["task"] == "pusht"]
    ftab, fstarts = table(f_rows)
    mtab, mstarts = table(m_rows)
    p4_rows = cohorts.read("p4", "pusht")
    assert fstarts[("vp_k300", "pusht")] == mstarts[("vp_k300", "pusht")] == [r["eval_index"] for r in p4_rows]
    f_arms = {a: ftab[a]["pusht"].mean(axis=1) * 100.0 for a in ftab}
    m_arms = {a: mtab[a]["pusht"].mean(axis=1) * 100.0 for a in mtab}

    with h5py.File(spec.STABLEWM / spec.e11_task("pusht")["dataset_file"], "r") as h5:
        g = h5["data"] if "data" in h5 and hasattr(h5["data"], "keys") else h5
        state = np.asarray(g["state"][()], dtype=np.float64)
        ep_offset = np.asarray(h5["ep_offset"][()])
        ep_len = np.asarray(h5["ep_len"][()])

    s0 = state[[r["source_global_row"] for r in p4_rows]]
    sg_f = state[[r["goal_global_row"] for r in p4_rows]]
    f_bdisp = np.linalg.norm(sg_f[:, 2:4] - s0[:, 2:4], axis=1)
    f_pdisp = np.linalg.norm(sg_f[:, 0:2] - s0[:, 0:2], axis=1)
    f_comb = np.linalg.norm(sg_f[:, 0:4] - s0[:, 0:4], axis=1)

    m_bdisp, m_pdisp, m_comb = [], [], []
    for r in cohorts.read("gpk", "pusht"):
        with np.load(spec.GOALPROP_ROOT / "references" / r["file"], allow_pickle=False) as z:
            s = z["states"]
            m_bdisp.append(float(np.linalg.norm(s[k, 2:4] - s[0, 2:4])))
            m_pdisp.append(float(np.linalg.norm(s[k, 0:2] - s[0, 0:2])))
            m_comb.append(float(np.linalg.norm(s[k, 0:4] - s[0, 0:4])))
    m_bdisp = np.asarray(m_bdisp); m_pdisp = np.asarray(m_pdisp); m_comb = np.asarray(m_comb)

    def geom_stats(a):
        return {
            "median": float(np.median(a)),
            "iqr": [float(np.percentile(a, 25)), float(np.percentile(a, 75))],
            "mean": float(np.mean(a)),
        }

    rng = np.random.default_rng(2026102103)
    val_f = {n: f_arms[x] - f_arms[y] for n, (x, y) in CONTRASTS.items()}
    val_m = {n: m_arms[x] - m_arms[y] for n, (x, y) in CONTRASTS.items()}

    subsets = {}
    for label, cap in (("Mk_block_le_F_median", float(np.median(f_bdisp))),
                       ("Mk_block_le_F_p75", float(np.percentile(f_bdisp, 75)))):
        mask = m_bdisp <= cap
        sub = {
            "cap_units": cap,
            "starts": int(mask.sum()),
            "geometry_F": {"block_disp": geom_stats(f_bdisp[mask]), "pusher_disp": geom_stats(f_pdisp[mask]), "combined_4d": geom_stats(f_comb[mask])},
            "geometry_M16": {"block_disp": geom_stats(m_bdisp[mask]), "pusher_disp": geom_stats(m_pdisp[mask]), "combined_4d": geom_stats(m_comb[mask])},
            "contrasts": {},
        }
        for n in CONTRASTS:
            d = val_m[n][mask] - val_f[n][mask]
            sub["contrasts"][n] = {
                "F": float(val_f[n][mask].mean()),
                "M16": float(val_m[n][mask].mean()),
                "change": summarize_ext(d.mean(), draws_paired(d, rng)),
            }
        subsets[label] = sub

    # F terciles on corrected renders
    edges = np.percentile(f_bdisp, [100 / 3, 200 / 3])
    terciles = {}
    for i, (lo, hi) in enumerate(((-np.inf, edges[0]), (edges[0], edges[1]), (edges[1], np.inf)), 1):
        mask = (f_bdisp > lo) & (f_bdisp <= hi)
        terciles[str(i)] = {
            "starts": int(mask.sum()),
            "F_block_disp": geom_stats(f_bdisp[mask]),
            "contrasts": {n: summarize_ext(val_f[n][mask].mean(), draws_paired(val_f[n][mask], rng)) for n in CONTRASTS},
        }

    # 5b) Goal coverage split on CORRECTED-RENDERER PushT U (results/p1r1-outline-ood + p1r1-e11)
    # Build exact coverage mask using training P1 frames
    part_path = spec.REMOTE / "manifests/partitions/pusht-v1/episodes-seed-20260728.tsv"
    with part_path.open() as f:
        train_eps = [int(r["episode_id"]) for r in csv.DictReader(f, delimiter="\t") if r["partition"] == "P1"]
    train_idx = np.concatenate([np.arange(ep_offset[e], ep_offset[e] + ep_len[e]) for e in train_eps])
    train_states = state[train_idx]
    tree = cKDTree(train_states[:, :4])
    TWO_PI = 2 * np.pi
    unfam_states = []
    for r in cohorts.read("indep", "pusht"):
        with np.load(spec.indep_collection("pusht") / r["file"], allow_pickle=False) as z:
            unfam_states.append(z["states"][spec.INDEP_GOAL_STEP].copy())
    unfam_states = np.asarray(unfam_states)
    counts = []
    for g0 in unfam_states:
        idx = tree.query_ball_point(g0[:4], r=20.0 - 1e-9)
        da = np.abs(train_states[idx, 4] - g0[4])
        counts.append(int(np.sum(np.minimum(da, TWO_PI - da) < np.pi / 9)))
    cov_mask = np.asarray(counts) > 0

    u_rows = load(RESULTS / "p1r1-outline-ood", "indep") + [r for r in load(spec.E11_ROOT, "indep") if r["task"] == "pusht"]
    utab, ustarts = table(u_rows)
    assert ustarts[("vp_k300", "pusht")] == list(range(len(cov_mask)))
    u_arms = {a: utab[a]["pusht"].mean(axis=1) * 100.0 for a in utab}
    cov_pairs = [
        ("O1 vp_k300 - plain_cem", "vp_k300", "plain_cem"),
        ("O2 vp_k300 - vp_k1", "vp_k300", "vp_k1"),
        ("O4 vp_k300 - gauss_tuned_k300", "vp_k300", "gauss_tuned_k300"),
        ("S gauss_tuned_k300 - gauss_k300", "gauss_tuned_k300", "gauss_k300"),
        ("vp_k300 - gauss_k300", "vp_k300", "gauss_k300"),
        ("vp_k300 - gmm_k300", "vp_k300", "gmm_k300"),
        ("gmm_cal_k300 - gmm_k300", "gmm_cal_k300", "gmm_k300"),
    ]
    cov_out = {"covered_starts": int(cov_mask.sum()), "uncovered_starts": int((~cov_mask).sum()),
               "covered": {}, "uncovered": {}, "interaction_covered_minus_uncovered": {}}
    for cname, x, y in cov_pairs:
        dc = (u_arms[x] - u_arms[y])[cov_mask]
        du = (u_arms[x] - u_arms[y])[~cov_mask]
        b_c = draws_paired(dc, rng)
        b_u = draws_paired(du, rng)
        cov_out["covered"][cname] = summarize_ext(dc.mean(), b_c)
        cov_out["uncovered"][cname] = summarize_ext(du.mean(), b_u)
        cov_out["interaction_covered_minus_uncovered"][cname] = summarize_ext(float(dc.mean() - du.mean()), b_c - b_u)

    return {
        "elapsed_s": round(time.perf_counter() - t0, 2),
        "full_400_geometry": {
            "F": {"block_disp": geom_stats(f_bdisp), "pusher_disp": geom_stats(f_pdisp), "combined_4d": geom_stats(f_comb)},
            "M16": {"block_disp": geom_stats(m_bdisp), "pusher_disp": geom_stats(m_pdisp), "combined_4d": geom_stats(m_comb)},
        },
        "block_displacement_subsets_corrected": subsets,
        "F_terciles_corrected": terciles,
        "pusht_U_goal_coverage_corrected": cov_out,
    }


# =============================================================================
# R6: P1 §6.5-6.6 E7 CIs, Table 14 Holm p-values, Cube t=0 subset, Latency audit
# =============================================================================
def run_r6() -> dict:
    t0 = time.perf_counter()
    rng = np.random.default_rng(BOOT_SEED)

    # 6a) E7 paired 95% CIs for EVERY row of Table 5 (PushT F, PushT U, 3-task F)
    e7_f = load(spec.E7_ROOT, "p4")
    e7_u = load(spec.E7_ROOT, "indep")
    tab_f, st_f = table(e7_f)
    tab_u, st_u = table(e7_u)
    e7_rows = [
        ("vp_cem", "vp_k300"),
        ("vp_cem_bf", "vp_k300"),
        ("vp_cem_ba", "vp_k300"),
        ("gauss_tuned_cem", "gauss_tuned_k300"),
        ("gauss_tuned_cem_bf", "gauss_tuned_k300"),
        ("gauss_tuned_cem_ba", "gauss_tuned_k300"),
        ("gmm_cem_bf", "gmm_k300"),
        ("gmm_cem_ba", "gmm_k300"),
    ]
    e7_cis = {}
    for x, y in e7_rows:
        df_p = (tab_f[x]["pusht"].mean(axis=1) - tab_f[y]["pusht"].mean(axis=1)) * 100.0
        du_p = (tab_u[x]["pusht"].mean(axis=1) - tab_u[y]["pusht"].mean(axis=1)) * 100.0
        # 3-task equal-task F
        ds = [(tab_f[x][t].mean(axis=1) - tab_f[y][t].mean(axis=1)) * 100.0 for t in spec.TASKS]
        pt_eq = float(np.mean([d.mean() for d in ds]))
        dr_eq = np.empty(BOOTSTRAP)
        for s in range(0, BOOTSTRAP, 10_000):
            n = min(10_000, BOOTSTRAP - s)
            acc = np.zeros(n)
            for d in ds:
                acc += d[rng.integers(0, len(d), size=(n, len(d)))].mean(axis=1)
            dr_eq[s:s + n] = acc / 3.0
        e7_cis[f"{x} - {y}"] = {
            "pusht_F": summarize_ext(df_p.mean(), draws_paired(df_p, rng)),
            "pusht_U": summarize_ext(du_p.mean(), draws_paired(du_p, rng)),
            "equal_task_F": summarize_ext(pt_eq, dr_eq),
            "reacher_F": summarize_ext(ds[1].mean(), draws_paired(ds[1], rng)),
            "cube_F": summarize_ext(ds[2].mean(), draws_paired(ds[2], rng)),
        }

    # 6b) Table 14 (vp_k300 - gauss_k300) exact raw + Holm p-values (6-set unfamiliar PushT family & 13-cell family)
    t14_specs = [
        ("LeWM_PushT_F", [r for r in load(RESULTS / "p1r1-outline-goalprop", "p4") if r["task"] == "pusht" and r.get("goal_source") == "render"], "pusht"),
        ("LeWM_PushT_M16", [r for r in load(RESULTS / "p1r1-outline-goalprop", "gpk") if r["task"] == "pusht"], "pusht"),
        ("LeWM_PushT_M24", [r for r in load(RESULTS / "p1r1-outline-goalprop", "gp24") if r["task"] == "pusht"], "pusht"),
        ("LeWM_PushT_U", [r for r in load(RESULTS / "p1r1-outline-ood", "indep") if r["task"] == "pusht"], "pusht"),
        ("LeWM_PushT_P20", [r for r in load(RESULTS / "p1r1-goalprop-push", "gpp") if r["task"] == "pusht"], "pusht"),
        ("LeWM_PushT_StackT", [r for r in load(spec.E10_ROOT, "agst") if r["task"] == "pusht"], "pusht"),
        ("LeWM_PushT_Antigoal", [r for r in load(spec.E10_ROOT, "agag") if r["task"] == "pusht"], "pusht"),
        ("DINO_PushT_F", [r for r in load(spec.E1_ROOT, "p4") if r["task"] == "pusht"], "pusht"),
        ("DINO_PushT_M16", [r for r in load(spec.E1_ROOT, "gpk") if r["task"] == "pusht"], "pusht"),
        ("LeWM_Cube_Fr", [r for r in load(spec.E3A_ROOT, "p4") if r["task"] == "cube"], "cube"),
        ("LeWM_Cube_P", [r for r in load(spec.E3A_ROOT, "gpc") if r["task"] == "cube"], "cube"),
        ("LeWM_Cube_A", [r for r in load(spec.CUBEARM_ROOT, "gca") if r["task"] == "cube"], "cube"),
        ("LeWM_Cube_Diagonal", [r for r in load(spec.E10_ROOT, "agcd") if r["task"] == "cube"], "cube"),
    ]
    t14 = {}
    for label, rows, task in t14_specs:
        tb, _ = table(rows)
        u = tb["gauss_k300"][task].mean(axis=1) * 100.0
        v = tb["vp_k300"][task].mean(axis=1) * 100.0
        d = v - u
        res = summarize_ext(d.mean(), draws_paired(d, rng))
        res["untuned_pct"] = float(u.mean())
        res["diffusion_pct"] = float(v.mean())
        t14[label] = res
    unfam6 = ["LeWM_PushT_M16", "LeWM_PushT_M24", "LeWM_PushT_U", "LeWM_PushT_P20", "LeWM_PushT_StackT", "LeWM_PushT_Antigoal"]
    h6 = holm_adjust({k: t14[k]["p_two_sided"] for k in unfam6})
    h13 = holm_adjust({k: t14[k]["p_two_sided"] for k in t14})
    for k in t14:
        t14[k]["p_holm_13cell"] = h13[k]
        if k in h6:
            t14[k]["p_holm_6unfam_pusht"] = h6[k]

    # 6c) Cube t=0 unsatisfied subset on confirmation cohort + equal-task recomputation
    p_rows = [r for r in load(RESULTS / "p1r1-outline", "p4") if r["task"] == "pusht"]
    r_rows = [r for r in load(RESULTS / "p1r1", "p4") if r["task"] == "reacher"]
    c_rows = [r for r in load(RESULTS / "p1r1", "p4") if r["task"] == "cube"]
    # Extract initial_predicate per eval_index on Cube
    cube_init = {}
    for r in c_rows:
        ei = r["eval_index"]
        ip = bool(r.get("initial_predicate", False))
        if ei in cube_init and cube_init[ei] != ip:
            raise RuntimeError(f"Cube initial_predicate inconsistent for start {ei}")
        cube_init[ei] = ip
    ptab, _ = table(p_rows); rtab, _ = table(r_rows); ctab, cstarts = table(c_rows)
    c_order = cstarts[("vp_k300", "cube")]
    unsat_mask = np.array([not cube_init[i] for i in c_order], dtype=bool)
    n_sat = int((~unsat_mask).sum()); n_unsat = int(unsat_mask.sum())
    cube_subset_arms = {}
    for arm in spec.P4_ARMS:
        p_m = float(ptab[arm]["pusht"].mean() * 100.0)
        r_m = float(rtab[arm]["reacher"].mean() * 100.0)
        c_all = float(ctab[arm]["cube"].mean() * 100.0)
        c_un = float(ctab[arm]["cube"][unsat_mask].mean() * 100.0)
        cube_subset_arms[arm] = {
            "pusht_corr_pct": p_m,
            "reacher_pct": r_m,
            "cube_all_400_pct": c_all,
            "cube_unsat_pct": c_un,
            "equal_task_all_pct": (p_m + r_m + c_all) / 3.0,
            "equal_task_cube_unsat_pct": (p_m + r_m + c_un) / 3.0,
        }
    # Key equal-task contrasts on initially-unsatisfied Cube subset
    cube_unsat_contrasts = {}
    for x, y in [("vp_k300", "plain_cem"), ("gauss_tuned_k300", "plain_cem"), ("gauss_tuned_k300", "acid_cem"),
                 ("vp_k300", "gauss_k300"), ("vp_k300", "gauss_tuned_k300"), ("vp_k300", "gmm_k300"), ("vp_k300", "vp_k1")]:
        ds = [
            (ptab[x]["pusht"].mean(axis=1) - ptab[y]["pusht"].mean(axis=1)) * 100.0,
            (rtab[x]["reacher"].mean(axis=1) - rtab[y]["reacher"].mean(axis=1)) * 100.0,
            (ctab[x]["cube"][unsat_mask].mean(axis=1) - ctab[y]["cube"][unsat_mask].mean(axis=1)) * 100.0,
        ]
        pt = float(np.mean([d.mean() for d in ds]))
        dr = np.empty(BOOTSTRAP)
        for s in range(0, BOOTSTRAP, 10_000):
            n = min(10_000, BOOTSTRAP - s)
            acc = np.zeros(n)
            for d in ds:
                acc += d[rng.integers(0, len(d), size=(n, len(d)))].mean(axis=1)
            dr[s:s + n] = acc / 3.0
        cube_unsat_contrasts[f"{x} - {y}"] = summarize_ext(pt, dr)

    # 6d) Exact decision latency audit across studies (median plan_seconds per decision, separated by GPU!)
    latency = {}
    for label, rows in [
        ("confirm_pusht_corr", p_rows),
        ("confirm_reacher", r_rows),
        ("confirm_cube", c_rows),
        ("e4_prism_pusht", [r for r in load(spec.E4_ROOT, "p4") if r["task"] == "pusht"]),
        ("e4_prism_cube", [r for r in load(spec.E4_ROOT, "p4") if r["task"] == "cube"]),
        ("e7_pusht_F", [r for r in e7_f if r["task"] == "pusht"]),
        ("refine_p4_pusht_orig", [r for r in load(RESULTS / "p1r1-refine", "p4") if r["task"] == "pusht"]),
    ]:
        by_arm_gpu = defaultdict(list)
        for r in rows:
            ps = r.get("plan_seconds")
            if isinstance(ps, list) and ps:
                by_arm_gpu[(r["arm"], r.get("gpu", "unknown"))].extend(ps)
            elif isinstance(ps, (int, float)):
                by_arm_gpu[(r["arm"], r.get("gpu", "unknown"))].append(float(ps))
        latency[label] = {
            f"{arm} [{gpu}]": {"n_decisions": len(vs), "median_s": float(np.median(vs)), "p90_s": float(np.percentile(vs, 90))}
            for (arm, gpu), vs in sorted(by_arm_gpu.items())
        }

    return {
        "elapsed_s": round(time.perf_counter() - t0, 2),
        "e7_table5_cis": e7_cis,
        "table14_holm": t14,
        "cube_initial_predicate": {
            "total_starts": len(c_order),
            "satisfied_at_t0": n_sat,
            "unsatisfied_at_t0": n_unsat,
            "satisfied_fraction_pct": float(n_sat / len(c_order) * 100.0),
            "arms": cube_subset_arms,
            "equal_task_contrasts_cube_unsat": cube_unsat_contrasts,
        },
        "decision_latency_audit": latency,
    }


def main() -> None:
    all_t0 = time.perf_counter()
    res = {}
    for name, fn in [
        ("R1_e11_shared_start", run_r1),
        ("R2_e6d_bank_selection", run_r2),
        ("R3_dino_lewm_interaction", run_r3),
        ("R4_crossed_instance_sensitivity", run_r4),
        ("R5_corrected_geometry_coverage", run_r5),
        ("R6_missing_cis_table14_cube_latency", run_r6),
    ]:
        print(f"Running {name}...", flush=True)
        out = fn()
        (OUT_DIR / f"{name}.json").write_text(json.dumps(out, indent=2, sort_keys=True))
        res[name] = out
        print(f"  Done {name} in {out['elapsed_s']}s", flush=True)
    print(f"ALL P0/P1 REANALYSES COMPLETE in {time.perf_counter() - all_t0:.1f}s -> {OUT_DIR}", flush=True)


if __name__ == "__main__":
    main()
