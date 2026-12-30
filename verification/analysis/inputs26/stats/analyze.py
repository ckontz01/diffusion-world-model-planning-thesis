"""Recompute the three planned comparisons and secondary diagnostics offline.
python -B stats/analyze.py PUSH_DIR CUBE_DIR CUBE_PRIOR_DIR OUTPUT_DIR
"""
import sys, json, hashlib, csv
from pathlib import Path
import numpy as np
import pandas as pd

SEED, B = 20261226, 50000
SEEDS=(6101,6102,6103)
FACTOR=['p_act','p_free','d_act','d_free']
CONTROL=['rdx','masked','permuted','free']
NEW=['randomized','d_act_zero','d_act_perm','d_act_randomized']+[a+'_s'+s for a in ('d_act','d_free') for s in ('025','1','4')]
PLAN='e4608e40ee0bcea097f9db9ca6f3ef2aa62e66096da6784606d79043c4a2ede2'
OLD='e9f3e7230483489522cf4a9ee97cb6222717c3de3d1a5464dbca2b0ffaf0c4c6'
PUSH='c665919583fe1fab514334735de72ad35429dccf9ae9ba430dcab892e69d8dbf'
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(path):
    v=json.loads((path/'verification.json').read_bytes())
    for name,digest in v['sha256'].items(): assert sha(path/name)==digest,name
    d=pd.read_csv(path/'trials.csv')
    return v,d
def inputs(push,cube,prior):
    vp,p=load(push);vc,c=load(cube);vo,o=load(prior)
    assert vp['plan_sha256']==vc['plan_sha256']==PLAN
    assert sha(prior/'trials.csv')==vc['reference_sha256']==OLD
    assert sha(push/'push.tsv')==PUSH
    assert len(p)==len(c)==9000 and len(o)==11700
    assert set(p.arm)==set(FACTOR+['plain']) and set(c.arm)==set(NEW)
    assert set(p.task)=={'pusht'} and set(c.task)=={'cube'}
    assert p.reindex(columns=['episode','start']).drop_duplicates().shape[0]==300
    assert (c.t0==0).all() and c.reused_from.isna().all()
    assert c.weight.eq(.25).all() and c.goal.eq('F').all()
    o=o[o.arm.isin(FACTOR+CONTROL+['plain'])].copy()
    assert len(o)==8100 and o.reused_from.isna().all()
    o['goal']='F';o['task']='cube'
    both=pd.concat([o,c],ignore_index=True)
    for task,df,mf,goals,arms in [('pusht',p,push/'push.tsv',{'F','M16'},5),('cube',both,prior/'eligible.tsv',{'F'},19)]:
        manifest=pd.read_csv(mf,sep='\t')[['eval_index','episode_id','start_step']]
        uniq=df[['index','episode','start']].drop_duplicates().sort_values('index')
        assert len(uniq)==uniq.episode.nunique()==uniq['index'].nunique()==300
        assert np.array_equal(uniq.values,manifest.values)
        assert not df.duplicated(['index','seed','goal','arm']).any()
        assert set(df.goal)==goals and set(df.seed)==set(SEEDS)
        assert len(df)==300*3*len(goals)*arms and df.arm.nunique()==arms
        assert df.success25.isin([0,1]).all() and df.success50.isin([0,1]).all()
        assert df.t0.isin([0,1]).all() and df.actions.between(1,50).all()
        assert (df.success50.eq(1)|df.actions.eq(50)).all()
        assert df.success25.eq(df.success50.eq(1)&df.actions.le(25)).all()
        assert df.weight.eq(np.where(df.arm=='plain',0.,.25)).all()
        assert df.decisions.eq(1+df.actions.gt(25)).all()
        g=df.groupby(['index','seed','goal'])
        pairing=['t0','opening_sha256','opening_cost_sha256']+(['cube_bank_sha256'] if task=='cube' else ['initial_sha256','target_sha256','planner_seed','environment_seed','initial_pixels_sha256','target_pixels_sha256'])
        for col in pairing:
            assert df[col].notna().all() and g[col].nunique().eq(1).all(),col
    return p,both
def uncertainty(y):
    # y contains per-parent totals over all repetitions for each estimating equation.
    n=len(y);gen=np.random.Generator(np.random.PCG64(SEED))
    result=np.empty((B,y.shape[1]),np.float64)
    for lo in range(0,B,1000):
        m=min(1000,B-lo)
        ids=gen.integers(0,n,(m,n),dtype=np.int64)
        ids+=np.arange(m)[:,None]*n
        weights=np.bincount(ids.ravel(),minlength=m*n).reshape(m,n)
        result[lo:lo+m]=weights@y
    return np.quantile(result,[.025,.975,.05/6,1-.05/6],axis=0)
def report(label,data):
    main=(label=='pusht')
    pairs=[(a,'plain') for a in sorted(set(data.arm)-{'plain'})]
    pairs.extend([('p_act','p_free'),('d_act','d_free'),('d_free','p_free'),('d_act','p_act'),('p_act','d_free')])
    diffs={'command_by_copy':('p_act','p_free','d_act','d_free')}
    if not main:
        pairs.extend([('rdx','permuted'),('rdx','masked'),('rdx','free'),('randomized','permuted'),
                      ('d_act','d_act_zero'),('d_act','d_act_perm'),('d_act_zero','d_act_perm'),
                      ('d_act_randomized','d_act_perm'),('d_act_zero','d_free'),('d_act','d_act_randomized')])
        for sig in ('025','1','4'):
            pairs+=[('d_act_s'+sig,'d_free_s'+sig)]
        diffs['noise_high_minus_low']=('d_act_s4','d_free_s4','d_act_s025','d_free_s025')
    parents=sorted(data['index'].unique())
    fields=[];columns=[]
    def add(meta,kind,key,value,win='',loss='',both='',neither=''):
        tot=value.groupby(level='index').sum().reindex(parents).values
        assert np.isfinite(tot).all()
        cols=dict(**meta,kind=kind,contrast=key,trials=len(value),successes=int(value.sum()) if kind=='rate' else '',
                  wins=win,losses=loss,both=both,neither=neither,count_difference=int(value.sum()) if kind!='rate' else '')
        fields.append(cols)
        columns.append(tot)
    for h in (25,50):
        wide=data.pivot(index=['index','seed','goal'],columns='arm',values='success'+str(h)).sort_index().astype(int)
        for goal in (['all','F','M16'] if main else ['F']):
            base=wide if goal=='all' else wide[wide.index.get_level_values('goal')==goal]
            for seed in ['all',*SEEDS]:
                d=base if seed=='all' else base[base.index.get_level_values('seed')==seed]
                meta=dict(task=label,horizon=h,goal=goal,seed=seed,parents=len(parents))
                for a in d.columns: add(meta,'rate',a,d[a])
                for a,b in pairs:
                    delta=d[a]-d[b]
                    add(meta,'pair',a+' - '+b,delta,int((delta>0).sum()),int((delta<0).sum()),int((d[a]&d[b]).sum()),int((1-(d[a]|d[b])).sum()))
                for key,(a,b,c,e) in diffs.items():add(meta,'interaction',key,d[a]-d[b]-d[c]+d[e])
    totals=np.column_stack(columns).astype(np.float64)
    bounds=uncertainty(totals)
    for i,r in enumerate(fields):
        scale=100/r['trials']
        r.update(estimate=float(totals[:,i].sum()*scale),low95=bounds[0,i]*scale,high95=bounds[1,i]*scale,
                 low_adj=bounds[2,i]*scale,high_adj=bounds[3,i]*scale)
        r['leading']=int(r['horizon']==50 and r['seed']=='all' and
            ((main and r['goal']=='all' and r['contrast']=='command_by_copy') or
             (not main and r['contrast'] in ['randomized - permuted','noise_high_minus_low'])))
    return fields

def diagnostic(path,task):
    v=json.loads((path/'validation.json').read_bytes())
    for a in FACTOR:
        for seed in SEEDS:
            item=v[a+'_'+str(seed)]
            assert item['step']==100000 and item['task']==task and not item['smoke']
            for sig in ('0.25','1.0','4.0'):
                yield dict(task=task,arm=a,seed=seed,sigma=sig,mse=item['validation']['by_sigma'][sig],
                           pairs=item['validation']['pairs'])
def main(push,cube,prior,output):
    assert __debug__
    p,c=inputs(push,cube,prior)
    rows=report('pusht',p)+report('cube',c)
    primary=[r for r in rows if r['leading']]
    assert len(primary)==3
    output.mkdir(parents=True,exist_ok=False)
    for name,items in [('primary',primary),('estimates',rows),('validation',list(diagnostic(push,'pusht'))+list(diagnostic(prior,'cube')))]:
        with (output/(name+'.csv')).open('x',newline='') as f:
            w=csv.DictWriter(f,fieldnames=items[0].keys());w.writeheader();w.writerows(items)
    obj=dict(plan=PLAN,bootstrap_reps=B,bootstrap_seed=SEED,unit='start',push_trials=len(p),cube_new=len(c)-8100,
             cube_inherited=8100,analysis=sha(__file__),sha256={p.name:sha(p) for p in output.glob('*.csv')})
    (output/'verification.json').write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')
    print((output/'primary.csv').read_text())
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
