"""Summarize logged, synchronized first-solve times. No hardware needed."""
from pathlib import Path
import numpy as np
import pandas as pd
ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUT = ROOT.parent / "generated"
LABELS = dict(plain="Plain CEM", acid="ACID", rtc="Round trip", forward="Forward",
              dtv="Noise prediction", raw="Action RMS", rdx="Matched",
              shuffled="Shuffled training", masked="Masked", permuted="Permuted",
              free="Copy only", direct="Direct prediction")

if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    raw = pd.read_csv(DATA/"latency.csv")
    old = pd.read_csv(DATA/"screen.csv").query("task == 'cube'")
    extra = pd.read_csv(DATA/"pooled.csv").query("group == 'cube_old'")
    trial = pd.concat([old,extra],ignore_index=True)
    keys = ["arm","index","seed"]
    trial = trial[keys+["success25","actions","weight"]].drop_duplicates()
    assert len(trial) == len(raw) == 10800 and set(raw.arm) == set(LABELS)
    assert set(raw.device) == {"NVIDIA RTX A5000"}
    x = trial.merge(raw, on=keys, validate="1:1")
    assert len(x) == len(raw) and (x.groupby("arm").size() == 900).all()
    assert (x.groupby(["index","seed"]).size() == len(LABELS)).all()
    assert set(x.seed) == {6101,6102,6103} and x["index"].nunique() == 300
    assert (x.second_seconds.notna() == (x.actions > 25)).all()
    assert (x.first_seconds > 0).all() and (x.second_seconds.dropna() > 0).all()
    table = x.groupby("arm").first_seconds.quantile([.25,.5,.75]).unstack().loc[list(LABELS)]
    table.columns = ["q25","median","q75"]
    table["relative"] = table["median"] / table.loc["plain","median"]
    table["weight"] = x.groupby("arm").weight.first()
    assert (x.groupby("arm").weight.nunique() == 1).all()
    OUT.mkdir(exist_ok=True,parents=True)
    table.to_csv(OUT/"latency.csv")
    with (OUT/"latency.tex").open("w",encoding="utf-8") as f:
        for a,row in table.iterrows():
            print(f"{LABELS[a]} & {row.weight:g} & {row['median']:.3f} & "
                  f"{row.q25:.3f} & {row.q75:.3f} & "+rf"{row.relative:.2f}$\times$ \\",file=f)
    print(table)
