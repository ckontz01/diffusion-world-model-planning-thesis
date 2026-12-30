"""Collect every Cube-Diagonal run after auditing all 693 five-arm pairs."""
from pathlib import Path
import csv
import json
import shutil
import sys
import hashlib

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'planner'))
from control import emit, check, sha, endpoint_fields
from build import GOAL, SETS, validated_rows
from analyze import ARMS, analyze
from p1r1 import spec

OUTPUT=Path('research_assets/verifier-20261224/out')
PLAN_HASH='2a7e21deb36d8d55600ff8a4829ba955826645ddb89ec00634e699f7c9b46f07'
FINGER=('initial_sha256','target_sha256','planner_seed','environment_seed','opening_sha256','opening_cost_sha256',
        'cube_bank_sha256','cube_registry_sha256','initial_distance_m','t0')
def read(p):
    return json.loads(p.read_bytes())

def csvwrite(p,items):
    with p.open('x',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(items[0]))
        writer.writeheader()
        writer.writerows(items)

def collect(frame_job,test_job,output,retry=''):
    check(__debug__,'Requires normal Python assertions')
    check(sha(HERE/'PLAN.md')==PLAN_HASH,'prospective plan changed')
    mf=HERE/'factor.tsv'
    manifest=validated_rows(mf,GOAL,'factor')
    assert [r['original_index'] for r in manifest if r['replay_flagged']]==[344,375]
    pilot=validated_rows(HERE/'pilot.tsv',GOAL,'pilot')
    assert {r['episode_id'] for r in manifest}.isdisjoint(r['episode_id'] for r in pilot)
    alt=read(Path(retry)) if retry else {}
    ids=set(); ref={}; hashes={}; items=[]; jobs=[]; deg=0
    for slot in range(75):
        group,kind=divmod(slot,5)
        name=ARMS[kind]
        weight=0 if name=='plain' else 0.25
        seed=6101+group%3
        lo=231*(group//3)//5
        hi=231*(group//3+1)//5
        source=OUTPUT/('cd27-factor-'+str(alt.get(str(slot),test_job)))/str(slot)
        frame_dir=OUTPUT/f'cd27-frames-{frame_job}'/str(group)
        frame_path=frame_dir/'render.json'
        frames=read(frame_path)
        assert frames['manifest']==sha(mf) and frames['seed']==seed and frames['cohort']=='cd27'
        assert set(frames['files'])=={str(r['eval_index']) for r in manifest[lo:hi]}
        frame_digest=sha(frame_path)
        s=read(source/'summary.json')
        assert s['trials_sha256']==sha(source/'trials.jsonl') and s['models_sha256']==sha(source/'models.json')
        assert s['task']=='cube' and s['goal']==GOAL and s['group']=='factor' and s['cohort']=='cd27'
        assert s['anygoal']=='agcd' and s['anygoal_sha256']==SETS[GOAL]['h5'] and s['manifest_sha256']==sha(mf)
        assert s['start']==lo and s['stop']==hi and s['arms']==[[name,weight]] and int(s['slot'])==slot
        assert s['seed']==seed and s['episodes']==hi-lo and s['status']=='ok'
        for file in ('run.py','build.py','control.py','verification.py'):
            assert s['code'][file]==sha(HERE/'planner'/file)
        for key,digest in s['code'].items():
            assert hashes.setdefault('code_'+key,digest)==digest
        models=read(source/'models.json')
        wm=models['world_model_sha256']
        assert hashes.setdefault('world_model',wm)==wm
        assert set(models['verifiers'])==(set() if name=='plain' else {name})
        if name!='plain':
            rec=models['verifiers'][name]
            fit=OUTPUT/'factorfit-9000690'/'cube'/name/str(seed)
            ck=rec['checksum']
            if f'{name}_{seed}' not in hashes:
                assert ck==read(fit/'summary.json')['checkpoint_sha256']==sha(fit/'final.pt')
            assert hashes.setdefault(f'{name}_{seed}',ck)==ck
            assert not rec['smoke'] and rec['step']==100000 and rec['seed']==seed and rec['condition']==name
        trials=[json.loads(line) for line in (source/'trials.jsonl').read_text().splitlines()]
        assert len(trials)==hi-lo
        jobs.append(dict(slot=slot,job=s['job'],device=s['device'],label=name,weight=weight,seed=seed,
                         seconds=s['seconds'],peak=s['peak_allocated_bytes'],trials=len(trials),sha256=sha(source/'summary.json')))
        for j,t in enumerate(trials,lo):
            case=manifest[j]
            i=case['eval_index']
            assert t['manifest_offset']==j and t['index']==i==t['eval_index']
            assert t['block']==t['seed']==seed and t['episode']==case['episode_id']==t['episode_id']
            assert t['start']==case['start_step']==t['start_step'] and t['target_step']==24
            assert all(t[k]==case[k] for k in ('original_index','replay_flagged','source_global_row','goal_global_row'))
            assert t['study']=='cube-anygoal-27' and t['group']=='factor' and t['cohort']=='cd27'
            assert t['anygoal']=='agcd' and t['cube_reset']=='cleared' and t['goal_source']=='render'
            assert t['arm']==name and t['lambda']==weight and t['goal']==GOAL
            assert not t['t0'] and t['initial_distance_m']>.04
            assert all(t[k]==v for k,v in endpoint_fields(t).items())
            bank=frames['files'][str(i)]
            assert bank['seeds']==t['seeds']==spec.episode_seeds('cube',seed,i,'cd27')
            assert bank['file']==t['cube_bank_sha256'] and t['cube_registry_sha256']==frame_digest
            if (i,seed) not in ref:assert sha(frame_dir/(str(i)+'.npz'))==bank['file']
            assert all(bank[k]==t[k] for k in ('initial_sha256','target_sha256','initial_distance_m'))
            assert t['planner_seed']==t['seeds']['planner'] and t['environment_seed']==t['seeds']['environment']
            finger=tuple(t[k] for k in FINGER)
            check(ref.setdefault((i,seed),finger)==finger,'pair mismatch at '+str((slot,i,seed)))
            assert len(t['native_opening_costs'])==300
            assert t['rounds'][0]['bank_sha256']==t['opening_sha256']
            assert t['rounds'][0]['goal_cost_sha256']==t['opening_cost_sha256']
            d=t['decisions']
            assert [r['round'] for r in t['rounds']]==[1,10,20,30]*d
            assert len(t['decision_seconds'])==d and len(t['raw_plans'])==d
            if name!='plain':
                assert all(r['condition_present']==int(name in ('p_act','d_act')) for r in t['rounds'])
            deg+=len(t.get('verifier_sd_degenerate_calls',[]))
            assert (i,seed,name) not in ids
            ids.add((i,seed,name))
            row={k:t[k] for k in ('index','episode','start','original_index','replay_flagged','source_global_row','goal_global_row',
                'seed','arm','actions','decisions','plan_sha256',*FINGER)}
            row.update(t0=0,weight=weight,success25=int(t['success25']),success50=int(t['success50']),
                       first_seconds=t['decision_seconds'][0],total_seconds=sum(t['decision_seconds']),slot=slot)
            items.append(row)
    assert len(items)==len(ids)==3465 and len(ref)==693 and len(jobs)==75
    output=Path(output)
    output.mkdir(exist_ok=False)
    for name in ('factor.tsv','pilot.tsv','agcd.tsv','agcd_eligibility.tsv','PLAN.md'):
        shutil.copyfile(HERE/name,output/name)
    csvwrite(output/'trials.csv',items)
    csvwrite(output/'jobs.csv',jobs)
    results=analyze(output/'trials.csv')
    emit(output/'analysis.json',results)
    emit(output/'verification.json',dict(plan_sha256=PLAN_HASH,frames=frame_job,evaluation=test_job,replacement_slots=alt,
        n_trials=len(items),n_jobs=len(jobs),n_pairs=len(ref),n_starts=231,replay_flags=[344,375],models_and_code=hashes,
        degenerate_calls=deg,sha256={p.name:sha(p) for p in output.iterdir()}))
    print('Verified 3,465 CubeDiagonal trials with 693 five-arm comparisons.')
    print(results['all']['command50']['contrasts']['d_free_minus_plain'])
if __name__=='__main__':collect(*sys.argv[1:])
