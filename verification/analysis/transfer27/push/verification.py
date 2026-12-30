"""One world-model rollout per cost call, with verifier-only action controls."""
from __future__ import annotations
import hashlib
import sys
from pathlib import Path
import numpy as np
import torch

from control import check, sha
import acid_alt_d2_models as d2
from acid_alternative.action_standardization import validate_planner_action_standardizer

CAMPAIGN=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(CAMPAIGN))
def load_heads(runner,args,arms):
    task, seed, device=runner.task, runner.seed, runner.device
    scaler=runner.action_scaler
    out={};records={}
    for name in dict.fromkeys(i for i,_ in arms):
        if name=="plain":
            out[name]=(None,None)
            continue
        if name in ("d_act","p_act","d_free","p_free"):
            from fits.train import load_factor
            p=args.factor_root/name/str(seed)/"final.pt"
            m,payload=load_factor(p,device=device,task=task,seed=seed,condition=name,allow_smoke=args.allow_smoke)
            record=dict(checkpoint=str(p),checksum=sha(p),seed=seed,condition=name,
                        step=int(payload["step"]),smoke=bool(payload["smoke"]))
        else:
            raise ValueError(f"Unknown input configuration {name}")
        check(int(payload["seed"])==seed,"wrong scorer seed")
        record["standardization"]=validate_planner_action_standardizer(
            np.asarray(runner.group["action"][()]),scaler.mean_,scaler.scale_,
            np.asarray(payload["planner_primitive_action_mean"],dtype=np.float64),
            np.asarray(payload["planner_primitive_action_std"],dtype=np.float64))
        records[name]=record
        out[name]=(m.eval().requires_grad_(False),payload)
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
        adapter="b0" if name=="plain" else "rdx"
        super().__init__(runner.wm,arm=adapter,task=runner.task,planner_seed=planner_seed,
                         scorer=head if adapter!="b0" else None,payload=payload,horizon=5,
                         record_diagnostics=False)
        self.name=name
        self.lambda_weight=weight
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
               "bank_command_rms":rms.mean().item(),
               "elite_overlap":int(torch.isin(base,idx).sum().item()),
               "elite_command_rms":rms[idx].mean().item(),"base_elite_command_rms":rms[base].mean().item(),
               "base_winner":int(g.argmin()),"scored_winner":int(s.argmin())}
            if j==1:
                d.update(bank_sha256=digest(a),goal_cost_sha256=digest(g))
            if r is not None:
                d["multiplier"]=float(combine(g,r,self.lambda_weight)[1][0])
                d["raw_verifier_mean"]=r.mean().item()
                d["scaled_verifier_sd"]=d["raw_verifier_sd"]*d["multiplier"]
                d["raw_verifier_sha256"]=digest(r)
            if self.name!="plain":
                present=self.name.endswith("_act")
                used=a if present else torch.zeros_like(a)
                d["condition_present"]=int(present)
                d["verifier_action_sha256"]=digest(used)
                d["verifier_action_rms_standardized"]=used.square().mean().sqrt().item()
                d["action_delta_rms_standardized"]=(used-a).square().mean().sqrt().item()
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
