"""Read-only validation of PushT pilots and all paired test shards, plus CSV collection."""
import csv
import hashlib
import json
import shutil
import sys
from pathlib import Path
BRANCH=sys.argv[1]
assert __debug__ and BRANCH in ("ag27","rp27")
AG=BRANCH=="ag27"
ROOT=Path(__file__).resolve().parent
SOURCES=ROOT/("ag" if AG else "push")
sys.path.insert(0,str(SOURCES))
from control import ARMS, FIELDS, check, emit, endpoint_fields, read_rows, sha, reference_label


OUT=Path('research_assets/verifier-20261224/out')
GOALS=('Antigoal','StackT') if AG else ('F','M16')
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

def layout(ix,n):
    check(0<=ix<30*((n+49)//50),'array index outside cohort')
    arm=ARMS[ix%5]
    lo=50*(ix//30)
    return GOALS[(ix//5)%2],SEEDS[(ix//10)%3],lo,min(n,lo+50),arm

def verify(test,fit="9000894"):
    directory=OUT/f'{BRANCH}-factor-{test}'
    pilot=False
    n=300
    group='factor'
    if AG:
        from build import validated_rows, SETS
        files={g:SOURCES/(g+".tsv") for g in GOALS}
        cases={g:validated_rows(files[g],g,"factor") for g in GOALS}
    else:
        mf=OUT/"axdata-9000032/push/goals.json"
        assert sha(mf)=="0cc457ce6cf81454b3ddff35571aab0f157c916e0230a0c8d01050703fd660d3"
        files={g:mf for g in GOALS}
        cases={g:read_rows(mf,"pusht") for g in GOALS}
        for j,r in enumerate(cases["M16"]):
            assert r["eval_index"]==20300+j
            assert sha(mf.parent/"references"/r["file"])==r["sha256"]
    assert all(len(rr)==n for rr in cases.values())
    paired={}; shared={}; models={}; validated={}; unique=set()
    jobs=[]; records=[]; degenerate=0
    for ix in range(180):
        goal,seed,lo,hi,arm=layout(ix,n)
        arms=[arm]
        cohort=SETS[goal]["stream"] if AG else "b"
        rows=cases[goal];mf=files[goal]
        shard=directory/str(ix)
        summary=get(shard/'summary.json')
        assert summary['group']==group and summary['task']=='pusht' and summary['goal']==goal
        assert summary['seed']==seed and summary['cohort']==cohort and summary['goal_source']=='render'
        assert summary['status']=='ok' and summary['manifest_sha256']==sha(mf)
        assert summary['start']==lo and summary['stop']==hi and int(summary['slot'])==ix
        assert summary['arms']==[[a,W[a]] for a in arms]
        assert summary['trials_sha256']==sha(shard/'trials.jsonl') and summary['models_sha256']==sha(shard/'models.json')
        for script in ('run.py','control.py','verification.py'):
            assert summary['code'][script]==sha(SOURCES/script),script
        if AG:
            assert summary["anygoal_sha256"]==SETS[goal]["h5"] and summary["code"]["build.py"]==sha(SOURCES/"build.py")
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
            assert t['study']==('pusht-anygoal-27' if AG else 'pusht-replay-27') and t['group']==group and t['goal']==goal
            assert t['arm']==arm and t['lambda']==W[arm] and t['block']==seed and t['manifest_offset']==pos
            assert t['episode']==row['episode_id'] and t['index']==idx and t['start']==row['start_step']
            assert t['target_step']==(16 if goal=='M16' else 24)
            assert t['outline']=='dataset' and t['goal_source']=='render'
            if goal=='M16': assert t['reference_sha256']==row['sha256']
            if AG:
                for k in ("anygoal","original_index","replay_flagged","source_global_row","goal_global_row"):
                    assert t[k]==row[k]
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
                original_index=t.get('original_index',idx),replay_flagged=t.get('replay_flagged',0),slot=ix,plan_sha256=t['plan_sha256'],reference_sha256=t.get('reference_sha256',''),
                **{k:t[k] for k in PAIR if k!='t0'}))
    reps=3
    assert len(records)==len(unique)==9000 and len(paired)==1800 and len(shared)==(1800 if AG else 900)
    assert models==get(OUT/"ivresults-9000904/verification.json")["models"]
    for seed in SEEDS[:reps]:
        for field in ('initial_state_sha256','draw_sha256','split_sha256','stats_sha256','parameter_count','model_config'):
            first=validated[f'd_act_{seed}'][field]
            assert all(validated[f'{a}_{seed}'][field]==first for a in ARMS[:-1])
    report=dict(trials=len(records),parents=(600 if AG else 300),paired=len(paired),shared_starts=len(shared),
                models=models,degenerate_calls=degenerate,manifest_sha256={g:sha(p) for g,p in files.items()},plan_sha256=sha(ROOT/'PLAN.md'))
    return report,records,validated,jobs,files

def prior_check(records):
    # Archived outcomes are a consistency check, never additional independent starts.
    paired={(t["index"],t["seed"],t["goal"],t["arm"]):t for t in records}
    checked=[]
    for job,n in ((9000034,192),(9000035,57)):
        for slot in range(n):
            d=OUT/f"axeval-{job}"/str(slot)
            s=get(d/"summary.json")
            if s["group"]!="push_new":continue
            arm=s["arms"][0][0]
            if arm not in ("plain","free","rdx"):continue
            assert sha(d/"trials.jsonl")==s["trials_sha256"]
            for raw in (d/"trials.jsonl").read_text().splitlines():
                t=json.loads(raw)
                new={"plain":"plain","free":"d_free","rdx":"d_act"}[arm]
                key=t["index"],t["block"],t["goal"],new
                x=paired[key]
                for k in ("index","episode","start","goal","t0","initial_sha256","target_sha256","planner_seed","environment_seed","opening_sha256","opening_cost_sha256"):
                    assert x[k]==t[k],(k,key)
                checked.append(dict(index=x["index"],seed=x["seed"],goal=x["goal"],arm=arm,new_arm=new,
                                     previous50=int(t["success50"]),current50=x["success50"],previous25=int(t["success25"]),
                                     previous_plan=t["plan_sha256"],same_plan=int(x["plan_sha256"]==t["plan_sha256"])))
    assert len(checked)==len(set((r["index"],r["seed"],r["goal"],r["arm"]) for r in checked))==5400
    return checked

def main(test,dest):
    report,records,training,jobs,files=verify(test)
    extra=None if AG else prior_check(records)
    out=Path(dest)
    out.mkdir(exist_ok=False)
    for src in set(files.values()):shutil.copyfile(src,out/src.name)
    if extra:write(out/"previous.csv",extra)
    write(out/'trials.csv',sorted(records,key=lambda r:(r['index'],r['seed'],r['goal'],r['arm'])))
    write(out/'jobs.csv',jobs)
    emit(out/'validation.json',training)
    report['sha256']={p.name:sha(p) for p in out.glob('*') if p.is_file()}
    emit(out/'verification.json',report)
    print("Paired trials verified",report["trials"])

if __name__=="__main__":main(*sys.argv[2:])
