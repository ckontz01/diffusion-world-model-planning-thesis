"""Replay both follow-up analyses from portable trial-level records."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib, json, subprocess, sys
import pandas as pd
import numpy as np

A = Path(__file__).resolve().parent
S = A/'follow27'
D = A/'data/follow27'
C = D/'cd27-results-9001648'
P = D/'pt27-results-9001635'
V = A/'data/inputs26/ivresults-9000904'
Z = D/'pt27-stats-9001809'

def get(p): return json.loads(p.read_bytes())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def run(script, *args):
    return subprocess.check_output([sys.executable, '-B', str(S/script), *map(str,args)], cwd=S)
def check_json(a,b):
    if isinstance(a,dict):
        assert a.keys()==b.keys()
        for k in a: check_json(a[k],b[k])
    elif isinstance(a,list):
        assert len(a)==len(b)
        for x,y in zip(a,b):check_json(x,y)
    elif isinstance(a,float):
        assert np.isclose(a,b,rtol=0,atol=1.e-9),(a,b)
    else: assert a==b,(a,b)

def source():
    for folder,stage in [('cube','cd27c1'),('push','pt27s1'),('stats','pt27a1')]:
        src=S/folder
        for line in (src/(stage+'.sha256')).read_text().splitlines():
            h,f=line.split('  ',1)
            assert sha(src/f)==h,(stage,f)
        assert sha(src/'PLAN.md')==sha(S/'PLAN.md')==sha(C/'PLAN.md')
    # Rebuild the 231 pre-selected windows, including both flagged replays.
    for f in ('agcd.tsv','agcd_eligibility.tsv','factor.tsv','pilot.tsv'):
        assert sha(S/'cube'/f)==sha(C/f)
    run('cube/planner/build.py')
    mf=pd.read_csv(C/'factor.tsv',sep='\t').rename(columns={'eval_index':'index','episode_id':'episode','start_step':'start'})
    trials=pd.read_csv(C/'trials.csv')
    keys=['index','episode','start','original_index','replay_flagged','source_global_row','goal_global_row']
    assert len(mf)==231 and len(mf.merge(trials,on=keys,validate='one_to_many'))==3465
    assert trials.weight.eq((trials.arm!='plain')*.25).all()
    assert trials.groupby(['index','seed']).cube_bank_sha256.nunique().eq(1).all()
    v=get(C/'verification.json')
    assert v['n_pairs']==693 and v['n_starts']==231 and not v['replacement_slots']
    # The 12 weights and world-model digest must match the earlier four-input study.
    prior=get(A/'data/factor26/verification.json')['models']
    trained={k:h for k,h in v['models_and_code'].items() if not k.startswith('code_')}
    assert len(trained)==13 and all(prior[k]==h for k,h in trained.items())
    for name in ('run.py','verification.py','control.py','build.py'):
        assert v['models_and_code']['code_'+name]==sha(S/'cube/planner'/name)
    assert sha(S/'push/reference.json')==get(P/'verification.json')['reference_sha256']
    assert get(S/'push/reference.json')==get(V/'verification.json')
    assert sha(Z/'analysis.json')==(Z/'analysis.sha256').read_text().split()[0]
    dev=pd.read_csv(P/'dev.csv')
    fields=['episode','start','initial_sha256','target_sha256','planner_seed','environment_seed','opening_sha256','opening_cost_sha256']
    assert dev.groupby(['index','goal'])[fields].nunique().eq(1).all().all()
    assert dev.groupby(['index','goal']).size().eq(33).all()
    test=pd.read_csv(P/'trials.csv')
    assert test.new_run.eq(test.arm.isin(['d_free','p_act'])).all()
    assert test.source_arm.eq(test.arm.where(test.arm!='p_free','plain')).all()
    print('Reconstructed Cube-Diagonal eligibility. Confirmed weights and common inputs.')

def accounting():
    jobs=pd.read_csv(D/'slurm.psv',sep='|')
    assert jobs.JobID.is_unique and jobs.State.eq('COMPLETED').all() and jobs.ExitCode.eq('0:0').all()
    gpu=jobs[jobs.AllocTRES.str.contains('gres/gpu=1',regex=False)]
    assert len(gpu)==193 and len(jobs)==197
    for job,n in [(9001629,1),(9001630,15),(9001631,75),(9001628,2),(9001632,64),(9001634,36)]:
        assert set(gpu[gpu.JobID.str.startswith(str(job)+'_')].JobID)=={str(job)+'_'+str(i) for i in range(n)}
    for f,n,slots,total in [(C/'jobs.csv',75,75,3465),(P/'grid-jobs.csv',64,64,3200),(P/'jobs.csv',72,36,3600)]:
        t=pd.read_csv(f)
        assert len(t)==n and t.trials.sum()==total and set(t.slot)==set(range(slots))
        assert set(t.device)=={'NVIDIA RTX A5000'}
        if 'degenerate' in t:assert t.degenerate.sum()==0
        print(f.parent.name,f.name,total,'trials, max %.4f GiB allocated'%(t.peak.max()/2**30))
    for label in ('cd27','pt27'):
        sec=gpu.loc[gpu.JobName.str.startswith('vt-'+label+'-'),'ElapsedRaw'].sum()
        print(label,sec,'GPU seconds, %.4f GPU hours'%(sec/3600))
    assert gpu.ElapsedRaw.sum()==104655
    assert jobs.loc[jobs.JobID=='9001633','EndOffset'].item()<jobs.loc[jobs.JobID.str.startswith('9001634_'),'StartOffset'].min()

def verify():
    if not __debug__:raise RuntimeError('Assertions required')
    source()
    accounting()
    # Run the original estimation scripts and compare every saved estimate.
    cube=json.loads(run('cube/analyze.py', C/'trials.csv'))
    check_json(cube,get(C/'analysis.json'))
    with TemporaryDirectory() as tmp:
        path=Path(tmp)/'push.json'
        run('stats/push_report.py',V,P,path)
        check_json(get(path),get(Z/'analysis.json'))
    # Independently recompute from matched arrays and check all weight selections.
    print(run('audit.py').decode('utf-8'))
    print('Both analyses reproduced, including both adjusted 97.5% intervals.')
if __name__=='__main__':verify()
