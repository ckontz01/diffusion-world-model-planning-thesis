"""Fixed technical/main writer role, invoked only by the frozen owned job.

No dispatcher, fitting, dataset-wide read, warmup, efficacy summary or retry.
Technical: original first plans are captured but NEVER physically delivered.
"""
import copy,gc,hashlib,json,os,resource,sys,time,traceback
from pathlib import Path
import numpy as np
from sealed_records import need,sha,write,read
from native_models import Templates,Lane,pinned,source_module
from native_initialization import Native,public_snapshot
from selected_inputs import load
from runtime_gate import verify as runtime_verify

def rngs(native):
 result={};seen=set()
 def visit(name,object,depth=0):
  if id(object) in seen or depth>6:return
  seen.add(id(object))
  for key,value in vars(object).items():
   if isinstance(value,np.random.Generator):result[name+'.'+key]=copy.deepcopy(value.bit_generator.state)
   elif isinstance(value,np.random.RandomState):result[name+'.'+key]=value.get_state()
  for key in ('variation_space','action_space','canonical_box','task'):
   # Avoid properties that lazily create a new RNG. Only already owned objects.
   value=vars(object).get(key)
   if value is not None and hasattr(value,'__dict__'):visit(name+'.'+key,value,depth+1)
  value=vars(object).get('spaces')
  if isinstance(value,dict):
   for key,child in sorted(value.items()):visit(name+'.spaces.'+key,child,depth+1)
 visit('native',native)
 if hasattr(native,'dmc_env'):visit('task',native.dmc_env.task)
 return result

def numeric(native):
 if native.task=='pusht':return dict(state=np.array(native.raw_initial_obs['state']),proprio=np.array(native.raw_initial_obs['proprio']))
 data=native.native.dmc_env.physics.data if native.task=='reacher' else native.native.data
 result=dict(qpos=np.array(data.qpos),qvel=np.array(data.qvel))
 if native.task=='cube':
  info=native.native.compute_ob_info()
  result.update(privileged_block_0_pos=np.array(info['privileged/block_0_pos']),privileged_block_0_quat=np.array(info['privileged/block_0_quat']))
 return result

def main(request,ordinal):
 import torch
 start=time.monotonic();need(start<request['work_deadline']-10,'owned job remaining work')
 task=request['task'];job=request['job'];technical=request['kind']=='technical';arm=request['arm_order'][ordinal]
 need(np.__version__=='2.2.6' and torch.__version__=='2.5.1+cu121' and sys.version_info[:3]==(3,11,10),'actual pinned numerical/model runtime')
 need(torch.cuda.is_available() and torch.cuda.device_count()==1 and torch.cuda.get_device_name(0)=='NVIDIA RTX 6000 Ada Generation','exact single allocated native GPU')
 torch.set_num_threads(8);torch.manual_seed(job['planner_seed']);np.random.seed(job['planner_seed']%(2**32));torch.cuda.manual_seed_all(job['planner_seed'])
 torch.backends.cudnn.benchmark=False;torch.backends.cudnn.deterministic=True;torch.use_deterministic_algorithms(True)
 before_loaded=runtime_verify(request['runtime_binding'],request['own_sources'],request['work_deadline']-10,store=request['runtime_evidence_root'],ordinal=ordinal,phase='before_decode')
 request=dict(request)
 predicates=source_module('original_contracts',request['contracts_source']['path'],request['contracts_source']['sha256'])
 file,_=pinned(request['coefficient_reference']['path'],request['coefficient_reference']['sha256'],262144)
 with file:coefficient_evidence=json.load(file)
 need(coefficient_evidence['status']=='RECONSTRUCTED_PREPROCESSING_INDEPENDENT_REPEAT_VERIFIED','accepted native coefficient artifact')
 request['coefficients']=coefficient_evidence['roles']['producer']['coefficients']
 episodes=[row for row in request['episodes'] if row['arm']==arm]
 reference=request['inputs']['tasks'][task]['dataset'];reference=dict(reference,bytes=reference['historical_bytes'])
 selected,exposure=load(task,request['sources'],episodes,reference,request['content_proof']['verified'][task])
 templates=Templates(request,arm)
 helper=source_module('fresh_helper',request['fresh_helper']['path'],request['fresh_helper']['sha256'])
 generator=templates.prepare_stream(job)
 if technical and ordinal>=2:
  # Restore the whole original initial state at the repeated BLOCK boundary,
  # never per source. The first block's independently closed state is reused.
  prior=request['prior_initial_rng'];state=np.array(prior,dtype=np.uint8)
  generator.set_state(torch.from_numpy(state))
 lanes=[];manifests=[]
 try:
  for lane,selected_record in enumerate(selected):
   need(time.monotonic()<request['work_deadline']-8,'fixed writer work deadline')
   before=generator.get_state().cpu().numpy().copy();native=Native(task,selected_record,helper,request['temporary_root'])
   after=generator.get_state().cpu().numpy().copy();need(np.array_equal(before,after),'no proposal draw during native constructor/reset/render')
   # Public target readback, not just a logger's declaration.
   if task=='pusht':target=np.asarray(native.native.goal_state);wanted=selected_record['goal']['state']
   elif task=='reacher':target=np.asarray(native.native.dmc_env.task.target_qpos);wanted=selected_record['goal']['qpos']
   else:
    index=native.native._cube_target_mocap_ids[0]
    target=np.r_[native.native.data.mocap_pos[index],native.native.data.mocap_quat[index]]
    wanted=np.r_[selected_record['goal']['privileged_block_0_pos'],selected_record['goal']['privileged_block_0_quat']]
   need(np.array_equal(target,wanted),'native target readback, no substituted goal')
   owner=Lane(templates,native,generator,job)
   if lane==0:before_first_forward=runtime_verify(request['runtime_binding'],request['own_sources'],request['work_deadline']-10,store=request['runtime_evidence_root'],ordinal=ordinal,phase='before_first_forward')
   initial_success=bool(predicates.native_success(task,native.initial_endpoint,native.goal_state))
   terminal=native.reset_lifecycle['terminated']
   need(type(terminal) is bool and (not terminal or initial_success),'authentic initial terminal lifecycle')
   initial=dict(initialization_complete=True,crashed=False,terminated=terminal,truncated=False,initial_success=initial_success,
    native_success_terminal=terminal,simulation_time=native.clock,native_reset_source_sha256=request['adapter_sha256'],
    reset_evidence_sha256=sha(json.dumps(native.reset_lifecycle,sort_keys=True).encode()))
   value=dict(task=task,block=request['block'],arm=arm,lane=lane,source_key=selected_record['source']['source_key'],
    environment_seed=selected_record['environment_seed'],model_sha256=templates.model_ref['checkpoint_sha256'],
    runtime_binding_sha256=request['runtime_binding_sha256'],source_bundle_sha256=request['source_bundle_sha256'],
    source=selected_record['source'],initial=initial,initial_endpoint=native.initial_endpoint,goal_endpoint=native.goal_state,
    initialization_precision=native.precision_report,actual_numeric=numeric(native),goal_numeric={k:v for k,v in selected_record['goal'].items() if k!='pixels'},
    raw_current=np.array(native.initial_info['pixels'][0,0]),raw_goal=np.array(selected_record['goal']['pixels']),
    default_integration=native.default_state,assigned_integration=native.assigned,environment_rng=rngs(native.native),
    proposal_rng_before_environment=before,proposal_rng_after_environment=after,
    canonical_physics_steps=0,preparation_integrations=native.initial_integrations,canonical_controller_refreshes=native.canonical_refresh_calls,history_length=1,initial_buffer_length=0,initial_policy_calls=0,
    trace=[],post_action_success=False,reset_lifecycle=native.reset_lifecycle,auxiliary_goal_audit=native.auxiliary_target)
   info=native.initial_info
   first=owner.plan(info,0,padding=terminal)
   if technical:
    zero=np.zeros(native.native.action_space.shape,dtype=native.native.action_space.dtype)
    need(native.native.action_space.contains(zero),'prespecified zero common command must be legal without clipping')
    for step in range(1,6):
     if terminal:break
     info,row=native.step(zero,step);value['trace'].append(row);terminal=row['terminated']
    value.update(calls=owner.calls,processed_images=owner.initial_images,render_calls=native.render_calls,
     closure_integration=public_snapshot(task,native.native),post_action_success=any(row['native_success'] for row in value['trace']))
    manifest=write(Path(request['output'])/f'block-{ordinal}-lane-{lane:02}.zip',value);manifests.append(manifest)
    owner.close();native.close();del owner,native,value;gc.collect()
   else:
    if not terminal:
     for step in range(1,26):
      action=first if step==1 else owner.action(info)
      info,row=native.step(action,step);value['trace'].append(row)
      if row['terminated']:terminal=True;break
    lanes.append(dict(owner=owner,native=native,value=value,info=info,terminal=terminal))
  if not technical:
   for lane,item in enumerate(lanes):
    need(time.monotonic()<request['work_deadline']-8,'fixed dense second cycle')
    owner=item['owner'];native=item['native'];value=item['value'];info=item['info'];terminal=item['terminal']
    first=owner.plan(info,1,padding=terminal)
    if not terminal:
     for step in range(26,51):
      action=first if step==26 else owner.action(info)
      info,row=native.step(action,step);value['trace'].append(row)
      if row['terminated']:break
    value.update(calls=owner.calls,processed_images=owner.initial_images,render_calls=native.render_calls,
     closure_integration=public_snapshot(task,native.native),post_action_success=any(row['native_success'] for row in value['trace']))
    manifest=write(Path(request['output'])/f'block-{ordinal}-lane-{lane:02}.zip',value);manifests.append(manifest)
    owner.close();native.close();item['closed']=True
  need(len(manifests)==50,'all original slots retained including terminal resets')
  closure_loaded=runtime_verify(request['runtime_binding'],request['own_sources'],request['work_deadline']-5,store=request['runtime_evidence_root'],ordinal=ordinal,phase='at_closure')
  control=dict(ordinal=ordinal,arm=arm,records=manifests,exposure=exposure,elapsed=time.monotonic()-start,
   runtime_before_decode=before_loaded,runtime_before_first_forward=before_first_forward,runtime_at_closure=closure_loaded,
   CPU_seconds=time.process_time(),peak_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
   first_generator_initial=read(Path(request['output'])/manifests[0]['path'],manifests[0])['calls'][0]['proposal_rng_before'].tolist(),
   actual_GPU=torch.cuda.get_device_name(0),no_neural_training_or_warmup=True)
  raw=(json.dumps(control,sort_keys=True,allow_nan=False)+'\n').encode();need(len(raw)<=350000,'compact complete block manifest BEFORE write')
  with open(Path(request['output'])/f'block-{ordinal}.json','xb') as file:file.write(raw);file.flush();os.fsync(file.fileno())
 finally:
  for item in lanes:
   if not item.get('closed'):item['owner'].close();item['native'].close()

if __name__=='__main__':raise PermissionError('owned frozen entry only; not a dispatcher')
