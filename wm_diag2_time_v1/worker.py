"""Exactly one streamed saved-data pass for the fixed temporal scoring test."""
import json,os,sys,time,traceback
from pathlib import Path
import numpy as np
from .common import identity,json_bound,write_new,check_time,SETTINGS
from .reused import array,clock_summary
from .numerics import select,bridge,paired,TIMES,RULES
from wm_diag0.core import array_id

ROLES=RULES+('P0','O0','native')
PHASES=('prefix_success','tail_success','failure')

def process_parent(meta,baseline,output,end):
    check_time(end);root=Path(meta['output']);parent=Path(meta['parent_path']);required=meta['required_members']
    ctl=json_bound(parent/'controls/ACCEPTED.json',meta['accepted_control']);result=json_bound(parent/'controls/RESULT.json',meta['accepted_result'])
    if ctl.get('accepted') is not True or ctl['output_seal']!=meta['output_seal'] or result['status']!='ACCEPTED':raise ValueError('same accepted supplier chain')
    members=json_bound(root/'MEMBERS.json',meta['output_seal'])
    if any(members.get(k)!=v for k,v in required.items()):raise ValueError('required subset accepted seals')
    selected=json_bound(root/'SELECTION.json',required['SELECTION.json']);external=json_bound(parent/'controls/SELECTION-EXTERNAL.json',meta['external_selection'])
    if external['seal']!=required['SELECTION.json'] or any(selected[k]!=meta[k] for k in ('candidate_ids','route','source_id','readout_id')):raise ValueError('exact source, representation, goal, action bank and selection identity')
    if meta['route']['positions']!=list(TIMES) or meta['route']['native_score_id']!=('terminal_sum' if meta['backbone']=='lewm' else 'terminal_mse'):raise ValueError('accepted temporal positions/reduction')
    if meta['backbone']=='dinowm_noprop' and meta['active_head']['role']!='RC1_pointwise_DINO':raise ValueError('no superseded DINO representation')
    arrays={name:array(root/name,required[name],header) for name,header in meta['array_headers'].items()}
    if set(arrays)!=set(('predicted.npy','goal.npy','costs.npy')) or array_id(arrays['goal.npy'])!=selected['selection']['goal_id']:raise ValueError('only required saved arrays and own goal')
    choices=selected['selection']['choices'];temporal=select(arrays['predicted.npy'],arrays['goal.npy'],meta['route']['native_score_id']);comparison=bridge(temporal,arrays['costs.npy'],choices)
    seal={'root_id':meta['root_id'],'backbone':meta['backbone'],'candidate_ids':meta['candidate_ids'],'source_id':meta['source_id'],'accepted_output_seal':meta['output_seal'],
        'temporal':temporal,'historical_indices':{'P0':choices[0],'O0':choices[2],'native':meta['native_index']},'evaluation_labels_opened_before_seal':False}
    sealed=write_new(output/'controls'/('SELECTORS-'+str(meta['setting'])+'-'+str(meta['root_index']).zfill(2)+'.json'),seal,limit=35000)
    candidates=[]
    for i in range(meta['candidate_count']):
        check_time(end);name='oracle/'+str(i)+'/PREFIX.json';pre=json_bound(root/name,required[name],500000);prefix=clock_summary(pre,True);draws=[]
        for draw in (0,1):
            name='evaluation/'+str(i)+'-'+str(draw)+'/BRANCH.json';record=json_bound(root/name,required[name],500000);clocks=clock_summary(record)
            upto=min(25,record['elapsed'])
            if record['events'][:upto+1]!=pre['events'][:upto+1] or record['draw_seed']!=selected['evaluation_draws'][draw]:raise ValueError('accepted same complete candidate prefix and recorded draw')
            clocks.update(success_strictly_before25=bool(clocks['success'] and clocks['success_clock']<25),success_exactly_at25=bool(clocks['success'] and clocks['success_clock']==25))
            draws.append(clocks)
        candidate_min_time=temporal['candidate_earliest_MIN_time'][i]
        candidates.append({'index':i,'candidate_id':meta['candidate_ids'][i],'predicted_S0_at_five_times':temporal['costs_by_candidate_time'][i],
            'earliest_MIN_time':candidate_min_time,'oracle_prefix':prefix,'oracle_feature_absorbed_at_candidate_MIN_time':candidate_min_time in prefix['absorbed_sampling_positions'],
            'evaluation_draws':draws,'two_outcomes':[int(x['success']) for x in draws],'mean_success':sum(int(x['success']) for x in draws)/2,
            'complete_action_chunk_length':25,'full_outcome_budget':50,'chunk_truncated_or_early_replan_by_new_selector':False})
    indices=dict(temporal['indices'],P0=int(choices[0]),O0=int(choices[2]),native=meta['native_index']);outcomes={}
    old=baseline['settings'][meta['task']+'|'+meta['backbone']];ri=meta['root_index']
    if old['parent_ids'][ri]!=meta['root_id'] or old['candidate_counts'][ri]!=meta['candidate_count'] or old['selected_indices'][ri]!=choices:raise ValueError('same complete original cohort/candidate choices')
    for cell,index in enumerate(choices):
        if old['source_cells'][ri][cell]!=candidates[index]['mean_success']:raise ValueError('accepted original outcomes immutable')
    for name,index in indices.items():
        c=candidates[index];outcomes[name]={'index':index,'candidate_id':c['candidate_id'],'mean':c['mean_success'],'two_outcomes':c['two_outcomes'],
            'draw_phases':[x['phase'] for x in c['evaluation_draws']],'prefix_success_mean':sum(x['phase']=='prefix_success' for x in c['evaluation_draws'])/2,
            'tail_success_mean':sum(x['phase']=='tail_success' for x in c['evaluation_draws'])/2,'candidate_MIN_time':c['earliest_MIN_time'],
            'oracle_terminal_post_stop_absorbed':c['oracle_prefix']['terminal_feature_post_stop_absorbed'],'oracle_feature_absorbed_at_candidate_MIN_time':c['oracle_feature_absorbed_at_candidate_MIN_time'],
            'actual_success_strictly_before25_by_draw':[x['success_strictly_before25'] for x in c['evaluation_draws']]}
    if old['native_parent'][ri]!=outcomes['native']['mean']:raise ValueError('recorded native-return identity/outcomes')
    comparison.update(F25_minus_historical_P0_outcome=outcomes['F25']['mean']-outcomes['P0']['mean'],F25_two_outcomes=outcomes['F25']['two_outcomes'],historical_P0_two_outcomes=outcomes['P0']['two_outcomes'])
    return {**{k:meta[k] for k in ('setting','task','backbone','root_index','root_id','candidate_count','candidate_ids','native_index','source_id','source_seal','route','readout_id','active_head','parent_path','output_seal')},
        'new_selector_seal_before_outcome_join':sealed,'selection':temporal,'numerical_bridge':comparison,'outcomes':outcomes,'candidates':candidates,
        'parent_MIN_minus_F25':outcomes['MIN']['mean']-outcomes['F25']['mean'],'parent_MIN_minus_P0':outcomes['MIN']['mean']-outcomes['P0']['mean']}

def effect(group,role,control):
    d=[r['outcomes'][role]['mean']-r['outcomes'][control]['mean'] for r in group]
    return {'difference':float(np.mean(d)),'gains':sum(x>0 for x in d),'losses':sum(x<0 for x in d),'ties':sum(x==0 for x in d)}

def aggregate(rows,baseline):
    intervals,resample_ids=paired(rows);settings={}
    for task,backbone in SETTINGS:
        key=task+'|'+backbone;group=[r for r in rows if r['task']==task and r['backbone']==backbone];old=baseline['settings'][key];selectors={}
        for role in ROLES:
            phases={phase:sum(r['outcomes'][role]['draw_phases'].count(phase) for r in group) for phase in PHASES}
            transitions={}
            for base in ('F25','P0'):
                change={}
                for r in group:
                    for x,y in zip(r['outcomes'][base]['draw_phases'],r['outcomes'][role]['draw_phases']):change[x+' -> '+y]=change.get(x+' -> '+y,0)+1
                transitions[base]=change
            selectors[role]={'mean_success':float(np.mean([r['outcomes'][role]['mean'] for r in group])),
                'vs_F25':effect(group,role,'F25'),'vs_P0':effect(group,role,'P0'),
                'choice_agreement':{base:sum(r['outcomes'][role]['index']==r['outcomes'][base]['index'] for r in group)/32 for base in ('P0','O0','native')},
                'recorded_draw_phase_counts_not_independent_n':phases,'transitions_from_baseline':transitions,
                'selected_candidate_MIN_time_distribution':{str(t):sum(r['outcomes'][role]['candidate_MIN_time']==t for r in group) for t in TIMES},
                'selected_oracle_terminal_post_stop_absorbed_parents':sum(r['outcomes'][role]['oracle_terminal_post_stop_absorbed'] for r in group),
                'selected_oracle_absorbed_at_candidate_MIN_time_parents':sum(r['outcomes'][role]['oracle_feature_absorbed_at_candidate_MIN_time'] for r in group),
                'actual_success_strictly_before25_draws':sum(sum(r['outcomes'][role]['actual_success_strictly_before25_by_draw']) for r in group)}
        settings[key]={'parents':32,'selectors':selectors,'MIN_comparisons':intervals[key],
            'original_copied_not_reestimated':{'P0':old['cells']['P0'],'O0':old['cells']['O0'],'P0_ci95':old['cell_ci95']['P0'],'O0_ci95':old['cell_ci95']['O0'],'O0_minus_P0':old['contrasts']['O0-P0'],'native_reference':old['native_reference']},
            'numerical_bridge':{'changed_F25_vs_P0_choices':sum(r['numerical_bridge']['choice_changed'] for r in group),'max_absolute_candidate_cost_difference':max(r['numerical_bridge']['max_absolute_cost_difference'] for r in group),
                'F25_minus_P0':effect(group,'F25','P0'),'parents_with_endpoint_min_ties':sum(len(r['numerical_bridge']['F25_tied_min_candidate_indices'])>1 for r in group),
                'parents_with_historical_min_ties':sum(len(r['numerical_bridge']['historical_tied_min_candidate_indices'])>1 for r in group)}}
    return settings,resample_ids

def main():
    import resource
    began=time.monotonic();source=Path(sys.argv[1]);freeze_id=json.loads(sys.argv[2]);output=Path(sys.argv[3]);end=float(sys.argv[4]);current=None
    try:
        freeze=json_bound(source/'FREEZE.json',freeze_id)
        if any(os.environ.get(k) for k in ('CUDA_VISIBLE_DEVICES','SLURM_JOB_GPUS','SLURM_STEP_GPUS')) or not 0<len(os.sched_getaffinity(0))<=4:raise PermissionError('CPU-only actual process placement')
        for name,want in freeze['members'].items():
            if identity(source/name)!=want:raise ValueError('frozen temporal source/spec/input changed '+name)
        manifest=json_bound(source/'INPUT-MANIFEST.json',freeze['members']['INPUT-MANIFEST.json']);baseline=json_bound(manifest['completed_results']['path'],manifest['completed_results']['identity']);accepted=json_bound(manifest['completed_acceptance']['path'],manifest['completed_acceptance']['identity'])
        if len(manifest['parents'])!=128 or len(accepted['parent_output_seals'])!=128:raise ValueError('complete128 accepted mapping')
        output.mkdir(exist_ok=False);(output/'controls').mkdir();rows=[]
        for meta in manifest['parents']:
            current={k:meta[k] for k in ('task','backbone','root_index')};check_time(end)
            if accepted['parent_output_seals'][meta['root_id']+'|'+meta['backbone']]!=meta['output_seal']:raise ValueError('same original accepted supplier map')
            rows.append(process_parent(meta,baseline,output,end))
        settings,resamples=aggregate(rows,baseline)
        if any(x.split('.')[0] in ('torch','mujoco','dm_control','pymunk','PIL','timm','h5py') for x in sys.modules):raise PermissionError('no model/physics/image imports')
        result={'study':'WM-DIAG2-TIME','status':'ONE_COMPLETE_FIXED_TEMPORAL_SAVED_DATA_PASS','freeze':freeze_id,'input_manifest':freeze['members']['INPUT-MANIFEST.json'],
            'settings':settings,'parents':rows,'all_physical_source_parents':64,'all_task_backbone_parent_evaluations':128,'new_bootstrap_seed':2026101702,'new_bootstrap_resamples':10000,'task_paired_resample_ids':resamples,
            'primary_comparison':'MIN-F25','sole_proposed_rule':'MIN','fixed_time_controls':list(TIMES),'old_estimator_or_intervals_rerun':False,
            'new_model_training_inference_encoding_physics_GPU_calls':0,'discovery_outcome_informed_not_confirmation':True,'original_publication':manifest['completed_publication'],'previous_DIAG1_publication':manifest['completed_DIAG1_publication'],
            'original_25_action_chunk_and_50_action_budget_unchanged':True,'no_full_planner_or_CEM_deployment_claim':True,'no_future_pipeline_launched':True}
        write_new(output/'DERIVED-RESULTS.json',result,limit=30000000);used=resource.getrusage(resource.RUSAGE_SELF)
        receipt={'status':'ONE_CPU_ONLY_SAVED_DATA_PASS_COMPLETED','elapsed_wall_seconds':time.monotonic()-began,'CPU_seconds':used.ru_utime+used.ru_stime,'peak_RSS_bytes':used.ru_maxrss*1024,
            'CPU_affinity':sorted(os.sched_getaffinity(0)),'NumPy':np.__version__,'python':sys.version,'thread_environment':{k:os.environ.get(k) for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS')},
            'rows':128,'only_required_saved_bytes_authenticated':manifest['required_saved_bytes_streamed_in_one_parent_at_a_time'],'no_model_or_simulator_modules_imported':True,'source':identity(__file__),'freeze':freeze_id,
            'new_derived_result':identity(output/'DERIVED-RESULTS.json'),'no_latent_banks_persisted':True,'realized_feature_arrays_read':False}
        write_new(output/'RESOURCE.json',receipt);members={p.relative_to(output).as_posix():identity(p) for p in output.rglob('*') if p.is_file()}
        if sum(v['bytes'] for v in members.values())>30000000:raise ValueError('compact output pre-write limits')
        write_new(output/'MEMBERS.json',members);check_time(end);print(json.dumps({'status':receipt['status'],'rows':128,'output_seal':identity(output/'MEMBERS.json')}))
    except BaseException as e:
        write_new(output.parent/'SAVED-DATA-STOP.json',{'status':'STOP_NO_AUTOMATIC_RETRY','parent':current,'error':repr(e),'traceback':traceback.format_exc()[-16000:]});raise

if __name__=='__main__':main()
