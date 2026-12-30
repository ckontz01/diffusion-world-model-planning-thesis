"""Validate shards, planner seeds, initial conditions, native goal costs and fixed frames."""
from pathlib import Path
import csv, json, sys, hashlib, collections
O=Path('research_assets/verifier-20261224/out')
ARMS=('d_act','d_free','p_act','p_free')
WEIGHTS=(0.005,0.04,0.07,0.1,0.25,0.5,1.0,2.0)
MAIN=ARMS+('plain','rdx','masked','permuted','free')
FINGER=('initial_sha256','target_sha256','planner_seed','environment_seed','opening_sha256','opening_cost_sha256','cube_bank_sha256','t0')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def get(p):return json.loads(Path(p).read_bytes())
def rows(p):
    with open(p,newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
def dump(p,items):
    with p.open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(items[0]));w.writeheader();w.writerows(items)
def getshard(loc,n):
    s=get(loc/'summary.json')
    assert s['trials_sha256']==sha(loc/'trials.jsonl') and s['status']=='ok'
    if 'models_sha256' in s: assert s['models_sha256']==sha(loc/'models.json')
    items=[json.loads(line) for line in (loc/'trials.jsonl').read_text().splitlines() if line.strip()]
    assert len(items)==n
    return s,items
def checkpilot(pjob):
    ids=set(); refs={}
    for i,arms in enumerate([MAIN[4:],ARMS]):
        s,ts=getshard(O/f'fcpilot-{pjob}'/str(i),len(arms)*2)
        assert s['group']=='pilot'
        for t in ts:
            a=t['arm']; idx=t['index'];assert a in arms and 10000<=idx<=10001
            assert (idx,a) not in ids
            ids.add((idx,a))
            if a in ('plain','rdx'):assert t['pilot_reproduced']
            h=tuple(t[k] for k in FINGER)
            assert refs.setdefault(idx,h)==h
            if a=='permuted':assert all(d['permutation_fixed_points']==0 for d in t['rounds'])
    assert len(ids)==18
    print('All nine arm routes verified on two development starts.')
def tune(grid,src,dest):
    old=O/'a3-9000030'/'3'
    _,orig=getshard(old,50)
    ref={t['index']:t for t in orig}
    assert len(ref)==50 and sum(t['success50'] for t in orig)==34
    assert {t['arm'] for t in orig}=={'plain'}
    assert not {int(t['episode_id']) for t in rows(O/f'fcsrc-{src}'/'eligible.tsv')}&{t['episode'] for t in orig}
    counts={a:{0:34} for a in ARMS}
    log=[]
    for i in range(32):
        a,w=ARMS[i%4],WEIGHTS[i//4]
        s,ts=getshard(O/f'fcgrid-{grid}'/str(i),50)
        assert s['seed']==6101 and s['group']=='grid'
        assert {t['index'] for t in ts}==set(ref)
        for t in ts:
            f=ref[t['index']]
            assert t['arm']==a and t['lambda']==w
            assert all(t[k]==f[k] for k in FINGER+('episode','start'))
            log.append({k:t[k] for k in ('index','episode','start','arm','lambda','success50','t0')})
        counts[a][w]=sum(t['success50'] for t in ts)
    selected={a:max(sorted(d),key=d.get) for a,d in counts.items()}
    for t in orig:log.append({k:t[k] for k in log[0]})
    dest.mkdir(exist_ok=False)
    dump(dest/'dev.csv',log)
    with (dest/'choice.json').open('x') as out:
        json.dump(dict(weights=selected,counts=counts,dev_sha256=sha(dest/'dev.csv'),grid=grid),out,sort_keys=True,indent=2)
    print('locked',selected)
def layout(slot,selected):
    part,ix=divmod(slot,13)
    assert 0<=part<18
    seed=6101+part%3; lo=50*(part//3)
    if ix<9:
        name=MAIN[ix];w=0. if name=='plain' else 0.25
    else:
        name=ARMS[ix-9]; w=selected[name]
        if w in (0.,0.25): name='reuse'
    return name,w,part,seed,lo,lo+50
if __name__=='__main__':
    phase,*args=sys.argv[1:]
    if phase=='pilot':checkpilot(*args)
    elif phase=='grid':tune(*args[:2],Path(args[2]))
    elif phase=='layout':
        print(*layout(int(args[0]),get(Path(args[1])/'choice.json')['weights']))
    else: raise ValueError(phase)
