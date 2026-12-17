"""Trace historical comparator rows to the arrays included in the preceding release."""

import csv
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
ARMS = {"D300": "vp_k300", "D9k": "diff9000", "D+CEM": "vp_refine", "CEM": "plain_cem"}


def check():
    with np.load(ROOT.parent / "dino/data/paired.npz", allow_pickle=False) as archive:
        d = {
            k: archive[k]
            for k in (
                "success",
                "steps",
                "lewm",
                "historical",
                "initial",
                "arms",
                "lewm_arms",
                "historical_arms",
                "blocks",
                "goals",
            )
        }
    with np.load(ROOT.parent / "original/outcomes.npz", allow_pickle=False) as archive:
        other = {g: archive["pusht_" + g + "__plain_cem"] for g in ("M24", "P20")}
    with np.load(
        ROOT.parent / "original/budget/budget.npz", allow_pickle=False
    ) as archive:
        j = archive["arms"].tolist().index("plain_cem")
        goal = archive["goals"].tolist().index("P20")
        p20 = np.stack(
            [archive[k][:, goal, :, j] for k in ("success", "steps")], axis=-1
        )
    counts = Counter()
    seen = set()
    with (ROOT / "data/trials.csv").open(newline="", encoding="utf-8-sig") as file:
        for t in csv.DictReader(file):
            src = t["source"]
            if src not in {
                "prior-ada",
                "prior-dino",
                "prior-lewm",
                "goalprop-push",
                "outline-goalprop",
                "p20_device",
            }:
                continue
            assert t["cohort"] == "original"
            i = int(t["index"])
            b = d["blocks"].tolist().index(int(t["block"]))
            name = t["goal"]
            arm = ARMS[t["planner"]]
            k = (src, i, b, name, arm)
            assert k not in seen and 0 <= i < 400
            seen.add(k)
            counts[src] += 1
            if src == "p20_device":
                assert (
                    name == "P20" and t["system"] == "lewm" and t["device"] == "A5000"
                )
                assert p20[i, b].tolist() == [int(t["success"]), int(t["actions"])], k
                continue
            if src in {"goalprop-push", "outline-goalprop"}:
                assert arm == "plain_cem" and t["system"] == "lewm"
                assert int(t["success"]) == other[name][i, b], k
                continue
            g = d["goals"].tolist().index(name)
            assert int(t["initial"]) == d["initial"][i, g, b], k
            if src == "prior-dino":
                j = d["arms"].tolist().index(arm)
                y, n = d["success"][i, g, b, j], d["steps"][i, g, b, j]
            else:
                ref = "historical" if src == "prior-ada" else "lewm"
                j = d[ref + "_arms"].tolist().index(arm)
                y, n = d[ref][i, g, b, j]
            assert (int(t["success"]), int(t["actions"])) == (int(y), int(n)), k
    assert counts == {
        "prior-dino": 7200,
        "prior-lewm": 9600,
        "prior-ada": 4800,
        "goalprop-push": 1200,
        "outline-goalprop": 1200,
        "p20_device": 1200,
    }
    print(
        "The 1,200 P20 hardware control outcomes and lengths agree with the earlier A5000 budget run."
    )
    print(
        "Matched 24,000 historical success flags and 21,600 action counts to earlier records."
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    check()
