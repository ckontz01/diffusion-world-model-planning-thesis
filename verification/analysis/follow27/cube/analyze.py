"""Paired, start-cluster intervals for Cube-Diagonal. Inputs are CSV rows after collection."""
import csv
import json
from pathlib import Path
import sys
import numpy as np

ARMS=('d_act','d_free','p_act','p_free','plain')
SEEDS=(6101,6102,6103)
B=50_000
RNG_SEED=20261227
CONTRASTS={
    'interaction': (-1,1,1,-1,0),
    'commands_without_copy': (0,0,1,-1,0),
    'commands_with_copy': (1,-1,0,0,0),
    'copy_without_commands': (0,1,0,-1,0),
    'copy_with_commands': (1,0,-1,0,0),
    'd_act_minus_plain': (1,0,0,0,-1),
    'd_free_minus_plain': (0,1,0,0,-1),
    'p_act_minus_plain': (0,0,1,0,-1),
    'p_free_minus_plain': (0,0,0,1,-1),
}

def estimate(rows, drop_flagged):
    subset=[r for r in rows if not(drop_flagged and int(r['replay_flagged']))]
    ids=sorted({int(r['original_index']) for r in subset})
    n=len(ids)
    assert n==(229 if drop_flagged else 231)
    idx={v:i for i,v in enumerate(ids)}
    arr=np.full((n,3,5,2),-1,dtype=np.int16)
    for r in subset:
        cell=arr[idx[int(r['original_index'])],SEEDS.index(int(r['seed'])),ARMS.index(r['arm'])]
        assert (cell==-1).all()
        cell[:]=[int(r['success25']),int(r['success50'])]
    assert np.all((arr==0)|(arr==1)) and (arr[:,:,:,1]>=arr[:,:,:,0]).all()
    # Use a common resample of episode IDs for every arm, seed and endpoint.
    gen=np.random.Generator(np.random.PCG64(RNG_SEED))
    total=arr.sum(axis=1)
    draws=np.empty((B,5,2),dtype=np.int32)
    for lo in range(0,B,500):
        hi=min(B,lo+500)
        rows=gen.integers(0,n,(hi-lo,n))
        draws[lo:hi]=total[rows].sum(axis=1)
    results={'n_starts':n,'n_per_arm':3*n,'n_trials':int(n*3*5)}
    for t,tag in enumerate(('command25','command50')):
        y=arr[:,:,:,t]
        counts=y.sum(axis=(0,1))
        out={'successes':dict(zip(ARMS,counts.tolist())),'contrasts':{}}
        for name,c in CONTRASTS.items():
            paired=y@np.array(c)
            raw=draws[:,:,t]@np.array(c)
            interval=np.percentile(raw,[2.5,97.5])*(100/(3*n))
            value={'points':float(paired.mean()*100),'95pct':interval.tolist(),
                   'per_seed':(paired.mean(axis=0)*100).tolist(),'net':int(paired.sum())}
            if name=='d_free_minus_plain' and t==1:
                value['97.5pct']=(np.percentile(raw,[1.25,98.75])*(100/(3*n))).tolist()
            if name!='interaction':
                value.update(wins=int((paired>0).sum()),losses=int((paired<0).sum()))
            out['contrasts'][name]=value
        results[tag]=out
    return results

def analyze(path):
    if not __debug__:raise RuntimeError('Assertions required')
    with Path(path).open(newline='') as f:rows=list(csv.DictReader(f))
    return {'leading_contrast':'d_free_minus_plain','seeds':list(SEEDS),'bootstrap':{'draws':B,'seed':RNG_SEED,'unit':'episode','interval':'paired percentile, 95% marginal and 97.5% for D0 minus CEM at command 50'},
            'all':estimate(rows,False),'excluding_replay_flags':estimate(rows,True)}

if __name__=='__main__':print(json.dumps(analyze(sys.argv[1]),sort_keys=True,allow_nan=False,indent=2))
