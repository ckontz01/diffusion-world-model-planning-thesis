"""Shared readers for the paired trial analyses."""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "analysis" / "data"
SEEDS = (6101, 6102, 6103)
KEYS = ["index", "seed"]
START = ["episode", "start", "t0"]
OUTCOMES = ["success25", "success50", "actions"]
COLUMNS = KEYS + START + ["arm", "weight"] + OUTCOMES


def check(ok, message):
    if not ok:
        raise ValueError(message)


def validate(frame, weights, name):
    """Require one complete cell per start and seed for each requested arm."""
    check(set(COLUMNS) <= set(frame), f"Missing trial fields in {name}")
    check(set(frame.arm) == set(weights), f"Incorrect arms in {name}")
    check(not frame[COLUMNS].isna().any().any(), f"Null trial fields in {name}")
    for col in KEYS + START + OUTCOMES:
        x = frame[col]
        check((x >= 0).all() and (x == x.astype("int64")).all(), f"Invalid {col} in {name}")
    check(set(frame.seed) == set(SEEDS), f"Incorrect seeds in {name}")
    check(frame["index"].nunique() == frame.episode.nunique() == 300, f"Wrong cohort size in {name}")
    check(frame.groupby("index")[START].nunique().eq(1).all().all(), f"Inconsistent starts in {name}")
    check(not frame.duplicated(KEYS + ["arm"]).any() and len(frame) == 900 * len(weights),
          f"Duplicate or missing conditions in {name}")
    check(frame.weight.eq(frame.arm.map(weights)).all(), f"Unexpected weight in {name}")
    check(frame[["t0", "success25", "success50"]].isin([0, 1]).all().all()
          and frame.actions.between(1, 50).all()
          and ((frame.success50 == 1) | (frame.actions == 50)).all()
          and frame.success25.eq((frame.success50 == 1) & (frame.actions <= 25)).all(),
          f"Inconsistent outcomes in {name}")


def check_matched(frame, columns, name):
    """Within a goal, all arms at a given start and seed must share these fields."""
    check(not frame[columns].isna().any().any(), f"Missing pairing data in {name}")
    pairs = frame.groupby(KEYS)
    check(pairs.ngroups == 900 and pairs[columns].nunique().eq(1).all().all(),
          f"Unmatched trials in {name}")


def bank(frame):
    """Return an ordered start-by-seed array per arm."""
    wide = frame.pivot(index=KEYS, columns="arm", values="success50").sort_index()
    return {k: v.to_numpy(dtype=np.int64).reshape(-1, len(SEEDS)) for k, v in wide.items()}


def emit(records, out, filename):
    table = pd.DataFrame(records)
    if out is None:
        print(table.to_csv(index=False, float_format="%.8f"), end="")
    else:
        out.mkdir(parents=True, exist_ok=True)
        table.to_csv(out / filename, index=False, float_format="%.8f", lineterminator="\n")
