"""Equal-evaluation PushT follow-up. Extends frozen P1R1, with no change to the episode loop."""
from pathlib import Path
import os, sys, json, time, hashlib
import numpy as np
import torch
from p1r1 import cohort, spec
from p1r1.runtime import Runner

ROOT = Path(__file__).resolve().parents[1]
GOALS = [('F','p4','render'),('M16','gpk','dataset'),('P20','gpp','dataset')]
METHODS = ['diff9000','iid9000','vp_refine','cem_best','rm_mean']
OLD = ['vp_k300','random_k300','plain_cem']
PROPOSALS = ['diff9000','vp_refine','vp_k300']

class Cached:
    """Encode the two images once per decision. Keep the 300-wide batch, fp32 and scoring operations."""
    def __init__(self, wm, detailed):
        self.wm, self.detailed = wm, detailed
        self.graph = None
        self.compared = 0
        self.worst = 0.

    def predict(self):
        emb = self.z.expand(300,-1,-1).clone()
        a = self.bank[0]
        for j in range(1,6):
            act = self.wm.action_encoder(a[:,:j].contiguous())
            pred = self.wm.predict(emb[:,-3:],act[:,-3:])[:,-1:]
            emb = torch.cat([emb,pred],dim=1)
        return self.wm.criterion({'predicted_emb':emb.unsqueeze(0),'goal_emb':self.g})

    def inputs(self, info):
        z,g = [self.wm.encode({'pixels':info[k].to('cuda')})['emb'] for k in ('pixels','goal')]
        if self.graph is None:
            self.z, self.g = z.clone(), g.clone()
            self.bank = torch.zeros((1,300,5,10),device='cuda')
            side = torch.cuda.Stream()
            side.wait_stream(torch.cuda.current_stream())
            with torch.cuda.stream(side):
                for _ in range(4): self.predict()
            torch.cuda.current_stream().wait_stream(side)
            self.graph = torch.cuda.CUDAGraph()
            with torch.cuda.graph(self.graph,stream=side):
                self.values = self.predict()
        self.z.copy_(z)
        self.g.copy_(g)

    def evaluate(self, info, a, audit):
        self.bank.copy_(a)
        self.graph.replay()
        val = self.values.clone()
        if audit:
            # Original Le-WM get_cost with the same candidates.
            d = {k: v.unsqueeze(1).expand(1,300,*v.shape[1:]) for k,v in info.items() if torch.is_tensor(v)}
            ref = self.wm.get_cost(d,a)
            error = (ref-val).abs().max().item()
            self.compared += 300
            self.worst = max(self.worst,error)
            if error>1e-4 or not torch.equal(ref.topk(30,largest=False).indices,val.topk(30,largest=False).indices):
                raise ValueError(('score disagreement',error,ref[0,:4],val[0,:4]))
        return val

class BudgetRunner(Runner):
    def solver(self, arm, seeds):
        src = 'vp_cem' if arm in PROPOSALS else 'plain_cem'
        solver, sampler, cost = super().solver(src,seeds)
        solver.decision_costs = []
        @torch.inference_mode()
        def decide(info, init_action=None):
            assert init_action is None or init_action.numel()==0
            assert solver.n_envs==1 and solver.horizon==5 and solver.action_dim==10
            self.cache.inputs(info)
            ctx = sampler.prepare(info) if sampler is not None else None
            mean, std = solver.init_action_distrib(init_action)
            mean, std = mean.to('cuda'),std.to('cuda')
            nrounds = 1 if arm in ['vp_k300','random_k300'] else 30
            chosen = None
            trace = []
            for j in range(nrounds):
                if sampler is not None and (j==0 or arm=='diff9000'):
                    a = sampler.sample(ctx,count=300,generator=solver.proposal_gen)
                else:
                    rm = arm=='rm_mean'
                    eps = torch.randn(1,300,5,2 if rm else 10,generator=solver.torch_gen,device='cuda')
                    if rm:
                        eps = eps.repeat(1,1,1,5)
                    a = eps * std.unsqueeze(1) + mean.unsqueeze(1)
                    if j==0 or arm!='iid9000':
                        a[:,0] = mean
                assert a.shape==(1,300,5,10)
                val = self.cache.evaluate(info,a,(self.cache.detailed and j in [0,1,29]) or (self.cache.compared==0 and j==0))
                cost.call_count += 1
                scores, index = torch.topk(val,30,dim=1,largest=False)
                elite = a[torch.arange(1,device='cuda').unsqueeze(1).expand(-1,30), index]
                if arm!='iid9000':
                    mean, std = elite.mean(1), elite.std(1)
                trace.append(scores[:,0])
                if chosen is None:
                    chosen, best = elite[:,0].clone(),scores[:,0].clone()
                else:
                    improve = scores[:,0]<best
                    chosen = torch.where(improve[:,None,None],elite[:,0],chosen)
                    best = torch.minimum(scores[:,0],best)
            if arm in ['rm_mean','plain_cem']: chosen = mean
            if arm=='rm_mean':
                assert torch.equal(chosen,chosen[:,:,:2].repeat(1,1,5))
            minima = torch.stack(trace).flatten().cpu().tolist()
            assert np.isfinite(minima).all()
            solver.decision_costs.append(dict(first=minima[0],lowest=min(minima),last=minima[-1],
                                          selected='mean' if arm in ['plain_cem','rm_mean'] else 'best_any'))
            return {'actions':chosen.cpu()}
        solver.solve = decide
        return solver,sampler,cost

def run():
    mode, slot = sys.argv[1],int(sys.argv[2])
    pilot = mode=='pilot'
    assert mode in ('pilot','main')
    torch.set_num_threads(4)
    torch.backends.cudnn.benchmark=False
    torch.backends.cudnn.deterministic=True
    torch.backends.cuda.matmul.allow_tf32=False
    torch.use_deterministic_algorithms(True)
    block = 25
    g, rem = divmod(slot,3*(400//block))
    seed, shard = divmod(rem,400//block)
    seed += 6101
    cells = GOALS if pilot else [GOALS[g]]
    path=ROOT/mode/str(slot)
    path.mkdir(parents=True,exist_ok=True)
    records = path/'episodes.jsonl'
    done = set()
    for line in (records.read_text().splitlines() if records.exists() else []):
        v=json.loads(line)
        done.add((v['cell'],v['eval_index'],v['arm']))
    print(mode, slot, torch.cuda.get_device_name(),flush=True)
    t0=time.time()
    runner=BudgetRunner('pusht',seed,['vp_cem','plain_cem','vp_k300','random_k300'])
    runner.cache=Cached(runner.wm,pilot)
    for name in METHODS:
        runner.arm_specs[name]=dict(family='velocity' if name in PROPOSALS else 'random',K=300,refine_steps=30)
    armset=OLD+METHODS if pilot else METHODS + ['vp_k300','plain_cem']
    meta={'job':os.getenv('SLURM_JOB_ID'),'seed':seed,'gpu':torch.cuda.get_device_name(),
          'script':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'wm':runner.record['world_model_sha256']}
    print(meta,flush=True)
    with records.open('a') as outfile:
        for cell,coh,source in cells:
            rows=sorted(cohort.read(coh,'pusht'),key=lambda r:r['eval_index'])
            assert [r['eval_index'] for r in rows]==list(range(400))
            for r in (rows[:1] if pilot else rows[shard*block:(shard+1)*block]):
                # Rotate method order across starts for timing. No shared mutable RNG state.
                shift=(r['eval_index']+seed)%len(armset)
                for arm in armset[shift:]+armset[:shift]:
                    if (cell,r['eval_index'],arm) in done: continue
                    e=runner.run(arm,r,coh,goal_source=source,outline='dataset')
                    assert e['wm_cost_calls']*300==e['decisions']*e['candidates_per_decision']
                    if arm in METHODS: assert e['candidates_per_decision']==9000
                    e.update(meta,cell=cell,study='pusht-equal-budget',peak_allocated=torch.cuda.max_memory_allocated())
                    if arm == 'plain_cem': e['refine_rounds']=30
                    print(json.dumps(e,allow_nan=False),file=outfile,flush=True)
                    if pilot: print(cell,arm,e['actions'],e['success'],e['episode_seconds'],e['decision_costs'][0],flush=True)
                print(cell,r['eval_index'],round(time.time()-t0,2),flush=True)
    meta.update(max_error=runner.cache.worst,scores_checked=runner.cache.compared,seconds=time.time()-t0,
                peak_allocated=torch.cuda.max_memory_allocated(),peak_reserved=torch.cuda.max_memory_reserved())
    (path/'complete.json').write_text(json.dumps(meta))
    print(meta)
    runner.close()

if __name__=='__main__': run()
