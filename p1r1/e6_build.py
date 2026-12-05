#!/usr/bin/env python3
"""P1R1-E6 (E6 Training-Support Causal Intervention): build augmented PushT sequence caches.

Follows STAGE2-HYPOTHESES.md §E6 + Amendment 1(ii):
  - Base: frozen P1 latents + sequences (1,183,514 P1_train windows across 11,814 episodes;
    129,488 P1_val windows across 1,295 episodes kept completely untouched & identical).
  - Controller augmentation (`e6_ctrl`): from step 0 of every P1_train episode (11,814 eps,
    zero P1_val/P2/P3/P4 overlap), one 50-action rollout of the P1R1-OOD controller
    (`independent_pusht_collect.weak_action`) in the clean-initialized PushT environment with
    the corrected dataset-outline renderer (`p1r1.outline`), encoded by the frozen Le-WM encoder.
  - Data control (`e6_demo_ctrl`): all 1,810 reserved P3 demonstration episodes (224,998 frames,
    179,748 valid 25-step windows), encoded by the exact same frozen Le-WM encoder.
  - Equal-size matching (`--mode merge`): N_add = min(N_ctrl, N_p3); deterministically subsample
    the larger addition so e6_ctrl and e6_demo_ctrl add the EXACT same number of training windows
    and differ ONLY in the kind of data added (undemonstrated controller motions vs P3 demos).

Modes:
  --mode p3                          Encode all P3 demo episodes & extract 25-step windows
  --mode ctrl --shard S --n-shards 8 Generate & encode controller rollouts for shard S
  --mode merge                       Merge P1 + equal-sized ctrl / P3 into e6_ctrl & e6_demo_ctrl
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import time
import warnings
from pathlib import Path

import h5py
import numpy as np
import torch
from PIL import Image
from sklearn import preprocessing
from torchvision import tv_tensors

warnings.filterwarnings("ignore", category=UserWarning)

from p1r1 import spec

TASK = "pusht"
MACRO_HORIZON = 5
PRIMITIVE_STEPS_PER_MACRO = 5
GOAL_OFFSET = 25
ROLLOUT_ACTIONS = 50
MAX_ATTEMPTS = 10
SUBSAMPLE_SEED = 20261205


def load_lewm_and_scaler(device: torch.device):
    import evaluate_gdp_cem_e8d_closed_loop as e8d
    import gdp_cem_e11_specs as e11spec
    import stable_worldmodel as swm

    t = e11spec.TASK_SPEC[TASK]
    ds_path = spec.STABLEWM / t["dataset_file"]
    with h5py.File(ds_path, "r") as fd:
        g = fd["data"] if "data" in fd and hasattr(fd["data"], "keys") else fd
        raw_act = np.asarray(g["action"][()])
        valid_raw = raw_act[~np.isnan(raw_act).any(axis=1)]
    action_scaler = preprocessing.StandardScaler().fit(valid_raw)
    del raw_act, valid_raw

    wm = swm.policy.AutoCostModel(t["world_model_policy"], cache_dir=spec.STABLEWM)
    wm = wm.to(device).eval().requires_grad_(False)
    if hasattr(wm, "interpolate_pos_encoding"):
        wm.interpolate_pos_encoding = True
    transform = e8d.image_transform(224)
    return wm, transform, action_scaler, ds_path


@torch.inference_mode()
def encode_frames(wm, transform, frames: np.ndarray | list[np.ndarray], device: torch.device, batch_size: int = 256) -> np.ndarray:
    """Encode uint8 (N, H, W, 3) frames into (N, 192) float32 Le-WM embeddings."""
    n = len(frames)
    out = np.empty((n, 192), dtype=np.float32)
    for start in range(0, n, batch_size):
        stop = min(start + batch_size, n)
        xs = [transform(tv_tensors.Image(np.transpose(np.asarray(frames[i], dtype=np.uint8), (2, 0, 1)))) for i in range(start, stop)]
        x = torch.stack(xs, dim=0).unsqueeze(1).to(device)
        e = wm.encode({"pixels": x})["emb"][:, -1].float().cpu().numpy()
        out[start:stop] = e
    return out


def verify_encoder_and_scaler_parity(wm, transform, action_scaler, ds_path: Path, device: torch.device) -> dict:
    """Assert our encoder and action scaler reproduce frozen P1 latents.h5 and sequences.h5."""
    with h5py.File(spec.P1_LATENTS / "latents.h5", "r") as fl, \
         h5py.File(spec.P1_SEQUENCES / "sequences.h5", "r") as fs, \
         h5py.File(ds_path, "r") as fd:
        g = fd["data"] if "data" in fd and hasattr(fd["data"], "keys") else fd
        test_lat_idx = [0, 1, 25, 1000, 50000]
        ds_rows = [int(fl["row_index"][i]) for i in test_lat_idx]
        ref_lat = np.stack([np.asarray(fl["latent"][i], dtype=np.float32) for i in test_lat_idx], axis=0)
        pix = np.stack([np.asarray(g["pixels"][r], dtype=np.uint8) for r in ds_rows], axis=0)
        got_lat = encode_frames(wm, transform, pix, device, batch_size=16)
        lat_diff = float(np.max(np.abs(got_lat - ref_lat)))

        # Action parity on sequence 0
        src0 = int(fs["source_index"][0])
        gr0 = int(fl["row_index"][src0])
        raw25 = np.asarray(g["action"][gr0 : gr0 + GOAL_OFFSET])
        std25 = action_scaler.transform(raw25).astype(np.float32).reshape(MACRO_HORIZON, 10)
        ref_act = np.asarray(fs["action"][0], dtype=np.float32)
        act_diff = float(np.max(np.abs(std25 - ref_act)))

    if lat_diff > 1e-3 or act_diff > 1e-5:
        raise RuntimeError(f"Parity check failed: lat_diff={lat_diff}, act_diff={act_diff}")
    return {"latent_max_abs_diff": lat_diff, "action_max_abs_diff": act_diff}


def mode_p3(out_dir: Path) -> None:
    t0 = time.perf_counter()
    device = torch.device("cuda")
    wm, transform, action_scaler, ds_path = load_lewm_and_scaler(device)
    parity = verify_encoder_and_scaler_parity(wm, transform, action_scaler, ds_path, device)
    print("P3 parity check passed:", parity, flush=True)

    part_path = spec.REMOTE / "manifests/partitions/pusht-v1/episodes-seed-20260728.tsv"
    with part_path.open() as f:
        p3_eps = sorted(int(r["episode_id"]) for r in csv.DictReader(f, delimiter="\t") if r["partition"] == "P3")

    with h5py.File(ds_path, "r") as fd:
        g = fd["data"] if "data" in fd and hasattr(fd["data"], "keys") else fd
        ep_offset = np.asarray(fd["ep_offset"][()], dtype=np.int64)
        ep_len = np.asarray(fd["ep_len"][()], dtype=np.int64)

        total_frames = sum(int(ep_len[e]) for e in p3_eps)
        total_windows = sum(max(int(ep_len[e]) - GOAL_OFFSET, 0) for e in p3_eps)
        latents = np.empty((total_frames, 192), dtype=np.float32)
        src_idx = np.empty(total_windows, dtype=np.int64)
        dst_idx = np.empty(total_windows, dtype=np.int64)
        ep_arr = np.empty(total_windows, dtype=np.int64)
        step_arr = np.empty(total_windows, dtype=np.int64)
        act_arr = np.empty((total_windows, MACRO_HORIZON, 10), dtype=np.float32)

        f_cur = 0
        w_cur = 0
        for idx, e in enumerate(p3_eps):
            off = int(ep_offset[e])
            ln = int(ep_len[e])
            pix = np.asarray(g["pixels"][off : off + ln], dtype=np.uint8)
            raw_a = np.asarray(g["action"][off : off + ln])
            emb = encode_frames(wm, transform, pix, device, batch_size=256)
            latents[f_cur : f_cur + ln] = emb

            n_w = max(ln - GOAL_OFFSET, 0)
            if n_w > 0:
                std_a = action_scaler.transform(raw_a).astype(np.float32)
                for t in range(n_w):
                    src_idx[w_cur] = f_cur + t
                    dst_idx[w_cur] = f_cur + t + GOAL_OFFSET
                    ep_arr[w_cur] = e
                    step_arr[w_cur] = t
                    act_arr[w_cur] = std_a[t : t + GOAL_OFFSET].reshape(MACRO_HORIZON, 10)
                    w_cur += 1
            f_cur += ln
            if (idx + 1) % 300 == 0 or idx + 1 == len(p3_eps):
                print(f"  P3 encoded {idx+1}/{len(p3_eps)} eps ({f_cur}/{total_frames} frames, {w_cur} win) in {time.perf_counter()-t0:.1f}s", flush=True)

    assert f_cur == total_frames and w_cur == total_windows
    out_dir.mkdir(parents=True, exist_ok=True)
    h5_path = out_dir / "p3_windows.h5"
    tmp_path = out_dir / f".p3_windows.h5.tmp-{os.getpid()}"
    with h5py.File(tmp_path, "w") as h:
        h.create_dataset("latent", data=latents, compression="lzf")
        h.create_dataset("source_index", data=src_idx, compression="lzf")
        h.create_dataset("goal_index", data=dst_idx, compression="lzf")
        h.create_dataset("episode_idx", data=ep_arr, compression="lzf")
        h.create_dataset("step_idx", data=step_arr, compression="lzf")
        h.create_dataset("action", data=act_arr, compression="lzf")
    os.replace(tmp_path, h5_path)
    meta = {
        "mode": "p3",
        "episodes": len(p3_eps),
        "frames": int(total_frames),
        "windows": int(total_windows),
        "parity": parity,
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    (out_dir / "p3_manifest.json").write_text(json.dumps(meta, indent=2, sort_keys=True))
    print("WROTE P3:", json.dumps(meta), flush=True)


def mode_ctrl(out_dir: Path, shard: int, n_shards: int) -> None:
    import pusht_fresh_initialization as fresh
    import stable_worldmodel as swm
    from independent_pusht_collect import weak_action
    from p1r1 import outline

    t0 = time.perf_counter()
    device = torch.device("cuda")
    wm, transform, action_scaler, ds_path = load_lewm_and_scaler(device)
    parity = verify_encoder_and_scaler_parity(wm, transform, action_scaler, ds_path, device)
    print(f"Ctrl shard {shard}/{n_shards} encoder parity passed:", parity, flush=True)

    # Strictly P1_train episodes (role == 0 in frozen sequences.h5 -> zero P1_val/P2/P3/P4 overlap!)
    with h5py.File(spec.P1_SEQUENCES / "sequences.h5", "r") as fs:
        seq_ep = np.asarray(fs["episode_idx"][:], dtype=np.int64)
        seq_role = np.asarray(fs["role"][:], dtype=np.uint8)
    p1_train_eps = sorted(np.unique(seq_ep[seq_role == 0]).tolist())
    shard_eps = [e for idx, e in enumerate(p1_train_eps) if idx % n_shards == shard]
    print(f"Shard {shard}: {len(shard_eps)}/{len(p1_train_eps)} P1_train episodes", flush=True)

    with h5py.File(ds_path, "r") as fd:
        g = fd["data"] if "data" in fd and hasattr(fd["data"], "keys") else fd
        ep_offset = np.asarray(fd["ep_offset"][()], dtype=np.int64)
        start_states = {e: np.asarray(g["state"][int(ep_offset[e])], dtype=np.float64) for e in shard_eps}

    outline.register()
    world = swm.World(
        env_name=outline.ENV_ID,
        num_envs=1,
        image_shape=(224, 224),
        max_episode_steps=100,
        verbose=0,
        correct_velocity_space=True,
    )
    native = world.envs.unwrapped.envs[0].unwrapped

    # Storage buffers
    max_frames = len(shard_eps) * (ROLLOUT_ACTIONS + 1)
    win_per_ep = ROLLOUT_ACTIONS + 1 - GOAL_OFFSET  # 26
    max_wins = len(shard_eps) * win_per_ep
    latents = np.empty((max_frames, 192), dtype=np.float32)
    src_idx = np.empty(max_wins, dtype=np.int64)
    dst_idx = np.empty(max_wins, dtype=np.int64)
    ep_arr = np.empty(max_wins, dtype=np.int64)
    step_arr = np.empty(max_wins, dtype=np.int64)
    act_arr = np.empty((max_wins, MACRO_HORIZON, 10), dtype=np.float32)

    f_cur = 0
    w_cur = 0
    valid_eps = 0
    failed_eps = 0
    attempts_used = 0
    resize_checked = False
    resize_needed = None
    render_parity_max_diff = -1

    try:
        batch_frames = []
        batch_meta = []  # (ep_id, actions_50)

        def flush_batch():
            nonlocal f_cur, w_cur, valid_eps
            if not batch_frames:
                return
            all_fr = np.concatenate(batch_frames, axis=0)  # (B*51, 224, 224, 3)
            embs = encode_frames(wm, transform, all_fr, device, batch_size=256)
            pos = 0
            for ep_id, raw_a50 in batch_meta:
                n_fr = ROLLOUT_ACTIONS + 1
                latents[f_cur : f_cur + n_fr] = embs[pos : pos + n_fr]
                std_a = action_scaler.transform(raw_a50).astype(np.float32)
                for t in range(win_per_ep):
                    src_idx[w_cur] = f_cur + t
                    dst_idx[w_cur] = f_cur + t + GOAL_OFFSET
                    ep_arr[w_cur] = ep_id
                    step_arr[w_cur] = t
                    act_arr[w_cur] = std_a[t : t + GOAL_OFFSET].reshape(MACRO_HORIZON, 10)
                    w_cur += 1
                f_cur += n_fr
                pos += n_fr
                valid_eps += 1
            batch_frames.clear()
            batch_meta.clear()

        for idx, e in enumerate(shard_eps):
            st = start_states[e]
            rec = {"state": st, "goal_state": st.copy(), "proprio": st[[0, 1, 5, 6]]}
            ok = False
            for attempt in range(MAX_ATTEMPTS):
                seed = spec.derived(f"p1r1-ext-e6|ctrl|{e}|{attempt}")
                fresh.reset_world(world, [rec], seed=int(seed))
                if not resize_checked:
                    w_pix = np.asarray(world.infos["pixels"][0, 0], dtype=np.uint8)
                    n_pix = np.asarray(native.render(), dtype=np.uint8)
                    if n_pix.shape != w_pix.shape:
                        resize_needed = (w_pix.shape[1], w_pix.shape[0])
                        n_pix_r = np.asarray(Image.fromarray(n_pix).resize(resize_needed))
                    else:
                        n_pix_r = n_pix
                    render_parity_max_diff = int(np.abs(n_pix_r.astype(np.int16) - w_pix.astype(np.int16)).max())
                    if render_parity_max_diff != 0:
                        raise RuntimeError(f"Corrected render parity mismatch: {render_parity_max_diff}")
                    resize_checked = True

                rng = np.random.default_rng(int(seed))
                s0 = np.asarray(native._get_obs(), dtype=np.float64).copy()
                fr0 = np.asarray(native.render(), dtype=np.uint8)
                if resize_needed is not None:
                    fr0 = np.asarray(Image.fromarray(fr0).resize(resize_needed))
                frames = [fr0]
                actions = []
                cur_s = s0
                bad = False
                for _t in range(ROLLOUT_ACTIONS):
                    a = np.asarray(weak_action(cur_s, rng), dtype=np.float32)
                    native.step(a)
                    cur_s = np.asarray(native._get_obs(), dtype=np.float64).copy()
                    if (not np.isfinite(cur_s).all()) or np.any(cur_s[:4] < 0) or np.any(cur_s[:4] > 512):
                        bad = True
                        break
                    fr = np.asarray(native.render(), dtype=np.uint8)
                    if resize_needed is not None:
                        fr = np.asarray(Image.fromarray(fr).resize(resize_needed))
                    frames.append(fr)
                    actions.append(a)
                if not bad:
                    attempts_used += attempt
                    batch_frames.append(np.stack(frames, axis=0))
                    batch_meta.append((e, np.stack(actions, axis=0)))
                    ok = True
                    break
            if not ok:
                failed_eps += 1
            if len(batch_frames) >= 16:
                flush_batch()
            if (idx + 1) % 250 == 0 or idx + 1 == len(shard_eps):
                flush_batch()
                print(
                    f"  Ctrl shard {shard}: {idx+1}/{len(shard_eps)} eps (valid={valid_eps}, fail={failed_eps}, wins={w_cur}) in {time.perf_counter()-t0:.1f}s",
                    flush=True,
                )
        flush_batch()
    finally:
        world.close()

    out_dir.mkdir(parents=True, exist_ok=True)
    h5_path = out_dir / f"ctrl_shard_{shard}.h5"
    tmp_path = out_dir / f".ctrl_shard_{shard}.h5.tmp-{os.getpid()}"
    with h5py.File(tmp_path, "w") as h:
        h.create_dataset("latent", data=latents[:f_cur], compression="lzf")
        h.create_dataset("source_index", data=src_idx[:w_cur], compression="lzf")
        h.create_dataset("goal_index", data=dst_idx[:w_cur], compression="lzf")
        h.create_dataset("episode_idx", data=ep_arr[:w_cur], compression="lzf")
        h.create_dataset("step_idx", data=step_arr[:w_cur], compression="lzf")
        h.create_dataset("action", data=act_arr[:w_cur], compression="lzf")
    os.replace(tmp_path, h5_path)
    meta = {
        "mode": "ctrl",
        "shard": shard,
        "n_shards": n_shards,
        "episodes_assigned": len(shard_eps),
        "valid_episodes": int(valid_eps),
        "failed_episodes": int(failed_eps),
        "rejected_attempts": int(attempts_used),
        "frames": int(f_cur),
        "windows": int(w_cur),
        "parity": parity,
        "render_parity_max_diff": int(render_parity_max_diff),
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    (out_dir / f"ctrl_shard_{shard}.json").write_text(json.dumps(meta, indent=2, sort_keys=True))
    print(f"WROTE CTRL SHARD {shard}:", json.dumps(meta), flush=True)


def write_merged_variant(
    out_h5: Path,
    p1_lat: np.ndarray,
    p1_src: np.ndarray,
    p1_dst: np.ndarray,
    p1_ep: np.ndarray,
    p1_step: np.ndarray,
    p1_role: np.ndarray,
    p1_act: np.ndarray,
    add_lat: np.ndarray,
    add_src: np.ndarray,
    add_dst: np.ndarray,
    add_ep: np.ndarray,
    add_step: np.ndarray,
    add_act: np.ndarray,
    keep_idx: np.ndarray,
) -> dict:
    """Create one complete self-contained E6 training HDF5 with untouched P1_val rows."""
    lat_offset = len(p1_lat)
    all_lat = np.concatenate([p1_lat, add_lat], axis=0)
    a_src = add_src[keep_idx] + lat_offset
    a_dst = add_dst[keep_idx] + lat_offset
    a_ep = add_ep[keep_idx]
    a_step = add_step[keep_idx]
    a_act = add_act[keep_idx]
    a_role = np.zeros(len(keep_idx), dtype=np.uint8)  # role 0 = train!

    # Keep original P1 rows at exact original indices 0..len(p1_role)-1 so validation_rows indices are UNCHANGED!
    src = np.concatenate([p1_src, a_src], axis=0)
    dst = np.concatenate([p1_dst, a_dst], axis=0)
    ep = np.concatenate([p1_ep, a_ep], axis=0)
    step = np.concatenate([p1_step, a_step], axis=0)
    role = np.concatenate([p1_role, a_role], axis=0)
    act = np.concatenate([p1_act, a_act], axis=0)

    train_mask = role == 0
    val_mask = role == 1
    # Compute latent_mean, latent_std strictly on unique training latent indices used by train windows
    tr_lat_ids = np.unique(np.concatenate([src[train_mask], dst[train_mask]]))
    tr_lats = all_lat[tr_lat_ids].astype(np.float64)
    latent_mean = tr_lats.mean(axis=0).astype(np.float32)
    latent_std = np.sqrt(np.maximum(tr_lats.var(axis=0), 1e-12)).astype(np.float32)
    del tr_lats, tr_lat_ids

    tr_acts = act[train_mask].reshape(-1, 2)
    robust_low = np.quantile(tr_acts, 0.001, axis=0).astype(np.float32)
    robust_high = np.quantile(tr_acts, 0.999, axis=0).astype(np.float32)
    del tr_acts

    tmp = out_h5.with_name(f".{out_h5.name}.tmp-{os.getpid()}")
    with h5py.File(tmp, "w") as h:
        h.create_dataset("latent", data=all_lat, compression="lzf")
        h.create_dataset("source_index", data=src, compression="lzf")
        h.create_dataset("goal_index", data=dst, compression="lzf")
        h.create_dataset("episode_idx", data=ep, compression="lzf")
        h.create_dataset("step_idx", data=step, compression="lzf")
        h.create_dataset("role", data=role, compression="lzf")
        h.create_dataset("action", data=act, compression="lzf")
        st = h.create_group("stats")
        st.create_dataset("latent_mean", data=latent_mean)
        st.create_dataset("latent_std", data=latent_std)
        st.create_dataset("p1_train_action_robust_low", data=robust_low)
        st.create_dataset("p1_train_action_robust_high", data=robust_high)
    os.replace(tmp, out_h5)
    return {
        "file": str(out_h5),
        "latents": int(len(all_lat)),
        "total_windows": int(len(role)),
        "train_windows": int(train_mask.sum()),
        "val_windows": int(val_mask.sum()),
        "added_windows": int(len(keep_idx)),
        "robust_low": robust_low.tolist(),
        "robust_high": robust_high.tolist(),
    }


def mode_merge(out_dir: Path, n_shards: int) -> None:
    t0 = time.perf_counter()
    with h5py.File(spec.P1_LATENTS / "latents.h5", "r") as fl, \
         h5py.File(spec.P1_SEQUENCES / "sequences.h5", "r") as fs:
        p1_lat = np.asarray(fl["latent"][:], dtype=np.float32)
        p1_src = np.asarray(fs["source_index"][:], dtype=np.int64)
        p1_dst = np.asarray(fs["goal_index"][:], dtype=np.int64)
        p1_ep = np.asarray(fs["episode_idx"][:], dtype=np.int64)
        p1_step = np.asarray(fs["step_idx"][:], dtype=np.int64)
        p1_role = np.asarray(fs["role"][:], dtype=np.uint8)
        p1_act = np.asarray(fs["action"][:], dtype=np.float32)

    with h5py.File(out_dir / "p3_windows.h5", "r") as fp3:
        p3_lat = np.asarray(fp3["latent"][:], dtype=np.float32)
        p3_src = np.asarray(fp3["source_index"][:], dtype=np.int64)
        p3_dst = np.asarray(fp3["goal_index"][:], dtype=np.int64)
        p3_ep = np.asarray(fp3["episode_idx"][:], dtype=np.int64)
        p3_step = np.asarray(fp3["step_idx"][:], dtype=np.int64)
        p3_act = np.asarray(fp3["action"][:], dtype=np.float32)

    c_lats, c_srcs, c_dsts, c_eps, c_steps, c_acts = [], [], [], [], [], []
    lat_off = 0
    for s in range(n_shards):
        with h5py.File(out_dir / f"ctrl_shard_{s}.h5", "r") as fc:
            la = np.asarray(fc["latent"][:], dtype=np.float32)
            c_lats.append(la)
            c_srcs.append(np.asarray(fc["source_index"][:], dtype=np.int64) + lat_off)
            c_dsts.append(np.asarray(fc["goal_index"][:], dtype=np.int64) + lat_off)
            c_eps.append(np.asarray(fc["episode_idx"][:], dtype=np.int64))
            c_steps.append(np.asarray(fc["step_idx"][:], dtype=np.int64))
            c_acts.append(np.asarray(fc["action"][:], dtype=np.float32))
            lat_off += len(la)
    ctrl_lat = np.concatenate(c_lats, axis=0)
    ctrl_src = np.concatenate(c_srcs, axis=0)
    ctrl_dst = np.concatenate(c_dsts, axis=0)
    ctrl_ep = np.concatenate(c_eps, axis=0)
    ctrl_step = np.concatenate(c_steps, axis=0)
    ctrl_act = np.concatenate(c_acts, axis=0)
    del c_lats, c_srcs, c_dsts, c_eps, c_steps, c_acts

    n_p3 = len(p3_src)
    n_ctrl = len(ctrl_src)
    n_add = min(n_p3, n_ctrl)
    rng = np.random.default_rng(SUBSAMPLE_SEED)
    p3_keep = np.arange(n_p3, dtype=np.int64) if n_p3 == n_add else np.sort(rng.choice(n_p3, size=n_add, replace=False))
    ctrl_keep = np.arange(n_ctrl, dtype=np.int64) if n_ctrl == n_add else np.sort(rng.choice(n_ctrl, size=n_add, replace=False))

    m_ctrl = write_merged_variant(
        out_dir / "e6_ctrl.h5",
        p1_lat, p1_src, p1_dst, p1_ep, p1_step, p1_role, p1_act,
        ctrl_lat, ctrl_src, ctrl_dst, ctrl_ep, ctrl_step, ctrl_act, ctrl_keep,
    )
    m_demo = write_merged_variant(
        out_dir / "e6_demo_ctrl.h5",
        p1_lat, p1_src, p1_dst, p1_ep, p1_step, p1_role, p1_act,
        p3_lat, p3_src, p3_dst, p3_ep, p3_step, p3_act, p3_keep,
    )
    assert m_ctrl["train_windows"] == m_demo["train_windows"]
    assert m_ctrl["val_windows"] == m_demo["val_windows"] == 129_488
    summary = {
        "n_p3_available": int(n_p3),
        "n_ctrl_available": int(n_ctrl),
        "n_add_matched": int(n_add),
        "subsample_seed": SUBSAMPLE_SEED,
        "e6_ctrl": m_ctrl,
        "e6_demo_ctrl": m_demo,
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    (out_dir / "merge_manifest.json").write_text(json.dumps(summary, indent=2, sort_keys=True))
    print("MERGED E6 DATASETS:", json.dumps(summary, indent=2), flush=True)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=("p3", "ctrl", "merge"), required=True)
    p.add_argument("--out-dir", type=Path, required=True)
    p.add_argument("--shard", type=int, default=0)
    p.add_argument("--n-shards", type=int, default=8)
    a = p.parse_args()
    if "p1r1-ext" not in str(a.out_dir):
        raise SystemExit(f"Refusing non-p1r1-ext out_dir: {a.out_dir}")
    if a.mode == "p3":
        mode_p3(a.out_dir)
    elif a.mode == "ctrl":
        mode_ctrl(a.out_dir, a.shard, a.n_shards)
    else:
        mode_merge(a.out_dir, a.n_shards)


if __name__ == "__main__":
    main()
