"""Bind completed publications and a required-subset manifest; no numeric analysis."""
import json,re,subprocess
from pathlib import Path
from .common import ROOT,DOC,OLD,identity,write_new

def published(path,commit):
    raw=subprocess.check_output(['git','show',commit+':'+path.relative_to(ROOT).as_posix()],cwd=ROOT,timeout=10)
    if raw!=path.read_bytes():raise ValueError('completed published evidence/source changed '+str(path))
    return identity(path)

def main():
    a=json.loads((DOC/'AUTHORITY.json').read_text());prior=ROOT/'docs/world-model-diagnostic-diag1-saved-v1-20261017'
    write_new(DOC/'ADOPTED-INSTRUCTIONS.txt',Path(a['adopted_instruction_file']).read_bytes())
    anchors={name:published(OLD/name,a['completed_publication']) for name in ('RESULTS-HANDOFF.txt','RESULTS.json','ACCEPTANCE.json','FINAL-SSD-VERIFIED.json','FINAL-CONTRACT-002.json')}
    previous={name:published(prior/name,a['completed_DIAG1_publication']) for name in ('INPUT-MANIFEST.json','FINAL-SSD-VERIFIED.json','RESULTS-HANDOFF.txt','ANALYSIS-PLAN.md')}
    for item in json.loads((DOC/'REUSED-INFRASTRUCTURE.json').read_text()):
        name=item if not item.startswith('reader_') else item[len('reader_'):]
        published(ROOT/'wm_diag1_saved_v1'/name,a['completed_DIAG1_publication'])
    # Targeted existing method records only: accepted scoring and latest follow-up.
    records=['wm_diag0/core.py','wm_diag0_campaign_v4/diagnostic.py','wm_diag0_rc1_grid_v1/worker.py','wm_diag0_rc1_recovery_r1/supervisor.py','wm_diag0_rc1_final_v1/analysis.py','wm_diag1_saved_v1/numerics.py',
        'docs/world-model-diagnostic-diag1-saved-v1-20261017/ANALYSIS-PLAN.md','docs/world-model-diagnostic-rc1-final-close-v1-20261017/RESULTS-HANDOFF.txt']
    hits={}
    for name in records:
        text=(ROOT/name).read_text(encoding='utf8')
        found=re.findall(r'(?im)^.*(?:trajectory.minimum|minimum.predicted.goal|MIN.scor|temporal.scor).*$' ,text)
        if found:hits[name]=found
    if hits:raise ValueError('potential existing equivalent requires review, no rerun: '+repr(hits))
    write_new(DOC/'EXACT-EQUIVALENT-CHECK.json',{'status':'NO_ALREADY_EXECUTED_EXACT_EQUIVALENT_FOUND_IN_TARGETED_ACCEPTED_METHOD_RECORDS',
        'review':'Accepted native S0 is terminal-only; DIAG1 corrections use only terminal features. No trajectory-MIN selector with the same bank, positions, dtype and native reduction is recorded in these current accepted method entries.',
        'records':{n:identity(ROOT/n) for n in records},'broad_literature_or_historical_audit':False,'numeric_saved_data_read':False})
    manifest=json.loads((prior/'INPUT-MANIFEST.json').read_text());parents=[]
    for meta in manifest['parents']:
        m=dict(meta);keep={k:v for k,v in m['required_members'].items() if k in ('SELECTION.json','predicted.npy','goal.npy','costs.npy') or k.startswith(('oracle/','evaluation/'))}
        if m['route']['positions']!=[5,10,15,20,25]:raise ValueError('five accepted positions')
        m['required_members']=keep;m['array_headers']={k:v for k,v in m['array_headers'].items() if k in ('predicted.npy','goal.npy','costs.npy')};parents.append(m)
    manifest.update(study='WM-DIAG2-TIME',parents=parents,accepted_DIAG1_input_manifest=previous['INPUT-MANIFEST.json'],completed_DIAG1_publication=a['completed_DIAG1_publication'],
        required_saved_bytes_streamed_in_one_parent_at_a_time=sum(v['bytes'] for m in parents for v in m['required_members'].values()),realized_numeric_features_required=False,new_numeric_derived_analysis_executed=False)
    write_new(DOC/'INPUT-MANIFEST.json',manifest)
    write_new(DOC/'ACTIVATION.json',{'status':'NEW_FIXED_TEMPORAL_SAVED_DATA_DISCOVERY_ACTIVATED','authority':identity(DOC/'AUTHORITY.json'),'instructions':identity(DOC/'ADOPTED-INSTRUCTIONS.txt'),
        'completed_anchors':anchors,'completed_DIAG1_anchors':previous,'input_manifest':identity(DOC/'INPUT-MANIFEST.json'),'old_monitors_resumed':False,'new_derived_results_computed':False})
    print(json.dumps({'status':'ACTIVATED_FIXED_TEMPORAL_DISCOVERY','parents':len(parents),'input_manifest':identity(DOC/'INPUT-MANIFEST.json'),'required_bytes':manifest['required_saved_bytes_streamed_in_one_parent_at_a_time']}))

if __name__=='__main__':main()
