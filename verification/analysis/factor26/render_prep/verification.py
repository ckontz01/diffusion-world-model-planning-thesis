"""Single-rollout verification, using the original E3 scorer functions."""
from __future__ import annotations
import hashlib
import json
import importlib.util
import sys
from pathlib import Path
import numpy as np
import torch

from control import check, sha
import acid_alt_d2_models as d2
from acid_alternative.action_standardization import validate_planner_action_standardizer
from p1r1 import spec

CAMPAIGN=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(CAMPAIGN))
DEFAULT_TRAINER=spec.REMOTE/"snapshots/acid-alt-v3-d2-875a9cbc19dba78d/train_residual_diffusion_pilot_20260816.py"
SCORER_ROOT=spec.REMOTE/"results/acid-alternative"


def trainer(path=None):
    if path is None:
        path=DEFAULT_TRAINER
        if not path.is_file():
            path=CAMPAIGN/"a2"/path.name
    check(sha(path)==d2.V2_TRAINER_SHA256,"unexpected frozen denoiser source")
    source=importlib.util.spec_from_file_location("frozen_verifier_d2",path)
    module=importlib.util.module_from_spec(source)
    source.loader.exec_module(module)
    return module


def checkpoint_path(task, seed, name, job=9000020, root=SCORER_ROOT):
    slot=spec.SEEDS.index(seed)
    t=("pusht","reacher","cube").index(task)
    if name in ("rdx","shuffled"):
        condition="true" if name=="rdx" else "shuffled_action"
        if slot==0:
            folder="scorers-v2-residual-diffusion-pilot"
            offset=2*t+int(name=="shuffled")
            job=9000019
        else:
            folder="scorers-v3-d2"
            offset=4*t+slot-1+2*int(name=="shuffled")
        return root/f"{folder}/{task}/{condition}/seed-{seed}-job-{job}-{offset}/summary.json"
    job=(9000014,9000015,9000018)[t]
    offset={"acid":0,"dtv":3,"forward":6}[name]+slot
    method="diffusion" if name=="dtv" else name
    return root/f"scorers/{task}/{method}/true/seed-{seed}-job-{job}-{offset}/best.pt"


def load_heads(runner,args,arms):
    import gdp_cem_e11_specs as e11
    task, seed, device=runner.task, runner.seed, runner.device
    scaler=runner.action_scaler
    out={};records={}
    for name in dict.fromkeys(i for i,_ in arms):
        if name in ("plain","raw"):
            out[name]=(None,None)
            continue
        if name=="rtc":
            from rtc import load_rtc
            p=args.rtc_checkpoint
            check(p is not None,"--rtc-checkpoint required for rtc")
            m=load_rtc(p,device=device,task=task,seed=seed,primitive_mean=scaler.mean_,
                       primitive_std=scaler.scale_,checkpoint_sha256=runner.record["world_model_sha256"])
            records[name]=dict(checkpoint=str(p),checksum=sha(p),seed=seed)
            out[name]=(m,None)
            continue
        p=checkpoint_path(task,seed,name,args.v3_job)
        if name in ("rdx","shuffled"):
            m,payload,record=d2.load_residual_model(
                p,expected_condition="true" if name=="rdx" else "shuffled_action",
                trainer_module=trainer(args.trainer_source),device=device)
        else:
            if name in ("acid","forward"):
                expected=e11.CORE_CHECKPOINT_SHA256[task][name][spec.SEEDS.index(seed)]
                check(sha(p)==expected,f"{name} checkpoint differs from E11")
            else:
                summary=p.with_name("summary.json")
                saved=json.loads(summary.read_bytes())
                check(saved.get("checkpoint_sha256")==sha(p),"DTV training hash mismatch")
            m,payload,record=d2.load_core_scorer(p,arm="diffusion" if name=="dtv" else name,
                                                 expected_seed=seed,device=device)
        check(int(payload["seed"])==seed,"wrong scorer seed")
        record["standardization"]=validate_planner_action_standardizer(
            np.asarray(runner.group["action"][()]),scaler.mean_,scaler.scale_,
            np.asarray(payload["planner_primitive_action_mean"],dtype=np.float64),
            np.asarray(payload["planner_primitive_action_std"],dtype=np.float64))
        records[name]=record
        out[name]=(m.eval().requires_grad_(False),payload)
    if "shuffled" in out and "rdx" in out:
        d2.validate_residual_pair(out["rdx"][1],out["shuffled"][1])
    runner.record["verifiers"]=records
    return out


def digest(t):
    return hashlib.sha256(t.detach().cpu().contiguous().numpy().tobytes()).hexdigest()


def raw_rms(actions,mean,scale):
    """Match sklearn's two in-place operations on float32 primitive commands."""
    z=actions.reshape(*actions.shape[:2],25,mean.numel())
    u=(z.double()*scale).float()
    u=(u.double()+mean).float()
    return u.square().mean(dim=(-1,-2)).sqrt()


def combine(goal,raw,weight):
    spread=goal.std(dim=1,unbiased=True)
    raw_std=raw.std(dim=1,unbiased=True)
    multiplier=weight*spread/raw_std.clamp_min(d2.SPREAD_EPSILON)
    return goal+multiplier[:,None]*raw,multiplier


class VerifiedCost(d2.D2CostModel):
    """The same prediction and inference as frozen E3. Standardize *within* each CEM round."""
    def __init__(self,runner,name,weight,planner_seed):
        head,payload=runner.heads[name]
        adapter={"plain":"b0","raw":"b0","rtc":"b0","shuffled":"rdx"}.get(name,name)
        super().__init__(runner.wm,arm=adapter,task=runner.task,planner_seed=planner_seed,
                         scorer=head if adapter!="b0" else None,payload=payload,horizon=5,
                         record_diagnostics=False)
        self.name=name
        self.lambda_weight=weight
        self.rtc=head if name=="rtc" else None
        self.register_buffer("primitive_mean",torch.as_tensor(runner.action_scaler.mean_,dtype=torch.float64))
        self.register_buffer("primitive_std",torch.as_tensor(runner.action_scaler.scale_,dtype=torch.float64))
        self.saved=[]
        self.spreads=[]
        self.plans=[]

    @torch.inference_mode()
    def get_cost(self,info_dict,action_candidates):
        goal,trajectory,actions,embedding=self.rollout_model._rollout_once(info_dict,action_candidates)
        self.call_count+=1
        check(goal.shape==(1,300) and trajectory.shape==(1,300,6,192) and
              actions.shape==(1,300,5,5*self.primitive_std.numel()),"planner tensor shape changed")
        if self.name=="plain":
            raw=None
            score=goal
        else:
            if self.name=="raw":
                raw=raw_rms(actions,self.primitive_mean,self.primitive_std)
            elif self.name=="rtc":
                from rtc import rtc_cost
                raw=rtc_cost(self.rtc,trajectory,actions)
            else:
                raw=self.raw_cost(trajectory,actions,embedding)
            check(raw.shape==goal.shape,"verifier shape changed")
            score,_=combine(goal,raw,self.lambda_weight)
        if not torch.isfinite(score).all():
            raise FloatingPointError("invalid candidate cost")
        self.spreads.append((goal.detach(), None if raw is None else raw.detach()))
        if (self.call_count-1)%30 in (0,9,19,29):
            self.saved.append((self.call_count,actions.detach(),goal.detach(),
                               None if raw is None else raw.detach(),score.detach()))
        return score

    @torch.inference_mode()
    def audit(self,scaler,n):
        check(len(self.plans)*30==self.call_count,"inconsistent planner calls")
        records=[]
        spreads={}
        for i,key in enumerate(("goal","verifier")):
            arrays=[item[i] for item in self.spreads if item[i] is not None]
            if arrays:
                sd=torch.cat(arrays).std(dim=1,unbiased=True).cpu().numpy()
                check(np.isfinite(sd).all(),"invalid spread")
                spreads[key+"_sd_min"]=float(sd.min())
                spreads[key+"_sd_degenerate_calls"]=(1+np.flatnonzero(sd<=d2.SPREAD_EPSILON)).tolist()
        for call,a,g,r,s in self.saved:
            j=(call-1)%30+1
            base=g.topk(30,largest=False,dim=1).indices[0]
            idx=s.topk(30,largest=False,dim=1).indices[0]
            if j==30:
                plan=a[0,idx].mean(dim=0).cpu()
                check(torch.equal(plan,self.plans[(call-1)//30]),"CEM did not return the final elite mean")
            rms=raw_rms(a,self.primitive_mean,self.primitive_std)[0]
            d={"decision":1+(call-1)//30,"round":j,
               "goal_sd":g.std().item(),"raw_verifier_sd":None if r is None else r.std().item(),
               "elite_overlap":int(torch.isin(base,idx).sum().item()),
               "elite_command_rms":rms[idx].mean().item(),"base_elite_command_rms":rms[base].mean().item(),
               "base_winner":int(g.argmin()),"scored_winner":int(s.argmin())}
            if j==1:
                d.update(bank_sha256=digest(a),goal_cost_sha256=digest(g))
            if r is not None:
                d["multiplier"]=float(combine(g,r,self.lambda_weight)[1][0])
            records.append(d)
        planned=torch.stack(self.plans).numpy().reshape(-1,len(scaler.mean_))
        commands=scaler.inverse_transform(planned.copy())
        check(np.isfinite(commands).all(),"invalid commanded controls")
        return {**spreads,"rounds":records,"opening_sha256":records[0]["bank_sha256"],
                "opening_cost_sha256":records[0]["goal_cost_sha256"],
                "plan_sha256":hashlib.sha256(planned.tobytes()).hexdigest(),
                "raw_plans":commands.reshape(len(self.plans),25,-1).tolist(),
                "command_rms25":float(np.sqrt(np.mean(commands[:min(25,n)].astype(float)**2))),
                "command_rms":float(np.sqrt(np.mean(commands[:n].astype(float)**2)))}
