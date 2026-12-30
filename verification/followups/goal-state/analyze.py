"""Statistics for paired goal changes and state reconstruction. Use verify.py."""
from __future__ import annotations

import hashlib
import json

import numpy as np
import pandas as pd

SEED, REPS = 20261230, 50_000
BLOCKS = (6101, 6102, 6103)
GRID = (0., .005, .04, .07, .10, .25, .50, 1., 2.)
FIELDS = "study goal index block arm weight success actions episode start".split()
CELL = ["study", "goal", "arm", "weight"]
ARMS = ("plain", "p_free", "p_act", "d_free", "d_act")
LABELS = dict(plain="Plain", p_free="State only", p_act="Commands only",
              d_free="Copy only", d_act="Both", vae="State VAE")

# Anchors from the original four-input test and the PushT weight follow-up.
# Hash sorted (index,episode,start) as little-endian 64-bit integers.
STARTS = dict(cube="6cff63b67fafac9430fd328786869777da9cee9894d9d4bc6df090080bfd7d66",
              push="0b34493399d89114812d64797af50a8b474ae0937ac6262847cce7b458dc33a5")
# First 16 hex characters of SHA256 of (success50,actions) in index,block order.
# These check reused records only. No fixed outcomes for new conditions.
ARCHIVE = {
    ("cube", "F"): dict(plain="f577c913b2be7caa", p_free="0dd942b175b8b7f0",
                        p_act="9cb593e5c0e834b5", d_free="e94eb2dd4cb2490a", d_act="5678f52290ba33d2"),
    ("push", "F"): dict(plain="1869a171a3eeb987", p_free="6d4cc99021e34e13", p_act="db5b90f948aae8d0",
                        d_free="7f58ea422642803b", d_act="fb5aecc17207eb9d", tuned="17576486f9f2e6a7"),
    ("push", "M16"): dict(plain="f6e1265c3af31165", p_free="7f017abfe678b3f5", p_act="097641552d441dc5",
                          d_free="be9802336e4f8b8b", d_act="311766eff448ecdc", tuned="c2c27c9b92d49b65"),
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(frame, columns):
    return hashlib.sha256(frame[columns].to_numpy(dtype="<i8").tobytes()).hexdigest()


def integers(frame, fields):
    for k in fields:
        x = pd.to_numeric(frame[k], errors="raise")
        require(x.notna().all() and (x >= 0).all() and (x == x.astype("int64")).all(),
                f"Invalid nonnegative integers in {k}")
        frame[k] = x.astype("int64")


def read_screen(path):
    raw = json.loads(path.read_bytes())
    require(isinstance(raw, list) and len(raw) == 300, "Expected 300 screened Cube starts")
    s = pd.DataFrame(raw)
    integers(s, ["eval_index", "episode_id", "start_step"])
    require(s.eval_index.is_unique and s.episode_id.is_unique, "Repeated screen episode or index")
    if {"goal_global_row", "source_global_row"} <= set(s):
        integers(s, ["goal_global_row", "source_global_row"])
        require((s.goal_global_row - s.source_global_row == 24).all(), "Recorded goal offset mismatch")
    for k in ("recorded_m", "scripted_m"):
        s[k] = pd.to_numeric(s[k], errors="raise")
        require(np.isfinite(s[k]).all() and (s[k] >= 0).all(), f"Invalid {k}")
    for k in ("pushed", "included"):
        require(s[k].dtype == bool, f"Expected booleans in {k}")
    require((s.recorded_m > .04).all(), "A recorded goal was initially met")
    require((s.included == (s.scripted_m > .04)).all(), "Scripted inclusion differs from >4 cm rule")
    require(s.included.all(), "Expected the complete screened cohort")
    s["within5"] = (s.scripted_m - s.recorded_m).abs() <= .05
    return s.sort_values("eval_index").reset_index(drop=True)


def read_trials(folder, screen):
    selected = json.loads((folder / "selection.json").read_bytes())
    for k in ("cube", "pusht"):
        require(type(selected.get(k)) in (float, int) and selected[k] in GRID,
                f"Missing or invalid frozen choice for {k}")
    weights = {"cube": float(selected["cube"]), "push": float(selected["pusht"])}
    df = pd.read_csv(folder / "trials.csv", usecols=FIELDS)
    integers(df, ["index", "block", "episode", "start", "success", "actions"])
    df["weight"] = pd.to_numeric(df.weight, errors="raise").astype(float)
    require(df.notna().all().all() and df.weight.isin(GRID).all(), "Missing field or invalid weight")
    require(df.success.isin([0, 1]).all() and df.actions.between(1, 50).all()
            and ((df.success == 1) | (df.actions == 50)).all(), "Invalid outcome or stopping time")
    require(df.block.isin(BLOCKS).all(), "Invalid block seed")
    require(not df.duplicated(CELL + ["index", "block"]).any(), "Duplicate paired trial")
    indices = {}
    for task in ("cube", "push"):
        keys = df.loc[df.study == task, ["index", "episode", "start"]].drop_duplicates()
        keys = keys.sort_values("index").reset_index(drop=True)
        require(len(keys) == 300 and keys["index"].is_unique and keys.episode.is_unique,
                f"Invalid or inconsistent {task} test keys")
        require(digest(keys, ["index", "episode", "start"]) == STARTS[task],
                f"Wrong {task} test starts")
        if task == "cube":
            require(np.array_equal(keys.to_numpy(), screen[["eval_index", "episode_id", "start_step"]].to_numpy()),
                    "Screen and Cube trial identities differ")
        indices[task] = keys["index"].to_numpy()
    indices["script"] = screen.loc[screen.included, "eval_index"].to_numpy()
    required = set()
    for task, goal in (("cube", "F"), ("cube", "P24"), ("push", "F"), ("push", "M16")):
        if goal == "P24" and not len(indices["script"]):
            continue
        required.add((task, goal, "plain", 0.))
        required.add((task, goal, "d_free", .25))
        if task == "push":
            required.add((task, goal, "d_free", .10))
        for arm in ("d_act", "p_act", "p_free"):
            required.add((task, goal, arm, .25))
        if goal != "P24":
            for w in {.25, weights[task]} - {0.}:
                required.add((task, goal, "vae", w))
    groups = df.groupby(CELL, sort=True)
    observed = set(groups.groups)
    require(required == observed, f"Missing or unexpected cells: {sorted(required ^ observed)}")

    cells = {}
    for key, group in groups:
        task, goal, arm, w = key
        expected = indices["script" if goal == "P24" else task]
        g = group.sort_values(["index", "block"])
        require(np.array_equal(g["index"], np.repeat(expected, 3))
                and np.array_equal(g.block, np.tile(BLOCKS, len(expected))),
                f"Incomplete index-by-seed pairing for {key}")
        if (task, goal) in ARCHIVE and arm != "vae":
            code = "tuned" if arm == "d_free" and w == .10 else arm
            require(digest(g, ["success", "actions"])[:16] == ARCHIVE[task, goal][code],
                    f"Archived outcomes differ for {key}")
        cells[key] = g.success.to_numpy().reshape(len(expected), 3)
    return cells, weights, len(df)


def intervals(sums, denominator, levels):
    """Integer sums over all goals and blocks within a start, jointly resampled."""
    n, k = sums.shape
    rng = np.random.Generator(np.random.PCG64(SEED))
    draws = np.empty((REPS, k), dtype=np.int64)
    for begin in range(0, REPS, 1000):
        batch = min(REPS - begin, 1000)
        idx = rng.integers(0, n, size=(batch, n))
        # Count repeats of each sampled start without expanding a third (arm) axis.
        idx += n * np.arange(batch)[:, None]
        multiplicity = np.bincount(idx.ravel(), minlength=batch * n).reshape(batch, n)
        draws[begin:begin + batch] = multiplicity @ sums
    result = []
    for j, level in enumerate(levels):
        tail = (100. - level) / 200.
        cuts = np.quantile(draws[:, j], [tail, 1. - tail], method="linear")
        result.append((cuts * 100. / denominator).tolist())
    return result


def summarize_screen(screen):
    rows = []
    for tag, part in [("screened", screen), ("included", screen[screen.included]),
                      ("excluded", screen[~screen.included])]:
        row = dict(subset=tag, starts=len(part), pushed=int(part.pushed.sum()),
                   within5=int(part.within5.sum()))
        for key in ("recorded_m", "scripted_m"):
            values = np.quantile(100 * part[key], [0, .25, .5, .75, 1]).tolist() if len(part) else None
            row[key[:-2] + "_cm"] = values
        rows.append(row)
    return rows


def compute(cells, weights, screen):
    rates, contrasts, omissions = [], [], []

    def summarize(panel, arrays, effects, primary=None):
        # All input arrays are (start, goal, seed), sorted by evaluation index.
        shape = next(iter(effects.values())).shape
        n, g, b = shape
        require(b == 3 and all(a.shape == shape for a in list(arrays.values()) + list(effects.values())),
                f"Unpaired contrast in {panel}")
        if not n:
            omissions.append(panel)
            return
        total = n * g * b
        basic = dict(**panel, starts=n, trials=total)
        for arm, x in arrays.items():
            counts = {f"n_{seed}": int(x[:, :, i].sum()) for i, seed in enumerate(BLOCKS)}
            rates.append(dict(**basic, arm=arm, successes=int(x.sum()), pct=100. * int(x.sum()) / total, **counts))
        values = np.column_stack([x.sum(axis=(1, 2)) for x in effects.values()])
        levels = [97.5 if k == primary else 95. for k in effects]
        bounds = intervals(values, total, levels)
        for (name, x), level, (lo, hi) in zip(effects.items(), levels, bounds):
            per_seed = {f"pp_{seed}": 100. * int(x[:, :, i].sum()) / (n * g) for i, seed in enumerate(BLOCKS)}
            contrasts.append(dict(**basic, contrast=name, primary=name == primary, confidence=level,
                                  net=int(x.sum()), pp=100. * int(x.sum()) / total, low=lo, high=hi,
                                  positive=int((x > 0).sum()), negative=int((x < 0).sum()), **per_seed))

    included = screen.included.to_numpy()
    flags = screen[screen.included]
    subsets = {"eligible": np.ones(len(flags), dtype=bool), "within5": flags.within5.to_numpy(),
               "pushed": flags.pushed.to_numpy(), "no_push": ~flags.pushed.to_numpy()}
    for subset, mask in subsets.items():
        by_goal = {}
        for goal in ("F", "P24"):
            a = {}
            for arm in ARMS:
                if not len(flags):
                    x = np.empty((0, 3), dtype=np.int64)
                else:
                    x = cells["cube", goal, arm, 0. if arm == "plain" else .25]
                a[arm] = (x[included] if goal == "F" and len(flags) else x)[mask, None, :]
            copy = a["d_free"] - a["plain"]
            with_copy = a["d_act"] - a["d_free"]
            without_copy = a["p_act"] - a["p_free"]
            by_goal[goal] = dict(copy_gain=copy, commands_with_copy=with_copy,
                                 commands_without_copy=without_copy, reduction=without_copy - with_copy)
            summarize(dict(experiment="controller", task="cube", goals=goal, subset=subset, weights="fixed"),
                      a, by_goal[goal])
        shifts = {k: by_goal["P24"][k] - v for k, v in by_goal["F"].items()}
        summarize(dict(experiment="controller", task="cube", goals="P24-F", subset=subset, weights="fixed"),
                  {}, shifts, "copy_gain" if subset == "eligible" else None)

    for task, goals in (("cube", ["F"]), ("push", ["F", "M16"])):
        for scheme in ("tuned", "fixed"):
            cw = .10 if task == "push" and scheme == "tuned" else .25
            vw = weights[task] if scheme == "tuned" else .25
            for which in ([goals] if task == "cube" else [goals, ["F"], ["M16"]]):
                a = {name: np.stack([cells[task, goal, arm, w] for goal in which], axis=1)
                     for name, arm, w in (("plain", "plain", 0.), ("d_free", "d_free", cw),
                                          ("vae", "vae" if vw else "plain", vw))}
                effects = dict(copy_minus_vae=a["d_free"] - a["vae"],
                               copy_gain=a["d_free"] - a["plain"], vae_gain=a["vae"] - a["plain"])
                panel = dict(experiment="reconstruction", task=task, goals="+".join(which),
                             subset="all", weights=scheme, copy_weight=cw, vae_weight=vw)
                summarize(panel, a, effects, "copy_minus_vae" if task == "cube" and scheme == "tuned" else None)
    return rates, contrasts, omissions


def markdown(doc):
    rates, rows = doc["rates"], doc["contrasts"]
    def ci(row):
        return f"{row['pp']:+.2f} [{row['low']:+.2f}, {row['high']:+.2f}]"

    def rates_for(row):
        return {r["arm"]: f"{r['successes']}/{r['trials']}" for r in rates
                if all(r[k] == row[k] for k in ("experiment", "goals", "subset", "task", "weights"))}

    def fmt_dist(values):
        return "—" if values is None else f"{values[2]:.2f} [{values[0]:.2f}, {values[4]:.2f}]"

    lines = ["# Scripted Cube goals and state reconstruction", "",
             f"The two analyses use {doc['trial_rows']:,} trial records across seeds 6101–6103. "
             "All differences are in percentage points of success within 50 commands.", "",
             "## Primary contrasts", "",
             "| Contrast | Starts | Estimate and 97.5% interval |",
             "|---|---:|---:|"]
    for row in rows:
        if row["primary"]:
            label = ("Change in copy-only gain, scripted minus recorded Cube" if row["experiment"] == "controller"
                     else "Tuned copy-only minus tuned state VAE, recorded Cube")
            lines.append(f"| {label} | {row['starts']} | {ci(row)} |")
    if not doc["screen"][1]["starts"]:
        lines += ["", "No scripted targets passed screening. The first primary comparison is undefined."]
    lines += ["", "## Cube controller goals", "",
              "Each recorded target was more than 4 cm from reset. We kept each scripted target more "
              "than 4 cm from that same reset. Distances are straight-line displacements at command 24, "
              "shown as median [minimum, maximum] in cm.", "",
              "| Subset | Starts | Entered push phase | Displacements within 5 cm | Recorded | Scripted |",
              "|---|---:|---:|---:|---:|---:|"]
    for row in doc["screen"]:
        lines += [f"| {row['subset']} | {row['starts']} | {row['pushed']} | {row['within5']} | "
                  f"{fmt_dist(row['recorded_cm'])} | {fmt_dist(row['scripted_cm'])} |"]
    lines += ["", "The phase flag records controller behavior. Releasing a held cube can also move it. "
              "Goal images, displacement and grasp can all differ between the two goals.", "",
              "All four verifiers use weight 0.25. F denotes recorded goals and P24 denotes scripted goals. "
              "For each subset we compare the same starts on both sides.", "",
              "| Subset | Goal | " + " | ".join(LABELS[k] for k in ARMS) + " |",
              "|---|---|---:|---:|---:|---:|---:|"]
    ctr = [r for r in rows if r["experiment"] == "controller"]
    for row in ctr:
        if row["contrast"] == "copy_gain" and row["goals"] != "P24-F":
            a = rates_for(row)
            lines += [f"| {row['subset']} | {row['goals']} | " + " | ".join(a[k] for k in ARMS) + " |"]
    lines += ["", "Copy gain compares copy-only with plain CEM. Reduction subtracts the command gain "
              "with the copy from the command gain without it. P24−F subtracts the recorded contrast "
              "from the scripted contrast. The full-sample P24−F copy gain has a 97.5% interval. "
              "All other entries below use 95% descriptive intervals. The within5, pushed and no_push subsets "
              "are exploratory.", "",
              "| Subset | Goal | Copy gain | Commands with copy | Commands without copy | Reduction |",
              "|---|---|---:|---:|---:|---:|"]
    for row in ctr:
        if row["contrast"] != "copy_gain":
            continue
        values = [ci(r) for r in ctr if (r["subset"], r["goals"]) == (row["subset"], row["goals"])]
        lines += [f"| {row['subset']} | {row['goals']} | " + " | ".join(values) + " |"]
    if doc["omissions"]:
        empty = sorted(set(r["subset"] for r in doc["omissions"]))
        lines += ["", "No eligible starts in " + ", ".join(empty) + ". Corresponding estimates are undefined."]
    lines += ["", "## State reconstruction", "",
              "The VAE reconstructs individual predicted states. Copy-only scores changes between states. "
              "Weights were selected separately. Zero uses the plain result. The fixed-weight rows "
              "use 0.25 for each verifier. F+M16 averages both PushT goals within each start.", "",
              "| Task | Goal | Weights | Copy λ | VAE λ | Plain | Copy only | State VAE | "
              "Copy − VAE | Copy − plain | VAE − plain |",
              "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    rec = [r for r in rows if r["experiment"] == "reconstruction"]
    for row in rec:
        if row["contrast"] != "copy_minus_vae":
            continue
        a = rates_for(row)
        values = [ci(r) for r in rec if all(r[k] == row[k] for k in ("task", "weights", "goals"))]
        label = "Cube" if row["task"] == "cube" else "PushT"
        lines += [f"| {label} | {row['goals']} | {row['weights']} | {row['copy_weight']:g} | "
                  f"{row['vae_weight']:g} | {a['plain']} | {a['d_free']} | {a['vae']} | "
                  + " | ".join(values) + " |"]
    lines += ["", "The tuned Cube copy-minus-VAE contrast uses a 97.5% interval. All other entries use 95%. "
              "The two primary intervals adjust for two planned contrasts. Each bootstrap resamples "
              "whole starts in sorted index order, retaining every seed, arm and paired goal. "
              "We use 50,000 draws, PCG64 seed 20261230 and linear percentile interpolation. "
              "Intervals condition on the fitted models and selected weights.", "",
              "The [plan](PLAN.md) was private when the experiments ran. The earlier outcomes were known.", ""]
    return "\n".join(lines)


def analyze(folder):
    screen = read_screen(folder / "screen.json")
    cells, weights, rows = read_trials(folder, screen)
    rates, effects, missing = compute(cells, weights, screen)
    files = ("screen.json", "selection.json", "trials.csv")
    return dict(trial_rows=rows, selection={"cube": weights["cube"], "pusht": weights["push"]},
                sha256={k: hashlib.sha256((folder / k).read_bytes()).hexdigest() for k in files},
                procedure=dict(seed=SEED, replicates=REPS, generator="PCG64", quantile="linear",
                               cluster="start", blocks=BLOCKS, numpy=np.__version__, pandas=pd.__version__),
                screen=summarize_screen(screen), rates=rates, contrasts=effects, omissions=missing)
