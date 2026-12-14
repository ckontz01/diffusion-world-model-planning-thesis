"""Separate control replay only. The study inputs are read-only and no observation is replaced."""
from pathlib import Path
import sys, os, hashlib, time, platform, json
import torch
import evaluate as frozen

ROOT=Path(__file__).resolve().parents[1]
AUX=[0,1,100,199,300,399]


class Observer(frozen.Continuation):
    def solver(self,arm,seeds):
        assert arm=='vp_k300'
        planner,sampler,cost=super().solver(arm,seeds)
        sample=sampler.sample
        self.recorded=[]

        def observe(context,*,count,generator):
            entry=generator.get_state().clone()
            actions=sample(context,count=count,generator=generator)
            if not self.recorded:
                # The live proposal draw is complete. Reproduce its source noise using a separate generator.
                exit_state=generator.get_state().clone()
                current,goal=context
                assert current.shape==goal.shape and current.shape[0]==1
                model=sampler.proposal_model
                shape=(current.shape[0]*count,model.action_horizon,model.primitive_action_dim)
                assert shape==(300,25,2)
                clone=torch.Generator(device=current.device)
                clone.set_state(entry)
                raw=torch.randn(shape,generator=clone,device=current.device,dtype=current.dtype)
                assert torch.equal(clone.get_state(),exit_state) and torch.equal(exit_state,generator.get_state())
                self.recorded.append(dict(current=frozen.digest(current),target=frozen.digest(goal),
                                          initial_noise=frozen.digest(raw),state=frozen.digest(entry),
                                          samples=frozen.digest(actions)))
            return actions
        sampler.sample=observe
        return planner,sampler,cost


def run():
    assert hashlib.sha256(Path(frozen.__file__).read_bytes()).hexdigest()=='f6efc07908d08a582b978b45e850c3dae902fc6384e2efdec1b46cd2e854444d'
    kind,slot=sys.argv[1],int(sys.argv[2])
    assert kind in ('ada','a5000')
    assert 0<=slot<(12 if kind=='ada' else 3)
    seed=6101+slot%3
    gpu=torch.cuda.get_device_name(0)
    assert gpu==('NVIDIA RTX 6000 Ada Generation' if kind=='ada' else 'NVIDIA RTX A5000')
    torch.set_num_threads(4)
    torch.backends.cudnn.benchmark=False
    torch.backends.cudnn.deterministic=True
    torch.backends.cuda.matmul.allow_tf32=False
    torch.use_deterministic_algorithms(True)
    begin=time.perf_counter()
    folder=ROOT/kind/str(slot)
    folder.mkdir(parents=True,exist_ok=True)
    job=os.environ['SLURM_JOB_ID']
    assert not (folder/'complete.json').exists()
    indices=list(range(slot//3*100,slot//3*100+100)) if kind=='ada' else list(AUX)
    script=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    meta=dict(mode=kind,slot=slot,seed=seed,indices=indices,script=script,job=job,host=platform.node(),
              python=platform.python_version(),torch=str(torch.__version__),gpu=gpu,start=frozen.now())
    print('start',meta,flush=True)
    runner=Observer('pusht',seed,['vp_k300'],world_model='dino')
    assert runner.record['velocity_checkpoint_sha256']==frozen.CHECKPOINTS[seed-6101]
    assert runner.record['dino']['grid']==7
    starts={coh:sorted(frozen.cohort.read(coh,'pusht'),key=lambda r:r['eval_index']) for _,coh,_ in frozen.GOALS}
    assert all([x['eval_index'] for x in rows]==list(range(400)) for rows in starts.values())
    meta.update(setup_seconds=time.perf_counter()-begin,config=runner.record)
    frozen.save(folder/('job-'+job+'.json'),meta)
    done=0
    for i in indices:
        path=folder/('unit-%03d.json'%i)
        if path.exists():
            old=json.loads(path.read_bytes())
            assert old['script']==script and old['gpu']==gpu and old['seed']==seed and old['index']==i
            assert len(old['episodes'])==2
            continue
        records=[]
        for goal,cohort,src in (frozen.GOALS if (i+seed)%2 else frozen.GOALS[::-1]):
            with torch.inference_mode():
                e=runner.run('vp_k300',starts[cohort][i],cohort,goal_source=src,outline='dataset')
            n=e['decisions']
            assert n==1+(e['actions']>25) and 1<=e['actions']<=50
            assert e['world_model']=='dino' and e['seeds']==frozen.spec.episode_seeds('pusht',seed,i,'p4')
            assert e['wm_cost_calls']==e['proposal_calls']==n and e['candidates_per_decision']==300
            assert len(runner.current_audit)==n and len(runner.recorded)==1
            r=runner.current_audit[0]['rounds'][0]
            assert r['candidates']==runner.recorded[0]['samples']
            e.update(cell=goal,audit=runner.current_audit,extra=runner.recorded[0])
            records.append(e)
            done+=1
        frozen.save(path,dict(job=job,mode=kind,index=i,seed=seed,gpu=gpu,script=script,episodes=records))
        print(frozen.now(),kind,slot,i,'checked',flush=True)
    runner.close()
    meta.update(executed=done,completed=frozen.now(),seconds=time.perf_counter()-begin,
                peak_allocated=torch.cuda.max_memory_allocated(),peak_reserved=torch.cuda.max_memory_reserved())
    frozen.save(folder/'complete.json',meta)
    print('complete',kind,slot,done,meta['seconds'],flush=True)


if __name__=='__main__':
    run()
