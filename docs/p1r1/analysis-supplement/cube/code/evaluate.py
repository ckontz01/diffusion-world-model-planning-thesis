"""Le-WM Cube. Match the reference best-scored search and the frozen E8 episode loop."""
from pathlib import Path
import hashlib, json, os, platform, sys, time
from datetime import datetime, timezone

import numpy as np
import torch

from p1r1 import cohort, spec
from p1r1.runtime import Runner
import reference_loop

ROOT = Path(__file__).resolve().parents[1]
GOALS = [('Fr','p4'), ('P','gpc')]
ARMS = ['vp_k300','diff9000','vp_refine','cem_best']
SEEDS = [6101,6102,6103]
PER_JOB = 25
PLAN = '3cff74b8899ca52bca96a2b81283cea2005779e416ce7cec60bdb1bc1f7303ea'
CHECKPOINTS = ['33cc2676640446d44b26946138b03724d2f2d24beb962c54e8dc3f4d0523dca2',
               '9f6fbf9a332707e47d94eb1c7d24ce7b720d6095248d55ce9fb5825da0a59d87',
               '786fb621ebbded5f78c4c5f6d7ac68d9f12768a6ed45ced26163ae8cbbd41fbe']


def digest(t):
    return hashlib.sha256(t.detach().cpu().contiguous().numpy().tobytes()).hexdigest()


def save(path, item):
    tmp = path.with_suffix('.partial-' + str(os.getpid()))
    tmp.write_bytes((json.dumps(item, allow_nan=False, sort_keys=True, separators=(',', ':')) + '\n').encode())
    os.replace(tmp, path)


def now():
    return datetime.now(timezone.utc).isoformat()


class CubeCost(reference_loop.Cached):
    def inputs(self, info):
        # The context and graph are identical to the reference solver, with the
        # input width set to 5 actions of 5 coordinates each for Cube.
        z,g = [self.wm.encode({'pixels':info[k].to('cuda')})['emb'] for k in ('pixels','goal')]
        if self.graph is None:
            self.z, self.g = z.clone(), g.clone()
            self.bank = torch.zeros((1,300,5,25),device='cuda')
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


class CubeRunner(Runner):
    def rendered_goal(self, world, row, target, seeds, start=None):
        image = super().rendered_goal(world, row, target, seeds, start=start)
        pixels = np.asarray(world.infos['pixels'])
        assert pixels.dtype == np.uint8 and pixels.shape == (1,1,224,224,3)
        if self.raw_start is None:
            self.raw_start = pixels.copy()
        delta = np.abs(self.raw_start.astype(np.int16)-pixels.astype(np.int16))
        self.start_check = dict(levels=int(delta.max()),pixels=int((delta.max(-1)>0).sum()))
        for key in ('levels','pixels'):
            assert self.start_check[key] <= spec.E3A_RENDER_TOLERANCE[key],self.start_check
        return image

    def solver(self, arm, seeds):
        source = 'plain_cem' if arm=='cem_best' else 'vp_cem'
        solver, sampler, cost = super().solver(source,seeds)
        solver.decision_costs = []
        self.current_audit = audit = []

        @torch.inference_mode()
        def decide(info, init_action=None):
            assert init_action is None or init_action.numel()==0
            assert solver.n_envs==1 and solver.horizon==5 and solver.action_dim==25
            if len(audit)==0:
                if self.initial_frame is None:
                    self.initial_frame=info['pixels'].clone()
                if self.start_check['pixels']==0:
                    assert torch.equal(self.initial_frame,info['pixels'])
                info=dict(info)
                info['pixels']=self.initial_frame.clone()
            self.cache.inputs(info)
            ctx = sampler.prepare(info) if sampler is not None else None
            mean, std = solver.init_action_distrib(init_action)
            mean, std = mean.to('cuda'),std.to('cuda')
            nrounds = 1 if arm=='vp_k300' else 30
            chosen = None
            trace = []
            for j in range(nrounds):
                if sampler is not None and (j==0 or arm=='diff9000'):
                    a = sampler.sample(ctx,count=300,generator=solver.proposal_gen)
                else:
                    eps = torch.randn(1,300,5,25,generator=solver.torch_gen,device='cuda')
                    a = eps * std.unsqueeze(1) + mean.unsqueeze(1)
                    a[:,0] = mean
                assert a.shape==(1,300,5,25)
                val = self.cache.evaluate(info,a,self.cache.detailed or self.cache.compared==0)
                cost.call_count += 1
                assert val.shape==(1,300) and torch.isfinite(val).all() and torch.isfinite(a).all()
                scores, index = torch.topk(val,30,dim=1,largest=False)
                elite = a[torch.arange(1,device='cuda').unsqueeze(1).expand(-1,30), index]
                mean, std = elite.mean(1), elite.std(1)
                entry = dict(minimum=scores[0,0].item(),index=index[0,0].item(),
                             candidates=digest(a),scores=digest(val),choice=digest(elite[:,0]))
                if j==0:
                    entry.update(pixels=digest(info['pixels']),goal=digest(info['goal']))
                trace.append(entry)
                if chosen is None:
                    chosen, best = elite[:,0].clone(),scores[:,0].clone()
                else:
                    improve = scores[:,0]<best
                    chosen = torch.where(improve[:,None,None],elite[:,0],chosen)
                    best = torch.minimum(scores[:,0],best)
            winner = min(range(nrounds),key=lambda j:trace[j]['minimum'])
            assert digest(chosen)==trace[winner]['choice'] and best.item()==trace[winner]['minimum']
            solver.decision_costs.append(dict(first=trace[0]['minimum'],lowest=best.item(),
                                              last=trace[-1]['minimum'],selected='best_any'))
            audit.append(dict(winner=winner,best=best.item(),executed=digest(chosen),rounds=trace))
            return {'actions':chosen.cpu()}
        solver.solve=decide
        return solver,sampler,cost


def check_bundle(rows, seed, index):
    assert len(rows)==8 and len({(e['episode_id'],e['start_step']) for e in rows})==1
    assert len({json.dumps(x['seeds'],sort_keys=True) for x in rows})==1
    for goal,coh in GOALS:
        rr=[e for e in rows if e['cell']==goal]
        assert sorted(x['arm'] for x in rr)==sorted(ARMS)
        assert len({x['initial_predicate'] for x in rr})==1
        starts=[x['audit'][0]['rounds'][0] for x in rr]
        assert len({x['pixels'] for x in starts})==1 and len({x['goal'] for x in starts})==1
        learned=[x['audit'][0]['rounds'][0] for x in rr if x['arm']!='cem_best']
        assert learned[0]==learned[1]==learned[2], 'learned first batches or scores differ'
        for x in rr:
            assert x['cohort']==coh and x['seed']==seed and x['eval_index']==index
            assert x.get('goal_step')==(20 if goal=='P' else None)


def evaluate():
    mode,slot=sys.argv[1],int(sys.argv[2])
    pilot=mode=='pilot'
    assert mode in ('pilot','main')
    assert hashlib.sha256((ROOT/'code'/'PROTOCOL.md').read_bytes()).hexdigest()==PLAN
    assert hashlib.sha256(Path(reference_loop.__file__).read_bytes()).hexdigest()=='639c07e7fcde24cc9b640ff79c1f1c5af34ae850d46055c4e2f5812e4de1eab5'
    assert 400 % PER_JOB==0 and 0<=slot<(1 if pilot else (400//PER_JOB)*3)
    seed=SEEDS[slot%3]
    begin=slot//3*PER_JOB
    indices=[0,1,2,327] if pilot else list(range(begin,begin+PER_JOB))
    torch.set_num_threads(4)
    torch.backends.cudnn.benchmark=False
    torch.backends.cudnn.deterministic=True
    torch.backends.cuda.matmul.allow_tf32=False
    torch.use_deterministic_algorithms(True)
    dest=ROOT/mode/str(slot)
    dest.mkdir(parents=True,exist_ok=True)
    job=os.environ.get('SLURM_JOB_ID') or 'local'
    script=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    t0=time.perf_counter()
    meta=dict(job=job,mode=mode,slot=slot,start_time=now(),seed=seed,indices=indices,host=platform.node(),
              gpu=torch.cuda.get_device_name(0),device_bytes=torch.cuda.get_device_properties(0).total_memory,
              python=platform.python_version(),torch=str(torch.__version__),script=script,plan=PLAN)
    print('begin',meta,flush=True)
    runner=CubeRunner('cube',seed,['vp_cem','plain_cem','vp_k300'])
    runner.cache=CubeCost(runner.wm,pilot)
    for name in ARMS[1:]:
        runner.arm_specs[name]=dict(family='random' if name=='cem_best' else 'velocity',K=300,refine_steps=30)
    assert runner.record['velocity_checkpoint_sha256']==CHECKPOINTS[seed-6101]
    assert runner.record['world_model_sha256']=='5175b8d7a99b3c19aeee08027c666fb0562e316f14c36e74ac3a52ecce531e07'
    starts={c:sorted(cohort.read(c,'cube'),key=lambda r:r['eval_index']) for _,c in GOALS}
    assert all([x['eval_index'] for x in rows]==list(range(400)) for rows in starts.values())
    for f,p in zip(starts['p4'],starts['gpc']):
        assert all(f[k]==p[k] for k in ('episode_id','start_step','source_global_row','goal_global_row'))
        assert p['goal_step']==20 and p['controller']=='cube_push'
    meta.update(setup_seconds=time.perf_counter()-t0,config=runner.record)
    save(dest/('job-'+job+'.json'),meta)
    print('ready',meta['setup_seconds'],flush=True)
    executed=0
    for index in indices:
        target=dest/('unit-%03d.json'%index)
        if target.exists():
            old=json.loads(target.read_text())
            assert old['script']==script and old['gpu']==meta['gpu'] and old['plan']==PLAN
            check_bundle(old['episodes'],seed,index)
            print('previously complete',index,flush=True)
            continue
        runner.cache.detailed=pilot and index==0
        rows=[]
        for g,(cell,coh) in enumerate(GOALS if (index+seed)%2 else GOALS[::-1]):
            runner.raw_start=None
            runner.initial_frame=None
            shift=0 if pilot else (index+seed+g)%len(ARMS)
            for arm in ARMS[shift:]+ARMS[:shift]:
                row=starts[coh][index]
                checked=runner.cache.compared
                with torch.inference_mode():
                    e=runner.run(arm,row,coh,goal_source='render',outline='native',cube_reset='cleared')
                n=e['decisions']
                k=1 if arm=='vp_k300' else 30
                assert e['goal_source']=='render' and e['cube_reset']=='cleared' and e['task']=='cube'
                assert e['candidates_per_decision']==300*k and e['wm_cost_calls']==n*k
                assert e['proposal_calls']==n*dict(vp_k300=1,diff9000=30,vp_refine=1,cem_best=0)[arm]
                assert 1<=e['actions']<=50 and n==1+(e['actions']>25)
                assert e['reason'] in ('success','budget') and (e['success'] or e['actions']==50)
                assert e['success']==(e['reason']=='success')
                assert len(runner.current_audit)==len(e['decision_seconds'])==n
                assert all(len(item['rounds'])==k for item in runner.current_audit)
                assert e['seeds']==spec.episode_seeds('cube',seed,index,'p4')
                e.update(study='cube-lewm-budget',cell=cell,audit=runner.current_audit,order=executed,
                         within_cell_render=runner.start_check,scores_checked=runner.cache.compared-checked)
                rows.append(e)
                executed+=1
                print(now(),index,cell,arm,round(e['episode_seconds'],3),'seconds',
                      'peak-MiB',round(torch.cuda.max_memory_allocated()/2**20),flush=True)
        check_bundle(rows,seed,index)
        save(target,dict(slot=slot,seed=seed,index=index,plan=PLAN,job=job,script=script,mode=mode,
                         gpu=meta['gpu'],episodes=rows,completed=now()))
        print('unit',index,'checked',flush=True)
    meta.update(completed=now(),seconds=time.perf_counter()-t0,executed=executed,max_error=runner.cache.worst,
                scores_checked=runner.cache.compared,peak_allocated=torch.cuda.max_memory_allocated(),
                peak_reserved=torch.cuda.max_memory_reserved())
    runner.close()
    save(dest/'complete.json',meta)
    print('complete',now(),executed,'direct checks',meta['scores_checked'],'worst error',meta['max_error'],
          'elapsed',round(meta['seconds'],2))


if __name__=='__main__':
    evaluate()
