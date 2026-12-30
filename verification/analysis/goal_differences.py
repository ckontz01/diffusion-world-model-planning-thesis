"""Exploratory paired differences across goal types, added after inspecting the task results."""
from pathlib import Path
import numpy as np
import pandas as pd
base=Path(__file__).resolve().parent
src,=(base/'data/inputs26').glob('ivresults-*')
dest=base.parent/'generated'
x=pd.read_csv(src/'trials.csv')
y=x.pivot(index=['index','seed','goal'],columns='arm',values='success50').sort_index().astype(int)
assert len(y)==1800 and not y.isna().any().any()
assert x.groupby(['index','goal']).t0.nunique().eq(1).all()
assert x.groupby(['goal','index']).t0.first().groupby('goal').sum().to_dict()=={'F':0,'M16':5}
ids=np.random.default_rng(20261226).integers(0,300,size=(50000,300))
out=[]
for k in ('p','d'):
    gain=y[k+'_act']-y[k+'_free']
    d=gain.unstack('goal')
    s=d.M16-d.F
    total=s.groupby(level='index').sum().to_numpy()
    lo,hi=np.percentile(total[ids].sum(axis=1),[2.5,97.5])/9
    byseed=s.groupby(level='seed').mean()*100
    out.append(dict(copy=k=='d',points=s.sum()/9,lo95=lo,hi95=hi,**{'seed'+str(i):byseed[i] for i in byseed.index}))
pd.DataFrame(out).to_csv(dest/'goal_differences.csv',index=False)
print(pd.DataFrame(out))
