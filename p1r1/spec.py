"""Frozen study constants for P1R1. Artifact paths mirror the E11/E13 launchers exactly."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

REMOTE = Path("/lustreFS/data/superworld/ckontzias/thesis")
STABLEWM = REMOTE / "data/stablewm"
STUDY = "P1R1"
TASKS = ("pusht", "reacher", "cube")
SEEDS = (6101, 6102, 6103)
# P1R1-E3B (docs/p1r1/P1R1-E3B-PROTOCOL.md): two more trained instances of every proposer in the primary family,
# trained with the confirmation study's recipes (the E10M script from its frozen snapshot; p1r1/train_gmm.py).
E3B_SEEDS = (6104, 6105)
ALL_SEEDS = SEEDS + E3B_SEEDS
E3B_ROOT = REMOTE / "results/p1r1-e3b"
E3B_SMOKE_ROOT = REMOTE / "results/p1r1-e3b-smoke"
E3B_ARMS = ("vp_k1", "vp_k300", "gauss_k300", "gauss_tuned_k300", "gmm_k300")
E10M_SNAPSHOT = REMOTE / "snapshots/gdp-cem-e10m-3231a9d92fc7f6eb"
GOAL_OFFSET = 25  # dataset goal row = start + 24, as in E11/E13
BUDGET = 50  # primitive actions per episode
CADENCE = 25  # primitive actions per plan (five blocks of five)
SHARD_SIZE = 50
P4_PER_TASK = 400
DEV_PER_TASK = 100
CALIBRATION = Path(__file__).with_name("FROZEN-CALIBRATION.json")

# Arms. The tuned-Gaussian temperature, its equal-time K and the GMM mode count are
# read from FROZEN-CALIBRATION.json, fixed on development data before P4 exists.
BASE_ARMS = {
    "vp_k1": dict(family="velocity", K=1),
    "vp_k4": dict(family="velocity", K=4),
    "vp_k16": dict(family="velocity", K=16),
    "vp_k64": dict(family="velocity", K=64),
    "vp_k300": dict(family="velocity", K=300),
    "gauss_k300": dict(family="gaussian", K=300, temperature=1.0, include_mean=False),
    "gauss_mean_k1": dict(family="gaussian", K=1, temperature=0.0, include_mean=True),
    "gmm_k300": dict(family="gmm", K=300),
    "acid_cem": dict(family="cem", scorer="acid"),
    "plain_cem": dict(family="cem", scorer=None),
}
P4_ARMS = (
    "vp_k1", "vp_k4", "vp_k16", "vp_k64", "vp_k300",
    "gauss_k300", "gauss_mean_k1", "gauss_tuned_k300", "gauss_tuned_keq",
    "gmm_k300", "acid_cem", "plain_cem",
)
D3_ARMS = ("vp_k300", "gauss_k300")

# Refinement study (P1R1-REFINE, docs/p1r1/P1R1-REFINE-PROTOCOL.md), specified
# after the P4 primary analysis and run on the same P4 starts. Each *_cem arm evaluates
# exactly the first-round bank of its ranked-once arm (same proposal stream), then 29
# rounds of the released CEM update (300 samples, 30 elites), and executes the final
# elite mean. random_k300 is the released CEM first round ranked once.
REFINE_STEPS = 30
REFINE_ARMS = ("vp_cem", "gauss_tuned_cem", "gmm_cem", "random_k300")
# Unfamiliar-goal study (P1R1-OOD, docs/p1r1/P1R1-OOD-PROTOCOL.md): PushT goals
# reached by a different controller from uniform clean starts (independent references).
INDEP_COLLECTION = REMOTE / "experiments/independent-pusht/final-20260906-4a608e5/collection"
INDEP_GOAL_STEP = 24  # goal = recorded state after 24 controller actions (main protocol: start + 24)
# P1R1-OOD-REACHER (docs/p1r1/P1R1-OOD-REACHER-PROTOCOL.md): Reacher references from a
# piecewise-constant random-torque controller, built by p1r1/reacher_ood.py.
INDEP_ROOT_REACHER = REMOTE / "experiments/independent-reacher/p1r1-ood-reacher-20261021"
INDEP_COLLECTION_REACHER = INDEP_ROOT_REACHER / "collection"


def indep_collection(task: str) -> Path:
    return {"pusht": INDEP_COLLECTION, "reacher": INDEP_COLLECTION_REACHER}[task]


# P1R1-GOALPROP (docs/p1r1/P1R1-GOALPROP-PROTOCOL.md): the confirmation PushT starts with
# goals from the P1R1-OOD controller after k actions (cohort gpk) or 24 actions (gp24). These
# cohorts reuse the confirmation cohort's random streams, so they pair with it start by start.
GOALPROP_ROOT = REMOTE / "experiments/goalprop-pusht/p1r1-goalprop-20261021"
GOALPROP_ARMS = ("vp_k1", "vp_k300", "gauss_k300", "gauss_tuned_k300", "plain_cem")
# P1R1-GOALPROP-PUSH (docs/p1r1/P1R1-GOALPROP-PUSH-PROTOCOL.md): the same starts with goals
# from a purposeful scripted pusher (p1r1/pusher.py) after k actions (cohort gpp).
GOALPROP_PUSH_ROOT = REMOTE / "experiments/goalprop-push-pusht/p1r1-goalprop-push-20261022"
GOALPROP_COHORTS = ("gpk", "gp24", "gpp", "gpc")  # gpc: P1R1-E3A's Cube cell P (below)


def seed_cohort(cohort: str) -> str:
    return "p4" if cohort in GOALPROP_COHORTS else cohort


# P1R1-E1 (docs/p1r1/P1R1-E1-PROTOCOL.md): cells F and M16 of P1R1-OUTLINE-GOALPROP with
# DINO-WM as the frozen world model, loaded as the world-model diagnostics campaign loaded it.
WMDIAG = REMOTE / "experiments/wm-diag0-a2-20261015"
DINO_PRIOR = WMDIAG / "preflight-v1-stage-r1/source"  # artifacts/, configs/pusht/, encoder/ (dinov2)
DINO_SOURCE = WMDIAG / "campaign-v4/source/dino"  # DINO-WM code (models.visual_world_model)
DINO_CAMPAIGN = WMDIAG / "campaign-v4/source"  # WM-DIAG adapter, used by the parity check only
DINO_BUNDLE_SHA256 = "14489cfdf4132a126fd1cb3cac39370a1fb2141503cd3e41aeb3c2dead271dd0"  # artifacts/pusht.pth
DINO_ENCODER_SHA256 = "b938bf1bc15cd2ec0feacfe3a1bb553fe8ea9ca46a7e1d8d00217f29aef60cd9"  # artifacts/dinov2_vits14.pth
E1_ROOT = REMOTE / "results/p1r1-e1"
E1_GRIDS = (4, 7)  # average-pooled patch grids; the pilot picks one (E1_POOLING)
E1_LATENT_DIM = 192
E1_PCA_FRAMES = 100_000
E1_POOLING = E1_ROOT / "train/POOLING.json"
# The confirmation study's PushT latent and sequence caches (E10M inputs): DINO latents are written for the same
# rows in the same order, so the sequence cache's indices, actions and roles are used unchanged.
P1_CACHE = STABLEWM / "derived/acid-alternative-v1/pusht/lewm-hf-22b330c"
P1_LATENTS = P1_CACHE / "p1-flat-latents-job-296628"
P1_SEQUENCES = P1_CACHE / "gdp-cem-sequence-cache-job-297698-0"


def e1_cache(grid: int) -> Path:
    return E1_ROOT / f"cache/pool{grid}"


def e1_checkpoint_dir(grid: int, condition: str, seed: int) -> Path:
    return E1_ROOT / f"train/pool{grid}/{condition}/seed-{seed}"



OOD_ARMS = (
    "vp_k1", "vp_k16", "vp_k300", "gauss_k300", "gauss_mean_k1", "gauss_tuned_k300", "gmm_k300",
    "plain_cem", "random_k300", "vp_cem", "gauss_tuned_cem", "gmm_cem",
)
# Goal-image source control (P1R1-RENDER, docs/p1r1/P1R1-RENDER-PROTOCOL.md): the
# confirmation cohort's PushT starts with the environment's render of the goal state as the goal image.
RENDER_ARMS = ("vp_k1", "vp_k300", "gauss_tuned_k300", "plain_cem")
BASE_ARMS.update({
    "vp_cem": dict(family="velocity", K=300, refine_steps=REFINE_STEPS),
    "gmm_cem": dict(family="gmm", K=300, refine_steps=REFINE_STEPS),
    "random_k300": dict(family="random", K=300),
})


# P1R1-E4 (docs/p1r1/P1R1-E4-PROTOCOL.md): E12's PRISM prior-guided MPPI with its frozen Stage-B prior heads, on the
# tasks where those heads passed E12's training-validity criterion; the tuned Gaussian is rerun in the same jobs.
E4_ROOT = REMOTE / "results/p1r1-e4"
E4_SMOKE_ROOT = REMOTE / "results/p1r1-e4-smoke"
E4_TASKS = ("pusht", "cube")
E4_ARMS = ("prism_h25_k128", "prism_endframe_k128", "mppi_k128", "gauss_tuned_k300")
MPPI = dict(iterations=30, temperature=0.5, topk=30, sigma_floor=0.05, prior_scale=1.0)  # E12 section 5.2
BASE_ARMS.update({
    "prism_h25_k128": dict(family="mppi", K=128, prior="h25"),
    "prism_endframe_k128": dict(family="mppi", K=128, prior="endframe"),
    "mppi_k128": dict(family="mppi", K=128, prior=None),
})

# P1R1-E3A (docs/p1r1/P1R1-E3A-PROTOCOL.md): the confirmation Cube starts with the environment's render of the goal
# state as the goal image, for the familiar goal (cell F_r: cohort p4, goal source render) and for the state of a
# scripted cube pusher (p1r1/cube_pusher.py) after k actions (cell P: cohort gpc); the five P1R1-GOALPROP arms.
E3A_ROOT = REMOTE / "results/p1r1-e3a"
E3A_SMOKE_ROOT = REMOTE / "results/p1r1-e3a-smoke"
E3A_BUILD = REMOTE / "experiments/goalprop-cube/p1r1-e3a-20261024"
E3A_ARMS = GOALPROP_ARMS
# Amendment 3: the start-frame check tolerates GPU rendering noise of at most this many intensity levels in at most
# this many pixels (of 224 x 224); larger differences stop the episode.
E3A_RENDER_TOLERANCE = dict(levels=2, pixels=50)

# P1R1-CONTROLS (docs/p1r1/P1R1-CONTROLS-PROTOCOL.md). C2: the mixture with within-component temperature and its
# component means among the candidates, calibrated on the development cohort (gmmc_* arms, block 6101), then the
# selected setting (gmm_cal_k300) and vp_k300 rerun in the same jobs on the confirmation cohort. C3: cell A of the
# Cube goal chain (cohort gca), the familiar goal's arm with the pusher's cube, the five P1R1-E3A arms.
GMMCAL_ROOT = REMOTE / "results/p1r1-gmmcal"
GMMCAL_SMOKE_ROOT = REMOTE / "results/p1r1-gmmcal-smoke"
GMMCAL_CALIBRATION = Path(__file__).with_name("GMMCAL-CALIBRATION.json")
GMMCAL_DEV_ARMS = tuple(f"gmmc_m{m}_t{t:03d}_k300" for m in (4, 8) for t in (25, 50, 75, 100))
GMMCAL_ARMS = ("gmm_cal_k300", "vp_k300")
CUBEARM_ROOT = REMOTE / "results/p1r1-cubearm"
CUBEARM_SMOKE_ROOT = REMOTE / "results/p1r1-cubearm-smoke"
CUBEARM_BUILD = REMOTE / "experiments/goalprop-cube-arm/p1r1-cubearm-20261025"
GOALPROP_COHORTS = GOALPROP_COHORTS + ("gca",)

# P1R1-E8 (docs/p1r1/P1R1-E8-PROTOCOL.md): P1R1-E3A's Cube cells F_r (p4) and P (gpc) rerun with MuJoCo's simulation
# data cleared before the recorded state is applied (p1r1/cube_cleared.py), as the reference builders do; the five arms.
E8_ROOT = REMOTE / "results/p1r1-e8"
E8_SMOKE_ROOT = REMOTE / "results/p1r1-e8-smoke"
# P1R1-E7 (docs/p1r1/P1R1-E7-PROTOCOL.md): the refinement study's three refined arms executing the best final-round
# candidate (suffix _bf) or the lowest-cost candidate of any round (_ba) instead of the final elite mean, with the
# elite-mean arms of diffusion and the tuned Gaussian and the ranked-once comparators rerun in the same jobs; PushT
# with the corrected renderer (STAGE2-HYPOTHESES.md's default), Reacher and Cube native.
E7_ROOT = REMOTE / "results/p1r1-e7"
E7_SMOKE_ROOT = REMOTE / "results/p1r1-e7-smoke"
E7_RULES = {"bf": "best", "ba": "best_any"}
E7_REFINED = ("vp_cem", "gauss_tuned_cem", "gmm_cem")
E7_ARMS = tuple(f"{a}_{r}" for a in E7_REFINED for r in E7_RULES) + (
    "vp_cem", "gauss_tuned_cem", "vp_k300", "gauss_tuned_k300", "gmm_k300")
# P1R1-E6D (docs/p1r1/P1R1-E6D-PROTOCOL.md): E6 amendment 1 (i) for the original proposers, before Stage 1. The
# first-decision banks of the K = 300 proposal arms in the goal-property cells F (p4, rendered goals) and P (gpp), every
# candidate executed open-loop from the start (p1r1/candidates.py), with the corrected renderer.
E6D_ROOT = REMOTE / "results/p1r1-e6d"
E6D_SMOKE_ROOT = REMOTE / "results/p1r1-e6d-smoke"
E6D_ARMS = ("vp_k300", "gauss_tuned_k300", "gauss_k300")
# P1R1-E10 (docs/p1r1/P1R1-E10-PROTOCOL.md): goals from AnyGoal's goal-shifted test sets (arXiv 2610.26844; Apache-2.0;
# Hugging Face dataset HazelNam/anygoal, files checked against their published SHA-256). Each start and its goal come from
# the same AnyGoal episode, the goal 24 steps after the start as in the familiar cells; the goal image is the environment's
# render of the goal state; the five P1R1-GOALPROP arms. Familiar comparators, not rerun: P1R1-OUTLINE-GOALPROP's cell F
# (PushT) and P1R1-E3A's cell F_r (Cube). Cohort -> (task, file, sha256).
E10_ROOT = REMOTE / "results/p1r1-e10"
E10_SMOKE_ROOT = REMOTE / "results/p1r1-e10-smoke"
E10_DATA = REMOTE / "data/anygoal"
E10_VARIANTS = {
    "agst": ("pusht", "stackt_test.h5", "9aa71b759b866cf88f8829f50f559e4f17da67327434b3401ddfea8ee08e625f"),
    "agag": ("pusht", "pusht_antigoal_test.h5", "c589e6a536af3c7e85e580d383e96f89a99b0f81756fb37368b4953ba438aec0"),
    "agcd": ("cube", "cube_diagonal_test.h5", "ce0039b41512562cf3e9fed483a35c7e85d6394b9ca4734a4c117ca70b0bd354"),
}
E10_ARMS = GOALPROP_ARMS
# P1R1-E11 (docs/p1r1/P1R1-E11-PROTOCOL.md; extension E11 of STAGE2-HYPOTHESES.md, unrelated to the historical E11
# cohort of gdp_cem_e11_specs): the confirmation study's mixture (gmm_k300, M = 8, unit temperature), the
# mixture as P1R1-CONTROLS C2 calibrated it (gmm_cal_k300) and diffusion at guidance 1.0 (vp_w100_k300), run on the cells
# of earlier studies with each cell's cohort, goal image and renderer, so that the new arms pair start by start with the
# arms already run there. The familiar PushT cell with dataset goal frames shares cohort p4 with the rendered-goal cell,
# so it writes to its own root ("fd").
E11_ROOT = REMOTE / "results/p1r1-e11"
E11_SMOKE_ROOT = REMOTE / "results/p1r1-e11-smoke"
E11_FD_ROOT = REMOTE / "results/p1r1-e11-fd"
E11_FD_SMOKE_ROOT = REMOTE / "results/p1r1-e11-fd-smoke"
E11_ARMS = ("gmm_k300", "gmm_cal_k300", "vp_w100_k300")
# cell -> (root key, cohort, task, goal source, outline, new arms, earlier roots holding the comparison arms)
E11_CELLS = {
    "pusht_F_dataset": ("fd", "p4", "pusht", "dataset", "dataset", ("vp_w100_k300",), ("p1r1-outline", "p1r1-e2")),
    "pusht_F": ("main", "p4", "pusht", "render", "dataset", E11_ARMS, ("p1r1-outline-goalprop",)),
    "pusht_M16": ("main", "gpk", "pusht", "dataset", "dataset", E11_ARMS, ("p1r1-outline-goalprop", "p1r1-e2")),
    "pusht_M24": ("main", "gp24", "pusht", "dataset", "dataset", E11_ARMS, ("p1r1-outline-goalprop",)),
    "pusht_U": ("main", "indep", "pusht", "dataset", "dataset", E11_ARMS, ("p1r1-outline-ood",)),
    "pusht_P20": ("main", "gpp", "pusht", "dataset", "dataset", E11_ARMS, ("p1r1-goalprop-push",)),
    "pusht_StackT": ("main", "agst", "pusht", "render", "dataset", E11_ARMS, ("p1r1-e10",)),
    "pusht_Antigoal": ("main", "agag", "pusht", "render", "dataset", E11_ARMS, ("p1r1-e10",)),
    "cube_F": ("main", "p4", "cube", "render", "native", E11_ARMS, ("p1r1-e3a",)),
    "cube_P": ("main", "gpc", "cube", "render", "native", E11_ARMS, ("p1r1-e3a",)),
    "cube_A": ("main", "gca", "cube", "render", "native", E11_ARMS, ("p1r1-cubearm",)),
    "reacher_F": ("main", "p4", "reacher", "dataset", "native", ("vp_w100_k300",), ("p1r1", "p1r1-gmmcal", "p1r1-e2")),
    "reacher_U": ("main", "indep", "reacher", "dataset", "native", ("gmm_cal_k300", "vp_w100_k300"), ("p1r1-ood-reacher",)),
}


def prism_head(task: str, seed: int, goal: str) -> Path:
    return REMOTE / f"results/acid-alternative/gdp-cem-e12/stage-b/{task}/seed-{seed}/prism-head-{goal}"


def calibration() -> dict:
    return json.loads(CALIBRATION.read_text(encoding="utf-8")) if CALIBRATION.exists() else {}


def arm_spec(arm: str, cal: dict | None = None) -> dict:
    cal = calibration() if cal is None else cal
    if arm in BASE_ARMS:
        out = dict(BASE_ARMS[arm])
    elif arm in ("gauss_tuned_k300", "gauss_tuned_keq"):
        out = dict(family="gaussian", temperature=float(cal["temperature"]), include_mean=True,
                   K=300 if arm == "gauss_tuned_k300" else int(cal["k_equal_time"]))
    elif arm == "gauss_tuned_cem":
        out = dict(family="gaussian", temperature=float(cal["temperature"]), include_mean=True, K=300,
                   refine_steps=REFINE_STEPS)
    elif arm.endswith("_cem_r1"):  # smoke only: one round, best returned; must reproduce the ranked-once arm
        out = dict(arm_spec(arm[: -len("_r1")], cal), refine_steps=1)
    elif arm.endswith(("_cem_bf", "_cem_ba")):  # P1R1-E7: the refined arm executing the best final-round candidate
        # (bf) or the lowest-cost candidate of any round (ba); before "gauss_t", which would misread gauss_tuned_cem_*
        out = dict(arm_spec(arm[:-3], cal), return_mode=E7_RULES[arm[-2:]])
    elif arm.startswith("gauss_t"):  # development grid, e.g. gauss_t050_k300
        tau = int(arm.split("_")[1][1:]) / 100.0
        out = dict(family="gaussian", temperature=tau, include_mean=True, K=int(arm.split("_k")[-1]))
    elif arm.startswith("gmmc_m"):  # P1R1-CONTROLS C2 development grid, e.g. gmmc_m8_t050_k300 (means included)
        _, m, t, k = arm.split("_")
        out = dict(family="gmm", fixed_modes=int(m[1:]), temperature=int(t[1:]) / 100.0, include_means=True,
                   K=int(k[1:]))
    elif arm == "gmm_cal_k300":  # P1R1-CONTROLS C2: the setting the development rule selected
        g = json.loads(GMMCAL_CALIBRATION.read_text(encoding="utf-8"))
        out = dict(family="gmm", fixed_modes=int(g["modes"]), temperature=float(g["temperature"]),
                   include_means=True, K=300)
    elif arm.startswith("vp_w"):  # P1R1-E2 guidance sweep, e.g. vp_w050_k300 (guidance weight 0.5; the confirmation study's is 1.5)
        out = dict(family="velocity", K=int(arm.split("_k")[-1]), guidance=int(arm.split("_")[1][1:]) / 100.0)
    elif arm.startswith("gmm_m"):  # development grid, e.g. gmm_m4_k300
        out = dict(family="gmm", K=int(arm.split("_k")[-1]), fixed_modes=int(arm.split("_")[1][1:]))
    else:
        raise KeyError(arm)
    if out["family"] == "gmm" and "fixed_modes" not in out:
        out["modes_by_task"] = cal.get("gmm_modes")
    return out


def derived(label: str) -> int:
    return int.from_bytes(hashlib.sha256(label.encode()).digest()[:8], "little") % (2**31 - 1)


def episode_seeds(task: str, seed: int, eval_index: int, cohort: str) -> dict:
    """Per-start streams. All velocity arms share one stream, so K=1,4,16,64 take the
    first candidates of the K=300 first-decision bank; the Gaussian arms share another."""
    key = f"{cohort}|{task}|{seed}|{eval_index}"
    return {
        "environment": derived(f"p1r1|environment|{key}"),
        "planner": derived(f"p1r1|planner|{key}"),
        "velocity": derived(f"p1r1|velocity|{key}"),
        "gaussian": derived(f"p1r1|gaussian|{key}"),
        "gmm": derived(f"p1r1|gmm|{key}"),
    }


def e11_task(task: str) -> dict:
    import gdp_cem_e11_specs as e11

    return e11.TASK_SPEC[task]


def proposal_summary(task: str, condition: str, seed: int) -> Path:
    """Exact E11 proposal artifacts (run_gdp_cem_e11_evaluate.slurm); P1R1-E3B's for seeds 6104 and 6105."""
    if seed in E3B_SEEDS:
        return E3B_ROOT / f"train/{task}/{condition}/seed-{seed}/summary.json"
    t = e11_task(task)
    base = REMOTE / "results/acid-alternative"
    if seed == 6101:
        if condition == "gaussian_true":
            return base / f"gdp-cem-e7p-proposals/{task}/gaussian_true/seed-6101-job-297703-{t['e7_gaussian_index']}/summary.json"
        return base / f"gdp-cem-e10v-train/{task}/{condition}/seed-6101-job-297778-{t['e10v_indices'][condition]}/summary.json"
    index = t["e10m_base"] + (seed - 6102) * 3 + {"vp_true": 0, "vp_shuffled_goal": 1, "gaussian_true": 2}[condition]
    return base / f"gdp-cem-e10m-train/{task}/{condition}/seed-{seed}-job-297788-{index}/summary.json"


def acid_checkpoint(task: str, seed: int) -> Path:
    t = e11_task(task)
    return REMOTE / f"results/acid-alternative/scorers/{task}/acid/true/seed-{seed}-job-{t['scorer_job']}-{SEEDS.index(seed)}/best.pt"


def gmm_checkpoint(task: str, seed: int, modes: int) -> Path:
    if seed in E3B_SEEDS:
        return E3B_ROOT / f"gmm-train/{task}/m{modes}/seed-{seed}/best.pt"
    return REMOTE / f"results/p1r1/gmm-train/{task}/m{modes}/seed-{seed}/best.pt"


def manifest_dir(cohort: str, task: str) -> Path:
    if cohort == "d3":
        return REMOTE / f"manifests/gdp-cem-e11-d3/{task}/job-297834"
    if cohort in ("indep", "indep_smoke"):
        return REMOTE / f"manifests/p1r1-indep/{task}"
    if cohort == "gpp":
        return REMOTE / f"manifests/p1r1-goalprop-push/{task}"
    if cohort == "gpc":
        return REMOTE / f"manifests/p1r1-e3a/{task}"
    if cohort == "gca":
        return REMOTE / f"manifests/p1r1-cubearm/{task}"
    if cohort in E10_VARIANTS:
        return REMOTE / f"manifests/p1r1-e10/{task}"
    if cohort in GOALPROP_COHORTS:
        return REMOTE / f"manifests/p1r1-goalprop/{task}"
    return REMOTE / f"manifests/p1r1-{cohort}/{task}"


def manifest_tsv(cohort: str, task: str) -> Path:
    name = {"d3": "d3-untouched.tsv", "p4": "p4-fresh.tsv", "dev": "p2-dev.tsv",
            "indep": "indep-fresh.tsv", "indep_smoke": "indep-smoke.tsv",
            "gpk": "gpk.tsv", "gp24": "gp24.tsv", "gpp": "gpp.tsv", "gpc": "gpc.tsv", "gca": "gca.tsv",
            "agst": "agst.tsv", "agag": "agag.tsv", "agcd": "agcd.tsv"}[cohort]
    return manifest_dir(cohort, task) / name
