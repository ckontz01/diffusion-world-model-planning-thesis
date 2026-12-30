"""Check both technical shards and the archived plain-CEM replay before full submission."""
from pathlib import Path
import json,sys,hashlib
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
def load(p): return json.loads(p.read_bytes())
def rows(p):
    s=load(p/'summary.json')
    assert s['status']=='ok' and sha(p/'trials.jsonl')==s['trials_sha256']
    return [json.loads(v) for v in (p/'trials.jsonl').read_text().splitlines()]
branch,job,rel=sys.argv[1:]
assert __debug__ and branch in ('rp27','ag27')
p=Path('out')/(branch+'-pilot-'+job)
folder='push' if branch=='rp27' else 'ag'
root=Path('src')/rel
assert sha(root/'PLAN.md')==sha(Path('src/v27p1/PLAN.md'))
for i,g in enumerate(('F','M16') if branch=='rp27' else ('Antigoal','StackT')):
    path=p/str(i)
    summary=load(path/'summary.json')
    assert summary['goal']==g and summary['seed']==6101 and summary['episodes']==10
    for script in ('run.py','control.py','verification.py'):
        assert summary['code'][script]==sha(root/folder/script)
    data=rows(path)
    assert len(data)==10
    for ii in range(2):
        part=data[5*ii:5*ii+5]
        assert [x['arm'] for x in part]==['plain','d_act','d_free','p_act','p_free']
        keys=('index','episode','start','environment_seed','planner_seed','initial_sha256','target_sha256','opening_sha256','opening_cost_sha256','t0','initial_pixels_sha256','target_pixels_sha256')
        for k in keys:assert len(set(x[k] for x in part))==1,k
        if branch=='rp27':
            ref=rows(Path('out/axeval-9000034')/str(4*i))[ii]
            assert ref['goal']==g and ref['arm']=='plain'
            for k in keys[:-2]+('plan_sha256','success50','actions'):
                assert ref[k]==part[0][k],(i,ii,k)
print('Verified technical pilot including opening and pixel identity',branch)
