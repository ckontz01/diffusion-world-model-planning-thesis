"""Development selection, execution checks and secondary analyses from the released rows."""
import json

import numpy as np
import pandas as pd

from analyze import BLOCKS, GRID, REPS, SEED, read_screen, require

TRIAL = ["study", "goal", "index", "block", "arm", "weight"]
OPEN = TRIAL[:4]
DEV = ["task", "goal", "index", "episode", "start", "lambda"]
GOALS = (("cube", "F"), ("pusht", "F"), ("pusht", "M16"))


def read_json(path):
    return json.loads(path.read_bytes())


def check_openings(data):
    trials = pd.read_csv(data / "trials.csv")
    outcomes = pd.read_csv(data / "decisions.csv", float_precision="round_trip")
    openings = pd.read_csv(data / "openings.csv")
    batches = pd.read_csv(data / "batches.csv")
    require((len(trials), len(outcomes), len(openings), len(batches)) == (25200, 25200, 3600, 450),
            "Wrong trial, opening or batch count")
    pairs = trials.merge(outcomes, on=TRIAL, validate="one_to_one")
    pairs = pairs.merge(openings, on=OPEN + ["episode", "start"], validate="many_to_one")
    require(len(pairs) == len(trials) and pairs[OPEN].drop_duplicates().shape[0] == len(openings),
            "Missing decision, start or opening")
    require(pairs.success25.eq(pairs.success.eq(1) & pairs.actions.le(25)).all(), "Command 25 mismatch")
    require(pairs.t0.isin([0, 1]).all() and not pairs.loc[pairs.study.eq("cube"), "t0"].any(),
            "Invalid initial status")
    require(pairs.min_sd.isna().eq(pairs.arm.eq("plain")).all(), "Wrong missing spreads")
    require(np.isfinite(pairs.min_sd.dropna()).all() and (pairs.min_sd.dropna() >= 0).all(),
            "Invalid penalty spreads")
    require((np.isfinite(pairs.first_seconds) & pairs.first_seconds.gt(0)).all(), "Invalid time")
    collisions = openings.groupby(["study", "index", "block"])[
        ["environment_seed", "planner_seed", "opening_sha256", "initial_sha256", "episode", "start"]
    ].nunique()
    require(len(collisions) == 1800 and collisions.eq(1).all().all(), "Goals have different openings")
    require(openings.groupby(["study", "index", "block"]).goal.nunique().eq(2).all(),
            "Expected paired goals")
    batch_keys = ["batch", "study", "goal", "block"]
    sizes = pairs.groupby(batch_keys).size().rename("size").reset_index()
    checked = batches.merge(sizes, on=batch_keys, validate="one_to_one")
    require(len(checked) == len(batches) and checked.episodes.eq(checked["size"]).all(),
            "Test batches do not reconcile")
    require(batches.groupby("study").world_sha256.nunique().eq(1).all(), "Unmatched world models")
    for frame in (pairs, batches):
        for key in frame.columns:
            if key.endswith("_sha256"):
                require(frame[key].str.fullmatch("[0-9a-f]{64}", na=False).all(), "Bad digest in " + key)
    return pairs, batches


def check_development(data, pairs, selected):
    grid = pd.DataFrame(read_json(data / "dev.json"))
    copy = pd.read_csv(data / "copy_dev.csv")
    totals = read_json(data / "counts.json")
    require(len(grid) == len(copy) == 1350 and grid.block.eq(6101).all() and copy.seed.eq(6101).all(),
            "Unexpected development size or seed")
    require(grid.groupby(["task", "index", "goal"])[
        ["opening_sha256", "opening_cost_sha256", "episode", "start", "t0"]
    ].nunique().eq(1).all().all(), "Mismatched development openings")
    for part, penalty in ((grid, "vae"), (copy, "d_free")):
        require(part.arm.eq(np.where(part["lambda"].eq(0), "plain", penalty)).all(),
                "Wrong development arm")
        require(set(part["lambda"]) == set(GRID) and part.success50.isin([0, 1]).all(),
                "Unexpected development conditions")
    paired = grid.merge(copy, on=DEV, suffixes=("_vae", "_copy"), validate="one_to_one")
    zeros = paired["lambda"].eq(0)
    require(len(paired) == 1350 and paired.t0_vae.eq(paired.t0_copy).all() and
            paired.loc[zeros, "success50_vae"].eq(paired.loc[zeros, "success50_copy"]).all(),
            "Archived development starts or plain results differ")
    for i, (task, goal) in enumerate(GOALS):
        group = grid.loc[grid.task.eq(task) & grid.goal.eq(goal)]
        require(len(group) == 450 and group.groupby("index")["lambda"].nunique().eq(9).all(),
                "Incomplete development grid")
        dev_counts = group.groupby("lambda").success50.sum().to_dict()
        require(dev_counts == {float(k): v for k, v in totals[str(i)].items()}, "VAE totals differ")
    rows = []
    for task, n in (("cube", 50), ("pusht", 100)):
        dev = paired[paired.task == task]
        test = pairs[pairs.study == ("cube" if task == "cube" else "push")]
        require(dev["index"].nunique() == dev.episode.nunique() == 50 and
                not set(dev.episode).intersection(test.episode), "Development overlaps test")
        tally = dev.groupby("lambda")[["success50_copy", "success50_vae"]].sum().sort_index()
        for method, expected in (("copy", .25 if task == "cube" else .1), ("vae", selected[task])):
            values = tally["success50_" + method]
            best = values.idxmax()
            require(best == expected, "Failed to reproduce " + method + " weight for " + task)
            rows.extend(dict(task=task, method=method, weight=weight, successes=int(value), trials=n,
                             selected=weight == best) for weight, value in values.items())
    return pd.DataFrame(rows)


def interval(delta, level, goals=1):
    """Separate direct-index bootstrap for validating paired contrasts, bounded memory."""
    n = len(delta)
    rng = np.random.default_rng(SEED)
    values = np.empty(REPS, dtype=np.int64)
    for begin in range(0, REPS, 1000):
        ids = rng.integers(0, n, size=(1000, n), dtype=np.int64)
        values[begin:begin + 1000] = delta[ids].sum(axis=1)
    tail = (100 - level) / 200
    ends = np.quantile(values, [tail, 1 - tail], method="linear")
    return np.r_[delta.sum(), ends] * 100. / (n * goals * len(BLOCKS))


def diagnostics(data, pairs, estimates):
    screen = read_screen(data / "screen.json").set_index("eval_index")
    require(len(screen) == 300 and screen.included.all(), "Missing scripted starts")

    def cube(goal, arm, weight=.25):
        rows = pairs[(pairs.study == "cube") & (pairs.goal == goal) &
                     (pairs.arm == arm) & (pairs.weight == weight)]
        panel = rows.pivot(index="index", columns="block", values="success").sort_index()
        require(panel.index.equals(screen.index) and tuple(panel.columns) == BLOCKS and
                panel.notna().all().all(), "Incomplete Cube comparison")
        return panel.sum(axis=1).to_numpy()

    recorded = cube("F", "d_free") - cube("F", "plain", 0)
    scripted = cube("P24", "d_free") - cube("P24", "plain", 0)
    command = cube("P24", "d_act") - cube("P24", "d_free")
    shift = scripted - recorded
    controls = estimates[(estimates.goals == "P24-F") & (estimates.contrast == "copy_gain")]
    masks = {"eligible": screen.included, "within5": screen.within5, "pushed": screen.pushed,
             "no_push": ~screen.pushed}
    for subset, mask in masks.items():
        row = controls[controls.subset.eq(subset)].iloc[0]
        require(row.starts == mask.sum() and np.allclose(interval(shift[mask], row.confidence),
                [row.pp, row.low, row.high]), "Change in gain differs on " + subset)
    for row in estimates.loc[estimates.contrast.eq("copy_minus_vae")].itertuples():
        goals = row.goals.split("+")
        part = pairs[pairs.study.eq(row.task) & pairs.goal.isin(goals)]
        arrays = []
        for arm, weight in (("d_free", row.copy_weight), ("vae", row.vae_weight)):
            wide = part[part.arm.eq(arm) & part.weight.eq(weight)].pivot(
                index="index", columns=["goal", "block"], values="success").sort_index()
            require(wide.shape == (300, 3 * len(goals)) and wide.notna().all().all(),
                    "Unpaired state-reconstruction comparison")
            arrays.append(wide.sum(axis=1).to_numpy())
        values = interval(arrays[0] - arrays[1], row.confidence, len(goals))
        require(np.allclose(values, [row.pp, row.low, row.high]), "State-reconstruction interval differs")

    # This split was chosen after the two planned tests.
    drop = screen.initial_z - screen.final_z
    horizontal2 = screen.scripted_m ** 2 - drop ** 2
    require((drop >= -.04).all() and (horizontal2 >= -1e-12).all(), "Invalid height or distance")
    height = []
    for label, mask in (("drop > 4 cm", drop > .04), ("within 4 cm", drop.abs() <= .04)):
        for name, vec in (("copy over plain, recorded", recorded),
                          ("copy over plain, scripted", scripted),
                          ("change in gain", shift), ("commands given copy, scripted", command)):
            pp, lo, hi = interval(vec[mask], 95)
            height.append(dict(height=label, starts=int(mask.sum()), contrast=name, pp=pp, low=lo, high=hi))
    return pd.DataFrame(height), int((horizontal2 > .04 ** 2).sum())


def resource_use(data, pairs, batches, selected):
    fits = read_json(data / "training.json")
    require(len(fits) == 6 and {(f["task"], f["seed"]) for f in fits} ==
            {(task, seed) for task in selected for seed in BLOCKS}, "Wrong training fits")
    require(all(f["status"] == "ok" and not f["smoke"] and f["step"] == 100000 for f in fits),
            "Wrong VAE training endpoint")
    alloc = pd.read_csv(data / "allocations.csv")
    require(alloc.gpus.isin([0, 1]).all() and alloc.seconds.ge(0).all(), "Invalid allocations")
    category = {"goals": "Scripted goals, rendering and tests", "render": "Scripted goals, rendering and tests",
                "scripted test": "Scripted goals, rendering and tests",
                "scripted pilot": "Pilots and retries", "VAE pilot": "Pilots and retries",
                "VAE training": "VAE training", "VAE development": "VAE development", "VAE test": "VAE test"}
    active = alloc[alloc.gpus.gt(0)].copy()
    active["group"] = active.stage.map(category)
    require(active.group.notna().all(), "Unknown GPU allocation")
    totals = active.groupby("group").seconds.sum()
    hours = pd.DataFrame({"stage": totals.index, "gpu_seconds": totals.values,
                          "gpu_hours": totals.values / 3600.})
    hours.loc[len(hours)] = ["Total", int(totals.sum()), totals.sum() / 3600.]
    new = batches[(batches.goal == "P24") | (batches.episodes == 100)]
    require(new.episodes.sum() == 9900 and new.device.eq("NVIDIA RTX A5000").all(),
            "Unexpected evaluation batches")
    timing = pairs[pairs.arm.eq("vae")].groupby(["study", "weight"]).first_seconds.agg(
        trials="size", median_seconds="median").reset_index()
    timing["tuned"] = timing.weight.eq(timing.study.map({"cube": selected["cube"], "push": selected["pusht"]}))
    require(timing.tuned.sum() == 2, "Expected two tuned VAE medians")
    peaks = {"training": max(f["peak_allocated_bytes"] for f in fits) / 2**30,
             "testing": float(new.peak_allocated_bytes.max()) / 2**30}
    return hours, timing, peaks


def run_checks(data, doc):
    pairs, batches = check_openings(data)
    weights = check_development(data, pairs, doc["selection"])
    intervals = pd.DataFrame(doc["contrasts"])
    require(len(intervals) == 72 and intervals.primary.sum() == 2, "Unexpected number of contrasts")
    heights, horizontal = diagnostics(data, pairs, intervals)
    hours, times, peaks = resource_use(data, pairs, batches, doc["selection"])
    tables = {"rates": pd.DataFrame(doc["rates"]), "contrasts": intervals,
              "exploratory_height": heights, "development": weights, "compute": hours,
              "first_solve": times}
    return tables, horizontal, peaks
