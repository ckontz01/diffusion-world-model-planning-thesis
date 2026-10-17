"""Freeze the reused control closure and exactly one new temporal scoring rule."""
import ast,json
from .common import ROOT,DOC,PKG,OLD,identity,write_new
DEPENDENCIES=('wm_diag0/__init__.py','wm_diag0/core.py','wm_diag0_rc1_final_v1/__init__.py','wm_diag0_rc1_final_v1/cpu_process_v2.py','wm_diag0_rc1_final_v1/archive_v1.py','wm_diag0_rc1_final_v1/inventory.py')

def payload():
    freeze=json.loads((DOC/'FREEZE.json').read_text());result={}
    for name,physical in freeze['physical_members'].items():
        p=ROOT/physical
        if identity(p)!=freeze['members'][name]:raise ValueError('frozen temporal source/spec/input changed '+name)
        result[name]=p.read_bytes()
    result['FREEZE.json']=(DOC/'FREEZE.json').read_bytes();return result

def main():
    test=json.loads((DOC/'ARTIFICIAL-001.json').read_text())
    if test['status']!='PASSED' or test['tests']!=10:raise ValueError('all ten new temporal tests required')
    for p in PKG.glob('*.py'):
        if identity(p)!=test['sources'][p.relative_to(ROOT).as_posix()]:raise ValueError('tested new source changed')
    c=json.loads((OLD/'FINAL-CONTRACT-002.json').read_text());physical={}
    for name in DEPENDENCIES:
        p=ROOT/name
        if identity(p)!=c['staged_members'][name]:raise ValueError('unchanged original pure-array/process dependency')
        target=DOC/'runtime-source'/name;write_new(target,p.read_bytes());physical[name]=target.relative_to(ROOT).as_posix()
    for p in PKG.glob('*.py'):physical[p.relative_to(ROOT).as_posix()]=p.relative_to(ROOT).as_posix()
    for name in ('AUTHORITY.json','ADOPTED-INSTRUCTIONS.txt','ACTIVATION.json','ANALYSIS-PLAN.md','INPUT-MANIFEST.json','ARTIFICIAL-001.json','EXACT-EQUIVALENT-CHECK.json','REUSED-INFRASTRUCTURE.json'):
        physical[name]=(DOC/name).relative_to(ROOT).as_posix()
    for name,path in physical.items():
        if name.endswith('.py'):ast.parse((ROOT/path).read_text(encoding='utf8'),feature_version=(3,11))
    for name in ('driver.py','common.py'):ast.parse((PKG/name).read_text(),feature_version=(3,6))
    m=json.loads((DOC/'INPUT-MANIFEST.json').read_text())
    if len(m['parents'])!=128 or m['new_numeric_derived_analysis_executed'] or m['realized_numeric_features_required']:raise ValueError('complete required-subset metadata only')
    freeze={'status':'FROZEN_OUTCOME_INFORMED_TEMPORAL_DISCOVERY_BEFORE_FIRST_DERIVED_PASS','members':{n:identity(ROOT/p) for n,p in physical.items()},'physical_members':physical,
        'saved_data_jobs':1,'allocation_wall_seconds':1200,'CPUs':4,'RAM_bytes':8589934592,'GPU_requested':0,'new_model_training_physics_inference_calls':0,
        'new_all_copy_bytes_cap':500000000,'prospective_new_all_copy_bytes':400000000,'sole_proposed_rule':'MIN','fixed_times':[5,10,15,20,25],'primary_comparison':'MIN-F25',
        'bootstrap_seed':2026101702,'bootstrap_resamples':10000,'new_derived_result_computed':False,'old_monitors_resumed':False}
    write_new(DOC/'FREEZE.json',freeze);write_new(DOC/'PRE-RUN-REVIEW.json',{'status':'FIXED_TEMPORAL_FORMULAS_ALL_CONTROLS_TIES_BRIDGE_AND_LABEL_ORDER_REVIEWED','freeze':identity(DOC/'FREEZE.json'),
        'review':'Native unchanged pure S0/F32 at all five positions; no future-input selector signature; exact earliest-time/lowest-candidate ties; primary same-path endpoint bridge; full25/50-action candidate-outcome mapping; all four source-paired settings; no horizon tuning or automatic follow-up.'})
    print(json.dumps({'status':freeze['status'],'freeze':identity(DOC/'FREEZE.json'),'members':len(physical)}))

if __name__=='__main__':main()
