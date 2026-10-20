"""Build the fixed grid from authenticated recovered identifiers and metadata only."""
import csv,hashlib,io,json,re,statistics
from evidence import CAT,SNAP,raw,data,named,identity,constants
from prepare_ops import ROOT,OLD,save
TASKS=('pusht','reacher','cube'); BLOCKS=(6101,6102,6103); ARMS=('velocity','gaussian')
ORIG={'velocity':'vp_true_select','gaussian':'gaussian_select'}
SPEC=constants('gdp_cem_e11_specs.py')
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def seed(ns,task,base,shard):return int.from_bytes(hashlib.sha256(f'gdp-e11|{ns}|{task}|{base}|{shard}'.encode()).digest()[:8],'little')%(2**63-1)
def main():
    inputs={'schema':'controlled-init-inputs-v1','execution_authorized':False,'recovery_commits':['9a984e572c1b472bb7465fa5dfd7962501c321ae','37527cfd3023bc9972397ae4b403b7de015b724f'],'source_anchor':'f0cabb92d4b4214f3d423d9d19c77d3083d547da','source_snapshot':SNAP,'original_source_manifest':identity(SNAP+'SOURCE-MANIFEST.sha256'),'models':[],'tasks':{},'source_evidence':[]}
    inputs['runtime']={'prefix':'/lustreFS/data/superworld/ckontzias/thesis/envs/hi-lewm-artifact-py311-cu121-swm006','sif':'/lustreFS/data/superworld/ckontzias/thesis/containers/pytorch-2.5.1-cuda12.1-cudnn9-runtime.sif','python':'3.11.10','torch':'2.5.1+cu121','torchvision':'0.20.1+cu121','stable_worldmodel':'0.0.6','stable_pretraining':'0.1.8','transformers':'4.57.6','gpu':'NVIDIA RTX 6000 Ada Generation','host':'gpu09.cluster','historical_runtime_equivalence_proved':False,'binding_status':'observed recovered cluster source, current exact full binding required before execution','local_backup_runtime_substitution_allowed':False,'precision':'original float32 image/proposal path, original checkpoint dtypes, no new autocast/kernel/chunking changes','environment':{'CUBLAS_WORKSPACE_CONFIG':':4096:8','PYTHONHASHSEED':'0','MUJOCO_GL':'egl','PYOPENGL_PLATFORM':'egl','SDL_VIDEODRIVER':'dummy','MPLBACKEND':'Agg','cudnn_benchmark':False,'cudnn_deterministic':True,'torch_deterministic_algorithms':True}}
    inputs['normalizers']={'native':{'status':'COEFFICIENTS_NOT_BOUND','historical_algorithm':'for each cfg.dataset.keys_to_cache except pixels: get_col_data(column), remove rows with any NaN, sklearn StandardScaler.fit; goal aliases share non-action coefficients','scope':'dataset-wide, distinct from training-only proposer statistics','permission_now':'no dataset payload access or fitting','recovery_requires_separate_review':'exact complete datasets, original columns/order/NaN filter/sklearn version; includes non-selected/protected-row exposure and cannot run under this request','execution_blocker':True},'proposer':{'status':'checkpoint-byte identities bound; tensor values not deserialized in preparation','fields':['latent_mean','latent_std','action_mean','action_std','robust_low','robust_high'],'scope':'original training-only saved tensors; no refit','validation':'future strict field/shape/dtype/finiteness/positive-scale checks against authenticated original checkpoint; values recorded numerically'},'image_transform':{'source':identity(SNAP+'evaluate_gdp_cem_e8d_closed_loop.py'),'function':'image_transform','order':['ToImage','ToDtype(float32,scale=True)','Normalize(stable_pretraining ImageNet)','Resize(cfg.eval.img_size)'],'resolved_image_size':224,'imagenet_coefficients_status':'exact installed stats source binding required; do not substitute defaults'}}
    sources=[]; measurements=[]; configs=[]
    for task in TASKS:
        manifest=named('/manifests/gdp-cem-e11-d3/'+task+'/job-297834/d3-untouched.tsv');p=data(named('/manifests/gdp-cem-e11-d3/'+task+'/job-297834/provenance.json'))
        assert sha(raw(manifest))==p['manifest_tsv_sha256'];assert p['count']==400 and p['partition']=='P3' and all(v==0 for v in p['selected_exclusion_intersections'].values())
        rows=list(csv.DictReader(io.StringIO(raw(manifest).decode()),delimiter='\t'))
        assert len(rows)==400
        used=set()
        for ix,r in enumerate(rows):
            r={k:(int(v) if k not in ('selection_hash',) else v) for k,v in r.items()}
            assert r['eval_index']==ix and r['shard_index']==ix//50 and r['dataset_goal_step']==r['start_step']+24 and r['goal_global_row']==r['source_global_row']+24
            assert r['episode_id'] not in used;used.add(r['episode_id'])
            h=sha(f'gdp-e11-d3\0{task}\0{2026081709}\0{r["episode_id"]}\0{r["start_step"]}'.encode());assert h==r['selection_hash']
            sources.append(dict(r,task=task,source_key=f'{task}:{ix:03}',row_sha256=sha(canonical(r))))
        role={'selected_identifiers_authenticated':True,'original_role':'P3','current_role':'exposed follow-up sources, not untouched','protected_payloads_read':False,'provenance':identity(named('/manifests/gdp-cem-e11-d3/'+task+'/job-297834/provenance.json')),'partition_manifest':{'path':p['partition_manifest'],'sha256':p['partition_manifest_sha256']},'role_check':'authenticated original identifier-only P3 provenance and exact selected rows; independent current partition join pending named partition metadata binding','selected_exclusion_intersections':p['selected_exclusion_intersections']}
        inputs['tasks'][task]={'manifest':identity(manifest),'ordered_rows_sha256':sha(canonical(rows)),'role':role,'dataset':{'path':p['dataset'],'sha256':p['dataset_sha256'],'historical_bytes':p['dataset_file_identity']['size']}}
        for bi,block in enumerate(BLOCKS):
            for arm in ARMS:
                summaries=[p for p in CAT if re.search('/gdp-cem-e11-d3/closed-loop/'+task+'/'+ORIG[arm]+'/model-seed-'+str(block)+r'/shard-[0-7]-.*summary.json$',p)]
                assert len(summaries)==8,(task,block,arm,len(summaries))
                observed=[]
                for sp in sorted(summaries):
                    s=data(sp);pr=s['proposal'];r=s['runtime']; assert r['hostname']=='gpu09.cluster' and r['gpu']=='NVIDIA RTX 6000 Ada Generation'
                    condition='vp_true' if arm=='velocity' else 'gaussian_true';expected=SPEC['PROPOSAL_ARTIFACT_SHA256'][task][condition][bi]
                    assert (pr['summary_sha256'],pr['checkpoint_sha256'])==tuple(expected)
                    assert sha(raw(pr['summary']))==pr['summary_sha256']
                    observed.append((pr['checkpoint'],pr['checkpoint_sha256'],pr['summary'],pr['summary_sha256']))
                    cp=sp.rsplit('/',1)[0]+'/resolved-config.json';c=data(cp);configs.append(identity(cp))
                    assert c['horizon']==5 and c['receding_horizon']==5 and c['action_block']==5 and c['cem_steps']==1 and c['cem_samples']==300 and c['eval_budget']==50
                    measurements.append({'task':task,'block':block,'arm':arm,'shard':c['shard'],'record':identity(sp),'raw_job_id':r['slurm_job_id'],'elapsed_50_start_evaluation_seconds':s['elapsed_seconds'],'proposal_seconds':s.get('proposal_seconds'),'planning_decisions':s['planning_decisions'],'cost_calls':s['lewm_cost_calls'],'candidate_trajectories':s['candidate_evaluations'],'cuda_peak_allocated_bytes':r.get('peak_cuda_memory_allocated_bytes'),'world_config':c['world']})
                    inputs['tasks'][task]['world_model']={'path':s['world_model_checkpoint'],'sha256':s['world_model_checkpoint_sha256']}
                assert len(set(observed))==1
                ck,h,sm,hs=observed[0]
                inputs['models'].append({'id':f'{task}/{block}/{arm}','task':task,'block':block,'arm':arm,'checkpoint_path':ck,'checkpoint_sha256':h,'summary':identity(sm),'parameter_count':pr['parameter_count'],'normalizer_fields':inputs['normalizers']['proposer']['fields']})
    for suffix in ('evaluate_gdp_cem_e11_d3.py','gdp_cem_e11_specs.py','gdp_cem_models.py','evaluate_gdp_cem_e8d_closed_loop.py','create_gdp_cem_e11_d3_manifest.py','ACID-ALTERNATIVE-E11-PURE-VELOCITY-UNTOUCHED-D3-PROTOCOL-2026-08-17.md','run_gdp_cem_e11_evaluate.slurm'):
        inputs['source_evidence'].append(identity(SNAP+suffix))
    for suffix in ('/stable_worldmodel/world.py','/stable_worldmodel/wrapper.py','/stable_worldmodel/policy.py','/stable_worldmodel/envs/pusht/env.py','/stable_worldmodel/envs/dmcontrol/reacher.py','/stable_worldmodel/envs/dmcontrol/custom_tasks/reacher.py','/stable_worldmodel/envs/dmcontrol/dmcontrol.py','/stable_worldmodel/envs/ogbench/cube_env.py','/third_party/lewm/jepa.py'):
        inputs['source_evidence'].append(identity(named(suffix)))
    jobs=[];episodes=[]
    for ti,task in enumerate(TASKS):
        for bi,block in enumerate(BLOCKS):
            for shard in range(8):
                jid=len(jobs);order=list(ARMS if (ti+bi+shard)%2==0 else reversed(ARMS))
                jobs.append({'job_index':jid,'task':task,'block':block,'shard':shard,'arm_order':order,'source_indices':list(range(50*shard,50*(shard+1))),'planner_seed':seed('planner',task,8301+bi,shard),'proposal_seeds':{'velocity':seed('velocity',task,9101+bi,shard),'gaussian':seed('gaussian',task,9201+bi,shard)},'output_namespace':f'controlled-init-v1/{task}/{block}/shard-{shard}','execution_enabled':False})
                for arm in order:
                    for lane in range(50):
                        ix=50*shard+lane;src=next(r for r in sources if r['task']==task and r['eval_index']==ix)
                        # Identifiers only. Common environment streams do not depend on arm or model construction.
                        envseed=int.from_bytes(hashlib.sha256(f'controlled-init-env-v1|{task}|{block}|{ix}'.encode()).digest()[:4],'little')
                        episodes.append({'episode_index':len(episodes),'job_index':jid,'task':task,'block':block,'arm':arm,'lane':lane,'source_key':src['source_key'],'eval_index':ix,'row_sha256':src['row_sha256'],'environment_seed':envseed,'model_id':f'{task}/{block}/{arm}'})
    assert len(episodes)==7200 and len(jobs)==72 and len(sources)==1200 and len(inputs['models'])==18
    grid={'schema':'controlled-init-grid-v1','execution_enabled':False,'ordered_sources':sources,'ordered_jobs':jobs,'ordered_episodes':episodes,'source_cluster_count':1200,'episode_count':7200,'source_order_sha256':sha(canonical(sources)),'episode_order_sha256':sha(canonical(episodes)),'technical_checks':{'separate_jobs':9,'layout':'one task/block job on original shard 0, four fresh 50-lane arm blocks in A,B,B,A order; same original per-arm seeds restored for repeats','extra_episode_instances':1800,'main_outcome_episodes':0,'commands_per_instance_max':5,'proposal_decisions_per_instance_max':1,'common_actions':'five zero vectors in native primitive action units, identical across arms; clip not allowed; bounds must contain zero','sources':'each task original eval_index 0..49; not new source clusters','main_included_checks':'first pre-action gate on every actual episode; no extra proposal or simulator call for logging'}}
    save('INPUTS.json',inputs);save('GRID.json',grid)
    taskscenarios={}
    for task in TASKS:
        subset=[r for r in measurements if r['task']==task];pairs=[]
        for block in BLOCKS:
            for shard in range(8):pairs.append(sum(r['elapsed_50_start_evaluation_seconds'] for r in subset if r['block']==block and r['shard']==shard))
        taskscenarios[task]={'paired_100_episode_job_observed_min':min(pairs),'median':statistics.median(pairs),'max':max(pairs),'sum_24_pairs':sum(pairs),'setup_included':False,'initialization_evidence_overhead_measured':False,'historical_dataset_bytes':inputs['tasks'][task]['dataset']['historical_bytes']}
    save('COST-INPUTS.json',{'measurements':measurements,'scenarios':taskscenarios,'two_arm_only':True,'outcomes_used':False,'configuration_identities':configs,'timing_boundary':'time.time around evaluate_from_dataset plus trailing CUDA sync; model/env creation and native scaler fitting excluded; 50-start shard throughput, not single-episode latency'})
    print(json.dumps({'models':18,'sources':1200,'episodes':7200,'jobs':72,'source_order_sha256':grid['source_order_sha256'],'timing_scenarios':taskscenarios},sort_keys=True))
if __name__=='__main__':main()
