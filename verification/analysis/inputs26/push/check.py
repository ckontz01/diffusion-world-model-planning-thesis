"""Read-only validation of PushT pilots and all paired test shards, plus CSV collection."""
import csv
import hashlib
import json
import shutil
import sys
from pathlib import Path
from control import ARMS, FIELDS, check, emit, endpoint_fields, read_rows, sha, reference_label

ROOT=Path(__file__).resolve().parents[1]
OUT=Path('research_assets/verifier-20261224/out')
GOALS=('F','M16')
SEEDS=(6101,6102,6103)
DEV=OUT/'goals-a3-9000025/goals.json'
W={arm:0. if arm=='plain' else .25 for arm in ARMS}
PAIR=('initial_sha256','target_sha256','initial_pixels_sha256','target_pixels_sha256','planner_seed','environment_seed','opening_sha256','opening_cost_sha256','t0')
SHARED=('initial_sha256','opening_sha256','planner_seed','environment_seed')
def get(p):return json.loads(Path(p).read_bytes())
def derived(text):return int.from_bytes(hashlib.sha256(text.encode()).digest()[:8],'little')%(2**31-1)
def write(path,rows):
    with path.open('x',encoding='utf-8',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]))
        out.writeheader()
        out.writerows(rows)

def manifest(job):
    src=ROOT/'cohort'/'push.tsv'
    base=OUT/f'ivgoals-{job}'
    rec=get(base/'checks.json')
    mf=base/'goals.json'
    check(rec['manifest']==sha(mf) and rec['source_sha256']==sha(src),'original manifest mismatch')
    check(rec['cohort']=='iv26' and rec['script']==sha(ROOT/'push/make_m16.py'),'wrong goals run')
    check(rec['screening_sha256']==sha(base/'screening.json') and not rec['models_called'],'screening mismatch')
    rows=read_rows(mf,'pusht')
    source=read_rows(src,'pusht')
    n=len(rows)
    check(rec['retained']==rec['exact_replays']==n and rec['outline_resets']==2*n,'goals incomplete')
    check(n==len(source) and 0<n<=300,'paired goals do not cover the planned manifest')
    for j,(r,s) in enumerate(zip(rows,source)):
        check(r['eval_index']==40000+j and all(r[k]==s[k] for k in FIELDS),'source changed')
        attempt=int(r['attempt'])
        check(0<=attempt<10 and int(r['goal_step'])==16,'reference horizon')
        check(derived(reference_label(r['eval_index'],attempt))==int(r['reference_seed']),'reference stream')
    return mf,rows

def layout(ix,n):
    check(0<=ix<30*((n+49)//50),'array index outside cohort')
    arm=ARMS[ix%5]
    lo=50*(ix//30)
    return GOALS[(ix//5)%2],SEEDS[(ix//10)%3],lo,min(n,lo+50),arm

def verify(test,fit,goaljob=None):
    pilot=goaljob is None
    if pilot:
        mf=DEV
        rows=read_rows(mf,'pusht')[:2]
        check([r['eval_index'] for r in rows]==[10000,10001],'wrong development starts')
        directory=OUT/f'ivpilot-{test}'
    else:
        mf,rows=manifest(goaljob)
        directory=OUT/f'ivtest-{test}'
    n=len(rows)
    group='pilot' if pilot else 'factor'
    cohort='a3' if pilot else 'iv26'
    for row in rows:
        path=mf.parent/'references'/row['file']
        check(path.parent==mf.parent/'references' and sha(path)==row['sha256'],'reference mismatch')
    paired={}; shared={}; models={}; validated={}; unique=set()
    jobs=[]; records=[]; degenerate=0
    for ix in range(2 if pilot else 30*((n+49)//50)):
        if pilot:
            goal,seed,lo,hi,arms=GOALS[ix],6101,0,2,['plain',*ARMS[:-1]]
        else:
            goal,seed,lo,hi,arm=layout(ix,n)
            arms=[arm]
        shard=directory/str(ix)
        summary=get(shard/'summary.json')
        assert summary['group']==group and summary['task']=='pusht' and summary['goal']==goal
        assert summary['seed']==seed and summary['cohort']==cohort and summary['goal_source']=='render'
        assert summary['status']=='ok' and summary['manifest_sha256']==sha(mf)
        assert summary['start']==lo and summary['stop']==hi and int(summary['slot'])==ix
        assert summary['arms']==[[a,W[a]] for a in arms]
        assert summary['trials_sha256']==sha(shard/'trials.jsonl') and summary['models_sha256']==sha(shard/'models.json')
        for script in ('run.py','control.py','verification.py'):
            assert summary['code'][script]==sha(ROOT/'push'/script),script
        model=get(shard/'models.json')
        wm=model['world_model_sha256']
        assert models.setdefault('world_model',wm)==wm
        assert set(model['verifiers'])==set(arms)-{'plain'}
        for arm,record in model['verifiers'].items():
            key=f'{arm}_{seed}'
            path=OUT/f'ivfit-{fit}/pusht/{arm}/{seed}'
            if key not in validated:
                training=get(path/'summary.json')
                assert training['status']=='ok' and training['task']=='pusht' and training['seed']==seed
                assert not training['smoke'] and training['step']==100000 and training['condition']==arm
                assert training['trainer_sha256']==sha(ROOT/'fits/train.py')
                assert training['checkpoint_sha256']==sha(path/'final.pt')
                validated[key]=training
            assert record['checksum']==validated[key]['checkpoint_sha256'] and record['condition']==arm
            assert record['step']==100000 and not record['smoke'] and record['seed']==seed
            models[key]=record['checksum']
        ts=[json.loads(line) for line in (shard/'trials.jsonl').read_text().splitlines()]
        assert len(ts)==summary['episodes']==(hi-lo)*len(arms)
        jobs.append(dict(slot=ix,job=summary['job'],device=summary['device'],goal=goal,seed=seed,
                         arm='+'.join(arms),seconds=summary['seconds'],peak=summary['peak_allocated_bytes'],
                         trials=len(ts),sha256=sha(shard/'summary.json')))
        for number,t in enumerate(ts):
            pos=lo+number//len(arms); arm=arms[number%len(arms)]; row=rows[pos]
            idx=row['eval_index']
            assert t['study']=='pusht-factor-26' and t['group']==group and t['goal']==goal
            assert t['arm']==arm and t['lambda']==W[arm] and t['block']==seed and t['manifest_offset']==pos
            assert t['episode']==row['episode_id'] and t['index']==idx and t['start']==row['start_step']
            assert t['target_step']==(24 if goal=='F' else 16)
            assert t['outline']=='dataset' and t['goal_source']=='render'
            if goal=='M16': assert t['reference_sha256']==row['sha256']
            if pilot and arm=='plain':assert t['pilot_reproduced']
            for stream in ('environment','planner'):
                assert t[stream+'_seed']==derived(f'p1r1|{stream}|{cohort}|pusht|{seed}|{idx}')
            for k,v in endpoint_fields(t).items():assert t[k]==v
            assert len(t['rounds'])==4*t['decisions'] and len(t['decision_seconds'])==t['decisions']
            assert len(t['native_opening_costs'])==300
            if arm!='plain':
                assert all(r['condition_present']==int(arm.endswith('_act')) for r in t['rounds'])
            degenerate+=len(t.get('verifier_sd_degenerate_calls',[]))
            key=idx,seed,goal,arm
            assert key not in unique
            unique.add(key)
            for dictionary,k,fields in ((shared,key[:2],SHARED),(paired,key[:3],PAIR)):
                values=tuple(t[z] for z in fields)
                assert dictionary.setdefault(k,values)==values,('pairing mismatch',key,fields)
            records.append(dict(index=idx,episode=t['episode'],start=t['start'],task='pusht',seed=seed,goal=goal,
                arm=arm,weight=W[arm],success25=int(t['success25']),success50=int(t['success50']),actions=t['actions'],
                t0=int(t['t0']),decisions=t['decisions'],first_seconds=t['decision_seconds'][0],total_seconds=sum(t['decision_seconds']),
                slot=ix,plan_sha256=t['plan_sha256'],reference_sha256=t.get('reference_sha256',''),
                **{k:t[k] for k in PAIR if k!='t0'}))
    reps=1 if pilot else 3
    assert len(records)==len(unique)==n*reps*10 and len(paired)==n*reps*2 and len(shared)==n*reps
    assert len(validated)==4*reps and len(set(models.values()))==4*reps+1
    for seed in SEEDS[:reps]:
        for field in ('initial_state_sha256','draw_sha256','split_sha256','stats_sha256','parameter_count','model_config'):
            first=validated[f'd_act_{seed}'][field]
            assert all(validated[f'{a}_{seed}'][field]==first for a in ARMS[:-1])
    report=dict(trials=len(records),parents=n,paired=len(paired),shared_starts=len(shared),
                models=models,degenerate_calls=degenerate,manifest_sha256=sha(mf),plan_sha256=sha(ROOT/'PLAN.md'))
    return report,records,validated,jobs,mf

def main(phase,*args):
    if not __debug__:raise RuntimeError('Assertions required')
    if phase=='layout':
        ix,job=args
        _,rows=manifest(job)
        goal,seed,lo,hi,arm=layout(int(ix),len(rows))
        print(goal,seed,lo,hi,arm if arm=='plain' else arm+':0.25')
    elif phase=='pilot':
        test,fit,dest=args
        report,*_=verify(test,fit)
        emit(dest,report)
        print('Development pilot verified',report['trials'])
    elif phase=='collect':
        test,goals,fit,dest=args
        report,records,training,jobs,mf=verify(test,fit,goals)
        out=Path(dest)
        out.mkdir(exist_ok=False)
        for src in [mf,mf.parent/'checks.json',mf.parent/'screening.json',ROOT/'cohort/push.tsv']:
            shutil.copyfile(src,out/src.name)
        write(out/'trials.csv',sorted(records,key=lambda r:(r['index'],r['seed'],r['goal'],r['arm'])))
        write(out/'jobs.csv',jobs)
        emit(out/'validation.json',training)
        report['sha256']={p.name:sha(p) for p in out.glob('*') if p.is_file()}
        emit(out/'verification.json',report)
        print('All paired PushT records verified',report['trials'])
    else:raise ValueError(phase)
if __name__=='__main__':main(*sys.argv[1:])
