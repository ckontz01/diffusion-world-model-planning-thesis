"""Clean closed-loop CEM arm evaluation. Each invocation writes one immutable shard."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))
from control import FIELDS, check, check_bounds, emit, endpoint_fields, parse_arms, read_rows, sha


def options():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--task",choices=["pusht"],required=True)
    p.add_argument("--manifest",type=Path,required=True)
    p.add_argument("--goal",choices=["F","M16"],required=True)
    p.add_argument("--cohort",required=True)
    p.add_argument("--seed",type=int,choices=[6101,6102,6103],required=True)
    p.add_argument("--arms",required=True,help="plain,d_act:0.25,d_free:0.25,p_act:0.25,p_free:0.25")
    p.add_argument("--start",type=int,default=0)
    p.add_argument("--stop",type=int)
    p.add_argument("--reference-dir",type=Path)
    p.add_argument("--factor-root",type=Path,required=True)
    p.add_argument("--group",choices=["factor","pilot","grid"],required=True)
    p.add_argument("--output-dir",type=Path,required=True)
    args=p.parse_args()
    args.goal_source="render"
    args.allow_smoke=False
    if args.reference_dir is None:
        args.reference_dir=args.manifest.parent/"references"
    return args


def target_from_reference(row,reference_dir,start):
    import numpy as np
    if "m16_state" in row:
        value=row["m16_state"]
        goal=np.asarray(json.loads(value) if isinstance(value,str) else value,dtype="<f8")
        check(hashlib.sha256(goal.tobytes()).hexdigest()==row["m16_sha256"],"inline reference digest mismatch")
    else:
        check(int(row["goal_step"])==16,"wrong controller horizon")
        path=(reference_dir/row["file"]).resolve()
        check(path.parent==reference_dir.resolve() and sha(path)==row["sha256"],"wrong controller file")
        with np.load(path,allow_pickle=False) as data:
            states=data["states"]
            check(states.shape==(25,7) and data["actions"].shape==(24,2),"unexpected controller bank")
            for key in ("episode_id","start_step"):
                if key in data:check(int(data[key])==row[key],"reference identity mismatch")
            if "reference_seed" in row:check(int(data["seed"])==int(row["reference_seed"]),"wrong reference seed")
            check(np.allclose(states[0],start,rtol=0,atol=1e-12),"reference origin differs")
            goal=states[16].copy()
    check(goal.shape==(7,) and np.isfinite(goal).all(),"invalid target")
    return {"state":goal,"proprio":goal[[0,1,5,6]]}


def runner_class():
    import numpy as np
    from p1r1.runtime import Runner
    from p1r1 import spec
    from verification import VerifiedCost

    class CleanRunner(Runner):
        def source(self,row):
            check_bounds(self.h5,row)
            data,target,pixels=super().source({k:row[k] for k in FIELDS})
            if self.config.goal=="M16":
                target=target_from_reference(row,self.config.reference_dir,data["state"])
                pixels=None
            self.identity={}
            for key,obj in (("initial",data),("target",target)):
                h=hashlib.sha256()
                for k,v in sorted(obj.items()):
                    h.update(k.encode())
                    h.update(np.asarray(v,dtype="<f8").tobytes())
                self.identity[key+"_sha256"]=h.hexdigest()
            return data,target,pixels

        def rendered_goal(self,world,row,target,seeds,start=None):
            goal=super().rendered_goal(world,row,target,seeds,start=start)
            for k,frame in (("initial_pixels",world.infos["pixels"]),("target_pixels",goal)):
                pixels=np.asarray(frame)
                check(pixels.dtype==np.uint8 and 3 in pixels.shape,"incorrect render")
                self.identity[k+"_sha256"]=hashlib.sha256(pixels.tobytes()).hexdigest()
            return goal

        def solver(self,arm,seeds):
            name,weight=self.current
            check(arm=="plain_cem","unexpected P1R1 routing")
            cost=VerifiedCost(self,name,weight,seeds["planner"]).to(self.device)
            solver=self.swm.solver.CEMSolver(model=cost,batch_size=1,num_samples=300,var_scale=1.,
                                             n_steps=30,topk=30,device=self.device,seed=seeds["planner"])
            original=solver.solve
            def record(info,init_action=None):
                out=original(info,init_action=init_action)
                cost.plans.append(out["actions"][0].detach().cpu().clone())
                return out
            solver.solve=record
            self.last_cost=cost
            return solver,None,cost

        def evaluate(self,row,name,weight):
            a=self.config
            self.current=(name,weight)
            kwargs={"outline":"dataset" if a.task=="pusht" else "native",
                    "cube_reset":"cleared" if a.task=="cube" else "native",
                    "goal_source":a.goal_source}
            episode={k:row[k] for k in FIELDS}
            if a.goal=="M16":
                episode.update({k:v for k,v in row.items() if k not in ("goal_step",) or "file" in row})
            trial=super().run("plain_cem",episode,a.cohort,**kwargs)
            check(trial["seeds"]==spec.episode_seeds(a.task,a.seed,row["eval_index"],a.cohort),
                  "unexpected random stream")
            trial.update(endpoint_fields(trial))
            if a.group=="pilot" and name=="plain":
                folder=Path("research_assets/verifier-20261224/out/a3-9000026")/str(int(a.goal=="M16"))
                summary=json.loads((folder/"summary.json").read_bytes())
                check(sha(folder/"trials.jsonl")==summary["trials_sha256"],"bad original trial digest")
                ref=json.loads((folder/"trials.jsonl").read_text().splitlines()[row["eval_index"]-10000])
                check(ref["arm"]==name and ref["lambda"]==weight and ref["episode"]==row["episode_id"],"wrong replay")
                self.pilot_reference=ref
            check("initial_pixels_sha256" in self.identity and "target_pixels_sha256" in self.identity,"missing render")
            trial.update(self.identity)
            trial["native_opening_costs"]=self.last_cost.saved[0][2].reshape(-1).cpu().tolist()
            trial.update(self.last_cost.audit(self.action_scaler,trial["actions"]))
            trial.update(kwargs)
            trial.update(study="pusht-weight-27",group=a.group,goal=a.goal,arm=name,block=a.seed,
                         index=row["eval_index"],episode=row["episode_id"],start=row["start_step"],
                         target_step=16 if a.goal=="M16" else 24,
                         environment_seed=trial["seeds"]["environment"],planner_seed=trial["seeds"]["planner"])
            trial["lambda"]=weight
            if a.group=="pilot" and name=="plain":
                for k in ("planner_seed","environment_seed","initial_sha256","target_sha256","opening_sha256","opening_cost_sha256","plan_sha256","success50","actions"):
                    check(trial[k]==self.pilot_reference[k],"pilot reference mismatch "+k)
                trial["pilot_reproduced"]=True
            if a.goal=="M16":
                trial.update(reference_sha256=row.get("sha256",row.get("m16_sha256")))
            return trial

    return CleanRunner


def main():
    a=options()
    check(__debug__,"requires normal Python checks")
    rows=read_rows(a.manifest,a.task)
    stop=len(rows) if a.stop is None else a.stop
    check(0<=a.start<stop<=len(rows),"invalid half-open range")
    arms=parse_arms(a.arms)
    check(a.cohort==("iv26" if a.group=="factor" else "a3"),"unexpected seed stream")
    check(all(w in (.005,.04,.07,.1,.25,.5,1.,2.) or (n=="plain" and w==0 and a.group=="pilot") for n,w in arms),"wrong weight")
    if a.group=="pilot":
        check(arms==[("plain",0.),("d_act",.25),("d_free",.25),("p_act",.25),("p_free",.25)],"pilot layout")
    elif a.group=="grid":
        check((a.start,stop,a.seed)==(0,50,6101) and len(arms)==1 and len(rows)==50,"dev grid")
    else:
        check(len(rows)==300 and len(arms)==1 and arms[0][1] not in (0.,.25) and stop-a.start==50,"test layout")
    rows=rows[a.start:stop]
    if a.group=="pilot":
        check((a.start,stop,a.seed)==(0,2,6101) and all(10000<=r["eval_index"]<10050 for r in rows),"dev only")
    elif a.group=="grid":
        check([r["eval_index"] for r in rows]==list(range(10000,10050)),"wrong dev cohort")
    else:
        check([r["eval_index"] for r in rows]==list(range(40000+a.start,40000+stop)),"wrong test cohort")
    check(all("file" in r and "sha256" in r and int(r["goal_step"])==16 for r in rows),"missing M16 references")
    t0=time.perf_counter()
    import torch
    import verification
    from p1r1 import runtime
    import importlib.metadata
    check(torch.cuda.is_available(),"GPU required for actual experiments")
    torch.cuda.set_device(0)
    torch.set_num_threads(4)
    torch.backends.cudnn.benchmark=False
    torch.backends.cudnn.deterministic=True
    torch.backends.cuda.matmul.allow_tf32=False
    torch.use_deterministic_algorithms(True)
    torch.cuda.reset_peak_memory_stats()
    dest=a.output_dir
    dest.mkdir(parents=True,exist_ok=False)
    ident=dict(group=a.group,task=a.task,cohort=a.cohort,goal=a.goal,seed=a.seed,arms=arms,start=a.start,stop=stop,
               goal_source=a.goal_source,manifest=str(a.manifest),manifest_sha256=sha(a.manifest),
               job=os.getenv("SLURM_JOB_ID"),slot=os.getenv("SLURM_ARRAY_TASK_ID"),
               device=torch.cuda.get_device_name(),torch=str(torch.__version__),
               stable_worldmodel=importlib.metadata.version("stable-worldmodel"),
               code={Path(f).name:sha(f) for f in [__file__,verification.__file__,runtime.__file__,
                      verification.d2.__file__,Path(__file__).with_name("control.py")]})
    emit(dest/"configuration.json",ident)
    runner=runner_class()(a.task,a.seed,["plain_cem"])
    runner.config=a
    try:
        runner.heads=verification.load_heads(runner,a,arms)
        runner.record["arms"]=arms
        runner.record.pop("arm_specs",None)
        emit(dest/"models.json",runner.record)
        setup=time.perf_counter()-t0
        written=0
        with (dest/"trials.jsonl").open("x",encoding="utf-8") as f:
            for j,row in enumerate(rows,a.start):
                pair=None
                for name,weight in arms:
                    result=runner.evaluate(row,name,weight)
                    key=tuple(result[k] for k in ("initial_sha256","target_sha256","t0","opening_sha256",
                                                  "opening_cost_sha256","planner_seed","environment_seed"))
                    check(pair is None or pair==key,"paired initial conditions or opening draws differ")
                    pair=key
                    result["manifest_offset"]=j
                    f.write(json.dumps(result,sort_keys=True,allow_nan=False)+"\n")
                    f.flush()
                    written+=1
                print("Completed manifest row",j,"episodes",written,flush=True)
        check(written==len(rows)*len(arms),"incomplete shard")
        emit(dest/"summary.json",dict(**ident,status="ok",episodes=written,setup_seconds=setup,
                                      seconds=time.perf_counter()-t0,
                                      peak_allocated_bytes=torch.cuda.max_memory_allocated(),
                                      models_sha256=sha(dest/"models.json"),trials_sha256=sha(dest/"trials.jsonl")))
    finally:
        runner.close()


if __name__=="__main__":
    main()
