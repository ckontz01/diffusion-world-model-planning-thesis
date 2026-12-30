"""Paired sensitivity to development-selected weights, using the existing test windows."""
import csv, json, os, sys, hashlib
from pathlib import Path
import numpy as np
ARMS=['d_act','d_free','p_act','p_free','plain']
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):
    a=np.full((300,3,2,5,2),-1,dtype=np.int16)
    identity={}
    with p.open(newline="") as src:
        for r in csv.DictReader(src):
            i=int(r['index'])-40000
            s=int(r['seed'])-6101
            g=['F','M16'].index(r['goal'])
            assert 0<=i<300 and 0<=s<3
            x=a[i,s,g,ARMS.index(r['arm'])]
            assert (x==-1).all()
            x[:]=[int(r['success25']),int(r['success50'])]
            tag=tuple(r[k] for k in ('index','episode','start','planner_seed','environment_seed','initial_sha256','target_sha256','opening_sha256','opening_cost_sha256'))
            assert identity.setdefault((i,s,g),tag)==tag
    assert (a>=0).all() and (a<=1).all() and (a[...,0]<=a[...,1]).all() and len(identity)==1800
    return a,identity
def main(ref,dest,output):
    assert __debug__
    ref,dest,output=map(Path,[ref,dest,output])
    verification=json.loads((dest/'verification.json').read_text())
    for name,value in verification['sha256'].items():
        assert Path(name).name==name and digest(dest/name)==value
    assert digest(ref/'trials.csv')==json.loads((ref/'verification.json').read_bytes())['sha256']['trials.csv']
    tuned,index=load(dest/'trials.csv')
    fixed,idx2=load(ref/'trials.csv')
    assert index==idx2
    assert np.array_equal(tuned[:,:,:,4],fixed[:,:,:,4])
    result={'primary':'D0_minus_plain, M16, command 50, 97.5% interval','weights':verification['weights'],'input_sha256':digest(dest/'trials.csv'),'bootstrap':{'seed':20261227,'n':50000,'unit':'start'},'endpoints':{}}
    b=50000
    rng=np.random.default_rng(20261227)
    hits=np.empty((b,300),dtype=np.int16)
    for k in range(0,b,500):
        draws=rng.integers(0,300,size=(500,300))
        hits[k:k+500]=np.bincount((draws+300*np.arange(500)[:,None]).ravel(),minlength=500*300).reshape(500,300)
    assert np.all(hits.sum(axis=1)==300)
    hits=hits.astype(float)
    for step,endpoint in enumerate(('25','50')):
        for tag,g in [('F',slice(0,1)),('M16',slice(1,2)),('pooled',slice(None))]:
            x=tuned[:,:,g,:,step]
            y=fixed[:,:,g,:,step]
            da,df,pa,pf,plain=np.moveaxis(x,-1,0)
            out={'n_per_arm':int(plain.size),'successes':dict(zip(ARMS,x.sum(axis=(0,1,2)).tolist())),'contrasts':{}}
            c={k+'_minus_plain':x[...,i]-plain for i,k in enumerate(['Dplus','D0','Pplus','P0'])}
            c.update({'commands_with_copy':da-df,'commands_without_copy':pa-pf,'interaction':(pa-pf)-(da-df)})
            for i,arm in enumerate(ARMS[:-1]):
                c[arm+'_tuned_minus_fixed']=x[...,i]-y[...,i]
            mat=np.stack(list(c.values()),axis=-1)
            boots=(hits @ mat.sum(axis=(1,2)).astype(float))*(100/plain.size)
            for j,(k,v) in enumerate(c.items()):
                z={'pp':100*float(v.mean()),'ci95':np.percentile(boots[:,j],[2.5,97.5]).tolist(),'per_seed':(v.mean(axis=(0,2))*100).tolist()}
                if k!='interaction':z.update(wins=int((v>0).sum()),losses=int((v<0).sum()))
                if endpoint=='50' and tag=='M16' and k=='D0_minus_plain':
                    z['ci97.5']=np.percentile(boots[:,j],[1.25,98.75]).tolist()
                out['contrasts'][k]=z
            result['endpoints'][tag+endpoint]=out
    with output.open('x') as f:json.dump(result,f,indent=2,allow_nan=False)
    print(result['weights'],result['endpoints']['M1650']['contrasts']['D0_minus_plain'])
if __name__=='__main__':main(*sys.argv[1:])
