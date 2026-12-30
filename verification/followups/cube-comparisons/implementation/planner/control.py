"""Control files and deterministic reference identifiers, without any model imports."""
from __future__ import annotations
import csv
import hashlib
import json
import math
from pathlib import Path

FIELDS = ("eval_index","episode_id","start_step","source_global_row","goal_global_row")
ARMS = ("acid","forward","rtc","plain","rdx","masked","permuted","free","d_act","p_act","d_free","p_free")


def sha(p):
    with Path(p).open("rb") as f:
        digest=hashlib.sha256()
        for buf in iter(lambda: f.read(1<<20),b""):
            digest.update(buf)
        return digest.hexdigest()


def emit(path, value):
    body=json.dumps(value, allow_nan=False, sort_keys=True, indent=2)+"\n"
    with Path(path).open("x", encoding="utf-8") as f:
        f.write(body)


def check(valid, error):
    if not valid:
        raise ValueError(error)


def integer(x):
    check(type(x) in (str,int) and str(x).isdecimal(), f"expected nonnegative integer, got {x!r}")
    return int(x)


def read_rows(path, task):
    path=Path(path)
    with path.open(encoding="utf-8-sig", newline="") as f:
        if path.suffix==".json":
            source=json.load(f)
        elif path.suffix==".jsonl":
            source=[json.loads(line) for line in f]
        else:
            source=list(csv.DictReader(f, delimiter="," if path.suffix==".csv" else "\t"))
    check(isinstance(source,list) and source, "input must be a nonempty ordered manifest")
    out=[]
    for item in source:
        check(item.get("task",task)==task,"task mismatch")
        rec={key:integer(item[key]) for key in FIELDS}
        check(rec["goal_global_row"]==rec["source_global_row"]+24,"expected goal row start+24")
        check(integer(item.get("declared_goal_offset",25))==25,"invalid offset")
        check(integer(item.get("dataset_goal_step",rec["start_step"]+24))==rec["start_step"]+24,
              "dataset goal step does not match start")
        for key in ("file","sha256","goal_step","reference_seed","attempt","m16_state","m16_sha256"):
            if key in item and item[key] not in ("",None):
                rec[key]=item[key]
        out.append(rec)
    for k in ("eval_index","episode_id","source_global_row"):
        check(len({r[k] for r in out})==len(out),f"duplicate {k} or repeated parent")
    return out


def check_bounds(h5, row):
    e=row["episode_id"]
    check(e<len(h5["ep_len"]),"unknown episode")
    check(int(h5["ep_offset"][e])+row["start_step"]==row["source_global_row"],"wrong global offset")
    check(row["start_step"]+25<int(h5["ep_len"][e]),"source too close to episode end")


def parse_arms(value):
    out=[]
    for token in value.split(","):
        name, sep, weight = token.strip().partition(":")
        check(name in ARMS,f"unknown verifier {name}")
        check(sep or name=="plain",f"specify {name}:lambda")
        weight=float(weight) if sep else 0.
        check(math.isfinite(weight) and weight>=0 and (weight==0 or name!="plain"),
              "lambda must be finite and nonnegative, plain requires zero")
        check((name,weight) not in out,"duplicate verifier/weight")
        out.append((name,weight))
    return out


def reference_label(i, attempt):
    return f"p1r1-goalprop|reference|{i}|{attempt}"


def endpoint_fields(result):
    n=result["actions"]
    check(1<=n<=50 and (result["success"] or n==50), "shortened non-success episode")
    check(result["reason"]==("success" if result["success"] else "budget"), "endpoint reason differs")
    check(result["decisions"]==1+int(n>25) and result["wm_cost_calls"]==30*result["decisions"],
          "changed CEM cadence")
    check(result["candidates_per_decision"]==9000 and result["proposal_calls"]==0,"changed CEM budget")
    return {"hit_step":n if result["success"] else None, "t0":bool(result["initial_predicate"]),
            "success25":bool(result["success"] and n<=25), "success50":bool(result["success"])}

