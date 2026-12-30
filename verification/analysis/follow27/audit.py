from pathlib import Path
import numpy as np, csv, json, hashlib, sys, datetime
base=Path(__file__).resolve().parent.parent/'data'/'follow27'
def read(p):return json.loads(Path(p).read_bytes())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def audit(branch,subset):
    is_cube=branch.startswith("cd27")
    folder=base/branch
    calc=folder/"analysis.json" if is_cube else base/"pt27-stats-9001809"/"analysis.json"
    verify=read(folder/"verification.json")
    for p,d in verify["sha256"].items():assert Path(p).name==p and sha(folder/p)==d
    with (folder/"trials.csv").open(newline="") as src:
        records=list(csv.DictReader(src))
    if is_cube:
        assert len(records)==3465 and verify['degenerate_calls']==0 and verify['plan_sha256']==sha(folder/"PLAN.md")
        assert all(float(r['initial_distance_m'])>.04 and int(r['t0'])==0 for r in records)
        assert sorted(set(int(t['original_index']) for t in records if int(t['replay_flagged'])))==[344,375]
        if subset=='excluding_replay_flags':records=[r for r in records if int(r['replay_flagged'])==0]
    else:
        assert len(records)==9000 and read(calc)['input_sha256']==sha(folder/'trials.csv')
        assert sum(int(t['new_run']) for t in records)==3600
        assert all(float(t['weight'])==verify['weights'].get(t['arm'],0.) for t in records)
        if subset!='pooled':records=[r for r in records if r['goal']==subset]
    lookup={}
    pairs={}
    episodes={}
    for t in records:
        i=int(t['original_index' if is_cube else 'index'])
        g='cd' if is_cube else t['goal']
        s=int(t['seed'])
        assert s in (6101,6102,6103)
        assert episodes.setdefault(i,t['episode'])==t['episode']
        key=(i,g,s,t['arm'])
        assert key not in lookup
        lookup[key]=np.asarray([int(t['success25']),int(t['success50'])])
        assert lookup[key][0]==int(int(t['actions'])<=25 and int(t['success50']))
        hashes=tuple(t[x] for x in ('initial_sha256','target_sha256','planner_seed','environment_seed','opening_sha256','opening_cost_sha256'))
        assert pairs.setdefault((i,g,s),hashes)==hashes
    idx=sorted(episodes)
    assert len(set(episodes.values()))==len(idx)==({'all':231,'excluding_replay_flags':229}.get(subset,300))
    goals=['cd'] if is_cube else (['F','M16'] if subset=='pooled' else [subset])
    arms=['plain','p_free','p_act','d_free','d_act']
    arr=np.array([[[lookup[i,g,s,a] for a in arms] for s in (6101,6102,6103) for g in goals] for i in idx])
    assert len(records)==int(np.prod(arr.shape[:-1]))
    a,b,c,d,e=arr.transpose(2,0,1,3)
    deltas=np.stack([d-a,c-b,e-d,c-b-e+d],axis=-1)
    rng=np.random.default_rng(20261227)
    bootstrap=[]
    for _ in range(100):
        subset_indices=rng.integers(len(idx),size=(500,len(idx)))
        bootstrap.append(deltas.sum(axis=1)[subset_indices].sum(axis=1))
    bootstrap=np.concatenate(bootstrap)*100/(len(idx)*len(goals)*3)
    for endpoint in [25,50]:
        j=endpoint//25-1
        analysis=read(calc)[subset]['command'+str(endpoint)] if is_cube else read(calc)['endpoints'][subset+str(endpoint)]
        assert list(arr[:,:,:,j].sum(axis=(0,1)))==[analysis['successes'][k] for k in arms]
        for k,r in enumerate(['d_free_minus_plain' if is_cube else 'D0_minus_plain','commands_without_copy','commands_with_copy','interaction']):
            q=analysis['contrasts'][r]
            assert np.isclose(q['points' if is_cube else 'pp'],deltas[:,:,j,k].mean()*100)
            assert np.allclose(q['95pct' if is_cube else 'ci95'], np.quantile(bootstrap[:,j,k],[.025,.975]))
            if k==0 and endpoint==50 and (is_cube or subset=='M16'):
                assert np.allclose(q['97.5pct' if is_cube else 'ci97.5'], np.quantile(bootstrap[:,j,k],[.0125,.9875]))
        if j==1:
            print(branch,subset,analysis['successes'],(deltas[:,:,j,:].mean(axis=(0,1))*100).round(3))
def audit_dev():
    from collections import Counter
    p=base/'pt27-results-9001635'
    choice=read(p/'choice.json')
    assert choice['dev_sha256']==sha(p/'dev.csv')
    with (p/'dev.csv').open(newline='') as stream: dev=list(csv.DictReader(stream))
    assert len(dev)==3300
    with (p/'trials.csv').open(newline='') as stream:test=list(csv.DictReader(stream))
    assert not {t['episode'] for t in test}&{t['episode'] for t in dev}
    assert len({t['episode'] for t in dev})==50
    assert {t['seed'] for t in dev}=={'6101'}
    assert len({(t['episode'],t['goal'],t['arm'],t['weight']) for t in dev})==3300
    sizes=Counter((t['arm'],float(t['weight'])) for t in dev)
    assert len(sizes)==33 and set(sizes.values())=={100}
    ok=Counter((t['arm'],float(t['weight'])) for t in dev if int(t['success50']))
    for k in ('d_act','d_free','p_act','p_free'):
        counts={w:ok[k,w] for w in (.005,.04,.07,.1,.25,.5,1.,2.)}
        counts[0.]=ok['plain',0.]
        assert counts=={float(w):v for w,v in choice['counts'][k].items()}
        assert min(counts,key=lambda w:(-counts[w],w))==choice['weights'][k]
    prev=base.parent/'inputs26'/'ivresults-9000904'/'trials.csv'
    with prev.open(newline='') as stream:
        old={(t['index'],t['seed'],t['goal'],t['arm']):t for t in csv.DictReader(stream)}
    for t in test:
        ref=old[t['index'],t['seed'],t['goal'],t['source_arm']]
        for field in ['initial_sha256','target_sha256','episode','start','planner_seed','environment_seed','opening_sha256','opening_cost_sha256']:
            assert t[field]==ref[field]
        if t['new_run']=='0':assert t['plan_sha256']==ref['plan_sha256'] and t['success50']==ref['success50']
    print('Selection and paired test identities verified.',choice['weights'])

if __name__=='__main__':
    for s in ('all','excluding_replay_flags'):audit('cd27-results-9001648',s)
    if '--cube' not in sys.argv:
        audit_dev()
        for s in ('M16','F','pooled'):audit('pt27-results-9001635',s)
    print('Independent audit passed.')
