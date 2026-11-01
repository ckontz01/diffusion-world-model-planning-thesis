"""Fresh-initialization closed-loop episodes for every P1R1 arm.

Environment construction and fresh initialization are DTV-EFF1's
(dtv_success_cost.native.environment, R3 on PushT, native qpos/qvel on Reacher/Cube),
called unchanged. Planning components are E11's: the frozen E11 snapshot is first on
the import path, so samplers, ProposalCEMSolver, checkpoint loaders and the ACID cost
are byte-identical to the evaluated E11 code. The episode endpoint follows E11: the
planner always acts from t0, success is the native predicate after any action within
the 50-action budget, and the t0 predicate is recorded separately.
"""
from __future__ import annotations

import hashlib
import json
import math
import time
from pathlib import Path

import h5py
import numpy as np
import torch

from p1r1 import spec

KEYS = {
    "pusht": ("state", "proprio"),
    "reacher": ("qpos", "qvel"),
    "cube": ("qpos", "qvel", "privileged_block_0_pos", "privileged_block_0_quat"),
}


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def finite_or_none(x):
    return None if x is None or not math.isfinite(x) else float(x)


def verify_reference_pusht(actual, expected, center_of_gravity) -> float:
    """R4's PushT contract for float64 reference requests (P1R1-OOD amendment 1).

    R4 requires non-position fields to be exact and bounds the Pymunk body-position round
    trip of the block, then additionally requires exact equality after recasting to the
    source dtype. That recast absorbs the round trip for float32 dataset states but not for
    the float64 reference requests, so it is omitted here; the bound is R4's own.
    """
    actual, source = np.asarray(actual, dtype=np.float64), np.asarray(expected)
    if actual.shape != (7,) or source.shape != (7,) or source.dtype != np.float64 or not np.isfinite(actual).all():
        raise RuntimeError("reference PushT initialization shape/precision/nonfinite mismatch")
    if not np.array_equal(np.asarray(center_of_gravity, dtype=np.float64), [0.0, 45.0]):
        raise RuntimeError("PushT native geometry changed")
    fixed = [0, 1, 4, 5, 6]
    if not np.array_equal(actual[fixed], source[fixed]):
        raise RuntimeError("reference PushT non-position initialization changed")
    delta = np.abs(actual[2:4] - source[2:4])
    bound = np.minimum(1e-12, 8 * np.finfo(np.float64).eps
                       * np.maximum.reduce([np.ones(2), np.abs(source[2:4]), np.full(2, 45.0)]))
    if np.any(delta > bound):
        raise RuntimeError("reference PushT block position changed beyond the round-trip bound")
    return float(delta.max())


class CountingCost(torch.nn.Module):
    """Count calls while delegating exactly to the released Le-WM cost (as E11)."""

    def __init__(self, model):
        super().__init__()
        self.model = model
        self.call_count = 0

    @torch.inference_mode()
    def get_cost(self, info, candidates):
        self.call_count += 1
        return self.model.get_cost(info, candidates)


class Runner:
    def __init__(self, task: str, seed: int, arms: list[str], *, calibration: dict | None = None,
                 device: str = "cuda", world_model: str = "lewm") -> None:
        import stable_worldmodel as swm
        from sklearn import preprocessing

        import acid_alt_d2_models as d2
        import evaluate_gdp_cem_e11_d3 as e11eval
        import evaluate_gdp_cem_e8d_closed_loop as e8d
        import gdp_cem_e11_specs as e11spec

        self.swm, self.d2 = swm, d2
        self.task, self.seed, self.device = task, seed, torch.device(device)
        self.cal = spec.calibration() if calibration is None else calibration
        self.arm_specs = {a: spec.arm_spec(a, self.cal) for a in arms}
        families = {s["family"] for s in self.arm_specs.values()}
        t = e11spec.TASK_SPEC[task]
        self.record: dict = {"task": task, "seed": seed, "arms": arms, "arm_specs": self.arm_specs}
        self._goal_cache: dict = {}
        self._start_render_diff: dict = {}

        # Dataset (identifier rows for this job's starts are read per episode).
        self.dataset_path = spec.STABLEWM / t["dataset_file"]
        self.h5 = h5py.File(self.dataset_path, "r")
        self.group = self.h5["data"] if "data" in self.h5 and hasattr(self.h5["data"], "keys") else self.h5

        # Native action preprocessing, the E11 recipe: one StandardScaler fit on the full
        # dataset action column in its source dtype, NaN rows removed ("reconstructed preprocessing").
        values = np.asarray(self.group["action"][()])
        values = values[~np.isnan(values).any(axis=1)]
        self.action_scaler = preprocessing.StandardScaler().fit(values)
        self.record["native_action_scaler"] = {
            "rows": int(len(values)), "dtype": str(values.dtype),
            "mean": self.action_scaler.mean_.tolist(), "scale": self.action_scaler.scale_.tolist(),
        }
        del values
        self.world_model = world_model
        if world_model == "dino":  # P1R1-E1: DINO-WM and proposers trained on its latents
            self._load_dino(families)
            return
        self.transform = {"pixels": e8d.image_transform(224), "goal": e8d.image_transform(224)}

        # Frozen Le-WM, verified against the E11 hash.
        wm_file = spec.STABLEWM / t["world_model_file"]
        if sha(wm_file) != t["world_model_sha256"]:
            raise RuntimeError("world-model checkpoint differs from E11")
        self.wm = swm.policy.AutoCostModel(t["world_model_policy"], cache_dir=spec.STABLEWM)
        self.wm = self.wm.to(self.device).eval().requires_grad_(False)
        if hasattr(self.wm, "interpolate_pos_encoding"):
            self.wm.interpolate_pos_encoding = True
        self.record["world_model_sha256"] = t["world_model_sha256"]

        # Proposers: exact E11 checkpoints through E11's own hash-checked loader; P1R1-E3B's seeds 6104 and 6105
        # through the E10M loader E11 uses for seeds 6102 and 6103, checked against the frozen E3B training record.
        self.models: dict = {}

        def proposal(condition):
            if seed in spec.E3B_SEEDS:
                from p1r1 import e3b

                return e3b.load_proposer(task, condition, seed, self.device)
            return e11eval.load_proposal(spec.proposal_summary(task, condition, seed), task=task,
                                         condition=condition, seed=seed, device=self.device)

        if "velocity" in families:
            m, p, r = proposal("vp_true")
            self.models["velocity"] = (m, p)
            self.record["velocity_checkpoint_sha256"] = r.get("checkpoint_sha256")
        if "gaussian" in families:
            m, p, r = proposal("gaussian_true")
            self.models["gaussian"] = (m, p)
            self.record["gaussian_checkpoint_sha256"] = r.get("checkpoint_sha256")
        if "gmm" in families:
            from p1r1.models import ConditionalGMM

            for arm, s in self.arm_specs.items():
                if s["family"] != "gmm":
                    continue
                modes = s.get("fixed_modes") or int(s["modes_by_task"][task])
                path = spec.gmm_checkpoint(task, seed, modes)
                if seed in spec.E3B_SEEDS:
                    from p1r1 import e3b

                    if sha(path) != e3b.gmm_sha256(task, seed, modes):
                        raise RuntimeError("E3B mixture checkpoint differs from the frozen record")
                payload = torch.load(path, map_location="cpu", weights_only=False)
                if payload.get("kind") != "p1r1_gmm_checkpoint" or payload["task"] != task or payload["seed"] != seed \
                        or payload["modes"] != modes:
                    raise RuntimeError("GMM checkpoint identity differs")
                model = ConditionalGMM(modes=modes, **payload["model_config"])
                model.load_state_dict(payload["ema_state_dict"], strict=True)
                self.models[("gmm", modes)] = (model.to(self.device).eval().requires_grad_(False), payload)
                self.record[f"gmm_m{modes}_checkpoint_sha256"] = sha(path)
        priors = sorted({s["prior"] for s in self.arm_specs.values() if s["family"] == "mppi" and s.get("prior")})
        if priors:  # P1R1-E4: E12's frozen PRISM prior heads, valid ones only
            from gdp_cem_e12_prism_models import PrismPriorHead

            self.prism_heads = {}
            for goal in priors:
                d = spec.prism_head(task, seed, goal)
                summary = json.loads((d / "summary.json").read_text())
                if (summary.get("status") != "ok" or summary.get("task") != task or summary.get("seed") != seed
                        or summary.get("goal_mode") != goal or sha(d / "best.pt") != summary["checkpoint_sha256"]):
                    raise RuntimeError("PRISM prior head differs or failed its validity criterion")
                payload = torch.load(d / "best.pt", map_location="cpu", weights_only=False)
                if (payload.get("kind") != "gdp_cem_e12_prism_prior_head_checkpoint" or payload["task"] != task
                        or payload["seed"] != seed or payload["goal_mode"] != goal):
                    raise RuntimeError("PRISM prior head identity differs")
                head = PrismPriorHead(**payload["model_config"])
                head.load_state_dict(payload["state_dict"], strict=True)
                self.prism_heads[goal] = (head.to(self.device).eval().requires_grad_(False), payload)
                self.record[f"prism_{goal}_checkpoint_sha256"] = summary["checkpoint_sha256"]
        if any(s.get("scorer") == "acid" for s in self.arm_specs.values()):
            if seed in spec.E3B_SEEDS:
                raise RuntimeError("P1R1-E3B trains no ACID scorer")
            path = spec.acid_checkpoint(task, seed)
            expected = e11spec.CORE_CHECKPOINT_SHA256[task]["acid"][spec.SEEDS.index(seed)]
            if sha(path) != expected:
                raise RuntimeError("ACID scorer checkpoint differs from E11")
            self.acid, self.acid_payload, _ = d2.load_core_scorer(path, arm="acid", expected_seed=seed, device=self.device)
            from acid_alternative.action_standardization import validate_planner_action_standardizer

            validate_planner_action_standardizer(
                np.asarray(self.group["action"][()]), self.action_scaler.mean_, self.action_scaler.scale_,
                np.asarray(self.acid_payload["planner_primitive_action_mean"], dtype=np.float64),
                np.asarray(self.acid_payload["planner_primitive_action_std"], dtype=np.float64),
            )
            self.record["acid_checkpoint_sha256"] = expected

    def _load_dino(self, families: set) -> None:
        """P1R1-E1: frozen DINO-WM (p1r1.dino) with the selected pooling, its transform and E1 proposers."""
        from p1r1 import dino

        if self.task != "pusht" or families - {"velocity", "gaussian", "cem"} \
                or any(s.get("scorer") or s.get("refine_steps") for s in self.arm_specs.values()):
            raise RuntimeError("P1R1-E1 covers PushT diffusion, Gaussian and plain CEM arms only")
        grid = dino.selected_grid()
        self.wm, cache = dino.load_world_model(grid, self.device)
        self.wm.set_planner_scaler(self.action_scaler.mean_, self.action_scaler.scale_)
        self.transform = {"pixels": dino.transform(), "goal": dino.transform()}
        self.record.update(world_model="dino", dino=self.wm.record)
        self.models = {}
        for family, condition in (("velocity", "vp_true"), ("gaussian", "gaussian_true")):
            if family in families:
                m, p, digest = dino.load_proposer(grid, condition, self.seed, self.device)
                if p["latent_cache_sha256"] != cache["output_h5_sha256"]:
                    raise RuntimeError("E1 proposer was trained on another latent cache")
                self.models[family] = (m, p)
                self.record[f"{family}_checkpoint_sha256"] = digest

    # ------------------------------------------------------------------ sources
    def source(self, row: dict):
        if "reference_index" in row:  # P1R1-OOD: independent reference, exact clean start
            if self.task not in ("pusht", "reacher"):
                raise RuntimeError("independent references exist for PushT and Reacher only")
            path = spec.indep_collection(self.task) / row["file"]
            if sha(path) != row["sha256"]:
                raise RuntimeError("independent reference hash differs")
            if self.task == "reacher":  # P1R1-OOD-REACHER: recorded states after every action
                with np.load(path, allow_pickle=False) as f:
                    qpos, qvel = f["qpos"].copy(), f["qvel"].copy()
                g = spec.INDEP_GOAL_STEP
                return ({"qpos": qpos[0], "qvel": qvel[0], "reference": True},
                        {"qpos": qpos[g], "qvel": qvel[g]}, None)
            with np.load(path, allow_pickle=False) as f:
                initial, states = f["initial_request"].copy(), f["states"].copy()
            goal = states[spec.INDEP_GOAL_STEP]
            data = {"state": initial, "proprio": initial[[0, 1, 5, 6]], "reference": True}
            target = {"state": goal, "proprio": goal[[0, 1, 5, 6]]}
            return data, target, None  # goal image: the environment's render of the goal state
        if "anygoal" in row:  # P1R1-E10: start and goal from the same AnyGoal episode, the goal 24 steps later
            if spec.E10_VARIANTS[row["anygoal"]][0] != self.task:
                raise RuntimeError("the AnyGoal test set belongs to another task")
            f = self._anygoal_file(row["anygoal"])
            g = f["data"] if "data" in f and hasattr(f["data"], "keys") else f
            e, s = row["episode_id"], row["start_step"]
            if int(f["ep_offset"][e]) + s != row["source_global_row"] or s + spec.GOAL_OFFSET > int(f["ep_len"][e]):
                raise RuntimeError("AnyGoal source row offset or episode length differs")
            if row["goal_global_row"] != row["source_global_row"] + spec.GOAL_OFFSET - 1:
                raise RuntimeError("AnyGoal goal row differs from start+24")
            data = {k: np.asarray(g[k][row["source_global_row"]]) for k in KEYS[self.task]}
            target = {k: np.asarray(g[k][row["goal_global_row"]]) for k in KEYS[self.task]}
            return data, target, None  # goal image: the environment's render of the goal state
        e, s = row["episode_id"], row["start_step"]
        if int(self.h5["ep_offset"][e]) + s != row["source_global_row"] or s + spec.GOAL_OFFSET > int(self.h5["ep_len"][e]):
            raise RuntimeError("source row offset or episode length differs")
        if row["goal_global_row"] != row["source_global_row"] + spec.GOAL_OFFSET - 1:
            raise RuntimeError("goal row differs from start+24")
        data = {k: np.asarray(self.group[k][row["source_global_row"]]) for k in KEYS[self.task]}
        if "goal_step" in row and row.get("controller") in ("cube_push", "cube_armfam"):
            # P1R1-E3A: the scripted cube pusher's state after k actions; P1R1-CONTROLS C3 (cube_armfam): the familiar
            # goal's robot joints with the pusher's cube, one composite state per start (goal_step 0)
            build = spec.E3A_BUILD if row["controller"] == "cube_push" else spec.CUBEARM_BUILD
            path = build / "references" / row["file"]
            if self.task != "cube" or sha(path) != row["sha256"]:
                raise RuntimeError("E3A reference differs")
            k = row["goal_step"]
            with np.load(path, allow_pickle=False) as f:
                goal = {"qpos": f["qpos"][k].copy(), "qvel": f["qvel"][k].copy(),
                        "privileged_block_0_pos": f["cube_pos"][k].copy(),
                        "privileged_block_0_quat": f["cube_quat"][k].copy()}
            return data, goal, None  # goal image: the render
        if "goal_step" in row:  # P1R1-GOALPROP: confirmation start, goal from the P1R1-OOD controller
            # (P1R1-GOALPROP-PUSH: from the scripted pusher, manifest column controller = push)
            root = spec.GOALPROP_PUSH_ROOT if row.get("controller") == "push" else spec.GOALPROP_ROOT
            path = root / "references" / row["file"]
            if self.task != "pusht" or sha(path) != row["sha256"]:
                raise RuntimeError("goal-property reference differs")
            with np.load(path, allow_pickle=False) as f:
                goal = f["states"][row["goal_step"]].copy()
            return data, {"state": goal, "proprio": goal[[0, 1, 5, 6]]}, None  # goal image: the render
        target = {k: np.asarray(self.group[k][row["goal_global_row"]]) for k in KEYS[self.task]}
        pixels = np.asarray(self.group["pixels"][row["goal_global_row"]])
        if pixels.dtype != np.uint8 or pixels.ndim != 3 or pixels.shape[-1] != 3:
            raise RuntimeError("goal frame interface differs")
        return data, target, pixels

    def _anygoal_file(self, cohort: str):
        """P1R1-E10: an AnyGoal test set, opened once per job after its SHA-256 is checked against the published one."""
        files = self.__dict__.setdefault("_anygoal_files", {})
        if cohort not in files:
            _, name, digest = spec.E10_VARIANTS[cohort]
            path = spec.E10_DATA / name
            if sha(path) != digest:
                raise RuntimeError(f"AnyGoal test set differs from its published SHA-256: {name}")
            files[cohort] = h5py.File(path, "r")
        return files[cohort]

    # ------------------------------------------------------------------ solvers
    def solver(self, arm: str, seeds: dict):
        from gdp_cem_models import GoalConditionedProposalSampler, ProposalCEMSolver
        from p1r1.models import GMMSampler, TemperedGaussianSampler, TemperedGMMSampler

        s = self.arm_specs[arm]
        if s["family"] == "random":  # P1R1-REFINE: the released CEM first round, ranked once
            from p1r1.refine import RefinedProposalCEMSolver

            cost = CountingCost(self.wm).to(self.device)
            solver = RefinedProposalCEMSolver(cost, proposal_sampler=None, proposal_fraction=0.0, refresh_mode="none",
                                              batch_size=1, num_samples=int(s["K"]), var_scale=1.0, n_steps=1,
                                              topk=30, device=self.device, seed=seeds["planner"],
                                              proposal_seed=seeds["planner"], return_mode="best",
                                              preserve_mean_candidate=True)
            return solver, None, cost
        if s["family"] == "cem":
            if s["scorer"] == "acid":
                cost = self.d2.D2CostModel(self.wm, arm="acid", task=self.task, planner_seed=seeds["planner"],
                                           scorer=self.acid, payload=self.acid_payload, horizon=5,
                                           record_diagnostics=True).to(self.device)
            else:
                cost = CountingCost(self.wm).to(self.device)
            solver = self.swm.solver.CEMSolver(model=cost, batch_size=1, num_samples=300, var_scale=1.0, n_steps=30,
                                              topk=30, device=self.device, seed=seeds["planner"])
            return solver, None, cost
        if s["family"] == "mppi":  # P1R1-E4: E12's PRISM PoG-MPPI; without a prior, the same MPPI alone
            from gdp_cem_e12_prism_models import PrismFixedStdMPPISolver, PrismHeadConditioner

            cost = CountingCost(self.wm).to(self.device)
            conditioner = None
            if s.get("prior"):
                head, payload = self.prism_heads[s["prior"]]
                conditioner = PrismHeadConditioner(
                    self.wm, head, p1_action_mean=torch.as_tensor(payload["p1_action_mean"], dtype=torch.float32),
                    p1_action_std=torch.as_tensor(payload["p1_action_std"], dtype=torch.float32),
                    planner_action_mean=torch.as_tensor(self.action_scaler.mean_, dtype=torch.float32),
                    planner_action_std=torch.as_tensor(self.action_scaler.scale_, dtype=torch.float32))
            m = spec.MPPI
            solver = PrismFixedStdMPPISolver(model=cost, batch_size=1, num_samples=int(s["K"]), var_scale=1.0,
                                             n_steps=m["iterations"], topk=m["topk"], temperature=m["temperature"],
                                             device=self.device, seed=seeds["planner"], prior_conditioner=conditioner,
                                             sigma_floor=m["sigma_floor"], prior_sigma_scale=m["prior_scale"])
            return solver, None, cost
        cost = CountingCost(self.wm).to(self.device)
        if s["family"] == "velocity":
            model, p = self.models["velocity"]
            sampler = GoalConditionedProposalSampler(
                self.wm, model, kind="velocity", latent_mean=p["latent_mean"], latent_std=p["latent_std"],
                action_mean=p["action_mean"], action_std=p["action_std"], robust_low=p["robust_low"],
                robust_high=p["robust_high"], inference_steps=5, schedule_steps=100,
                guidance_scale=float(s.get("guidance", 1.5)))  # P1R1-E2 varies it; every other arm uses 1.5
            stream = seeds["velocity"]
        elif s["family"] == "gaussian":
            model, p = self.models["gaussian"]
            sampler = TemperedGaussianSampler(
                self.wm, model, kind="gaussian", latent_mean=p["latent_mean"], latent_std=p["latent_std"],
                action_mean=p["action_mean"], action_std=p["action_std"], robust_low=p["robust_low"],
                robust_high=p["robust_high"], inference_steps=10, schedule_steps=100, guidance_scale=1.0,
                temperature=s["temperature"], include_mean=s["include_mean"])
            stream = seeds["gaussian"]
        else:
            modes = s.get("fixed_modes") or int(s["modes_by_task"][self.task])
            model, p = self.models[("gmm", modes)]
            common = dict(latent_mean=p["latent_mean"], latent_std=p["latent_std"], action_mean=p["action_mean"],
                          action_std=p["action_std"], robust_low=p["robust_low"], robust_high=p["robust_high"],
                          inference_steps=10, schedule_steps=100, guidance_scale=1.0)
            if "temperature" in s:  # P1R1-CONTROLS C2: within-component temperature, component means as candidates
                sampler = TemperedGMMSampler(self.wm, model, temperature=float(s["temperature"]),
                                             include_means=bool(s["include_means"]), **common)
            else:
                sampler = GMMSampler(self.wm, model, **common)
            stream = seeds["gmm"]
        k = int(s["K"])
        if s.get("refine_steps"):  # P1R1-REFINE: same first-round bank, then released CEM rounds
            from p1r1.refine import RefinedProposalCEMSolver

            solver = RefinedProposalCEMSolver(cost, proposal_sampler=sampler, proposal_fraction=1.0,
                                              refresh_mode="first", batch_size=1, num_samples=k, var_scale=1.0,
                                              n_steps=int(s["refine_steps"]), topk=30, device=self.device,
                                              seed=seeds["planner"], proposal_seed=stream,
                                              # P1R1-E7 arms name their rule; otherwise the refinement study's
                                              return_mode=s.get("return_mode") or (
                                                  "mean" if int(s["refine_steps"]) > 1 else "best"),
                                              preserve_mean_candidate=False)
            return solver, sampler, cost
        solver = ProposalCEMSolver(cost, proposal_sampler=sampler, proposal_fraction=1.0, refresh_mode="first",
                                   batch_size=1, num_samples=k, var_scale=1.0, n_steps=1, topk=min(30, k),
                                   device=self.device, seed=seeds["planner"], proposal_seed=stream,
                                   return_mode="best", preserve_mean_candidate=False)
        return solver, sampler, cost

    # ------------------------------------------------------------------ episode
    def run(self, arm: str, row: dict, cohort: str, goal_source: str = "dataset", outline: str = "native",
            cube_reset: str = "native") -> dict:
        from dtv_success_cost.episode import success as endpoint
        from dtv_success_cost_r4.native import environment  # the executed DTV-EFF1 lineage (R4)
        if outline == "dataset":  # P1R1-OUTLINE: PushT renders draw the target outline where the dataset does
            from p1r1.outline import environment
        if cube_reset == "cleared":  # P1R1-E8: Cube with MuJoCo's simulation data cleared before the state is set
            if self.task != "cube" or outline != "native":
                raise RuntimeError("the cleared reset exists for Cube with the native renderer only")
            from p1r1.cube_cleared import environment
        elif cube_reset != "native":
            raise RuntimeError(f"unknown cube_reset {cube_reset!r}")
        self._cube_reset = cube_reset  # the goal render path uses the same environment (rendered_goal)

        swm = self.swm
        seeds = spec.episode_seeds(self.task, self.seed, row["eval_index"], spec.seed_cohort(cohort))
        data, target, pixels = self.source(row)
        began = time.perf_counter()
        np.random.seed(seeds["environment"])
        torch.manual_seed(seeds["planner"])
        torch.cuda.manual_seed_all(seeds["planner"])
        world, reset = environment(self.task, data, target, seeds["environment"])
        try:
            solver, sampler, cost = self.solver(arm, seeds)
            decision_seconds: list[float] = []
            original = solver.solve

            def timed(info, init_action=None):
                torch.cuda.synchronize()
                t0 = time.perf_counter()
                out = original(info, init_action=init_action)
                torch.cuda.synchronize()
                decision_seconds.append(time.perf_counter() - t0)
                return out

            solver.solve = timed
            policy = swm.policy.WorldModelPolicy(
                solver, swm.PlanConfig(horizon=5, receding_horizon=5, action_block=5),
                process={"action": self.action_scaler}, transform=self.transform)
            world.set_policy(policy)
            construction = time.perf_counter() - began
            reset()
            native = world.envs.unwrapped.envs[0].unwrapped
            init_error = self._verify_initial(native, data)
            initial = self._evidence(native)
            initial_predicate = endpoint(self.task, initial)
            if self._native_success(native) != initial_predicate:
                raise RuntimeError("initial native endpoint disagreement")
            # P1R1-OOD, and P1R1-RENDER with goal_source="render": the environment's render of the goal
            # state on separate fresh physics at reset, in place of the dataset goal frame.
            if pixels is None or goal_source == "render":
                goal = self.rendered_goal(world, row, target, seeds, start=data)
                if goal.dtype != np.uint8 or goal.shape[:2] != (1, 1) or goal.shape[-1] != 3:
                    raise RuntimeError(f"rendered goal interface differs: {goal.dtype} {goal.shape}")
            else:
                goal = pixels[None, None]
            success, reason, actions = False, "budget", 0
            for step in range(spec.BUDGET):
                decision = step % spec.CADENCE == 0
                before = len(decision_seconds)
                info = dict(world.infos)  # copy: the policy converts entries in place
                info["goal"] = goal  # exact dataset goal frame (start+24), as in E11 and DTV-EFF1
                action = policy.get_action(info)
                if (len(decision_seconds) > before) != decision:
                    raise RuntimeError("planning cadence changed")
                if not np.isfinite(np.asarray(action)).all():
                    raise RuntimeError("non-finite delivered action")
                world.states, world.rewards, terminated, truncated, world.infos = world.envs.step(action)
                actions = step + 1
                evidence = self._evidence(native)
                found = endpoint(self.task, evidence)
                if found != self._native_success(native):
                    raise RuntimeError("native success and independent endpoint differ")
                if found:
                    success, reason = True, "success"
                    break
                if bool(terminated[0]) or bool(truncated[0]):
                    reason = "terminated" if bool(terminated[0]) else "truncated"
                    break
            history = sampler.diagnostic_history if sampler is not None else []
            k = self.arm_specs[arm].get("K")
            rounds = int(self.arm_specs[arm].get("refine_steps") or 1)
            refine = {}
            if self.arm_specs[arm]["family"] == "mppi":  # P1R1-E4: MPPI iterations and the prior's spread
                rounds = spec.MPPI["iterations"]
                prior = getattr(solver, "prior_conditioner", None)
                refine = {"mppi_iterations": rounds, "prior_sigma_mean": (
                    float(np.mean([h["sigma_mean"] for h in prior.diagnostic_history])) if prior is not None
                    and prior.diagnostic_history else None)}
            if hasattr(solver, "decision_costs"):  # P1R1-REFINE diagnostics (predicted costs per decision)
                refine = {"refine_rounds": rounds, "decision_costs": solver.decision_costs}
            return {
                **refine,
                **({"goal_source": "render"} if goal_source == "render" else {}),
                **(self._start_render_diff if self.task == "cube" and goal_source == "render" else {}),
                **({"outline": "dataset"} if outline == "dataset" else {}),
                **({"cube_reset": "cleared"} if cube_reset == "cleared" else {}),
                **({"goal_step": row["goal_step"], "reference_file": row["file"]} if "goal_step" in row else {}),
                **({"controller": row["controller"]} if "controller" in row else {}),
                **({"anygoal": row["anygoal"]} if "anygoal" in row else {}),
                **({"world_model": "dino"} if self.world_model == "dino" else {}),
                "study": spec.STUDY, "cohort": cohort, "task": self.task, "seed": self.seed, "arm": arm,
                "eval_index": row["eval_index"], "episode_id": row.get("episode_id"),
                "start_step": row.get("start_step"), "reference_index": row.get("reference_index"),
                "success": bool(success), "reason": reason, "actions": actions,
                "initial_predicate": bool(initial_predicate),
                "decisions": len(decision_seconds), "decision_seconds": decision_seconds,
                "wm_cost_calls": int(getattr(cost, "call_count", len(decision_seconds) * (30 if k is None else 1))),
                "candidates_per_decision": 9000 if k is None else int(k) * rounds,
                "boundary_fraction_max": max((h["boundary_fraction"] for h in history), default=None),
                "diversity_min": finite_or_none(min((h["mean_coordinate_std"] for h in history), default=None)),
                "proposal_calls": len(history),
                "construction_seconds": construction,
                "initialization_max_abs_error": float(init_error),
                "episode_seconds": time.perf_counter() - began,
                "seeds": seeds,
            }
        finally:
            world.close()

    def rendered_goal(self, world, row: dict, target: dict, seeds: dict, start: dict | None = None) -> np.ndarray:
        """The environment's render of the goal state, in place of a dataset goal frame.

        PushT renders it at reset on separate fresh physics (pusht_fresh_initialization). Reacher
        (P1R1-OOD-REACHER) and Cube (P1R1-E3A) render it here on a separate fresh environment set to the goal state,
        through the same path that renders the start. On Cube the start state is rendered the same way first and
        must match the episode's own start frame, within spec.E3A_RENDER_TOLERANCE (P1R1-E3A amendment 3: GPU
        rendering noise of one intensity level in a few pixels); the difference is recorded with every episode. Workers
        run every arm of a start in turn, so the last start's render is cached; the global NumPy and torch random
        states are restored.
        """
        if self.task == "pusht":
            return np.asarray(world.infos["goal"]).copy()
        if self.task not in ("reacher", "cube"):
            raise RuntimeError("rendered goals exist for PushT, Reacher and Cube only")
        key = (row.get("reference_index"), row.get("episode_id"), row.get("start_step"), row["eval_index"],
               row.get("goal_step"))
        if key not in self._goal_cache:
            from dtv_success_cost_r4.native import environment
            if getattr(self, "_cube_reset", "native") == "cleared":  # P1R1-E8: the episode's own (cleared) environment
                from p1r1.cube_cleared import environment

            def render(state):
                w, reset = environment(self.task, state, state, seeds["environment"])
                try:
                    reset()
                    return np.asarray(w.infos["pixels"]).copy()
                finally:
                    w.close()

            np_state, torch_state = np.random.get_state(), torch.random.get_rng_state()
            cuda_state = torch.cuda.get_rng_state_all() if torch.cuda.is_available() else None
            try:
                if self.task == "cube":
                    if start is None:
                        raise RuntimeError("the start-frame check needs the start state")
                    d = np.abs(render(start).astype(np.int16) - np.asarray(world.infos["pixels"]).astype(np.int16))
                    diff = {"start_render_equal": bool(d.max() == 0),
                            "start_render_pixels_differing": int((d.max(axis=-1) > 0).sum()),
                            "start_render_max_abs": int(d.max())}
                    tol = spec.E3A_RENDER_TOLERANCE
                    if diff["start_render_max_abs"] > tol["levels"] or diff["start_render_pixels_differing"] > tol["pixels"]:
                        raise RuntimeError(f"the goal render path does not reproduce the episode's start frame: {diff}")
                    self._start_render_diff = diff
                image = render(target)
            finally:
                np.random.set_state(np_state)
                torch.random.set_rng_state(torch_state)
                if cuda_state is not None:
                    torch.cuda.set_rng_state_all(cuda_state)
            self._goal_cache = {key: image}
        return self._goal_cache[key]

    def _verify_initial(self, native, data):
        if self.task == "pusht" and data.get("reference"):  # P1R1-OOD amendment 1
            return verify_reference_pusht(native._get_obs(), data["state"], native.block.center_of_gravity)
        if self.task == "pusht":  # DTV-EFF1 R4: exact except the Pymunk CoG round trip (bounded)
            from dtv_success_cost_r4.initialization import verify_pusht_initialization

            return verify_pusht_initialization(native._get_obs(), data["state"],
                                               native.block.center_of_gravity)["max_absolute_error"]
        d = native.env.physics.data if self.task == "reacher" else native._data
        if not (np.allclose(d.qpos, data["qpos"], rtol=0, atol=1e-12)
                and np.allclose(d.qvel, data["qvel"], rtol=0, atol=1e-12)):
            raise RuntimeError("source physical initialization changed")
        return float(max(np.abs(d.qpos - data["qpos"]).max(), np.abs(d.qvel - data["qvel"]).max()))

    def _evidence(self, n):
        if self.task == "pusht":
            current, target = n._get_obs(), n.goal_state
        elif self.task == "reacher":
            current, target = n.env.physics.data.qpos.copy(), n.env.task.target_qpos.copy()
        else:
            current = n._data.joint("object_joint_0").qpos[:3].copy()
            target = n._data.mocap_pos[n._cube_target_mocap_ids[0]].copy()
        return {"current": np.asarray(current).tolist(), "target": np.asarray(target).tolist()}

    def _native_success(self, n) -> bool:
        if self.task == "pusht":
            e = self._evidence(n)
            return bool(n.eval_state(np.array(e["target"]), np.array(e["current"]))[0])
        if self.task == "reacher":
            return n.env.task.get_termination(n.env.physics) is not None
        return bool(n._success)

    def close(self):
        self.h5.close()
        for f in self.__dict__.get("_anygoal_files", {}).values():
            f.close()
