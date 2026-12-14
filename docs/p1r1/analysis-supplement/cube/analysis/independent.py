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
            g = {'p4':0,'gpc':1}[record['cohort']]
            b = record['seed']-6101
            a = {'vp_k300':0,'diff9000':1,'vp_refine':2,'cem_best':3}[record['arm']]
            assert unit['index']==i and unit['slot']==(i//25)*3+b
            key = i,g,b,a
            assert key not in indices
            indices.add(key)
            assert d['success'][key] == int(record['reason']=='success')
            assert d['steps'][key]==record['actions']
            first=record['audit'][0]['rounds'][0]
            if a<3:
                assert first==reference.setdefault((i,g,b),first)
            assert d['bank_hash'][key].decode()==first['candidates']
            assert d['score_hash'][key].decode()==first['scores']
            assert d['chosen_hash'][key].decode()==record['audit'][0]['executed']
            for j,trace in enumerate(record['audit']):
                costs=[x['minimum'] for x in trace['rounds']]
                assert len(costs)==(1 if a==0 else 30)
                assert min(costs)==d['best_min'][key+(j,)]
                assert costs.index(min(costs))==d['winner'][key+(j,)]
                assert trace['executed']==trace['rounds'][costs.index(min(costs))]['choice']
                decision_count += 1
    assert len(indices)==9600 and len(reference)==2400
    assert decision_count==np.isfinite(d['timing']).sum()
    print('Independent audit of 9600 raw episodes and',decision_count,'decisions passed.')


def direct(d):
    """Construct contrasts without the estimators in analyze.py."""
    assert list(d['goals'])==['Fr','P'] and list(d['arms'])==['vp_k300','diff9000','vp_refine','cem_best']
    x=d['success'].astype(np.int32)
    result={}
    for stem,y in [('Cube',x),('Cube25',(d['steps']<=25).astype(np.int32))]:
        for goal,j in [('Fr',0),('P',1)]:
            k=stem+'_'+goal
            control,extra,hybrid,gaussian=[y[:,j,:,ii] for ii in range(4)]
            result[k]=hybrid-extra
            result[k+'_D9k_minus_CEMbest']=extra-gaussian
            result[k+'_hybrid_minus_CEMbest']=hybrid-gaussian
            result[k+'_D9k_minus_D300']=extra-control
            result[k+'_hybrid_minus_D300']=hybrid-control
            result[k+'_CEMbest_minus_D300']=gaussian-control
        for key in list(result):
            if key.startswith(stem+'_Fr'):
                result[key.replace('_Fr','_shift')]=result[key.replace('_Fr','_P')]-result[key]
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
    assert report['draws']==100000 and report['seed']==2026121308
    checked=compare_with_simulation(vals,report['contrasts'],100000,2026121308)
    keep=np.where(d['initial'].sum(axis=(1,2))==0)[0]
    subset={k:vals[k][keep] for k in ('Cube_Fr','Cube_P','Cube_shift')}
    checked_sub=compare_with_simulation(subset,report['neither_initially_met'],100000,2026121308)
    for g,goal in enumerate(['Fr','P']):
        for a,name in enumerate(['vp_k300','diff9000','vp_refine','cem_best']):
            table=report['goals'][goal][name]
            assert table['successes']==sum(map(int,d['success'][:,g,:,a].ravel()))
            assert table['hits25']==int((d['steps'][:,g,:,a]<=25).sum())
        for h in ('25','50'):
            records=report['goals'][goal]['paired_'+h]
            assert sum(records.values())==1200
            key=('Cube25_' if h=='25' else 'Cube_')+goal
            assert (records['switch_only']-records['more_only'])==int(vals[key].sum())
    for k in ('Cube_Fr','Cube_P','Cube_shift','Cube25_shift','Cube_P_hybrid_minus_CEMbest'):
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
