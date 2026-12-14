"""Independent, simulator-free DINO-WM follow-up analysis. Python 3.10, NumPy 1.26.4.

From the results folder run python analysis/analyze.py. No external files required.
The output contains the preplanned start-paired intervals including the two goals,
their difference, and unadjusted descriptive checks. All effects are in points.
"""
from pathlib import Path
import numpy as np
import hashlib, json, argparse, sys

ROOT = Path(__file__).resolve().parents[1]
SEED = 2026121307
B = 100000
GOALS = ['F','M16']
ARMS = ['vp_k300','diff9000','vp_refine']


def load_data(path):
    with np.load(path,allow_pickle=False) as data:
        d = dict(data)
    assert d['goals'].tolist()==GOALS and d['arms'].tolist()==ARMS and d['blocks'].tolist()==[6101,6102,6103]
    assert d['lewm_arms'].tolist()==ARMS+['plain_cem']
    assert d['historical_arms'].tolist()==['vp_k300','plain_cem']
    h,steps = d['success'],d['steps']
    assert h.shape == steps.shape == (400,2,3,3)
    assert np.isin(h,[0,1]).all() and (steps>=1).all() and (steps<=50).all() and (steps[h==0]==50).all()
    assert d['initial'].shape==(400,2,3) and np.isin(d['initial'],[0,1]).all()
    assert not np.ptp(d['initial'],axis=2).any()
    assert d['lewm'].shape==(400,2,3,4,2) and d['historical'].shape==(400,2,3,2,2)
    for k in ['bank_hash','score_hash']:
        x=d[k]
        assert x.shape==h.shape and (x==x[...,0:1]).all() and (np.char.str_len(x)==64).all()
    assert (np.ptp(d['first_min'][...,0],axis=3)==0).all()
    assert (d['first_min'][...,0]>=d['best_min'][...,0]).all()
    assert (d['last_min'][...,0]>=d['best_min'][...,0]).all()
    active = np.stack([np.ones_like(h,dtype=bool),steps>25],axis=-1)
    assert (np.isfinite(d['timing'])==active).all() and (d['timing'][active]>0).all()
    assert ((d['winner']>=0)==active).all() and (d['winner'][active]<30).all()
    return d


def rate_block(x):
    return [float(v) for v in x.mean(0)*100.0]


def describe(d):
    h = d['success'].astype(int)
    early = h*(d['steps']<=25)
    le = d['lewm'][...,0].astype(int)
    le25 = le*(d['lewm'][...,1]<=25)
    old = d['historical'][...,0].astype(int)
    summary = {}
    for g,goal in enumerate(GOALS):
        result = {}
        for a,name in enumerate(ARMS):
            v,first = h[:,g,:,a],early[:,g,:,a]
            st = d['steps'][:,g,:,a]
            result[name] = dict(trials=int(v.size),successes=int(v.sum()),success_percent=float(v.mean()*100),
                                hits25=int(first.sum()),hits25_percent=float(first.mean()*100),
                                block_percent=rate_block(v),block25_percent=rate_block(first),
                                decisions=int(v.size+(st>25).sum()),
                                median_actions=float(np.median(st)),mean_actions=float(st.mean()))
        for name,mat in [('50',h),('25',early)]:
            p,q = mat[:,g,:,1],mat[:,g,:,2]
            result['paired_'+name] = dict(both=int((p*q).sum()),neither=int(((1-p)*(1-q)).sum()),
                                         switch_only=int((q>p).sum()),more_only=int((p>q).sum()))
        result['historical_D300'] = dict(changed_success=int((h[:,g,:,0]!=old[:,g,:,0]).sum()),
                                          changed_steps=int((d['steps'][:,g,:,0]!=d['historical'][:,g,:,0,1]).sum()),
                                          net_success=int(h[:,g,:,0].sum()-old[:,g,:,0].sum()))
        result['historical_standard_CEM_pct'] = float(old[:,g,:,1].mean()*100)
        summary[goal] = result
    timing={}
    for a,name in enumerate(ARMS):
        t = d['timing'][...,a,:].astype(float)
        t[...,0][d['warmup'][...,a]] = np.nan
        tt = t[np.isfinite(t)]
        all_times = d['timing'][...,a,:]
        timing[name] = dict(decisions=int(np.isfinite(all_times).sum()),eligible=int(tt.size),
                           median_seconds=float(np.median(tt)),q25=float(np.quantile(tt,.25)),
                           q75=float(np.quantile(tt,.75)),mean_seconds=float(tt.mean()),
                           total_solver_hours=float(np.nansum(all_times)/3600),
                           total_episode_hours=float(d['episode_seconds'][...,a].sum()/3600),
                           evaluations=int(np.isfinite(all_times).sum()*(300 if a==0 else 9000)))
    return summary,timing,(h,early,le,le25)


def contrast_arrays(h,early,le,le25):
    arrays={}
    for name,mat in [('DINO',h),('DINO25',early),('Le',le),('Le25',le25)]:
        dif = mat[...,2] - mat[...,1]
        arrays[name+'_F'] = dif[:,0]
        arrays[name+'_M16'] = dif[:,1]
        arrays[name+'_shift'] = dif[:,1]-dif[:,0]
        if name.startswith('DINO'):
            for a,label in [(1,'D9k'),(2,'hybrid')]:
                for j,goal in enumerate(GOALS):
                    arrays[f'{name}_{goal}_{label}_minus_D300'] = mat[:,j,:,a]-mat[:,j,:,0]
    for suffix in ('','25'):
        for goal in ['F','M16','shift']:
            arrays['DINO_minus_Le'+suffix+'_'+goal] = arrays['DINO'+suffix+'_'+goal] - arrays['Le'+suffix+'_'+goal]
    return arrays


def bootstrap(arrays,seed):
    """Use one resampled vector of start multiplicities for all paired contrasts."""
    keys = list(arrays)
    x = np.stack([arrays[k].sum(1) for k in keys],axis=1).astype(np.int32)
    n,m = x.shape
    assert all(v.shape==(n,3) for v in arrays.values())
    rng = np.random.default_rng(seed)
    sums=np.empty((B,m),dtype=np.int32)
    chunk=500
    for start in range(0,B,chunk):
        take = rng.integers(0,n,size=(chunk,n))
        multiplicity=np.bincount((take + np.arange(chunk)[:,None]*n).ravel(),minlength=chunk*n)
        sums[start:start+chunk] = multiplicity.reshape(chunk,n).astype(np.int32) @ x
    results={}
    for j,key in enumerate(keys):
        draws = sums[:,j].astype(np.float64)*(100/(3*n))
        point = 100*int(x[:,j].sum())/(3*n)
        out = dict(pp=point,ci95=np.quantile(draws,[.025,.975]).tolist(),block_pp=rate_block(arrays[key]),
                   positive_starts=int((x[:,j]>0).sum()),negative_starts=int((x[:,j]<0).sum()),
                   tied_starts=int((x[:,j]==0).sum()),starts=n)
        if key in ['DINO_F','DINO_M16','DINO_shift']:
            out['ci_three_contrasts'] = np.quantile(draws,[.025/3,1-.025/3]).tolist()
        results[key]=out
    return results

def analyze(d):
    summary,timing,matrices = describe(d)
    designs = contrast_arrays(*matrices)
    results = bootstrap(designs,SEED)
    keep = (d['initial']==0).all(axis=(1,2))
    sub = {k:v[keep] for k,v in designs.items() if k in ['DINO_F','DINO_M16','DINO_shift']}
    neither = bootstrap(sub,SEED)
    f,m,delta = [results['DINO_'+k] for k in ('F','M16','shift')]
    decisions=dict(positive_shift=bool(delta['ci95'][0]>0),negative_shift=bool(delta['ci95'][1]<0),
                   reversal_in_expected_direction=bool(f['pp']<0<m['pp']),
                   both_expected_signs_resolved=bool(f['ci95'][1]<0<m['ci95'][0]),
                   both_expected_signs_resolved_bonferroni=bool(
                       f['ci_three_contrasts'][1]<0<m['ci_three_contrasts'][0]))
    return dict(seed=SEED,draws=B,goals=summary,timing=timing,contrasts=results,neither_initially_met=neither,
                decisions=decisions,initially_satisfied_by_goal=d['initial'][:,:,0].sum(0).tolist(),
                distinct_excluded=int((~keep).sum()))


def cli():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,default=ROOT/'data'/'paired.npz')
    p.add_argument('--write',type=Path)
    p.add_argument('--check',type=Path)
    options=p.parse_args()
    d=load_data(options.data)
    results=analyze(d)
    if options.write:
        options.write.write_text(json.dumps(results,indent=2,sort_keys=True,allow_nan=False)+'\n',encoding='utf-8')
    if options.check:
        expected=json.loads(options.check.read_text(encoding='utf-8'))
        assert results==expected, 'Reported and recomputed estimates differ'
        print('Reproduced all estimates in',options.check.name)
    print('Success counts out of 1200 per goal/block-averaged arm. Rates in percent.')
    for goal in GOALS:
        for name in ARMS:
            r=results['goals'][goal][name]
            print(f"{goal:4} {name:12s} {r['successes']:4d} ({r['success_percent']:6.2f}%) "
                  f"  through 25 {r['hits25']:4d} ({r['hits25_percent']:6.2f}%)")
    print('Changes in percentage points with paired 95% intervals. Hybrid minus 9000 diffusion draws.')
    for k,item in results['contrasts'].items():
        lo,hi=item['ci95']
        print(f"{k:35s} {item['pp']:+7.2f} [{lo:+7.2f}, {hi:+7.2f}]",
              ' '.join(f"{z:+6.2f}" for z in item['block_pp']))
    print('Primary change among initially unsatisfied pairs',results['neither_initially_met']['DINO_shift'])
    print('Median solver seconds per decision after first call',
          {k:round(v['median_seconds'],3) for k,v in results['timing'].items()})
    print('Decision under the dated plan',results['decisions'])


if __name__ == '__main__':
    cli()
