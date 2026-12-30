"""Verify the frozen Cube controls and export exactly the 9,000 new outcomes."""
import csv, json, sys, shutil
from pathlib import Path
from check import (O, ARMS, WRONG, RANDOM, LEVELS, SIGMAS, sha, get, rows, dump,
                   getshard, layout, validate, modelcheck, compare)

PRIOR=O/'fcresults-9000694'
PLAN='e4608e40ee0bcea097f9db9ca6f3ef2aa62e66096da6784606d79043c4a2ede2'
TRIALS='e9f3e7230483489522cf4a9ee97cb6222717c3de3d1a5464dbca2b0ffaf0c4c6'
PRIORHASH='341cbce8b55fdb868c400909e4859a3557112892f807e355c44339a4f2c39a3b'
MANIFEST='882df11daa6214faeddf5752d8cecab9c2203d939b77dc82f82bf2f62f74ad47'

def prior_data():
    assert sha('../PLAN.md')==PLAN
    assert sha(PRIOR/'verification.json')==PRIORHASH
    verified=get(PRIOR/'verification.json')
    assert sha(PRIOR/'trials.csv')==verified['sha256']['trials.csv']==TRIALS
    assert sha(PRIOR/'eligible.tsv')==verified['sha256']['eligible.tsv']==MANIFEST
    assert sha(PRIOR/'tiers.tsv')==verified['sha256']['tiers.tsv']
    with (PRIOR/'trials.csv').open(newline='') as f:
        old={(int(r['index']),int(r['seed']),r['arm']):r for r in csv.DictReader(f)}
    assert len(old)==11700
    with (PRIOR/'jobs.csv').open(newline='') as f:
        assert sha(PRIOR/'jobs.csv')==verified['sha256']['jobs.csv']
        jobs={int(r['slot']):r['sha256'] for r in csv.DictReader(f)}
    manifest=rows(PRIOR/'eligible.tsv')
    assert len(jobs)==198 and len(manifest)==300
    return old, jobs, manifest

def first_pass(t):
    z=t['rounds'][0]
    return dict(raw_verifier_sha256=z['raw_verifier_sha256'],
                noise_sha256=t.get('residual_noise_sha256',''),
                level=t.get('level',''),level_noise_sha256=t.get('level_noise_sha256',''),
                mismatch_raw_sha256=z.get('mismatch_raw_sha256',''),
                permutation_sha256=z.get('permutation_sha256',''),
                reassigned_sha256=z.get('score_assignment_sha256',''),
                command_sha256=z['verifier_action_sha256'],multiplier=z['multiplier'],
                score_randomizations=t.get('scores_randomized',0),
                n_verifier_degenerate=len(t['verifier_sd_degenerate_calls']),
                n_goal_degenerate=len(t['goal_sd_degenerate_calls']))

def collect(job,destination,overrides=None):
    if not __debug__:raise RuntimeError('Assertions required')
    old,previousjobs,manifest=prior_data()
    retries=get(overrides) if overrides else {}
    assert set(retries)<=set(map(str,range(180)))
    out=[]; jobs=[]; audit=[]; anchors=[]; refs=set()
    for part in range(18):
        _,_,seed,lo,hi=layout(10*part)
        rslot=13*part+7
        refdir=O/'fctest-9000693'/str(rslot)
        assert sha(refdir/'summary.json')==previousjobs[rslot]
        sr,orig=getshard(refdir,50)
        assert sr['arms']==[['permuted',.25]] and sr['seed']==seed
        assert sr['manifest_sha256']==MANIFEST and sr['start']==lo and sr['stop']==hi
        groups={}
        for off,t in enumerate(orig,lo):
            idx=t['index']; episode=t['episode']
            assert idx==int(manifest[off]['eval_index']) and episode==int(manifest[off]['episode_id'])
            assert t['start']==int(manifest[off]['start_step']) and t['manifest_offset']==off
            assert not t['t0'] and t['block']==seed and t['arm']=='permuted' and t['lambda']==.25
            assert (idx,seed) not in refs
            refs.add((idx,seed))
            for arm in ('plain','rdx','masked','permuted','free','p_act','p_free','d_act','d_free'):
                row=old[idx,seed,arm]
                assert not row['reused_from'] and int(row['episode'])==episode and int(row['start'])==t['start']
                for k in ('opening_sha256','opening_cost_sha256','cube_bank_sha256'): assert t[k]==row[k]
                if arm=='permuted':
                    assert row['plan_sha256']==t['plan_sha256']
                    for k in ('success50','success25','actions'): assert int(row[k])==int(t[k])
            groups[idx]={'permuted':t}
            z=t['rounds'][0]
            anchors.append(dict(index=idx,seed=seed,episode=episode,slot=rslot,
                           mismatch_raw_sha256=z['raw_verifier_sha256'],permutation_sha256=z['permutation_sha256'],
                           multiplier=z['multiplier'],command_sha256=z['verifier_action_sha256']))
        for slot in range(part*10,part*10+10):
            name,shard,block,start,stop=layout(slot)
            assert (shard,block,start,stop)==(part,seed,lo,hi)
            batch=str(retries.get(str(slot),job))
            assert batch.isdecimal()
            loc=O/('ictest-'+batch)/str(slot)
            s,ts=getshard(loc,50)
            assert s['group']=='factor' and s['manifest_sha256']==MANIFEST
            assert s['seed']==seed and s['start']==lo and s['stop']==hi
            assert s['task']=='cube' and s['goal']=='F' and s['cohort']=='fc26'
            assert s['arms']==[[name,.25]] and int(s['slot'])==slot
            modelcheck(loc,[name],seed)
            jobs.append(dict(slot=slot,array=batch,job=s['job'],device=s['device'],label=name,weight=.25,
                             seed=seed,seconds=s['seconds'],peak=s['peak_allocated_bytes'],
                             trials=50,sha256=sha(loc/'summary.json'),trials_sha256=s['trials_sha256']))
            for off,t in enumerate(ts,lo):
                idx=t['index']; group=groups[idx]
                assert t['manifest_offset']==off and idx==int(manifest[off]['eval_index'])
                assert name not in group and t['study']=='cube-inputs-26'
                validate(t,name,group['permuted'])
                group[name]=t
                out.append(dict(index=idx,episode=t['episode'],start=t['start'],seed=seed,
                   tier=old[idx,seed,'plain']['tier'],arm=name,weight=.25,
                   success25=int(t['success25']),success50=int(t['success50']),actions=t['actions'],
                   t0=int(t['t0']),decisions=t['decisions'],first_seconds=t['decision_seconds'][0],
                   total_seconds=sum(t['decision_seconds']),slot=slot,reused_from='',
                   plan_sha256=t['plan_sha256'],opening_sha256=t['opening_sha256'],
                   opening_cost_sha256=t['opening_cost_sha256'],cube_bank_sha256=t['cube_bank_sha256'],
                   task='cube',goal='F'))
                audit.append(dict(index=idx,episode=t['episode'],seed=seed,arm=name,**first_pass(t)))
        assert len(groups)==50
        for group in groups.values():
            assert set(group)==set(ARMS)|{'permuted'}
            compare(group)
    assert len(refs)==len(anchors)==900 and len(jobs)==180 and len(out)==len(audit)==9000
    assert len({(r['index'],r['seed'],r['arm']) for r in out})==9000
    assert all(sum(r['arm']==name for r in out)==900 for name in ARMS)
    assert len({a['noise_sha256'] for a in audit})==3
    target=Path(destination)
    target.mkdir(exist_ok=False)
    for n,r in [('jobs',jobs),('trials',out),('opening',audit),('permuted_reference',anchors)]:
        dump(target/(n+'.csv'),r)
    report=dict(trials=len(out),logical=len(out),paired=len(refs),parents=300,arm_names=ARMS,
                plan_sha256=PLAN,reference_sha256=TRIALS,reference_verification_sha256=PRIORHASH,
                eligible_sha256=MANIFEST,reference_results='9000694',reference_test='9000693',
                sha256={p.name:sha(p) for p in target.iterdir()},
                degenerate_calls=sum(v['n_verifier_degenerate'] for v in audit),
                degenerate_goal_calls=sum(v['n_goal_degenerate'] for v in audit),
                reassigned_rounds=sum(v['score_randomizations'] for v in audit),
                level_draws=8,levels=SIGMAS)
    with (target/'verification.json').open('x') as outfp:
        json.dump(report,outfp,indent=2,sort_keys=True)
    print(json.dumps(report,indent=2,sort_keys=True))
if __name__=='__main__':
    collect(*sys.argv[1:])
