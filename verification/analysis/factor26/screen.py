"""Confirm earlier reset predicates before locking the new Cube sample. No planning calls."""
import csv, json, hashlib, sys, os
from pathlib import Path
import numpy as np
import h5py
from p1r1 import spec
from dtv_success_cost.episode import success
root=Path(sys.argv[1])
def read(p):
    with p.open(newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
prior=Path('research_assets/verifier-20261224/out/inputs-9000024/cube-confirm.tsv')
source=root/'cube-confirm.tsv'
old=read(prior); rows=read(source)
assert len(old)==331
assert not {x['episode_id'] for x in old} & {x['episode_id'] for x in rows}
assert len(rows)==len(set(x['episode_id'] for x in rows))
dest=root/'eligible.tsv'
with h5py.File(spec.STABLEWM/spec.e11_task('cube')['dataset_file'],'r') as h:
    group=h['data'] if 'data' in h and hasattr(h['data'],'keys') else h
    poses=group['privileged_block_0_pos']
    offsets=h['ep_offset'][:].reshape(-1);length=h['ep_len'][:].reshape(-1)
    def unmet(row):
        e,s,f,t=[int(row[k]) for k in ('episode_id','start_step','source_global_row','goal_global_row')]
        assert 0<=s<length[e]-25 and offsets[e]+s==f and t==f+24
        cur=group['qpos'][f][-7:-4].astype(float)
        assert np.allclose(cur,poses[f],atol=2e-5,rtol=0),(e,cur,poses[f])
        goal=poses[t].astype(float)
        return not success('cube',dict(current=cur.tolist(),target=goal.tolist()))
    hits=[int(not unmet(r)) for r in old]
    expected=json.loads(Path('past_resets.json').read_text())
    assert hits==expected
    keep=[x for x in rows if unmet(x)]
    final=keep[:300]
    assert len(final)>0 and min(int(row['eval_index']) for row in final)>=30000
with dest.open('x',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t')
    w.writeheader();w.writerows(final)
report=dict(source=sha(source),eligible=sha(dest),total=len(rows),unmet=len(keep),selected=len(final),
            old_check=sum(hits),plan_sha256=sha(Path('PLAN.md')))
with (root/'selection.json').open('x') as out:json.dump(report,out,sort_keys=True,indent=2)
print(report)
