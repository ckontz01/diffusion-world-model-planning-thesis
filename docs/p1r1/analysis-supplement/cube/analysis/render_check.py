"""Descriptive rendering check, added after completing the planned Cube analysis."""
from pathlib import Path
import numpy as np
import json
from analyze import bootstrap,SEED

root=Path(__file__).resolve().parents[1]
folder=root/'data'
validation=json.loads((folder/'validation.json').read_bytes())
rows=validation['render_details']
flags=sorted({r[0] for r in rows})
# Each row gives the start, goal, block, policy, internal repeat-render change
# (intensity levels, pixels) and between-policy change (levels, pixels).
assert len(rows)==len({tuple(x[:4]) for x in rows})
assert len(flags)==4
assert max(max(x[4],x[6]) for x in rows)==validation['render_levels_max']==1
assert max(max(x[5],x[7]) for x in rows)==validation['render_pixels_max']==7
assert sum(x[7]>0 for x in rows)==validation['counts']['shared_frame_corrections']==15
assert sum(x[5]>0 for x in rows)==validation['counts']['internal_render_differences']==16
with np.load(folder/'paired.npz',allow_pickle=False) as data:
    y=data['success'].astype(int)
    early=(data['steps']<=25).astype(int)
    good=(data['initial']==0).all(axis=(1,2))
    hits=y[good].sum(axis=(0,2))
    assert hits.tolist()==[[738,738,738,347],[421,458,479,481]]
use=~np.isin(np.arange(len(y)),flags)
contrasts={}
for k,m in [('Cube_shift',y),('Cube25_shift',early)]:
    change=(m[:,1,:,2]-m[:,1,:,1])-(m[:,0,:,2]-m[:,0,:,1])
    assert change[~use].sum()==0
    contrasts[k]=change[use]
stats=bootstrap(contrasts,SEED)
assert stats['Cube_shift']['starts']==396
np.testing.assert_allclose([stats['Cube_shift']['pp'], *stats['Cube_shift']['ci95']],
                           [2.441077441077441,-0.25252525252525254,5.134680134680135])
print('All 400 starts retained in the main analysis. Render sensitivity excludes',flags)
print('50-action change, pp',stats['Cube_shift']['pp'],stats['Cube_shift']['ci95'])
