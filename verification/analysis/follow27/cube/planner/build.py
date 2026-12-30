"""Use the exact historical CubeDiagonal windows, selected solely on the initial predicate."""
import csv
import hashlib
import io
import json
from pathlib import Path
from control import FIELDS, check, integer, sha

HERE=Path(__file__).resolve().parents[1]
GOAL="CubeDiagonal"
SETS={GOAL: dict(code="agcd", stream="cd27", filename="cube_diagonal_test.h5",
    manifest="9652acc6fd9a8f8f9aced97d286534f0fd91feb7c9c4c6a7b32502dcd15a60a8",
    h5="ce0039b41512562cf3e9fed483a35c7e85d6394b9ca4734a4c117ca70b0bd354")}

def tab(path):
    with path.open(encoding="utf-8-sig",newline="") as stream:
        return list(csv.DictReader(stream,delimiter="\t"))

def all_rows():
    raw=HERE/"agcd.tsv"
    check(sha(raw)==SETS[GOAL]["manifest"],"E10 input checksum differs")
    inputs=tab(raw)
    check(sha(HERE/"agcd_eligibility.tsv")=="d5104a4ecb0001700097c5b2d886d3acf1366235802f5d040325a57bbf9f6550","changed E10 flags")
    flags=tab(HERE/"agcd_eligibility.tsv")
    check(len(inputs)==len(flags)==400,"wrong length")
    out=[]
    for i,(r,f) in enumerate(zip(inputs,flags)):
        row={k: integer(r[k]) for k in FIELDS+("dataset_goal_step","declared_goal_offset","replay_flagged")}
        check(row["eval_index"]==i and r["anygoal"]=="agcd","unexpected E10 identity")
        check(row["declared_goal_offset"]==25 and row["dataset_goal_step"]==row["start_step"]+24
              and row["goal_global_row"]==row["source_global_row"]+24,"unexpected E10 offset")
        check(all(integer(f[k])==row[k] for k in ("eval_index","episode_id","start_step"))
              and integer(f["goal_step"])==row["dataset_goal_step"],"eligibility keys differ")
        e=row["episode_id"]
        s=row["start_step"]
        check(r["selection_hash"]==hashlib.sha256("\0".join(("p1r1-e10","agcd","2026110101",str(e),str(s))).encode()).hexdigest(),
              "E10 window identity changed")
        row.update(anygoal="agcd",original_index=i,eval_index=52000+i,initial_predicate=integer(f["initial_predicate"]),
                   selection_hash=r["selection_hash"])
        check(row["initial_predicate"] in (0,1) and row["replay_flagged"] in (0,1),"unexpected flag")
        out.append(row)
    for k in ("episode_id","source_global_row","eval_index"):
        check(len({r[k] for r in out})==400,"duplicate E10 row")
    check(sum(r["replay_flagged"] for r in out)==2 and sum(r["initial_predicate"] for r in out)==169,"replay or reset discrepancy")
    return out

def selected(group):
    check(group in ("factor","pilot"),"unknown stage")
    return [r for r in all_rows() if r["initial_predicate"]==int(group=="pilot")][:(2 if group=="pilot" else 231)]

def tsv(rows):
    s=io.StringIO(newline="")
    w=csv.DictWriter(s,fieldnames=list(rows[0]),delimiter="\t",lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return s.getvalue().encode()

def validated_rows(path,goal,group):
    rows=selected(group)
    check(goal==GOAL and Path(path).read_bytes()==tsv(rows),"changed CubeDiagonal selection")
    return rows

if __name__=="__main__":
    for group in ("pilot","factor"):
        path=HERE/(group+".tsv")
        rows=selected(group)
        if not path.exists():
            with path.open("xb") as f:f.write(tsv(rows))
        validated_rows(path,GOAL,group)
        print(group,sha(path),len(rows),'flagged',[(r["original_index"],r["episode_id"]) for r in rows if r["replay_flagged"]])
