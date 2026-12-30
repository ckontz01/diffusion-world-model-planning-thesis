"""Build and validate paired PushT F/M16 references without running a planner."""
from __future__ import annotations
import argparse
from pathlib import Path
import h5py
import numpy as np
from control import FIELDS, check, check_bounds, emit, read_rows, reference_label, sha


def setup():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest",type=Path,required=True)
    p.add_argument("--cohort",required=True)
    p.add_argument("--output-dir",type=Path,required=True)
    p.add_argument("--count",type=int)
    return p.parse_args()


def validate_goal(start,goal,initial,env_seed):
    from p1r1.outline import environment
    data={"state":start,"proprio":start[[0,1,5,6]]}
    request={"state":goal,"proprio":goal[[0,1,5,6]]}
    world,reset=environment("pusht",data,request,env_seed)
    try:
        reset()
        native=world.envs.unwrapped.envs[0].unwrapped
        check(np.array_equal(native._get_obs(),initial),"initial state differs after renderer reset")
        check(np.array_equal(np.asarray(native.goal_state)[:5],goal[:5]),"native goal mismatch")
    finally:
        world.close()


def main():
    a=setup()
    from p1r1 import goalprop as gp, spec
    check((gp.ACTIONS,gp.MAX_ATTEMPTS)==(24,10),"reference protocol differs")
    rows=read_rows(a.manifest,"pusht")
    n=min(300,len(rows))
    check(a.cohort=="iv26" and all(r["eval_index"]>=40000 for r in rows),"test only")
    check(0<n<=len(rows),"invalid requested count")
    dst=a.output_dir
    dst.mkdir(parents=True,exist_ok=False)
    refs=dst/"references"
    refs.mkdir()
    ds=spec.STABLEWM/spec.e11_task("pusht")["dataset_file"]
    creator=gp.make_env()
    checker=gp.make_env()
    kept=[]; seen=set(); audit=[]
    try:
        with h5py.File(ds,"r") as f:
            g=f["data"] if "data" in f and hasattr(f["data"],"keys") else f
            for index,item in enumerate(rows):
                if len(kept)==n:
                    break
                row={k:item[k] for k in FIELDS}
                check_bounds(f,row)
                i=row["eval_index"]
                start=np.asarray(g["state"][row["source_global_row"]])
                familiar=np.asarray(g["state"][row["goal_global_row"]])
                check(start.shape==familiar.shape==(7,) and np.isfinite([start,familiar]).all(),"bad PushT source")
                check(tuple(start) not in seen,"duplicate physical start")
                seen.add(tuple(start))
                reasons=[]
                for attempt in range(gp.MAX_ATTEMPTS):
                    seed=spec.derived(reference_label(i,attempt))
                    states,actions,reason=gp.rollout(creator,start,seed)
                    if reason is None:
                        break
                    reasons.append(reason)
                audit.append(dict(row_index=index,eval_index=i,episode_id=row["episode_id"],rejections=reasons,
                                  admitted=reason is None))
                if reason is not None:
                    check(reason=="position_outside_arena" and all(x==reason for x in reasons),
                          "non-geometric generation failure")
                    continue
                check(all(x=="position_outside_arena" for x in reasons),"non-geometric generation failure")
                replay,act2,bad=gp.rollout(checker,start,seed,actions=actions)
                check(bad is None and np.array_equal(replay,states) and np.array_equal(act2,actions),
                      "reference replay mismatch")
                check(states.shape==(25,7) and actions.shape==(24,2) and np.isfinite(actions).all(),
                      "reference shape or action mismatch")
                env_seed=spec.episode_seeds("pusht",6101,i,a.cohort)["environment"]
                for goal in (familiar,states[16]):
                    validate_goal(start,goal,states[0],env_seed)
                path=refs/f"reference-{i:06d}.npz"
                np.savez(path, states=states,actions=actions,seed=np.int64(seed),attempt=np.int64(attempt),
                         episode_id=np.int64(row["episode_id"]),start_step=np.int64(row["start_step"]))
                kept.append(dict(**row,goal_step=16,attempt=attempt,file=path.name,sha256=sha(path),reference_seed=seed))
    finally:
        creator.close()
        checker.close()
    emit(dst/"screening.json",audit)
    check(0<len(kept)<=n,"no valid paired goals")
    requested=n
    n=len(kept)
    emit(dst/"goals.json",kept)
    emit(dst/"checks.json",dict(cohort=a.cohort,requested=n,retained=len(kept),screened=len(audit),
                                unused_reserves=len(rows)-len(audit),models_called=False,exact_replays=n,
                                outline_resets=2*n,goal_step=16,manifest=sha(dst/"goals.json"),
                                screening_sha256=sha(dst/"screening.json"),source_sha256=sha(a.manifest),
                                controller_module_sha256=sha(gp.__file__),script=sha(__file__)))
    print("Validated paired starts",n,"of",len(audit),"screened")


if __name__=="__main__":
    main()
