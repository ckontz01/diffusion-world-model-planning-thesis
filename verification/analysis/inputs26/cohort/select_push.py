"""Generate or check the revised PushT assignments using only identifier metadata."""
import argparse, csv, hashlib, io, json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def sha(data): return hashlib.sha256(data).hexdigest()
def digest(*parts): return sha('\0'.join(map(str,parts)).encode('ascii'))
def read(name,ref):
    b=(HERE/name).read_bytes()
    assert sha(b)==ref, name
    return json.loads(b)
def build():
    if not __debug__: raise RuntimeError('Assertions must be enabled')
    a=read('metadata.json','88fbf365b7282e8e2d3b9d05f804f8aa68e1cdd408438e440dc0ba9ca14d7910')
    old=read('legacy.json','5f4e266007570735349276be2a86f9bf0f23cac66d7e71501d8a6ecf299d5a74')
    assert old['master']==a['inputs']['manifests/partitions/pusht-v1/episodes-seed-20260728.tsv']
    lens=a['lengths']
    offsets=[0]
    for n in lens:offsets.append(offsets[-1]+n)
    assert len(lens)==18685 and len(a['p0'])==51
    p3={i for i,n in enumerate(lens) if n>25 and i not in a['p0'] and .8<=int(digest('pusht_expert_train',20260728,i)[:16],16)/2**64<.9}
    for side in ['source','target']:
        assert a['replay_'+side+'_verified'] and set(a[side+'_ids'])==p3
        assert len(a[side+'_ids'])==len(a['replay_'+side+'_global_row'])==3072
        for e,g in zip(a[side+'_ids'],a['replay_'+side+'_global_row']):
            assert offsets[e]<=g<offsets[e+1]
    assert len(p3)==1810 and a['replay']['status']=='ok' and a['replay']['coverage']['candidate_executions']==15360
    assert len(a['prior']['verifier-20261224/out/axdata-9000032/pusht-confirm.tsv'])==686
    assert len([k for k in a['prior'] if '/official-sage/' in k])==18
    all_roles={**old['prior'],**a['prior']}
    groups={}
    for name,ids in all_roles.items():
        key=('Historical D2, D3 and D4' if any(k in name for k in ['d2-fresh','d3-untouched','d4-untouched']) else
             'Earlier hierarchical searches' if 'p3-stratum3' in name else
             'Controller calibration' if name=='controller_calibration' else
             'SAGE local ID precaution' if '/official-sage/' in name else
             'AnyGoal local ID precaution' if 'p1r1-e10/' in name else
             'Other recorded assignments')
        groups.setdefault(key,set()).update(ids)
    prev=set().union(*groups.values())
    strict=p3-prev-set(a['source_ids'])
    assert not strict
    keep=p3.copy()
    tally=[]
    for title in ['Historical D2, D3 and D4','Earlier hierarchical searches','Controller calibration',
                  'Other recorded assignments','SAGE local ID precaution','AnyGoal local ID precaution']:
        intersect=keep & groups[title]
        keep-=intersect
        tally.append([title,len(intersect),len(keep)])
    assert not keep&prev
    candidates=sorted(keep,key=lambda e:digest('vt-push-order-v1',20261226,'pusht',e))
    source=set(a['replay_source_global_row'])
    target=set(a['replay_target_global_row'])
    eligible=[]
    removed=[]
    for e in candidates:
        s=int(digest('vt-push-step-v1',20261226,'pusht',e),16)%(lens[e]-25)
        if offsets[e]+s in source:
            removed.append(e)
            continue
        eligible.append((e,s))
    tally.append(['Fixed offset previously a replay start',len(removed),len(eligible)])
    preliminary=eligible[:300]
    replay=source|target
    additional=[e for e,s in eligible if offsets[e]+s in replay or offsets[e]+s+24 in replay]
    eligible=[(e,s) for e,s in eligible if e not in set(additional)]
    tally.append(['Either endpoint in the earlier replay',len(additional),len(eligible)])
    sink=io.StringIO(newline='')
    wr=csv.writer(sink,delimiter='\t')
    wr.writerow('eval_index shard_index episode_id start_step dataset_goal_step declared_goal_offset source_global_row goal_global_row selection_hash'.split())
    selected=eligible[:300]
    for i,(e,s) in enumerate(selected):
        g=offsets[e]+s
        assert g not in replay and g+24 not in replay and g+24<offsets[e+1]
        wr.writerow([40000+i,i//50,e,s,s+24,25,g,g+24,digest('vt-row','push','pusht',e,s)])
    b=sink.getvalue().encode('ascii')
    selected_rows={offsets[e]+s for e,s in selected}
    prelim_source={offsets[e]+s for e,s in preliminary}
    prelim_goal={g+24 for g in prelim_source}
    assert [len(prelim_source&source),len(prelim_source&target),len(prelim_goal&source),len(prelim_goal&target)]==[0,8,5,4]
    report=dict(strict_eligible=0,additional_endpoint_exclusions=additional,
                initial_manifest_sha256='ad97495e3d71c4b04a3425fe45a392aef02e23c3062d21b6339abd52f4f2f7e1',
                initial_parents_with_endpoint_overlap=len(set(e for e,s in preliminary)&set(additional)),
                prior_overlap_counts=dict(start_source=0,start_target=8,goal_source=5,goal_target=4),previous_offline_replay_ids=len(set(a['source_ids'])),
                prior_replay_candidate_rows=len(a['source_ids']),initial_p3=len(p3),exclusions=tally,
                exact_source_repeats=removed,available=len(eligible),selected=len(selected),
                selected_source_repeats=len(selected_rows & source),
                selected_sources_seen_as_targets=len(selected_rows & target),
                selected_goals_seen_as_sources=len({g+24 for g in selected_rows} & source),
                selected_goals_seen_as_targets=len({g+24 for g in selected_rows} & target),
                selected_parents_in_prior_roles=len({e for e,s in selected}&prev),
                selected_parents_in_prior_offline_replay=len({e for e,s in selected}&set(a['source_ids'])),
                goals=['F','M16'],manifest_sha256=sha(b))
    return {'push.tsv':b,'audit.json':(json.dumps(report,indent=2,sort_keys=True)+'\n').encode()}
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--write',type=Path,help='write to a new directory or to an existing one without output files')
    arg=ap.parse_args()
    outputs=build()
    if arg.write:
        arg.write.mkdir(exist_ok=True,parents=True)
        for k,b in outputs.items():
            with (arg.write/k).open('xb') as f:f.write(b)
    else:
        for k,b in outputs.items():assert (HERE/k).read_bytes()==b,k
    print(outputs['audit.json'].decode())

