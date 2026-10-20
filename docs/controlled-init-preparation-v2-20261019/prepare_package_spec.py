"""Build bounded specification JSON/diff from named source and existing metadata.
No native import, dataset values, fit or analysis of research outcomes.
"""
import ast,difflib,hashlib,itertools,json,subprocess
from pathlib import Path
from v2_ops import ROOT,V1,AUDIT,REVIEWED,put as exclusive_put,run,sha,ledger
from source_view import record
PREFIX='docs/controlled-init-preparation-20261019/'
def put(name,value):
    # Exact continuation after saved local-only builder failures: authenticate
    # completed identical partials, never replace them or repeat external work.
    b=value if isinstance(value,bytes) else (json.dumps(value,sort_keys=True,ensure_ascii=False)+'\n').encode()
    p=ROOT/name
    if p.exists():assert p.read_bytes()==b,('existing partial mismatch',name)
    else:exclusive_put(name,value)
def main():
    # Authenticate reviewed baseline by blob IDs, without copying its big GRID.
    # Resume by authenticating the already completed local tree receipt. Do not
    # repeat that operation or reuse its exclusive label after the audit failure.
    prior=json.loads((ROOT/'operations/V2BASELINETREE001.json').read_text())
    b=(ROOT/'operations/V2BASELINETREE001.stdout').read_bytes()
    assert prior['returncode']==0 and sha(b)==prior['stdout_sha256']
    assert prior['argv']==['git','--git-dir='+str(V1/'publication.git'),'ls-tree','-r',REVIEWED,PREFIX]
    entries={line.split('\t')[1][len(PREFIX):]:line.split()[2] for line in b.decode().splitlines()}
    protected=['contracts.py','analysis_design.py','GRID.json','INPUTS.json','PROTOCOL.md','INITIALIZATION-AND-ENDPOINTS.md','RESOURCE-ARITHMETIC.json','READINESS.md']
    identities={}
    for name in protected:
        data=(V1/name).read_bytes();local=data
        oid=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
        if entries[name]!=oid:
            # Explicit lossless TEXT newline bridge, not a semantic relaxation:
            # reviewed JSON has LF; local has one CRLF. Exact normalized bytes
            # must match its reviewed Git object. Original bytes stay untouched.
            assert name in ('GRID.json','INPUTS.json')
            data=local.replace(b'\r\n',b'\n')
            oid=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
            assert entries[name]==oid,(name,'not exactly the reviewed bytes after declared newline-only bridge')
        identities[name]={'reviewed_bytes':len(data),'reviewed_sha256':sha(data),'reviewed_git_blob':oid,'local_bytes':len(local),'local_sha256':sha(local),'local_raw_equals_reviewed':local==data,'explicit_newline_only_bridge':local!=data}
    grid=json.loads((V1/'GRID.json').read_text());inputs=json.loads((V1/'INPUTS.json').read_text())
    put('V2-INPUT-BINDING.json',{'reviewed_parent_commit':REVIEWED,'old_prefix':PREFIX,'baseline_files':identities,'grid_replaced':False,'source_order_sha256':grid['source_order_sha256'],'episode_order_sha256':grid['episode_order_sha256'],'main_episodes':7200,'source_clusters':1200,'proposers_unchanged':inputs['models'],'lewm_unchanged':{t:inputs['tasks'][t]['world_model'] for t in ('pusht','reacher','cube')},'original_score_and_native_predicates':'unchanged; hash-pinned baseline contracts and original JEPA score/topk source','execution_authorized':False})
    specs=[('historical_distribution','analyze_gdp_cem_e11_d3.py','803-881'),('proposal_coordinate_layers','gdp_cem_models.py','549-740'),('native_scaler_fit','evaluate_gdp_cem_e11_d3.py','448-620'),('transition_float32_bridge','acid_alternative/build_transition_cache.py','20-52,95-155,265-305'),('sequence_cache','build_goal_conditioned_action_sequence_cache.py','150-310'),('proposer_training','train_gdp_cem_proposal.py','117-139,319+'),('velocity_training','train_gdp_cem_vp_proposal.py','same fixed P1 action normalizer'),('blocks_6102_6103','train_gdp_cem_e10m_models.py','same fixed P1 action normalizer'),('native_policy','@current:/stable_worldmodel/policy.py','121-181,383-424'),('dataset_loader','/stable_worldmodel/data/dataset.py','119-194'),('cube','@current:/stable_worldmodel/envs/ogbench/cube_env.py','reset,initialize_episode,get_reset_info'),('cube_parent','@current:/ogbench/manipspace/envs/manipspace_env.py','reset,action_space,set_control,pre_step,post_step'),('cube_engine','@current:/ogbench/manipspace/envs/env.py','reset,set_state,model,data'),('reacher','@current:/stable_worldmodel/envs/dmcontrol/reacher.py','compile_model,reset,set_target_qpos,_is_terminated'),('reacher_bridge','@current:/stable_worldmodel/envs/dmcontrol/dmcontrol.py','reset,step,set_state'),('reacher_predicate','@current:/stable_worldmodel/envs/dmcontrol/custom_tasks/reacher.py','native raw qpos predicate'),('dm_control_lifecycle','@current:/dm_control/rl/control.py','constructor,reset,step,reset_context'),('dm_control_physics','@current:/dm_control/mujoco/engine.py','reset,after_reset'),('pusht','@current:/stable_worldmodel/envs/pusht/env.py','fresh native body/controller clock/predicate'),('pusht_fresh_helper','cluster/prometheus/pusht_fresh_initialization.py','entire public helper')]
    sources=[]
    for role,suffix,lines in specs:
        if role=='pusht_fresh_helper':
            p=subprocess.run(['git','--git-dir='+str(AUDIT/'objects.git'),'show','f0cabb92d4b4214f3d423d9d19c77d3083d547da:'+suffix],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=15);assert p.returncode==0
            assert sha(p.stdout)=='798bb6749dd30b9c6a91ac7018422edbefd356f3bb6bc322bd8ca95987506a65'
            r={'path':'git:f0cabb92d4b4214f3d423d9d19c77d3083d547da:'+suffix,'bytes':len(p.stdout),'sha256':sha(p.stdout)}
        else:
            if not suffix.startswith(('@','/')):suffix='/snapshots/gdp-cem-e11-1c52b60488373719/'+suffix
            r,_=record(suffix)
        sources.append({'role':role,'path':r['path'],'bytes':r['bytes'],'sha256':r['sha256'],'source_ranges':lines,'storage':'previously retained named source, not recopied'})
    for name in ('CONTROLLER-SOURCES.json','IMPLEMENTATION-SOURCES.json','STATE-API-SOURCES.json'):
        for r in json.loads((ROOT/name).read_text())['files']:
            sources.append(dict(r,role=name,storage='new bounded source read; byte file included in new delta'))
    put('BINDING-SOURCES.json',{'sources':sources,'historical_runtime_equivalence_proved':False,'source_only_no_native_import_or_execution':True})
    headers=json.loads((ROOT/'DATASET-HEADERS.json').read_text());assert not headers['array_values_read'] and not headers['fitting'] and not headers['errors']
    columns=[]
    for r in headers['records']:
        task=next(t for t in inputs['tasks'] if inputs['tasks'][t]['dataset']['path']==r['path'])
        columns.append(dict(r,task=task,dataset_historical_identity=inputs['tasks'][task]['dataset'],row_order='HDF5 global row 0..N-1, original column coordinate order; no shuffle/sort/partition subset',raw_dtype_conversion='NONE before native fit; Reacher stays float64',nan_rule='drop a whole row iff ANY coordinate in this column is NaN; preserve relative order',infinity_rule='do not drop; StandardScaler finite validation must reject'))
    logical=sum(r['logical_bytes'] for r in columns);assert logical==193870272
    put('SCALER-RECOVERY.json',{
        'schema':'controlled-init-one-disabled-native-scaler-recovery-v2','execution_enabled':False,'entry':'scaler_recovery.py execute always raises','access_granted_now':False,'single_specification':True,
        'exact_columns':columns,'total_full_column_logical_bytes_once':logical,'current_observation':'headers only, no values read','native_recipe':'original HDF5 get_col_data preserves on-disk dtype; remove any-NaN rows per column; StandardScaler().fit(full valid array, sample_weight=None), one full batch, ddof0, with_mean=True, with_std=True, copy=True','no_substitutions':['no training-only/P1 native fit','no partial_fit/chunkwise-fit algorithm','no Reacher float32 cast','no Inf-dropping','no extra column or pixel/metric/outcome access','no retuning or efficacy review'],
        'implementation':{'StandardScaler_source_sha256':'361f058b427be49ff21c7ac10cda03ac59e2768a13b8d71a9f69c27b69558133','incremental_mean_var_source_sha256':'f18ecc695d9b949c83dd27f0e8fd839279da07b2ed273d452edf6b12c0ac041e','current_retained_freeze_numpy':'2.2.6','current_retained_freeze_sklearn':'1.9.0','historical_same_library_identity_proved':False,'must_bind_before_execution':'exact Python/numpy/scipy/sklearn source, binary modules, BLAS, CPU/dtype/endianness and whole current runtime; matching freeze text is not whole runtime proof','constant_features':'retain exact installed _is_constant_feature/_handle_zeros_in_scale behavior; no epsilon substitute','physical_action_inverse':'native dense inverse_transform casts scale_/mean_ to the selected command array dtype, then multiply/add in original order'},
        'coefficient_fields':['mean_','var_','scale_','n_samples_seen_','n_features_in_','with_mean','with_std','copy','feature_order','input_dtype','input_shape','valid_row_count','dropped_nan_row_count','raw_selected_column_sha256','valid_row_mask_sha256','valid_row_order_sha256','coefficient_dtype_shape_and_raw_byte_sha256'],
        'required_identity_checks':['exact named dataset historical SHA/size plus independently trusted current immutable-file/content binding; stat/mtime alone insufficient','if trusted full-file identity unavailable, STOP for separately reviewed whole-file hash scope; do not read pixel/other payloads as a hidden fallback','column header shape/dtype/chunks match this specification','hash original raw selected-column bytes and exact valid-row mask/order during authorized read; retain no raw-column disk copy','retain full numeric coefficient arrays at their original precision and all fit state; do not publish raw rows','repeat fixed fit in an independent fresh CPU process under SAME finite operation, require exact coefficient and transformed/inverse probe bits on fixed artificial probes, not research outcome probes','cache planner stats may be reused ONLY with separately authenticated executed input/dtype/NaN/library mapping and exact numeric comparison; Reacher float32-cache mismatch must not be silently ignored','historical-coefficient identity only if bitwise-equal to an execution-bound historical native coefficient record; otherwise label RECONSTRUCTED_PREPROCESSING and return for interpretation review'],
        'proposer_layer':'18 exact original checkpoint fields remain unchanged and unfitted; no checkpoint tensor deserialization now. Future checkpoint-byte-authenticated extraction is distinct from the native dataset-wide fit.',
        'protected_exposure':{'nonselected_rows':True,'other_or_protected_partition_rows':True,'scope':'all rows of exactly action columns and PushT state/proprio columns, including P1/P2/P3 membership; not just the 1200 selected sources','not_accessed_now':True,'forbidden':['pixels/images','reward/success/outcome columns','new labels/role payloads','model/source/goal selection from these values','any new scientific fit']},
        'proposed_unapproved_cost':{'CPU_only_operations':1,'wall_seconds':3600,'work_seconds':3000,'preservation_seconds':480,'cleanup_seconds':120,'CPUs':4,'RAM_bytes':8*1024**3,'GPU_seconds':0,'read_pass_max':2,'selected_column_logical_read_bytes_max':2*logical,'extra_raw_column_disk_copies':0,'coefficient_evidence_all_logical_copies_reserved_bytes':4*1024**2,'hard_output_limit_each_copy_bytes':1024**2,'copy_count_max':4,'sequential_columns':True,'second_fit_same_loaded_array_or_second_read_within_this_bound':True,'no_automatic_retry':True},
        'stop_after':'return numeric identity/reconstruction decision and protected-exposure audit for review; no research run follows'})
    base=json.loads((V1/'RESOURCE-ARITHMETIC.json').read_text());res=copy_json(base)
    res.update(schema='controlled-init-resource-v2-unapproved',execution_approved=False,gpu_plan_unchanged=True)
    res['job_contracts']['native_scaler_recovery_CPU_UNAPPROVED']={'count':1,'cpu_each':4,'ram_bytes_each':8*1024**3,'wall_seconds_each':3600,'work_seconds_each':3000,'preservation_seconds_each':480,'cleanup_seconds_each':120,'GPU':0}
    res['job_contracts']['complete_runtime_inventory_CPU_UNAPPROVED']={'count':1,'cpu_each':4,'ram_bytes_each':8*1024**3,'wall_seconds_each':1800,'work_seconds_each':1500,'preservation_seconds_each':240,'cleanup_seconds_each':60,'GPU':0,'scope':'no-follow content/member/alias/assets/library inventory of exact current runtime/model/source references, not another archival search; input actual-copy/retention and quota proof still separately required'}
    res['cpu_capacity_seconds_all_allocated_and_local_max']=604800+4*(3600+1800)
    res['wall_seconds_serial_gpu_plus_cpu_max']=78300+3600+1800
    res['GPU_jobs']=81;res['GPU_hours']=20.25;res['additional_proposed_CPU_only_operations']=2
    res['storage']['scaler_coefficients_all_copies_reserved_bytes']=4*1024**2
    res['storage']['runtime_inventory_all_copies_reserved_bytes']=64*1024**2
    res['storage']['remaining_other_run_source_control_within_original_1500000000']=1500000000-68*1024**2
    res['storage']['new_inclusive_bytes_max']=86000000000
    res['storage']['suballocations_not_extra_storage_grant']=True
    res['storage']['scaler_raw_column_disk_copies']=0
    res['storage']['v2_preparation_conservative_all_copy_reservation_bytes']=200000000
    res['storage']['v1_retained_preparation_all_copy_reservation_bytes']=150694922
    res['storage']['combined_preparation_all_copy_reservation_bytes']=350694922
    res['usage_maxima'].update(cube_additional_nonintegrating_canonical_controller_refreshes_max=3000,cube_additional_nonintegrating_IK_iterations_max=60000,canonical_full_engine_resets_after_native_preparation_max=6000,episode_instances_unchanged=9000,native_integration_source_bound_total_max=4701000,native_clock_actual_compiled_proof=False)
    res['source_bound_physics_maxima']={'pusht':{'commands':123000,'integrations_per_command':10,'integrations':1230000,'dt':.01},'reacher':{'commands':123000,'integrations_per_command_max':2,'integrations_max':246000,'dt':.02},'cube':{'commands_including_preparation':129000,'integrations_per_command':25,'integrations':3225000,'dt':.002},'total':4701000,'conditional_on_source_defaults':'actual compiled options/clocks must match; retain old outer 375M safety ceiling, no claim this is measured actual usage','IK_scratch_kinematics_are_not_world_steps':True}
    res['recovery_and_inventory_status']='DISABLED AND UNAPPROVED; finite proposed CPU costs only, no actual fit/content scan/allocation done'
    res['feasibility']='not established: native scaler identity/reconstruction review, full runtime/assets/integration/technical driver proof, all-copy/retention and quota remain gates; no timing guarantee or automatic retries'
    put('RESOURCE-ARITHMETIC.json',res)
    put('SCHEMAS.json',{'schema':'controlled-init-v2-model-free-interface-contract','distribution':{'records':18,'key':['task','block','arm'],'each_calls':800,'call_key':['shard:int 0..7','cycle:int 0..1','lane:int 0..49'],'call_fields':['boundary_fraction:finite [0,1]','call_mean_coordinate_std:finite >=0','candidate_count:int exactly300','finite_proposals:bool true'],'derived':['maximum_call_boundary_fraction <0.25 STRICT','mean_boundary_fraction DESCRIPTIVE ONLY','minimum_call_mean_coordinate_std >0'],'both_arm_gate_is_new':True},'initial':{'external_record_sha256_required':True,'external_trusted_association_required':['task','source_key/eval_index','block','arm','row/model/runtime/source identity','complete numeric/image/history/controller/RNG record','native reset lifecycle and closed logs'],'strict_booleans':['initialization_complete','crashed','terminated','truncated','initial_success','native_success_terminal'],'required':['native_reset_source_sha256','reset_evidence_sha256','simulation_time=0'],'categories':['SUCCESS_TERMINAL_RESET','NONTERMINAL_INITIAL_SUCCESS','NONTERMINAL_INITIAL_NONSUCCESS'],'pair_category_exact_match':True,'empty_valid_only':'SUCCESS_TERMINAL_RESET AND post_action_success false','external_digest_is_not_itself_native_execution_proof':True},'trace':{'max_commands':50,'cycles':2,'commands_per_cycle':25,'no_unexpected_truncation':True,'required_per_command':['exact action','native numeric state','native success/termination/truncation','simulation time','actual internal_steps','Reacher every actual repeat state/native termination/time'],'complete':'success terminal OR50 commands; t0 exception separate','postaction_event_primary':True},'production_binding_status':'disabled; interface schemas do not supply native logger/dispatch/runtime/closure authentication'})
    # Human-readable unified diff, including unchanged-parent references and all
    # newly implemented/source-only interfaces. Generated only after authored docs.
    replacements=['analysis_design.py','PROTOCOL.md','INITIALIZATION-AND-ENDPOINTS.md','READINESS.md','RESOURCE-ARITHMETIC.json']
    additions=['acceptance_v2.py','native_adapters.py','streams_v2.py','baseline.py','scaler_recovery.py','test_v2.py','SCALER-DECISION.md','SCALER-RECOVERY.json','SCHEMAS.json','V2-INPUT-BINDING.json','BINDING-SOURCES.json','HANDOFF.md']
    chunks=[]
    for name in replacements+additions:
        old=(V1/name).read_text().splitlines(keepends=True) if name in replacements else []
        new=(ROOT/name).read_text().splitlines(keepends=True)
        chunks.extend(difflib.unified_diff(old,new,fromfile='reviewed-v1/'+name if old else '/dev/null',tofile='proposed-v2/'+name))
    put('V2-CORRECTIONS.patch',''.join(chunks).encode())
    put('PREPARATION-ACCOUNTING.json',dict(ledger(),future_publication_backup_full_reservation_seconds=700,no_new_allowance=True,all_prior_funding_untouched=True,scientific_execution=False))
    print(json.dumps({'specifications_built':True,'grid_unchanged':True,'sources_bound':len(sources),'selected_column_logical_bytes':logical,'GPU_UNAPPROVED':81,'storage_UNAPPROVED':86000000000,'all_new_copy_reservation':350694922}))
def copy_json(v):return json.loads(json.dumps(v))
if __name__=='__main__':main()
