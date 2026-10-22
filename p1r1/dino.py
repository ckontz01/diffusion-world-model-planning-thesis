"""DINO-WM as the frozen planning world model of P1R1-E1 (docs/p1r1/P1R1-E1-PROTOCOL.md).

The PushT release used by the world-model diagnostics study (WM-DIAG), loaded as that study's
campaign loaded it (wm_diag0_campaign_v4.models.Adapter, backbone "dinowm_noprop"): DINOv2 ViT-S/14
patch tokens of a 196-pixel image (196 x 384), zero proprioception, one observed frame of context,
five predictor steps per five-action chunk under bfloat16 autocast, and the release's planning
objective, the mean squared difference between the predicted and the goal patch features after the
last chunk. Planner candidates are in the confirmation study's action coordinates (the native standardiser of the
dataset actions); get_cost converts them exactly to the release's action normalisation first.

encode() gives the proposers their conditioning latent: the 14 x 14 patch grid average-pooled to
G x G, then projected onto the first 192 principal components of the pooled training features
(p1r1.e1_cache). The same functions build the latent caches and the planner's conditions.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

from p1r1 import spec

PATCHES, FEATURES, SIDE = 196, 384, 14
ACTION_EMBEDDING = 10  # trailing action channels of the predictor tokens
CHUNK = 100  # candidates per predictor batch, as the WM-DIAG adapter's cost


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def import_paths() -> None:
    """The WM-DIAG adapter's import order: LeWM source, DINO-WM source, DINOv2 encoder package."""
    paths = [str(spec.DINO_PRIOR / "lewm"), str(spec.DINO_SOURCE), str(spec.DINO_PRIOR / "encoder")]
    if sys.path[:3] != paths:
        sys.path[:0] = paths


def transform():
    """The release's image transform (the WM-DIAG adapter's), applied per frame by the planner policy."""
    from torchvision.transforms import v2

    return v2.Compose([v2.ToImage(), v2.ToDtype(torch.float32, scale=True), v2.Resize(224), v2.CenterCrop(224),
                       v2.Normalize([0.5] * 3, [0.5] * 3)])


def validate_structure(bundle) -> list[str]:
    """WM-DIAG's structure check of the predictor bundle (wm_diag0_preflight_v1.worker)."""
    from models.proprio import ProprioceptiveEmbedding
    from models.vit import Attention, ViTPredictor

    if type(bundle) is not dict:
        raise ValueError("DINO bundle must be a mapping")
    p, a, r = (bundle[k] for k in ("predictor", "action_encoder", "proprio_encoder"))
    if type(p) is not ViTPredictor or type(a) is not ProprioceptiveEmbedding or type(r) is not ProprioceptiveEmbedding:
        raise ValueError("DINO explicit class binding")
    if list(p.pos_embedding.shape) != [1, 588, 404] or p.pool != "mean" or len(p.transformer.layers) != 6:
        raise ValueError("DINO 3-history/196-patch/404-channel predictor architecture")
    if (a.in_chans, a.emb_dim, a.num_frames, a.tubelet_size) != (10, 10, 1, 1):
        raise ValueError("action architecture")
    if (r.in_chans, r.emb_dim, r.num_frames, r.tubelet_size) != (1, 10, 1, 1):
        raise ValueError("noprop architecture")
    expected = torch.arange(588).div(196, rounding_mode="floor")
    expected = (expected[:, None] >= expected[None, :]).to(torch.float32)[None, None]
    masks = []
    for name, m in p.named_modules():
        if type(m) is Attention:
            if m.heads != 16 or not hasattr(m, "bias") or m.bias.dtype != torch.float32 or not torch.equal(m.bias, expected):
                raise ValueError("missing/changed unregistered causal mask: " + name)
            if "bias" in m._parameters or "bias" in m._buffers:
                raise ValueError("mask registration differs from the released implementation")
            masks.append(name + ".bias")
    if len(masks) != 6:
        raise ValueError("exactly six causal masks required")
    return masks


def pool(tokens: torch.Tensor, grid: int) -> torch.Tensor:
    """(..., 196, 384) patch tokens -> (..., 384 * grid * grid), channel-major, average-pooled."""
    lead = tokens.shape[:-2]
    x = tokens.reshape(-1, SIDE, SIDE, FEATURES).permute(0, 3, 1, 2)
    return F.adaptive_avg_pool2d(x, grid).flatten(1).reshape(*lead, -1)


class DinoWM(torch.nn.Module):
    """Frozen DINO-WM with the planner interface of the released LeWorldModel (encode, get_cost)."""

    def __init__(self, *, grid: int | None = None, pca_mean=None, pca_components=None, device="cuda") -> None:
        super().__init__()
        import_paths()
        from dinov2.models.vision_transformer import vit_small
        from models.visual_world_model import VWorldModel

        device = torch.device(device)
        bundle_path, encoder_path = spec.DINO_PRIOR / "artifacts/pusht.pth", spec.DINO_PRIOR / "artifacts/dinov2_vits14.pth"
        if sha(bundle_path) != spec.DINO_BUNDLE_SHA256 or sha(encoder_path) != spec.DINO_ENCODER_SHA256:
            raise RuntimeError("DINO-WM artifact differs from the diagnostics study's")
        encoder = vit_small(img_size=518, patch_size=14, init_values=1.0, ffn_layer="mlp", block_chunks=0,
                            num_register_tokens=0, interpolate_antialias=False, interpolate_offset=0.1)
        encoder.load_state_dict(torch.load(encoder_path, weights_only=True, map_location="cpu"), strict=True)
        bundle = torch.load(bundle_path, weights_only=False, map_location="cpu")
        self.masks = validate_structure(bundle)
        self.wm = VWorldModel(image_size=224, num_hist=3, num_pred=1, encoder=PatchEncoder(encoder),
                              proprio_encoder=bundle["proprio_encoder"], action_encoder=bundle["action_encoder"],
                              decoder=None, predictor=bundle["predictor"], proprio_dim=10, action_dim=10, concat_dim=1,
                              num_action_repeat=1, num_proprio_repeat=1, train_encoder=False, train_predictor=False,
                              train_decoder=False)
        self.wm.eval()  # the release's VWorldModel.eval() returns None, so no chaining (as WM-DIAG's adapter)
        self.wm.requires_grad_(False)
        self.wm.to(device)
        for m in self.wm.modules():  # the causal masks are unregistered tensors (validate_structure)
            if hasattr(m, "bias") and torch.is_tensor(m.bias) and not isinstance(m.bias, torch.nn.Parameter):
                m.bias = m.bias.to(device)
        stats = json.loads((spec.DINO_PRIOR / "configs/pusht/swm_h5_norm_stats.json").read_text())
        self.release_mean = np.asarray(stats["action_mean"], dtype=np.float64)
        self.release_std = np.asarray(stats["action_std"], dtype=np.float64)
        if self.release_mean.shape != (2,) or self.release_std.shape != (2,) or not np.all(self.release_std > 0):
            raise ValueError("release action normalisation")
        self.grid = grid
        if grid is not None:
            self.register_buffer("pca_mean", torch.as_tensor(np.asarray(pca_mean), dtype=torch.float32, device=device))
            self.register_buffer("pca_components", torch.as_tensor(np.asarray(pca_components), dtype=torch.float32,
                                                                   device=device))
            if self.pca_components.shape != (FEATURES * grid * grid, spec.E1_LATENT_DIM) \
                    or self.pca_mean.shape != (FEATURES * grid * grid,):
                raise ValueError("PCA shape")
        self.scale = self.shift = None
        self.cost_calls = 0
        self.record = {"dino_bundle_sha256": spec.DINO_BUNDLE_SHA256, "dino_encoder_sha256": spec.DINO_ENCODER_SHA256,
                       "release_action_mean": self.release_mean.tolist(), "release_action_std": self.release_std.tolist(),
                       "grid": grid, "causal_masks": len(self.masks)}

    def autocast(self):
        return torch.autocast("cuda", dtype=torch.bfloat16, enabled=self.release_device().type == "cuda")

    def release_device(self) -> torch.device:
        return next(self.wm.parameters()).device

    def set_planner_scaler(self, mean, scale) -> None:
        """Planner coordinates c (native standardiser) -> release coordinates (c * scale + mean - m_r) / s_r."""
        mean, scale = np.asarray(mean, dtype=np.float64), np.asarray(scale, dtype=np.float64)
        if mean.shape != (2,) or scale.shape != (2,) or not np.all(scale > 0):
            raise ValueError("planner action standardiser")
        self.scale = torch.as_tensor(scale / self.release_std, dtype=torch.float64, device=self.release_device())
        self.shift = torch.as_tensor((mean - self.release_mean) / self.release_std, dtype=torch.float64,
                                     device=self.release_device())
        self.record.update(planner_action_mean=mean.tolist(), planner_action_scale=scale.tolist())

    def release_actions(self, candidates: torch.Tensor) -> torch.Tensor:
        """(..., 5, 10) planner candidates -> (..., 5, 10) release-normalised (five 2-D actions per chunk)."""
        if self.scale is None:
            raise RuntimeError("planner action standardiser not set")
        x = candidates.to(self.release_device(), torch.float64).reshape(*candidates.shape[:-1], 5, 2)
        return (x * self.scale + self.shift).to(torch.float32).reshape(candidates.shape)

    @torch.inference_mode()
    def tokens(self, pixels: torch.Tensor) -> torch.Tensor:
        """(B, T, 3, 224, 224) transformed frames -> (B, T, 196, 384) float32 patch tokens."""
        pixels = pixels.to(self.release_device())
        b, t = pixels.shape[:2]
        with self.autocast():
            z = self.wm.encode_obs({"visual": pixels, "proprio": torch.zeros(b, t, 1, device=pixels.device)})["visual"]
        z = z.float()
        if tuple(z.shape[2:]) != (PATCHES, FEATURES) or not torch.isfinite(z).all():
            raise RuntimeError("DINO-WM representation shape/finite")
        return z

    def latent(self, tokens: torch.Tensor) -> torch.Tensor:
        return (pool(tokens, self.grid) - self.pca_mean) @ self.pca_components

    @torch.inference_mode()
    def encode(self, info: dict) -> dict:
        """Proposer conditions, as LeWorldModel's encode(info)["emb"]: (B, T, 192)."""
        if self.grid is None:
            raise RuntimeError("no PCA basis loaded")
        return {"emb": self.latent(self.tokens(info["pixels"]))}

    @torch.inference_mode()
    def rollout(self, initial: torch.Tensor, actions: torch.Tensor) -> torch.Tensor:
        """WM-DIAG's cost rollout: (m, 1, 196, 384) tokens and (m, 5, 10) release actions -> final (m, 196, 384)."""
        wm, m, h = self.wm, actions.shape[0], actions.shape[1]
        with self.autocast():
            ae = wm.encode_act(actions)
            pe = wm.encode_proprio(torch.zeros(m, 1, 1, device=actions.device))

            def tile(t):
                return t.unsqueeze(2).expand(-1, -1, PATCHES, -1)

            z = torch.cat([initial, tile(pe), tile(ae[:, :1])], dim=-1)
            for t in range(1, h):
                pred = wm.predict(z[:, -3:])[:, -1:]
                z = torch.cat([z, torch.cat([pred[..., :-ACTION_EMBEDDING], tile(ae[:, t:t + 1])], dim=-1)], dim=1)
            pred = wm.predict(z[:, -3:])
        return pred[:, -1, :, :FEATURES].float()

    @torch.inference_mode()
    def get_cost(self, info: dict, candidates: torch.Tensor) -> torch.Tensor:
        """Terminal patch MSE to the goal after five chunks; candidates (B, N, 5, 10) planner coordinates."""
        b, n, h, d = candidates.shape
        if (h, d) != (5, 10):
            raise ValueError("five chunks of five two-dimensional actions")
        self.cost_calls += 1
        device = self.release_device()
        hist = self.tokens(info["pixels"][:, 0][:, -1:])  # one observed frame (the evaluated T = 1 context)
        goal = self.tokens(info["goal"][:, 0][:, -1:])[:, 0]
        actions = self.release_actions(candidates)
        out = torch.empty(b, n, device=device)
        for i in range(b):
            for j in range(0, n, CHUNK):
                k = min(CHUNK, n - j)
                last = self.rollout(hist[i:i + 1].expand(k, -1, -1, -1), actions[i, j:j + k])
                out[i, j:j + k] = (last - goal[i:i + 1]).pow(2).mean((1, 2))
        return out


class PatchEncoder(torch.nn.Module):
    """WM-DIAG's encoder wrapper: DINOv2 normalised patch tokens."""

    def __init__(self, encoder):
        super().__init__()
        self.model, self.emb_dim, self.patch_size, self.name = encoder, FEATURES, 14, "dinov2_vits14"

    def forward(self, x):
        return self.model.forward_features(x)["x_norm_patchtokens"].float()


def cache_paths(grid: int) -> tuple[Path, Path]:
    d = spec.e1_cache(grid)
    return d / "latents.h5", d / "manifest.json"


def load_world_model(grid: int, device) -> tuple[DinoWM, dict]:
    """The frozen model with the PCA basis of the grid's latent cache (hash-checked against its manifest)."""
    import h5py

    path, manifest_path = cache_paths(grid)
    manifest = json.loads(manifest_path.read_text())
    if manifest.get("status") != "ok" or manifest.get("grid") != grid or sha(path) != manifest["output_h5_sha256"]:
        raise RuntimeError("E1 latent cache differs from its manifest")
    with h5py.File(path, "r") as f:
        mean, components = f["pca/mean"][()], f["pca/components"][()]
    model = DinoWM(grid=grid, pca_mean=mean, pca_components=components, device=device)
    model.record["latent_cache_sha256"] = manifest["output_h5_sha256"]
    return model, manifest


def selected_grid() -> int:
    record = json.loads(spec.E1_POOLING.read_text())
    if record.get("study") != "P1R1-E1" or record.get("grid") not in spec.E1_GRIDS:
        raise RuntimeError("E1 pooling selection is missing or invalid")
    return int(record["grid"])


def load_proposer(grid: int, condition: str, seed: int, device) -> tuple[torch.nn.Module, dict, str]:
    """An E1 proposer (p1r1.e1_train) with its statistics, checked against its training summary."""
    from gdp_cem_models import load_proposal_model

    d = spec.e1_checkpoint_dir(grid, condition, seed)
    summary = json.loads((d / "summary.json").read_text())
    path = d / "best.pt"
    digest = sha(path)
    if summary.get("status") != "ok" or summary.get("checkpoint_sha256") != digest:
        raise RuntimeError("E1 proposer checkpoint differs from its summary")
    payload = torch.load(path, map_location="cpu", weights_only=False)
    if payload.get("kind") != "p1r1_e1_dino_proposal_checkpoint" or payload["condition"] != condition \
            or payload["seed"] != seed or payload["grid"] != grid:
        raise RuntimeError("E1 proposer identity differs")
    return load_proposal_model(payload, device=torch.device(device)), payload, digest
