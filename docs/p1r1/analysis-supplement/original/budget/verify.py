"""Reproduce the additional analyses from de-identified paired outcomes (Python 3 + NumPy)."""
from pathlib import Path
import os, json, statistics, math, sys, hashlib
for variable in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:
    os.environ[variable]='1'
import numpy as np
if not __debug__:
    raise SystemExit('Run verification with assertions enabled (omit -O and -OO).')
ROOT=Path(__file__).resolve().parent
REPS=100000
def load_file(name):
    with np.load(ROOT/name,allow_pickle=False) as archive:
        return {key:archive[key] for key in archive.files}

def intervals(*parts):
    """Average contrasts within each start first. Each part uses independent starting states."""
    generator=np.random.default_rng(20261213)
    point=np.mean([v.mean(axis=0) for v in parts],axis=0)
    draws=np.zeros((REPS,len(point)))
    for v in parts:
        n=len(v)
        offset=np.arange(1000)[:,None]*n
        for ix in range(0,REPS,1000):
            indices=generator.integers(n,size=(1000,n))
            counts=np.bincount((indices+offset).ravel(),minlength=n*1000).reshape(1000,n)
            draws[ix:ix+1000]+=(counts @ v)/(n*len(parts))
    lo,hi=np.percentile(draws,[2.5,97.5],axis=0)
    return np.column_stack((point,lo,hi))

def legacy():
    data=load_file('legacy.npz')
    def deltas(cell):
        one,rank,cem=data['pusht_'+cell].T.astype(np.float64)
        return np.column_stack((rank-cem,rank-one))*(100/3)
    shared=np.mean([deltas(x) for x in ('M16','M24','P20')],axis=0)
    independent=[deltas(x) for x in ('U','StackT','Antigoal')]
    summary={'shared':intervals(shared).tolist(),'separate':intervals(*independent).tolist()}
    seeds=json.loads((ROOT/'seed-estimates.json').read_text(encoding='utf-8'))
    critical=math.sqrt(2*.95**2/(1-.95**2))
    tcheck={}
    for group,rows in seeds.items():
        for label,values in rows.items():
            assert len(values)==3
            avg=statistics.mean(values)
            width=critical*statistics.stdev(values)/math.sqrt(3)
            tcheck[group+' / '+label]=[avg,avg-width,avg+width]
    summary['block_t']=tcheck
    return summary

def budgets():
    d=load_file('budget.npz')
    y=d['success']
    assert y.shape==(400,3,3,7) and np.isin(y,[0,1]).all()
    assert d['goals'].tolist()==['F','M16','P20']
    assert d['arms'].tolist()==['vp_k300','diff9000','iid9000','vp_refine','cem_best','plain_cem','rm_mean']
    assert np.isin(d['original'],[0,1]).all()
    assert np.isin(d['hardware'],[1,2]).all()
    assert np.isin(d['steps'],np.arange(1,51)).all()
    assert np.all(y[d['steps']<50]==1)
    first=d['first_min']
    assert np.ptp(first[..., [0,1,3]],axis=-1).max()==0
    assert np.ptp(first[..., [2,4,5]],axis=-1).max()==0
    assert np.isfinite(first).all() and (first>=0).all()
    s=d['timing'].copy()
    assert np.array_equal(s[...,1]>0,d['steps']>25)
    assert np.isfinite(s).all() and (s[...,0]>0).all() and (s[...,1]>=0).all()
    # Remove the first timed decision in each job, which sets up the CUDA graph and checks scores.
    assert d['warmup'].sum()==144
    s[...,0][d['warmup']==1]=0
    times={}
    for device in [1,2]:
        if not (d['hardware']==device).any(): continue
        times[str(device)]=[]
        for j in range(7):
            t=s[...,j,:][d['hardware']==device]
            t=t[t>0]
            times[str(device)].append([int(len(t)),float(np.median(t))])
    out={'arms':d['arms'].tolist(),'goals':d['goals'].tolist(),'episodes':int(y.size),
         'evaluations_for_planning':int(np.sum((1+(d['steps']>25).astype(np.int32))*
                                              np.array([300,9000,9000,9000,9000,9000,9000]))),
         'decisions':np.sum(d['timing']>0,axis=(0,1,2,4)).tolist(),
         'success_percent':(y.mean(axis=(0,2))*100).tolist(),
         'initial_count_by_goal':d['init'].sum(axis=(0,2)).tolist(),
         'differences_from_legacy':(y[..., [0,5]]!=d['original']).sum(axis=(0,2)).tolist(),
         'decision_seconds':times,
         'per_block_percent':(y.mean(axis=0)*100).tolist()}
    # A single vector per physical start preserves every dependence across arms, goals and blocks.
    diffs=[(0,5),(1,5),(1,0),(1,2),(1,4),(1,3),(4,2),(3,1),(3,4),(6,5),(0,6),(1,6),(4,5),(3,0),(2,5)]
    means=y.mean(axis=2)*100
    matrix=[]
    for a,b in diffs:
        gap=means[:,:,a]-means[:,:,b]
        matrix.append(np.column_stack((gap,gap[:,1:]-gap[:,:1])))
    summary=intervals(np.hstack(matrix)).reshape(len(diffs),5,3)
    out['contrasts']={out['arms'][a]+' - '+out['arms'][b]:res.tolist() for (a,b),res in zip(diffs,summary)}
    return out

def hardware():
    d=load_file('budget.npz')
    devices=json.loads((ROOT/'hardware.json').read_text(encoding='utf-8'))
    allcases=set((6101+int(s),int(i),['vp_k300','plain_cem'][k]) for i,s,k in
                 np.argwhere(d['original'][:,2]!=d['success'][:,2][:,:,[0,5]]))
    assert len(allcases)==46
    assert allcases==set(tuple(w) for w in json.loads((ROOT/'experiment/differences.json').read_text()))
    out={}
    for name in ['A5000','Ada']:
        info=devices[name]
        assert len(info['native'])==len(allcases) and len(info['seconds'])==3
        assert {tuple(row[:3]) for row in info['native']}==allcases
        same_old,same_new,same_steps=0,0,0
        for seed,i,arm,y,steps,oldsteps in info['native']:
            j=['vp_k300','plain_cem'].index(arm)
            newindex=[0,5][j]
            same_old+=int(y==d['original'][i,2,seed-6101,j])
            same_new+=int(y==d['success'][i,2,seed-6101,newindex])
            same_steps+=int(steps==(oldsteps if name=='Ada' else d['steps'][i,2,seed-6101,newindex]))
        out[name]={'matches_earlier':same_old,'matches_new':same_new,'same_device_steps':same_steps,
                   'elapsed_seconds':sum(info['seconds']),'gpu_hours':sum(info['seconds'])/3600}
    return out

def allocations():
    groups=json.loads((ROOT/'allocations.json').read_text(encoding='utf-8'))
    output={}
    for title,d in groups.items():
        seconds=d['seconds']
        assert min(seconds)>=0
        output[title]=[len(seconds),sum(seconds),sum(seconds)/3600]
    assert output['Equal-budget comparison'][0]==144
    assert output['Mixture training'][0]==12
    assert output['Technical pilot'][0]==1
    assert output['Training process only'][1]<=output['Mixture training'][1]
    excluded={'Training process only','Technical pilot','Equal-budget comparison','Excluded unsuccessful unlearned jobs'}
    sums=[y for k,y in output.items() if k not in excluded]
    assert len(sums)==8
    output['Earlier December successful jobs']=np.sum(sums,axis=0).tolist()
    return output

def check_execution(d):
    """Check all independent job summaries against the layout and the published totals."""
    record=json.loads((ROOT/'execution.json').read_text(encoding='utf-8'))
    pilot=record['pilot']
    assert pilot['scores_checked']==25500 and pilot['max_error']==0.0
    assert len(record['main'])==144
    for part,job in enumerate(record['main']):
        g,remaining=divmod(part,48)
        s,chunk=divmod(remaining,16)
        assert job['scores_checked']==300 and job['max_error']==0.0
        assert job['episodes']==175 and job['shard']==part
        first=chunk*25
        mark=d['warmup'][first:first+25,g,s]
        # The evaluator rotates the order of the seven planners on each start.
        first_arm=[1,2,3,4,6,0,5][(first+6101+s)%7]
        assert mark.sum()==1 and mark[0,first_arm]==1
        assert 0<job['peak_allocated']<=job['peak_reserved']
        assert job['decisions']==int((d['timing'][first:first+25,g,s]>0).sum())
    assert sum(job['scores_checked'] for job in record['main'])==43200
    assert sum(job['episodes'] for job in record['main'])==d['success'].size
    for key in ['peak_allocated','peak_reserved']:
        peak=max(job[key] for job in record['main'])
        assert peak==record[key]
    print('Checked pilot and 144 job summaries for 43,200 direct score comparisons.')
    print('Peak allocated and reserved memory (GiB):',
          *[round(record[key]/2**30,2) for key in ('peak_allocated','peak_reserved')])


def compare(a,b):
    if isinstance(a,dict):
        assert set(a)==set(b)
        return sum(compare(a[k],b[k]) for k in a)
    if isinstance(a,list):
        assert isinstance(b,list) and len(a)==len(b)
        return sum(compare(u,w) for u,w in zip(a,b))
    if isinstance(a,str):
        assert a==b
        return 0
    assert math.isclose(a,b,abs_tol=1e-8,rel_tol=1e-10),(a,b)
    return 1

if __name__=='__main__':
    if '--legacy' in sys.argv:
        print(json.dumps(legacy(),indent=2))
    else:
        results={'earlier':legacy(),'followup':budgets(),'ledger':allocations(),'diagnostic':hardware()}
        if '--json' in sys.argv:
            print(json.dumps(results,indent=2,sort_keys=True,allow_nan=False))
        else:
            for line in (ROOT/'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines():
                h,filename=line.split('  ')
                assert hashlib.sha256((ROOT/filename).read_bytes()).hexdigest()==h,filename
            reference=json.loads((ROOT/'results.json').read_text(encoding='utf-8'))
            check_execution(load_file('budget.npz'))
            number=compare(results,reference)
            print('Verified',number,'numerical values in results.json.')
