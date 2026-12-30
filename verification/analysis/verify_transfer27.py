"""Recheck December 27 trials, paired comparisons, flags and allocation ledger offline."""
from pathlib import Path
import numpy as np
import pandas as pd
import hashlib, json, os, sys, tempfile, subprocess
from collections import Counter
A=Path(__file__).resolve().parent
S=A/'transfer27'
D=A/'data/transfer27'
P=A/'data/inputs26/ivresults-9000904'
T=A.parent/'generated'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def get(p):return json.loads(p.read_bytes())
def interval(x):return np.percentile(x,[2.5,97.5])
def draws(y,rng):
    # Keep every seed and, on replay, every goal for a selected parent.
    return np.concatenate([y[rng.integers(len(y),size=(1000,len(y)))].mean(axis=1) for _ in range(50)])
def run(*a):subprocess.run([sys.executable,'-B',*map(str,a)],check=True,cwd=S)
def folder(tag):return next(D.glob(tag+'-results-*'))
def verify():
    if not __debug__:raise ValueError('Run without -O')
    rp=folder('rp27');ag=folder('ag27')
    run('ag/build.py','--check')
    for p in (rp,ag):
        check=get(p/'verification.json')
        assert check['models']==get(P/'verification.json')['models']
        assert check['plan_sha256']==sha(S/'PLAN.md')
        assert check['trials']==9000 and check['paired']==1800
        for n,h in check['sha256'].items():assert h==sha(p/n),n
        t=pd.read_csv(p/'jobs.csv')
        assert len(t)==180 and t.trials.eq(50).all() and set(t.slot)==set(range(180))
        print(p.name,Counter(t.device),t.peak.max()/2**30,check['degenerate_calls'])
    with tempfile.TemporaryDirectory() as temp:
        dest=Path(temp)/'out'
        run(S/'stats/analyze.py',rp/'trials.csv',ag/'trials.csv',P/'trials.csv',dest)
        for n in ('estimates','primary','seeds'):
            f=n+'.csv'
            pd.testing.assert_frame_equal(pd.read_csv(dest/f),pd.read_csv(D/'analysis'/f),rtol=0,atol=1e-8)
    q=pd.read_csv(D/'analysis/estimates.csv')
    raw={s:pd.read_csv(p/'trials.csv') for s,p in (('replay',rp),('anygoal',ag),('p3',P))}
    assert set(raw['replay'].episode).isdisjoint(raw['p3'].episode)
    old=pd.read_csv(A/'data/pooled.csv').query("task=='pusht' and arm in ['plain','free','rdx']")
    v=pd.read_csv(rp/'previous.csv')
    b=v.merge(old,on=['index','seed','goal','arm'],validate='one_to_one')
    assert len(b)==5400 and (b.previous50==b.success50).all() and (b.previous25==b.success25).all()
    b=b.merge(raw['replay'],left_on=['index','seed','goal','new_arm','episode','start'],right_on=['index','seed','goal','arm','episode','start'],suffixes=('_old',''),validate='one_to_one')
    assert len(b)==5400 and (b.current50==b.success50).all() and ((b.previous_plan==b.plan_sha256)==b.same_plan).all()
    print('Archived vs rerun',b.groupby('arm').agg(identical_plans=('same_plan','sum'),before=('previous50','sum'),after=('current50','sum')))
    assert (b.query("arm=='plain'").previous50==b.query("arm=='plain'").current50).all()
    rng=np.random.default_rng(20261227)
    for study,goals in [('replay',('F','M16')),('anygoal',('Antigoal','StackT'))]:
        r=raw[study]
        sample=[]
        for goal in goals:
            d=r[r.goal==goal]
            assert len(d)==4500 and d.episode.nunique()==300
            assert ((d.actions<=25)==(d.success25==1)).all() and (d.loc[d.success50==0,'actions']==50).all()
            assert d.weight.eq((d.arm!='plain')*.25).all()
            assert d.groupby(['index','seed']).arm.nunique().eq(5).all()
            if study=='anygoal':
                path=ag/(goal+'.tsv')
                assert sha(path)==sha(S/'ag'/path.name)
                m=pd.read_csv(path,sep='\t').rename(columns={'eval_index':'index','episode_id':'episode','start_step':'start'})
                assert len(m.merge(d,on=['index','episode','start','original_index','replay_flagged'],validate='one_to_many'))==4500
            c=d.pivot_table(index='index',columns='arm',values='success50',aggfunc='sum').sort_index()
            y=(c.d_act-c.d_free).values
            sample.append(y)
            print(study,goal,c.sum().to_dict(),'initial parents',d[d.t0==1]['index'].nunique())
        if study=='replay':
            bs=draws(sample[1],rng)*100/3
        else:
            bs=(draws(sample[0],rng)+draws(sample[1],rng))*100/6
        m=q[(q.study==study)&(q.leading==1)].iloc[0]
        np.testing.assert_allclose(np.percentile(bs,[1.25,98.75]),[m.low_adj,m.high_adj],atol=1e-7)
    agd=raw['anygoal']
    bad=set(agd[agd.replay_flagged==1]['index'])
    assert bad=={51099,51179,51235}
    # Descriptive flag exclusion, retaining equal weight per dataset.
    rng=np.random.default_rng(20261228)
    x=[];bs=[]
    for goal in ('Antigoal','StackT'):
        gg=agd[(agd.goal==goal)&(agd.replay_flagged==0)]
        c=gg.pivot_table(index='index',columns='arm',values='success50',aggfunc='sum').sort_index()
        delta=(c.d_act-c.d_free).values
        x.append(delta.mean()*100/3);bs.append(draws(delta,rng)*100/3)
    print('Omit flagged StackT, then equal-weight mean',x[1],interval(bs[1]),np.mean(x),interval(np.mean(bs,axis=0)))
    # Paired secondary comparison: both methods for computing the value of commands.
    b=b[b.arm!='plain'].copy()
    b['diff']=b['current50']-b['previous50']
    rates=b.pivot_table(index='index',columns=['goal','arm'],values='diff',aggfunc='sum').sort_index()
    y=(rates['M16','d_act']-rates['M16','d_free']).values
    alt=draws(y,np.random.default_rng(20261229))*100/3
    print('Replay minus original recipe benefit, M16',y.mean()*100/3,interval(alt))
    l=pd.read_csv(D/'slurm.psv',sep='|')
    assert l.JobID.is_unique
    gl=l[l.AllocTRES.str.contains('gres/gpu=1',na=False)]
    assert len(gl)==364 and gl.State.eq('COMPLETED').all() and gl.ExitCode.eq('0:0').all()
    for j,n in [(9001264,2),(9001265,2),(9001266,180),(9001267,180)]:
        assert set(gl[gl.JobID.str.startswith(str(j)+'_')].JobID)=={str(j)+'_'+str(i) for i in range(n)}
    print(gl.groupby('JobName').ElapsedRaw.sum()/3600,gl.ElapsedRaw.sum()/3600)
    print('Reproduced both primary figures independently and all complete-study estimates.')
if __name__=='__main__':verify()
