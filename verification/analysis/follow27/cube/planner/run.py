"""AnyGoal Cube-Diagonal transfer with frozen verifier weights. Each invocation writes one immutable shard."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))
from control import FIELDS, check, check_bounds, emit, endpoint_fields, parse_arms, sha
from build import SETS, validated_rows, all_rows


def options():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--task",choices=["cube"],required=True)
    p.add_argument("--manifest",type=Path,required=True)
    p.add_argument("--goal",choices=tuple(SETS),required=True)
    p.add_argument("--cohort",required=True)
    p.add_argument("--seed",type=int,choices=[6101,6102,6103],required=True)
    p.add_argument("--arms",required=True,help="plain,d_act:0.25,d_free:0.25,p_act:0.25,p_free:0.25")
    p.add_argument("--start",type=int,default=0)
    p.add_argument("--stop",type=int)
    p.add_argument("--factor-root",type=Path,required=True)
    p.add_argument("--bank",type=Path)
    p.add_argument("--group",choices=["factor","pilot"],required=True)
    p.add_argument("--output-dir",type=Path,required=True)
    args=p.parse_args()
    args.goal_source="render"
    args.allow_smoke=False
    return args


def runner_class():
    import numpy as np
    from p1r1.runtime import Runner
    from p1r1 import spec
    from verification import VerifiedCost

    class CleanRunner(Runner):
        def source(self,row):
            cfg=SETS[self.config.goal]
            code=cfg["code"]
            check(row["anygoal"]==code,"incorrect AnyGoal variant")
            check(spec.E10_VARIANTS[code]==("cube",cfg["filename"],cfg["h5"]),"AnyGoal asset identity changed")
            # The frozen loader checks the published digest before opening the
            # test set. self.h5 is the *training* file used for action scaling.
            bank=self._anygoal_file(code)
            check(row["start_step"]+25<=int(bank["ep_len"][row["episode_id"]]),"short episode")
            data,target,pixels=super().source(row)
            check(pixels is None,"expected a fresh render of the AnyGoal target")
            g=bank["data"] if "data" in bank and hasattr(bank["data"],"keys") else bank
            for obj,i in ((data,row["source_global_row"]),(target,row["goal_global_row"])):
                for key in ("qpos","qvel","privileged_block_0_pos","privileged_block_0_quat"):
                    arr=np.asarray(obj[key])
                    check(np.isfinite(arr).all() and np.array_equal(arr,np.asarray(g[key][i])),
                          "source or target mismatch in AnyGoal asset")
            cur=np.asarray(data["qpos"],dtype=float)[-7:-4]
            dest=np.asarray(target["privileged_block_0_pos"],dtype=float)
            distance=float(np.linalg.norm(cur-dest))
            check((distance<=.04)==(self.config.group=="pilot"),"incorrect initial distance")
            self.identity={"initial_distance_m":distance}
            for key,obj in (("initial",data),("target",target)):
                h=hashlib.sha256()
                for k,v in sorted(obj.items()):
                    h.update(k.encode())
                    h.update(np.asarray(v,dtype="<f8").tobytes())
                self.identity[key+"_sha256"]=h.hexdigest()
            return data,target,pixels

        def rendered_goal(self,world,row,target,seeds,start=None):
            goal=super().rendered_goal(world,row,target,seeds,start=start)
            if self.config.bank is None:return goal
            a=self.config
            folder=a.bank
            f=folder/'render.json' 
            reg=json.loads(f.read_bytes())
            key=str(row["eval_index"])
            it=reg["files"][key]
            check(reg["manifest"]==sha(a.manifest) and reg["seed"]==a.seed and reg["cohort"]==a.cohort,"wrong render shard")
            check(seeds==it["seeds"] and all(it[k]==v for k,v in self.identity.items()),"wrong rendered state")
            image=folder/(key+'.npz')
            check(sha(image)==it["file"],"image bank digest")
            images={}
            with np.load(image,allow_pickle=False) as data:
                for k,raw in (("pixels",np.asarray(world.infos["pixels"])),("goal",goal)):
                    fixed=data[k]
                    check(raw.shape==fixed.shape and fixed.dtype==raw.dtype==np.uint8,"image representation")
                    d=np.abs(raw.astype(np.int16)-fixed.astype(np.int16))
                    n=int((d.max(axis=-1)>0).sum())
                    tol=spec.E3A_RENDER_TOLERANCE
                    check(d.max()<=tol['levels'] and n<=tol['pixels'],"canonical frame exceeds existing tolerance")
                    self.identity["cube_"+k+"_delta"]=[int(d.max()),n]
                    self.identity["cube_"+k+"_native_sha256"]=hashlib.sha256(raw.tobytes()).hexdigest()
                    images[k]=fixed.copy()
            self.identity["cube_bank_sha256"]=it["file"]
            self.identity["cube_registry_sha256"]=sha(f)
            world.infos["pixels"]=images["pixels"]
            return images["goal"]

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
            kwargs={"outline":"native",
                    "cube_reset":"cleared" if a.task=="cube" else "native",
                    "goal_source":a.goal_source}
            episode={k:row[k] for k in FIELDS+("anygoal",)}
            trial=super().run("plain_cem",episode,a.cohort,**kwargs)
            check(trial["seeds"]==spec.episode_seeds(a.task,a.seed,row["eval_index"],a.cohort),
                  "unexpected random stream")
            trial.update(endpoint_fields(trial))
            check(trial["anygoal"]==row["anygoal"],"lost test variant")
            check("cube_bank_sha256" in self.identity,"missing canonical bank")
            check(int(trial["t0"])==row["initial_predicate"],"native t0 mismatch")
            trial.update(self.identity)
            trial["native_opening_costs"]=self.last_cost.saved[0][2].reshape(-1).cpu().tolist()
            trial.update(self.last_cost.audit(self.action_scaler,trial["actions"]))
            trial.update(kwargs)
            trial.update(study="cube-anygoal-27",group=a.group,goal=a.goal,arm=name,block=a.seed,
                         index=row["eval_index"],episode=row["episode_id"],start=row["start_step"],
                         target_step=24,original_index=row["original_index"],replay_flagged=row["replay_flagged"],
                         source_global_row=row["source_global_row"],goal_global_row=row["goal_global_row"],
                         environment_seed=trial["seeds"]["environment"],planner_seed=trial["seeds"]["planner"])
            trial["lambda"]=weight
            return trial

    return CleanRunner


def main():
    a=options()
    check(__debug__,"requires normal Python checks")
    rows=validated_rows(a.manifest,a.goal,a.group)
    stop=len(rows) if a.stop is None else a.stop
    check(0<=a.start<stop<=len(rows),"invalid half-open range")
    arms=parse_arms(a.arms)
    check(a.bank is not None and all(n in ("plain","d_act","p_act","d_free","p_free") for n,_ in arms),"wrong verifier")
    check(a.cohort==SETS[a.goal]["stream"],"unexpected seed stream")
    check(all(w==(0 if n=="plain" else .25) for n,w in arms),"wrong weight")
    rows=rows[a.start:stop]
    if a.group=="pilot":
        check((a.start,stop,a.seed)==(0,2,6101),"pilot must use only both separate pilot starts")
    else:
        check(len(arms)==1,"one arm per evaluation shard")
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
               anygoal=SETS[a.goal]["code"],anygoal_sha256=SETS[a.goal]["h5"],
               job=os.getenv("SLURM_JOB_ID"),slot=os.getenv("SLURM_ARRAY_TASK_ID"),
               device=torch.cuda.get_device_name(),torch=str(torch.__version__),
               stable_worldmodel=importlib.metadata.version("stable-worldmodel"),
               code={Path(f).name:sha(f) for f in [__file__,verification.__file__,runtime.__file__,
                      verification.d2.__file__,Path(__file__).with_name("control.py"),
                      Path(__file__).with_name("build.py")]})
    emit(dest/"configuration.json",ident)
    runner=runner_class()(a.task,a.seed,["plain_cem"])
    runner.config=a
    try:
        runner.heads=verification.load_heads(runner,a,arms)
        for name,record in runner.record["verifiers"].items():
            summary=json.loads((a.factor_root/name/str(a.seed)/"summary.json").read_bytes())
            check(record["checksum"]==summary["checkpoint_sha256"] and not record["smoke"] and record["step"]==100000,"changed fit")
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
                    key=tuple(result[k] for k in ("initial_sha256","target_sha256","t0","cube_bank_sha256","opening_sha256",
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
