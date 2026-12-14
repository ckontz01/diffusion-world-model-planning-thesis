"""Independent check of paired conclusions using direct indexing and discrete convolution.

Run this after analyze.py writes data/results.json. The optional --raw flag checks
all rows of the local full archive against the reduced arrays. No private paths
are needed for the default checks.
"""
from pathlib import Path
import math
import json
import argparse
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def exact(v):
    """Distribution of a resampled start total, convolved n times and scaled."""
    n = len(v)
    lower = int(v.min())
    freq = np.bincount(v-lower)/float(n)
    p = np.ones(1)
    for _ in range(n):
        p = np.convolve(p, freq)
    values = (np.arange(p.size) + lower*n) * 100.0/(3*n)
    np.testing.assert_allclose(p.sum(), 1, atol=1e-10)
    np.testing.assert_allclose(p @ values, v.mean()*100/3, atol=1e-10)
    np.testing.assert_allclose(p @ (values - v.mean()*100/3)**2, v.var()/n*(100/3)**2, atol=1e-10)
    qt = values[np.searchsorted(np.cumsum(p), [0.025, 0.975])]
    return qt.tolist()


def verify_raw(d):
    indices = set()
    reference = {}
    decision_count = 0
    for p in (ROOT/'raw'/'main').glob('*/unit-*.json'):
        unit = json.loads(p.read_bytes())
        assert unit['mode']=='main'
        for record in unit['episodes']:
            i = record['eval_index']
            g = {'p4':0,'gpk':1}[record['cohort']]
            b = record['seed']-6101
            a = {'vp_k300':0,'diff9000':1,'vp_refine':2}[record['arm']]
            assert unit['index']==i and unit['slot']==(i//5)*3+b
            key = i,g,b,a
            assert key not in indices
            indices.add(key)
            assert d['success'][key] == int(record['reason']=='success')
            assert d['steps'][key]==record['actions']
            assert record['audit'][0]['rounds'][0]==reference.setdefault((i,g,b),record['audit'][0]['rounds'][0])
            assert d['bank_hash'][key].decode()==reference[(i,g,b)]['candidates']
            assert d['score_hash'][key].decode()==reference[(i,g,b)]['scores']
            assert d['chosen_hash'][key].decode()==record['audit'][0]['executed']
            for j,trace in enumerate(record['audit']):
                costs=[x['minimum'] for x in trace['rounds']]
                assert len(costs)==(1 if a==0 else 30)
                assert min(costs)==d['best_min'][key+(j,)]
                assert costs.index(min(costs))==d['winner'][key+(j,)]
                decision_count += 1
    assert len(indices)==7200 and len(reference)==2400
    assert decision_count==np.isfinite(d['timing']).sum()
    print('Independent audit of 7200 raw episodes and',decision_count,'decisions passed.')


def direct(d):
    """Construct contrasts without the estimators in analyze.py."""
    assert list(d['goals'])==['F','M16'] and list(d['arms'])==['vp_k300','diff9000','vp_refine']
    x=d['success'].astype(np.int32)
    y=d['lewm'][...,0].astype(np.int32)
    l=d['steps']
    r=d['lewm'][...,1]
    result={}
    for suffix in ('','25'):
        for name,arm,step in [('DINO',x,l),('Le',y,r)]:
            m=arm if not suffix else np.where(step>25,0,arm)
            f=m[:,0,:,2]-m[:,0,:,1]
            alt=m[:,1,:,2]-m[:,1,:,1]
            result[name+suffix+'_F']=f
            result[name+suffix+'_M16']=alt
            result[name+suffix+'_shift']=alt-f
            if name=='DINO':
                for group,j in [('F',0),('M16',1)]:
                    result[name+suffix+'_'+group+'_D9k_minus_D300']=m[:,j,:,1]-m[:,j,:,0]
                    result[name+suffix+'_'+group+'_hybrid_minus_D300']=m[:,j,:,2]-m[:,j,:,0]
        for group in ('F','M16','shift'):
            result['DINO_minus_Le'+suffix+'_'+group]=result['DINO'+suffix+'_'+group]-result['Le'+suffix+'_'+group]
    return result


def compare_with_simulation(series,reported,draws,seed):
    keys=list(series)
    n=len(series[keys[0]])
    assert all(v.shape==(n,3) for v in series.values())
    v=np.stack([m.sum(axis=1) for m in series.values()],axis=-1).astype(np.int16)
    rng=np.random.default_rng(seed)
    sums=np.empty((draws,len(keys)),np.int32)
    for b in range(0,draws,400):
        m=min(400,draws-b)
        idx=rng.integers(n,size=(m,n))
        sums[b:b+m]=v[idx].sum(1,dtype=np.int32)
    output={}
    for j,k in enumerate(keys):
        diff=v[:,j].astype(np.int32)
        r=reported[k]
        np.testing.assert_allclose(r['pp'],sum(map(int,diff))*100/(n*3),atol=1e-11)
        np.testing.assert_allclose(r['block_pp'], np.sum(series[k],axis=0)*100/n,atol=1e-11)
        np.testing.assert_allclose(r['ci95'], np.percentile(sums[:,j],[2.5,97.5])*100/(3*n), atol=1e-10)
        if 'ci_three_contrasts' in r:
            np.testing.assert_allclose(r['ci_three_contrasts'],
                np.quantile(sums[:,j],[1/120,119/120])*100/(3*n),atol=1e-10)
        output[k]=dict(pp=r['pp'],empirical_interval=exact(diff),planned_interval=r['ci95'])
    return output


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw',action='store_true')
    parser.add_argument('--write',type=Path)
    opt=parser.parse_args()
    with np.load(ROOT/'data'/'paired.npz',allow_pickle=False) as inp:
        d=dict(inp)
    if opt.raw:verify_raw(d)
    report=json.loads((ROOT/'data'/'results.json').read_bytes())
    vals=direct(d)
    assert set(vals)==set(report['contrasts'])
    assert report['draws']==100000 and report['seed']==2026121307
    checked=compare_with_simulation(vals,report['contrasts'],100000,2026121307)
    keep=np.where(d['initial'].sum(axis=(1,2))==0)[0]
    subset={k:vals[k][keep] for k in ('DINO_F','DINO_M16','DINO_shift')}
    checked_sub=compare_with_simulation(subset,report['neither_initially_met'],100000,2026121307)
    for g,goal in enumerate(['F','M16']):
        for a,name in enumerate(['vp_k300','diff9000','vp_refine']):
            table=report['goals'][goal][name]
            assert table['successes']==sum(map(int,d['success'][:,g,:,a].ravel()))
            assert table['hits25']==int((d['steps'][:,g,:,a]<=25).sum())
        for h in ('25','50'):
            records=report['goals'][goal]['paired_'+h]
            assert sum(records.values())==1200
            key=('DINO25_' if h=='25' else 'DINO_')+goal
            assert (records['switch_only']-records['more_only'])==int(vals[key].sum())
    for k in ('DINO_F','DINO_M16','DINO_shift','DINO25_shift','DINO_minus_Le_shift'):
        print(k,checked[k])
    print('Paired resampling by direct indexing agrees with the independent multiplicity calculation.')
    print('Supplementary convolution estimates have no Monte Carlo variability.')
    comparison=dict(full=checked,neither=checked_sub)
    if opt.write:
        opt.write.write_text(json.dumps(comparison,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    else:
        assert comparison==json.loads((ROOT/'data'/'independent.json').read_bytes())


if __name__=='__main__':
    main()
