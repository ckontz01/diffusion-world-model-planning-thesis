"""One world-model rollout per cost call, with verifier-only action controls."""
from __future__ import annotations
import hashlib
import json
import importlib.util
import sys
from pathlib import Path
import numpy as np
import torch

from control import check, sha
from design import ARMS, WRONG, RANDOM, LEVELS, SIGMAS, base_arm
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
    if name in ("masked","permuted"):
        name="rdx"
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
    for name in dict.fromkeys(base_arm(i) for i,_ in arms):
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
        if name in ("d_act","p_act","d_free","p_free"):
            from fits.train import load_factor
            p=args.factor_root/name/str(seed)/"final.pt"
            m,payload=load_factor(p,device=device,task=task,seed=seed,condition=name,allow_smoke=False)
            record=dict(checkpoint=str(p),checksum=sha(p),seed=seed,condition=name,
                        step=int(payload["step"]),smoke=bool(payload["smoke"]))
        elif name=="free":
            from free.train import load_free
            p=args.free_checkpoint
            check(p is not None,"--free-checkpoint required for free")
            m,payload=load_free(p,device=device,task=task,seed=seed,
                                allow_smoke=getattr(args,"allow_smoke",False))
            check(payload["condition"]=="free" and payload["task"]==task,"wrong free identity")
            record=dict(checkpoint=str(p),checksum=sha(p),seed=seed,condition="free",
                        step=int(payload["step"]),smoke=bool(payload["smoke"]))
        elif name in ("rdx","masked","permuted","shuffled"):
            p=checkpoint_path(task,seed,name,args.v3_job)
            m,payload,record=d2.load_residual_model(
                p,expected_condition="shuffled_action" if name=="shuffled" else "true",
                trainer_module=trainer(args.trainer_source),device=device)
        else:
            p=checkpoint_path(task,seed,name,args.v3_job)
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
    aligned=[k for k in ("rdx","masked","permuted") if k in out]
    if aligned:
        ref=aligned[0]
        for k in aligned[1:]:
            check(records[k]["checkpoint_sha256"]==records[ref]["checkpoint_sha256"],
                  "aligned checkpoint mismatch")
        for k in ("shuffled","free"):
            if k in out:
                d2.validate_residual_pair(out[ref][1],out[k][1])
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


def action_derangement(task,planner_seed,call):
    """Uniform fixed-point-free candidate permutation from an isolated stream.

    The same 300 row indices apply at every horizon step, noise level and draw.
    """
    seed=d2.derived_seed(f"action25|task={task}|planner={planner_seed}|call={call}")
    rng=np.random.Generator(np.random.PCG64(seed))
    rows=np.arange(300,dtype=np.int64)
    while True:
        perm=rng.permutation(rows)
        if not np.any(perm==rows):
            return torch.from_numpy(perm)


class VerifiedCost(d2.D2CostModel):
    """The same prediction and inference as frozen E3. Standardize *within* each CEM round."""
    def __init__(self,runner,name,weight,planner_seed):
        head,payload=runner.heads[base_arm(name)]
        adapter={"plain":"b0","raw":"b0","rtc":"b0","shuffled":"rdx",
                 "d_act":"rdx","p_act":"rdx","d_free":"rdx","p_free":"rdx",
                 "masked":"rdx","permuted":"rdx","free":"rdx"}.get(base_arm(name),base_arm(name))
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
        self.permutations={}
        self.reassigned={}
        self.reassignment_seeds={}
        self.before_shuffle={}
        self.pilot=runner.config.group=="pilot"
        self.level_verified=False
        self.zero_verified=False
        check(tuple(d2.SIGMAS)==SIGMAS and d2.NOISE_DRAWS==8,"noise schedule changed")

    @torch.inference_mode()
    def single_level(self,current,clean,actions,level):
        # Same flattened conditional forward and float64 reduction as d2.
        # Keep the existing sigma-specific common bank. No resampling.
        check(self.residual_noise_bank.shape==(3,8,5,192),"wrong bank")
        check(clean.shape==current.shape==(1,300,5,192),"wrong endpoint shape")
        z=current.reshape(-1,192)
        x=clean.reshape(-1,192)
        a=actions.reshape(z.shape[0],-1)
        def accumulate(out,k):
            sigma=z.new_full((len(z),),SIGMAS[k])
            for eps in self.residual_noise_bank[k]:
                perturb=eps.to(z).expand_as(current).reshape_as(z)
                prediction=self.scorer(z,a,x+sigma[:,None]*perturb,sigma,torch.ones_like(sigma))
                transition=(prediction-x).square().mean(dim=-1).float().reshape(1,300,5)
                out+=transition.mean(dim=-1).double()
            return out
        def empty():
            return current.new_zeros((1,300),dtype=torch.float64)
        raw=(accumulate(empty(),level)/8.).float()
        if self.pilot and self.call_count==1:
            total=empty()
            for k in range(3):accumulate(total,k)
            reference,_,_=d2.residual_endpoint_costs(self.scorer,current=current,clean=clean,actions=actions,
                                                     noise_bank=self.residual_noise_bank)
            check(torch.equal((total/24.).float(),reference),"all-level aggregation diverged from frozen reference")
            self.level_verified=True
        return raw

    @torch.inference_mode()
    def raw_cost(self,trajectory,actions,goal_embedding):
        if self.name in WRONG:
            perm=action_derangement(self.task,self.planner_seed,self.call_count)
            self.permutations[self.call_count]=perm
            # Only the verifier sees the wrong action. Never modify the rollout bank.
            wrong=actions.index_select(1,perm.to(actions.device))
            return super().raw_cost(trajectory,wrong,goal_embedding)
        if self.name in LEVELS:
            current,clean=d2.standardized_residual_inputs(trajectory,self.payload)
            level=LEVELS[self.name]
            return self.single_level(current, clean, actions, level)
        if self.name=="d_act_zero":
            current,clean=d2.standardized_residual_inputs(trajectory,self.payload)
            # Route both branches through the no-action input. This also keeps
            # the frozen E3 reduction and number of denoiser evaluations intact.
            def no_action(z,a,noisy,sigma,present):
                return self.scorer(z,torch.zeros_like(a),noisy,sigma,torch.zeros_like(present))
            _,_,unconditional=d2.residual_endpoint_costs(
                no_action,current=current,clean=clean,actions=actions,noise_bank=self.residual_noise_bank)
            if self.pilot and self.call_count==1:
                _,_,original=d2.residual_endpoint_costs(
                    self.scorer,current=current,clean=clean,actions=actions,noise_bank=self.residual_noise_bank)
                check(torch.equal(original,unconditional),"zero-command reduction differs")
                self.zero_verified=True
            return unconditional
        return super().raw_cost(trajectory,actions,goal_embedding)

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
            if self.name in RANDOM:
                # Preserve the multiplier computed on the original raw vector.
                # Only shuffle the link between the scalar penalties and plans.
                key=d2.derived_seed(f"score26|task={self.task}|planner={self.planner_seed}|call={self.call_count}")
                ids=np.random.Generator(np.random.PCG64(key)).permutation(300)
                perm=torch.from_numpy(ids.astype(np.int64))
                self.reassigned[self.call_count]=perm
                self.reassignment_seeds[self.call_count]=key
                self.before_shuffle[self.call_count]=raw.detach()
                _,scale=combine(goal,raw,self.lambda_weight)
                raw=raw.index_select(1,perm.to(raw.device))
                score=goal+scale[:,None]*raw
            else:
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
        spreads={"checkpoint_arm":base_arm(self.name),"residual_noise_sha256":digest(self.residual_noise_bank)}
        if self.name in LEVELS:
            k=LEVELS[self.name]
            spreads.update(level=SIGMAS[k],level_noise_sha256=digest(self.residual_noise_bank[k]),level_draws=8,
                           level_verified=self.level_verified)
        if self.name=="d_act_zero":spreads["zero_verified"]=self.zero_verified
        if self.name in WRONG:
            check(len(self.permutations)==self.call_count,"missing candidate permutations")
            spreads["permutations_sha256"]=digest(torch.stack(list(self.permutations.values())))
        if self.name in RANDOM:
            ncall=self.call_count
            check(len(self.reassigned)==len(self.before_shuffle)==ncall,"missing score shuffles")
            ids=torch.stack(list(self.reassigned.values()))
            check(torch.equal(ids.sort(dim=1).values,torch.arange(300).expand_as(ids)),"invalid permutation")
            before=torch.cat(list(self.before_shuffle.values()))
            after=torch.cat([r for _,r in self.spreads])
            check(torch.equal(before.gather(1,ids.to(before.device)),after),"bad score reassignment")
            check(torch.equal(before.sort(dim=1).values,after.sort(dim=1).values),"score distribution changed")
            spreads["scores_randomized"]=ncall
            spreads["score_permutations_sha256"]=digest(ids)
            spreads["score_fixed_points"]=(ids==torch.arange(300)).sum(dim=1).tolist()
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
                orig=r
                if self.name in RANDOM:
                    orig=self.before_shuffle[call]
                    d["mismatch_raw_sha256"]=digest(orig)
                    d["score_assignment_sha256"]=digest(self.reassigned[call])
                    d["score_seed"]=int(self.reassignment_seeds[call])
                d["multiplier"]=float(combine(g,orig,self.lambda_weight)[1][0])
                d["raw_verifier_mean"]=r.mean().item()
                d["scaled_verifier_sd"]=d["raw_verifier_sd"]*d["multiplier"]
                d["raw_verifier_sha256"]=digest(r)
            if self.name in (*ARMS,"permuted","d_act","d_free"):
                present=self.name!="d_act_zero" and base_arm(self.name)!="d_free"
                used=a if present else torch.zeros_like(a)
                if self.name in WRONG:
                    perm=self.permutations[call]
                    used=a.index_select(1,perm.to(a.device))
                    d["permutation_sha256"]=digest(perm)
                    d["permutation_fixed_points"]=int((perm==torch.arange(300)).sum())
                    d["identical_action_rows"]=int((used==a).flatten(2).all(-1).sum())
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
