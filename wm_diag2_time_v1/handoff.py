"""Technical compact-output check and final preservation-proof publication."""
import json,sys
from pathlib import Path
from .common import ROOT,DOC,BRANCH,identity,write_new
from .freeze import payload
from .publish import git,git_paths
from wm_diag0_preflight_v1.preserve import volume

def audit():
    payload();pub=json.loads((DOC/'SOURCE-PUBLISHED.json').read_text());out=DOC/'collected/output';collected=json.loads((DOC/'COLLECTED.json').read_text());report=json.loads((DOC/'REPORT-RECEIPT.json').read_text())
    members=json.loads((out/'MEMBERS.json').read_text())
    if identity(out/'MEMBERS.json')!=collected['output_seal'] or any(identity(out/n)!=w for n,w in members.items()):raise ValueError('all complete compact output bytes')
    r=json.loads((out/'DERIVED-RESULTS.json').read_text());resource=json.loads((out/'RESOURCE.json').read_text());groups={}
    if r['status']!='ONE_COMPLETE_FIXED_TEMPORAL_SAVED_DATA_PASS' or len(r['parents'])!=128 or len(r['settings'])!=4 or r['freeze']!=pub['freeze']:raise ValueError('complete frozen temporal cohort')
    if resource['source']!=json.loads((DOC/'FREEZE.json').read_text())['members']['wm_diag2_time_v1/worker.py'] or resource['realized_feature_arrays_read'] or not resource['no_model_or_simulator_modules_imported'] or r['new_model_training_inference_encoding_physics_GPU_calls']!=0:raise ValueError('actual fixed saved-only worker identity/scope')
    for row in r['parents']:
        groups.setdefault(row['task']+'|'+row['backbone'],[]).append(row['root_index']);p=out/'controls'/('SELECTORS-'+str(row['setting'])+'-'+str(row['root_index']).zfill(2)+'.json')
        if identity(p)!=row['new_selector_seal_before_outcome_join']:raise ValueError('retained all new pre-label seals')
        for role,x in row['outcomes'].items():
            c=row['candidates'][x['index']]
            if x['candidate_id']!=c['candidate_id'] or x['two_outcomes']!=c['two_outcomes'] or c['complete_action_chunk_length']!=25 or c['full_outcome_budget']!=50:raise ValueError('same complete candidate identity/outcome mapping')
    if any(sorted(v)!=list(range(32)) for v in groups.values()) or identity(DOC/'RESULTS.md')!=report['report']:raise ValueError('all parent report and groups')
    text=(DOC/'RESULTS.md').read_text(encoding='utf8')
    if text.count('### pusht / ')+text.count('### reacher / ')!=128:raise ValueError('all128 parent sections')
    proof={'status':'COMPLETE_FIXED_TEMPORAL_COMPACT_RESULTS_ALL128_PARENTS_RECONCILED','source_commit':pub['source_commit'],'freeze':pub['freeze'],'report':report['report'],
        'derived_results':identity(out/'DERIVED-RESULTS.json'),'resource':identity(out/'RESOURCE.json'),'all_parent_rows':128,'groups':{k:len(v) for k,v in groups.items()},
        'original_arrays_reread_by_review':False,'scientific_estimator_or_bootstrap_rerun_by_review':False,'old_monitors_or_future_pipeline_launched':False}
    write_new(DOC/'FINAL-TECHNICAL-REVIEW.json',proof);print(json.dumps(proof))

def seal():
    volume();receipt=json.loads((DOC/'FINAL-SSD-VERIFIED.json').read_text())
    if identity(receipt['archive'])!=receipt['whole'] or receipt['status']!='COMPLETE_DISCOVERY_RESULTS_FULL_REMOTE_AND_NEW_SSD_WHOLE_EVERY_MEMBER_VERIFIED':raise ValueError('actual complete new SSD package')
    if git('branch','--show-current').decode().strip()!=BRANCH:raise ValueError('separate temporal branch')
    names=[p.relative_to(ROOT).as_posix() for p in (DOC/'FINAL-SSD-VERIFIED.json',DOC/'LOCAL-FINALPUBLISH001.json',DOC/'LOCAL-FINALPUBLISH001.started.json')]
    git_paths(['add'],names);git('diff','--cached','--check','--',*names);git_paths(['commit','--only','-m','Record verified WM-DIAG2 temporal result backup and handoff evidence'],names)
    commit=git('rev-parse','HEAD').decode().strip();git('push','origin','HEAD:refs/heads/'+BRANCH);remote=git('ls-remote','origin','refs/heads/'+BRANCH).decode().split()[0]
    if remote!=commit:raise ValueError('final full remote commit')
    for name in names:
        if git('show',commit+':'+name)!=(ROOT/name).read_bytes():raise ValueError('actual published raw preservation proof')
    proof={'status':'WM_DIAG2_TIME_COMPLETE_REPORT_BACKUP_AND_FULL_REMOTE_HANDOFF','final_commit':commit,'full_remote_hash':remote,'results_commit':receipt['results_commit'],'frozen_source_commit':receipt['source_commit'],
        'branch':BRANCH,'SSD_results_package':receipt['whole'],'all_parent_rows':128,'old_monitors_remain_paused':True,'prospective_evaluation_launched':False,'learned_correction_selected':False}
    write_new(DOC/'COMPLETE-HANDOFF.json',proof);write_new(Path(receipt['archive']).parent/'COMPLETE-HANDOFF.json',proof);print(json.dumps(proof))

if __name__=='__main__':
    if sys.argv[1]=='audit':audit()
    elif sys.argv[1]=='seal':seal()
    else:raise ValueError('fixed audit/seal modes')
