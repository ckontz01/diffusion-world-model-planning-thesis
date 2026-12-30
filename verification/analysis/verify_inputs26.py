"""Verify the additional trials and recompute the planned tests from scratch."""
from pathlib import Path
import hashlib, json, os, sys, tempfile, subprocess
import numpy as np
import pandas as pd

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())

def verify(source,results,prior):
    if not __debug__:raise RuntimeError('Assertions required')
    def data(prefix):
        dirs=list(results.glob(prefix+'results-[0-9]*'))
        assert len(dirs)==1,dirs
        dest=dirs[0]
        v=read(dest/'verification.json')
        assert v.get('plan_sha256',v.get('plan'))==digest(source/'PLAN.md')
        for n,h in v['sha256'].items():assert digest(dest/n)==h,n
        return dest,v
    p,vp=data('iv')
    c,vc=data('ic')
    stats,vs=data('i7')
    assert vs['analysis']==digest(source/'stats/analyze.py')
    assert vc['reference_sha256']==digest(prior/'trials.csv')
    assert vc['reference_verification_sha256']==digest(prior/'verification.json')
    assert vp['trials']==vc['trials']==9000 and vp['paired']==1800 and vc['paired']==900
    for folder in (p,c):
        jobs=pd.read_csv(folder/'jobs.csv')
        assert len(jobs)==jobs.slot.nunique()==180 and jobs.trials.eq(50).all()
        assert jobs.seconds.gt(0).all() and jobs.peak.gt(0).all()
    train=read(p/'validation.json')
    assert len(train)==12
    for seed in range(6101,6104):
        items=[v for k,v in train.items() if k.endswith(str(seed))]
        assert len(items)==4
        for key in ('initial_state_sha256','draw_sha256','split_sha256','stats_sha256','parameter_count','model_config'):
            assert all(i[key]==items[0][key] for i in items)
        for i in items:
            assert i['step']==100000 and i['task']=='pusht' and not i['smoke']
            assert i['checkpoint_sha256']==vp['models'][i['condition']+'_'+str(seed)]
    tx=pd.read_csv(p/'trials.csv')
    group=tx.groupby(['index','seed'])
    assert len(group)==900 and group.size().eq(10).all()
    for col in ('planner_seed','environment_seed','opening_sha256','initial_sha256'):
        assert group[col].nunique().eq(1).all()
    goals=read(p/'goals.json')
    checks=read(p/'checks.json')
    assert checks['manifest']==digest(p/'goals.json') and checks['source_sha256']==digest(p/'push.tsv')
    assert len(goals)==checks['exact_replays']==checks['retained']==300 and checks['outline_resets']==600
    for g in goals:
        u=tx[(tx['index']==int(g['eval_index']))&(tx.goal=='M16')]
        assert len(u)==15 and u.reference_sha256.eq(g['sha256']).all()
    before=pd.read_csv(c/'permuted_reference.csv').set_index(['index','seed']).sort_index()
    diag=pd.read_csv(c/'opening.csv')
    assert len(diag)==9000 and len(before)==900
    def arm(a):return diag[diag.arm.eq(a)].set_index(['index','seed']).sort_index()
    for a,b,col in [(arm('randomized'),before,'mismatch_raw_sha256'),
                    (arm('d_act_randomized'),arm('d_act_perm'),'raw_verifier_sha256')]:
        assert a.mismatch_raw_sha256.eq(b[col]).all()
        for k in ('permutation_sha256','command_sha256','multiplier'):assert a[k].eq(b[k]).all(),k
    assert arm('randomized').reassigned_sha256.eq(arm('d_act_randomized').reassigned_sha256).all()
    assert before.permutation_sha256.eq(arm('d_act_perm').permutation_sha256).all()
    for s in ('025','1','4'):
        a=arm('d_act_s'+s);b=arm('d_free_s'+s)
        assert a.level_noise_sha256.notna().all() and a.level_noise_sha256.eq(b.level_noise_sha256).all()
    assert diag.groupby(['index','seed']).level_noise_sha256.nunique().eq(3).all()
    new=pd.read_csv(c/'trials.csv')
    joined=new.merge(diag,on=['index','seed','arm','episode'],validate='one_to_one')
    assert len(joined)==9000
    assert joined.score_randomizations.eq(joined.arm.isin(['randomized','d_act_randomized'])*30*joined.decisions).all()
    selected=pd.read_csv(prior/'trials.csv')
    selected=selected[~selected.arm.str.endswith('_opt')].copy()
    selected['goal']='F'
    assert len(selected)==8100 and selected.reused_from.isna().all()
    combined=pd.concat([selected,new],ignore_index=True)
    env=dict(os.environ,OPENBLAS_NUM_THREADS='2',MKL_NUM_THREADS='2',OMP_NUM_THREADS='2')
    with tempfile.TemporaryDirectory() as td:
        tmp=Path(td)/'result'
        subprocess.run([sys.executable,'-B',str(source/'stats/analyze.py'),str(p),str(c),str(prior),str(tmp)],check=True,env=env,stdout=subprocess.DEVNULL)
        for n in ('validation','estimates','primary'):
            pd.testing.assert_frame_equal(pd.read_csv(tmp/(n+'.csv')),pd.read_csv(stats/(n+'.csv')),check_dtype=False,rtol=0.0,atol=1.e-8)
    t=pd.read_csv(stats/'estimates.csv',dtype={'seed':str})
    assert len(t)==816 and t.leading.sum()==3
    for label,records in [('cube',combined),('pusht',tx)]:
        audit(t[t.task==label],records)
    old=pd.read_csv(prior/'analysis/primary.csv').iloc[0]
    q=t.query("task=='cube' and seed=='all' and contrast=='command_by_copy' and horizon==50").iloc[0]
    assert np.allclose([old.difference_pp,old.lower95_pp,old.upper95_pp],[q.estimate,q.low95,q.high95],atol=1e-8)
    print('Verified 18,000 additional trials. Recomputed all follow-up comparisons and independently bootstrapped all pooled estimates.')

def audit(t,data):
    # Independent estimator with direct parent row bootstrap, integer success totals.
    res=np.random.default_rng(20261226).integers(0,300,size=(50000,300))
    for k,g in t.groupby(['goal','seed','horizon']):
        goal,seed,h=k
        dd=data if goal=='all' else data[data.goal==goal]
        if seed!='all':dd=dd[dd.seed==int(seed)]
        y=dd.pivot(index=['index','seed','goal'],columns='arm',values=f'success{h}').sort_index().astype(int)
        assert not y.isna().any().any()
        counts=y.groupby(level='index').sum().to_numpy()
        if seed=='all' and goal in ['all','F','M16']:
            sums=np.empty((len(res),y.shape[1]))
            for i in range(y.shape[1]):sums[:,i]=counts[:,i][res].sum(axis=1)
            totals=pd.DataFrame(sums,columns=y.columns)
        for r in g.itertuples():
            if r.kind=='rate':
                delta=y[r.contrast]
                assert delta.sum()==r.successes
                f=lambda z:z[r.contrast]
            elif r.kind=='pair':
                aa,bb=r.contrast.split(' - ')
                f=lambda z:z[aa]-z[bb]
                delta=f(y)
                assert [r.wins,r.losses,r.neither,r.both]==[int((delta==1).sum()),int((delta==-1).sum()),int(((y[aa]==0)&(y[bb]==0)).sum()),int(((y[aa]==1)&(y[bb]==1)).sum())]
            else:
                if r.contrast=='command_by_copy':f=lambda z:(z.p_act-z.p_free)-(z.d_act-z.d_free)
                else:
                    assert r.contrast=='noise_high_minus_low'
                    f=lambda z:(z.d_act_s4-z.d_free_s4)-(z.d_act_s025-z.d_free_s025)
                delta=f(y)
            assert len(delta)==r.trials and np.isclose(delta.mean()*100,r.estimate)
            if seed=='all':
                q=np.quantile(f(totals)*100/len(delta),[.025,.975,1/120,119/120],method='linear')
                assert np.allclose(q,[r.low95,r.high95,r.low_adj,r.high_adj],atol=1e-8), (r,q)

if __name__=='__main__':
    base=Path(__file__).resolve().parent
    if len(sys.argv)>1:
        assert len(sys.argv)==4
        verify(*map(Path,sys.argv[1:]))
    else:verify(base/'inputs26',base/'data/inputs26',base/'data/factor26')
