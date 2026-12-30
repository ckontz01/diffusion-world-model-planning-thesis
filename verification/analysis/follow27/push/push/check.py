"""Audit development draws and select weights without reading test outcomes.
Then verify matched test rows against the frozen iv26 references.
"""
import csv
import hashlib
import json
import sys
import shutil
from pathlib import Path
from common36 import ARMS, endpoint_fields, emit, sha, read_rows

if not __debug__:
    raise RuntimeError("Assertions required")
ROOT=Path(__file__).resolve().parents[1]
OUT=Path('research_assets/verifier-20261224/out')
DEV=OUT/'goals-a3-9000025/goals.json'
TEST=OUT/'ivgoals-9000902/goals.json'
PRIOR=OUT/'ivresults-9000904'
DEV_SHA='606a2958df366deadda2c1e1e3742d5817e01559d8fc5cc5fe698f65fdc8eb5b'
REF=json.loads((ROOT/'reference.json').read_bytes())
NETS=ARMS[:-1]
WEIGHTS=(0.005,0.04,0.07,0.1,0.25,0.5,1.0,2.0)
GOALS=('F','M16')
BASE=('index','episode','start','planner_seed','environment_seed','initial_sha256','target_sha256','opening_sha256','opening_cost_sha256','t0')
PIX=('initial_pixels_sha256','target_pixels_sha256')
PAIR=BASE+PIX
def get(path):
    return json.loads(path.read_bytes())
def write(path,rows):
    with path.open('x',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def derived(text):
    return int.from_bytes(hashlib.sha256(text.encode()).digest()[:8],'little')%(2**31-1)

def rows_at(folder):
    s=get(folder/'summary.json')
    assert s['status']=='ok' and s['trials_sha256']==sha(folder/'trials.jsonl'),folder
    rows=[json.loads(line) for line in (folder/'trials.jsonl').read_text().splitlines()]
    assert len(rows)==s['episodes']
    return s,rows

def inputs():
    assert sha(DEV)==DEV_SHA and sha(TEST)==REF['manifest_sha256']
    dev,test=[read_rows(p,'pusht') for p in (DEV,TEST)]
    assert [r['eval_index'] for r in dev]==list(range(10000,10050))
    assert [r['eval_index'] for r in test]==list(range(40000,40300))
    assert not {r['episode_id'] for r in dev}&{r['episode_id'] for r in test}
    return dev,test

def job(folder,stage,i,goal,seed,lo,hi,arms,mf):
    s,ts=rows_at(folder)
    assert s['group']==stage and s['task']=='pusht' and s['goal']==goal and s['seed']==seed
    cohort='iv26' if stage=='factor' else 'a3'
    assert s['cohort']==cohort and s['goal_source']=='render'
    assert s['manifest_sha256']==(REF['manifest_sha256'] if stage=='factor' else DEV_SHA)
    assert s['start']==lo and s['stop']==hi and int(s['slot'])==i
    assert s['arms']==[[a,w] for a,w in arms] and len(ts)==(hi-lo)*len(arms)
    assert s['models_sha256']==sha(folder/'models.json')
    for f in ('run.py','control.py','verification.py'):
        assert s['code'][f]==sha(ROOT/'push'/f),(stage,i,f)
    model=get(folder/'models.json')
    assert model['world_model_sha256']==REF['models']['world_model']
    assert set(model['verifiers'])=={a for a,w in arms}-{'plain'}
    for a,v in model['verifiers'].items():
        assert v['checksum']==REF['models'][a+'_'+str(seed)]
        assert v['condition']==a and v['step']==100000 and not v['smoke'] and v['seed']==seed
    for j,t in enumerate(ts):
        pos=lo+j//len(arms); a,w=arms[j%len(arms)]; row=mf[pos]
        idx=row['eval_index']
        assert t['study']=='pusht-weight-27' and t['group']==stage and t['goal']==goal
        assert t['arm']==a and t['lambda']==w and t['block']==seed and t['manifest_offset']==pos
        assert t['episode']==row['episode_id'] and t['index']==idx and t['start']==row['start_step']
        assert t['target_step']==(24 if goal=='F' else 16)
        assert t['outline']=='dataset' and t['goal_source']=='render'
        if goal=='M16':
            assert t['reference_sha256']==row['sha256']
        for stream in ('environment','planner'):
            assert t[stream+'_seed']==derived(f'p1r1|{stream}|{cohort}|pusht|{seed}|{idx}')
        for k,v in endpoint_fields(t).items():
            assert t[k]==v
        assert len(t['rounds'])==4*t['decisions'] and len(t['decision_seconds'])==t['decisions']
        assert len(t['native_opening_costs'])==300
        if a!='plain':
            assert all(r['condition_present']==int(a.endswith('_act')) for r in t['rounds'])
            assert all(abs(r['scaled_verifier_sd']-w*r['goal_sd']) <= max(1e-6,abs(w*r['goal_sd'])*1e-5)
                       for r in t['rounds'] if r['raw_verifier_sd']>1e-8)
    record=dict(slot=i,job=s['job'],device=s['device'],goal=goal,seed=seed,
                arm='+'.join(a for a,w in arms),weights='+'.join(str(w) for a,w in arms),
                seconds=s['seconds'],peak=s['peak_allocated_bytes'],trials=len(ts),
                degenerate=sum(len(t.get('verifier_sd_degenerate_calls',[])) for t in ts),
                sha256=sha(folder/'summary.json'))
    return record,ts

def pilot(jid):
    dev,_=inputs()
    arms=[('plain',0.)]+[(a,.25) for a in NETS]
    for i,g in enumerate(GOALS):
        _,data=job(OUT/f'pt27-pilot-{jid}'/str(i),'pilot',i,g,6101,0,2,arms,dev)
        _,prior=rows_at(OUT/'ivpilot-9000896'/str(i))
        assert len(prior)==len(data)==10
        for r,t in zip(prior,data):
            for k in PAIR+('arm','lambda','goal','block','actions','plan_sha256','success25','success50'):
                assert r[k]==t[k],(i,k,t['index'],t['arm'])
            if t['arm']=='plain':
                assert t['pilot_reproduced']
        old,plain=rows_at(OUT/'a3-9000026'/str(i))
        assert len(plain)==50 and all(t['arm']=='plain' and t['goal']==g for t in plain)
        for k in BASE:
            assert plain[0][k]==data[0][k]
    print('All 20 pilot cases exactly reproduced archived plans and outcomes. Dev/test episodes disjoint.')

def compact(t):
    return dict(index=t['index'],episode=t['episode'],start=t['start'],task='pusht',seed=t['block'],
                goal=t['goal'],arm=t['arm'],weight=t['lambda'],success25=int(t['success25']),
                success50=int(t['success50']),actions=t['actions'],t0=int(t['t0']),plan_sha256=t['plan_sha256'],
                **{k:t.get(k,'') for k in PAIR if k not in ('index','episode','start','t0')})

def lock(grid,dest):
    dev,_=inputs()
    plain={}; log=[]; jobs=[]; paired={}; first={}; shared={}
    for i,g in enumerate(GOALS):
        _,rows=rows_at(OUT/'a3-9000026'/str(i))
        assert len(rows)==50
        for row,t in zip(dev,rows):
            assert t['arm']=='plain' and t['lambda']==0 and t['goal']==g and t['block']==6101
            assert t['index']==row['eval_index'] and t['episode']==row['episode_id']
            for k,v in endpoint_fields(t).items():
                assert t[k]==v
            plain[g,t['index']]=t
            log.append(compact(t))
    n=sum(int(t['success50']) for t in plain.values())
    assert len(plain)==100 and n==79
    counts={a:{0.:n} for a in NETS}
    for i in range(64):
        g=GOALS[i%2]; a=NETS[(i//2)%4]; w=WEIGHTS[i//8]
        record,ts=job(OUT/f'pt27-grid-{grid}'/str(i),'grid',i,g,6101,0,50,[(a,w)],dev)
        jobs.append(record)
        counts[a][w]=counts[a].get(w,0)+sum(int(t['success50']) for t in ts)
        for t in ts:
            idx=t['index']; p=plain[g,idx]
            assert all(t[k]==p[k] for k in BASE),(i,idx,'plain opening')
            pair=tuple(t[k] for k in PAIR)
            assert paired.setdefault((g,idx),pair)==pair
            key=tuple(t[k] for k in ('initial_sha256','opening_sha256','planner_seed','environment_seed'))
            assert shared.setdefault(idx,key)==key
            raw=t['rounds'][0]['raw_verifier_sha256']
            assert first.setdefault((idx,g,a),raw)==raw,(i,idx,a,'weight changed raw score')
            log.append(compact(t))
    assert len(log)==3300 and len(paired)==100 and len(shared)==50 and len(first)==400
    assert len({(r['goal'],r['index'],r['arm'],r['weight']) for r in log})==3300
    selected={a:max(sorted(d),key=d.get) for a,d in counts.items()}
    dest.mkdir(exist_ok=False)
    write(dest/'dev.csv',log); write(dest/'grid-jobs.csv',jobs)
    emit(dest/'choice.json',dict(weights=selected,grid=grid,counts={a:{str(w):n for w,n in d.items()} for a,d in counts.items()},
          dev_sha256=sha(dest/'dev.csv'),jobs_sha256=sha(dest/'grid-jobs.csv'),dev_manifest=DEV_SHA,
          new_trials=3200,archived_plain=100,rule="Largest success50 sum over 50 starts x F,M16 with seed 6101. Tie to smaller weight including 0."))
    print('Locked',selected)

def read_choice(lockdir):
    choice=get(lockdir/'choice.json')
    assert choice['dev_manifest']==DEV_SHA and choice['dev_sha256']==sha(lockdir/'dev.csv')
    assert choice['jobs_sha256']==sha(lockdir/'grid-jobs.csv') and set(choice['weights'])==set(NETS)
    for arm,w in choice['weights'].items():
        d={float(k):n for k,n in choice['counts'][arm].items()}
        assert sorted(d)==[0.,*WEIGHTS] and max(sorted(d),key=d.get)==w
    return choice['weights']

def results(lockid,jobid,dest):
    lockdir=OUT/f'pt27-lock-{lockid}'
    weights=read_choice(lockdir)
    _,test=inputs()
    assert sha(PRIOR/'trials.csv')==REF['sha256']['trials.csv']
    with (PRIOR/'trials.csv').open(newline='') as f:
        prior=list(csv.DictReader(f))
    assert len(prior)==9000
    history={(int(t['index']),int(t['seed']),t['goal'],t['arm']):t for t in prior}
    assert len(history)==9000
    changed=[a for a in NETS if weights[a] not in (0.,.25)]
    output=[]; jobs=[]; unique=set()
    for i in range(36):
        folder=OUT/f'pt27-factor-{jobid}'/str(i)
        assert (folder/'locked.sha256').read_text().split()[0]==sha(lockdir/'choice.json')
        assert sorted(p.name for p in folder.iterdir() if p.is_dir())==sorted(changed)
        g=GOALS[i%2]; seed=6101+(i//2)%3; lo=50*(i//6)
        runs={}
        for arm in changed:
            rec,rows=job(folder/arm,'factor',i,g,seed,lo,lo+50,[(arm,weights[arm])],test)
            jobs.append(rec)
            runs[arm]=rows
        for j in range(50):
            idx=40000+lo+j
            plain=history[idx,seed,g,'plain']
            for arm in ARMS:
                key=idx,seed,g,arm
                assert key not in unique
                unique.add(key)
                w=weights.get(arm,0.)
                source='plain' if w==0 else arm
                if arm in changed:
                    trial=runs[arm][j]
                    row=compact(trial)
                    row.update(decisions=trial['decisions'],first_seconds=trial['decision_seconds'][0],
                               total_seconds=sum(trial['decision_seconds']),slot=i,reference_sha256=trial.get('reference_sha256',''))
                    row={k:row[k] for k in plain}
                    src=f'pt27-factor-{jobid}'
                else:
                    row=dict(history[idx,seed,g,source])
                    src='ivresults-9000904'
                assert float(row['weight'])==w and row['arm']==source
                for k in PAIR+('reference_sha256',):
                    assert str(row[k])==str(plain[k]),(arm,key,k,row[k],plain[k])
                row.update(arm=arm,source_arm=source,source_run=src,new_run=int(arm in changed))
                output.append(row)
    assert len(output)==len(unique)==9000
    nnew=sum(row['new_run'] for row in output)
    assert nnew==len(changed)*1800 and len(jobs)==len(changed)*36
    dest.mkdir(exist_ok=False)
    for f in ('choice.json','grid-jobs.csv','dev.csv'):
        shutil.copyfile(lockdir/f,dest/f)
    write(dest/'trials.csv',sorted(output,key=lambda t:(int(t['index']),int(t['seed']),t['goal'],t['arm'])))
    if jobs:
        write(dest/'jobs.csv',jobs)
    counts={a:{g:sum(int(r['success50']) for r in output if r['arm']==a and r['goal']==g) for g in GOALS} for a in ARMS}
    report=dict(weights=weights,counts=counts,parents=300,paired=1800,locked=lockid,test=jobid,
                new_evaluation_trials=nnew,reused_evaluation_rows=9000-nnew,rows=9000,
                new_grid_trials=3200,shared_development_plain=100,reference_sha256=sha(ROOT/'reference.json'),
                manifest_sha256=REF['manifest_sha256'],sha256={p.name:sha(p) for p in dest.iterdir()})
    emit(dest/'verification.json',report)
    print('Verified',nnew,'new test trials',weights,counts)

if __name__=='__main__':
    phase,*args=sys.argv[1:]
    if phase=='pilot':
        pilot(*args)
    elif phase=='lock':
        lock(args[0],Path(args[1]))
    elif phase=='testlist':
        weights=read_choice(Path(args[0]))
        print(' '.join(a+':'+str(weights[a]) for a in NETS if weights[a] not in (0.,.25)))
    elif phase=='results':
        results(args[0],args[1],Path(args[2]))
    else:
        raise ValueError(phase)
