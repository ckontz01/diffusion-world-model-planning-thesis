"""Aggregate immutable shards only after full logical coverage and pairing checks."""
import shutil
from check import *
def collect(src, frames, fits, lock, test, dest, retry=None):
    if not __debug__: raise RuntimeError("Run with verification enabled")
    source=O/f'fcsrc-{src}'
    mf=source/'eligible.tsv'
    sel=get(source/'selection.json')
    assert sha(mf)==sel['eligible']=='882df11daa6214faeddf5752d8cecab9c2203d939b77dc82f82bf2f62f74ad47'
    assert sha('PLAN.md')==sel['plan_sha256']
    manifest=rows(mf)
    assert len(manifest)==300 and len({int(r['episode_id']) for r in manifest})==300
    assert sha(source/'tiers.tsv')==get(source/'audit.json')['tiers_sha256']
    tier={int(row['episode_id']):row['tier'] for row in rows(source/'tiers.tsv')}
    choice=O/f'fclock-{lock}'/'choice.json'
    chosen=get(choice)
    assert sha(choice.parent/'dev.csv')==chosen['dev_sha256']
    opt=chosen['weights']
    for a in ARMS:
        counts={float(w):v for w,v in chosen['counts'][a].items()}
        assert sorted(counts)==[0,*WEIGHTS] and max(sorted(counts),key=counts.get)==opt[a]
    runs=0; base={}; rowsout=[]; ref={}; joblog=[]; params={}; deg=0
    restarts={} if not retry else get(retry)
    for slot in range(234):
        name,w,part,seed,lo,hi=layout(slot,opt)
        label=name if slot%13<9 else ARMS[slot%13-9]+'_opt'
        loc=O/('fctest-'+str(restarts.get(str(slot),test)))/str(slot)
        if name=='reuse':
            assert (loc/'reuse.txt').read_text().split()[0]==sha(choice)
            for item in manifest[lo:hi]:
                ix=int(item['eval_index'])
                refname='plain' if w==0 else label[:-4]
                row=dict(base[ix,seed,refname])
                assert row['weight']==w
                row.update(arm=label,reused_from=refname)
                rowsout.append(row)
            continue
        s,ts=getshard(loc,hi-lo)
        assert s['group']=='factor' and s['manifest_sha256']==sha(mf) and s['seed']==seed
        assert s['start']==lo and s['stop']==hi and s['arms']==[[name,w]]
        assert s['task']=='cube' and s['goal']=='F' and s['cohort']=='fc26' and int(s['slot'])==slot
        runs+=len(ts)
        joblog.append(dict(slot=slot,job=s['job'],device=s['device'],label=label,weight=w,seed=seed,
             seconds=s['seconds'],peak=s['peak_allocated_bytes'],trials=len(ts),sha256=sha(loc/'summary.json')))
        render=O/f'fcframes-{frames}'/str(part)/'render.json'
        frameset=get(render)
        assert frameset['manifest']==sha(mf) and frameset['seed']==seed
        models=get(loc/'models.json')
        wm=models['world_model_sha256']
        assert params.setdefault('world_model',wm)==wm
        if name!='plain':
            rec=models['verifiers'][name]
            ck=rec.get('checksum') or rec['checkpoint_sha256']
            alias='rdx' if name in ('masked','permuted') else name
            assert params.setdefault(f'{alias}_{seed}',ck)==ck
            if name in ARMS:
                assert ck==get(O/f'factorfit-{fits}'/'cube'/name/str(seed)/'summary.json')['checkpoint_sha256']
                assert not rec['smoke'] and rec['step']==100000
        for j,t in enumerate(ts,lo):
            ix=t['index']; e=t['episode']; trial=ix,seed
            assert t['arm']==name and t['lambda']==w and t['block']==seed and not t['t0']
            assert t['manifest_offset']==j and ix==int(manifest[j]['eval_index']) and e==int(manifest[j]['episode_id'])
            assert int(manifest[j]['start_step'])==t['start'] and t['target_step']==24
            assert t['cube_registry_sha256']==sha(render) and t['cube_bank_sha256']==frameset['files'][str(ix)]['file']
            h=tuple(t[k] for k in FINGER)
            assert ref.setdefault(trial,h)==h
            n=t['actions']; d=t['decisions']
            assert d==1+int(n>25) and t['wm_cost_calls']==d*30 and t['candidates_per_decision']==9000
            assert len(t['rounds'])==4*d and t['success25']==(t['success50'] and n<=25)
            assert len(t['decision_seconds'])==d and (t['success50'] or n==50)
            if name=='permuted':assert all(d['permutation_fixed_points']==0 for d in t['rounds'])
            deg+=len(t.get('verifier_sd_degenerate_calls',[]))
            row=dict(index=ix,episode=e,start=t['start'],seed=seed,tier=tier[e],arm=label,weight=w,
                     success25=int(t['success25']),success50=int(t['success50']),actions=n,t0=int(t['t0']),
                     decisions=d,first_seconds=t['decision_seconds'][0],total_seconds=sum(t['decision_seconds']),
                     slot=slot,reused_from='',plan_sha256=t['plan_sha256'],opening_sha256=t['opening_sha256'],
                     opening_cost_sha256=t['opening_cost_sha256'],cube_bank_sha256=t['cube_bank_sha256'])
            if slot%13<9:
                assert (ix,seed,name) not in base
                base[ix,seed,name]=row
            rowsout.append(row)
    assert len(ref)==900 and len(base)==8100 and len(rowsout)==11700
    assert len({(r['index'],r['seed'],r['arm']) for r in rowsout})==11700
    dest=Path(dest);dest.mkdir(exist_ok=False)
    for p in (mf,source/'tiers.tsv',source/'selection.json',source/'audit.json',choice,choice.parent/'dev.csv'):
        shutil.copyfile(p,dest/p.name)
    dump(dest/'trials.csv',rowsout);dump(dest/'jobs.csv',joblog)
    training={f'{a}_{s}':get(O/f'factorfit-{fits}'/'cube'/a/str(s)/'summary.json') for a in ARMS for s in (6101,6102,6103)}
    with (dest/'validation.json').open('x') as out:json.dump(training,out,sort_keys=True,indent=2)
    report=dict(trials=runs,logical=len(rowsout),paired=len(ref),models=params,degenerate_calls=deg,
                sha256={p.name:sha(p) for p in dest.glob('*')},plan_sha256=sha('PLAN.md'))
    with (dest/'verification.json').open('x') as out:json.dump(report,out,sort_keys=True,indent=2)
    print('Verified',runs,'actual trials and',len(rowsout),'logical outcomes')
if __name__=='__main__': collect(*sys.argv[1:])
