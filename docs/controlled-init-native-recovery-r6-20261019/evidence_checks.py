"""Independent model-free native evidence checks. No Torch/simulator imports."""
import math
import numpy as np
from sealed_records import need,sha
from precision_binding import validate_state

COUNTS=dict(image_encoder=4,predictor=5,action_encoder=6,cost=1)

def same(a,b,exact=True):
 if isinstance(a,np.ndarray) or isinstance(b,np.ndarray):
  a=np.asarray(a);b=np.asarray(b)
  need(a.dtype==b.dtype and a.shape==b.shape,'repeat dtype/shape')
  if exact or a.dtype.kind not in 'f':need(a.tobytes()==b.tobytes(),'exact repeated bytes')
  else:need(bool(np.allclose(a,b,rtol=0,atol=1e-10 if a.dtype.itemsize==8 else 1e-6,equal_nan=False)),'fixed same-runtime numeric repeat tolerance')
 elif isinstance(a,dict):
  need(type(b) is dict and set(a)==set(b),'repeat complete keys')
  for key in a:same(a[key],b[key],exact)
 elif isinstance(a,list):
  need(type(b) is list and len(a)==len(b),'repeat complete sequence')
  for x,y in zip(a,b):same(x,y,exact)
 elif type(a) is float and not exact:
  need(type(b) is float and math.isclose(a,b,rel_tol=0,abs_tol=1e-10),'fixed float64 scalar tolerance')
 else:need(type(a) is type(b) and a==b,'exact repeat metadata')

def check_calls(calls,arm,count):
 need(type(calls) is list and len(calls)==count,'complete dense call layout')
 for cycle,call in enumerate(calls):
  need(call['cycle']==cycle and type(call['padding']) is bool,'ordered original planning cycles')
  need(call['counts']==dict(COUNTS,proposal=10 if arm=='velocity' else 1),'actual exact original neural dispatch')
  costs=np.asarray(call['costs']);index=call['selected_index'];selected=call['selected_normalized_plan']
  need(costs.shape==(300,) and costs.dtype.kind=='f' and np.isfinite(costs).all(),'all candidate costs finite')
  need(type(index) is int and 0<=index<300 and costs[index]==costs.min(),'actual returned minimum candidate')
  need(np.array_equal(call['tied_indices'],np.flatnonzero(costs==costs.min())),'all exact minimum ties, no invented tie convention')
  need(selected.ndim==2 and selected.shape[0]==5 and selected.shape[1] in (10,25) and selected.dtype==np.float32 and np.isfinite(selected).all(),'five original groups with five distinct primitive slots')
  diagnostic=call['diagnostic']
  need(diagnostic['candidate_count']==300 and diagnostic['kind']==arm and diagnostic['guidance_scale']==(1.5 if arm=='velocity' else 1.),'source-bound sampler settings')
  for field in ('boundary_fraction','mean_coordinate_std'):need(type(diagnostic[field]) is float and math.isfinite(diagnostic[field]),'finite original call-level diagnostic')
  need(0<=diagnostic['boundary_fraction']<=1 and diagnostic['mean_coordinate_std']>=0,'valid distribution statistic domain')
  for suffix in ('before','after'):
   state=call['proposal_rng_'+suffix]
   need(state.dtype==np.uint8 and state.ndim==1 and sha(state.tobytes())==diagnostic['generator_state_'+suffix+'_sha256'],'whole proposal generator state binding')
  if 'cem_rng_before' in call:
   need(call['cem_rng_before'].dtype==np.uint8 and np.array_equal(call['cem_rng_before'],call['cem_rng_after']),'no unused CEM Gaussian draw in full-bank selector')

def technical_trace(task,goal,initial,rows,checker):
 category=checker.initial_category(initial,checker.digest(initial))
 if category=='SUCCESS_TERMINAL_RESET':need(rows==[],'terminal reset cannot receive a command');return
 need(1<=len(rows)<=5,'one prespecified common zero trace, no policy actions')
 prior=0.;done=False
 for index,row in enumerate(rows,1):
  need(not done and row['command']==index and row['planning_cycle']==0,'no later command after termination')
  need(np.asarray(row['action']).shape==({'pusht':2,'reacher':2,'cube':5}[task],) and np.count_nonzero(row['action'])==0,'exact native-unit common zero action')
  success=checker.native_success(task,row['endpoint_state'],goal)
  need(type(row['native_success']) is bool and row['native_success']==success and type(row['terminated']) is bool and row['terminated']==success,'both directions of source terminate-on-success; no flag repair')
  need(row['truncated'] is False,'no unreviewed truncation')
  n=row['internal_steps'];need(type(n) is int and n in {'pusht':(10,),'cube':(25,),'reacher':(1,2)}[task],'actual source-bound integrations')
  now=row['simulation_time'];need(type(now) in (int,float) and math.isfinite(now) and math.isclose(now-prior,n*{'pusht':.01,'cube':.002,'reacher':.02}[task],rel_tol=0,abs_tol=1e-10),'exact native physical clock')
  if task=='reacher':
   repeats=row['repeat_evidence'];need(len(repeats)==n,'all actual dm_control repeats')
   for j,repeat in enumerate(repeats):
    hit=checker.native_success(task,repeat['state'],goal)
    need(repeat['success']==hit and (not hit or j==n-1),'immediate native repeat stop')
   need(repeats[-1]['state']==row['endpoint_state'] and (n==2 or success),'actual repeat endpoint/count')
  prior=now;done=success
 need(done or len(rows)==5,'incomplete common trace is a fault, not a negative result')

def assigned_numeric(task,actual,requested,assigned):
 report=None
 for key,wanted in requested.items():
  if task=='pusht':
   source=np.asarray(wanted);native=np.asarray(actual[key])
   need(key in ('state','proprio') and source.dtype==np.float32 and native.dtype==np.float64,'explicit recorded-F32/native-F64 PushT source bridge')
   if key=='state':report=validate_state(native,source,assigned)
   else:same(native,source.astype(np.float64)) # exact non-origin bridge remains
  else:same(actual[key],wanted)
 return report

def record(value,expected,checker,technical):
 for key in ('task','block','arm','source_key','lane','environment_seed','model_sha256','runtime_binding_sha256','source_bundle_sha256'):
  need(value[key]==expected[key],'external frozen job/source/row association: '+key)
 need(value['canonical_physics_steps']==0 and value['initial']['simulation_time']==0,'no hidden post-assignment advancement')
 need(value['history_length']==1 and value['initial_buffer_length']==0 and value['initial_policy_calls']==0,'fresh wrapper/history/policy')
 precision=assigned_numeric(value['task'],value['actual_numeric'],expected['start'],value['assigned_integration'])
 same(value['initialization_precision'],precision)
 same(value['goal_numeric'],{key:item for key,item in expected['goal'].items() if key!='pixels'})
 same(value['raw_goal'],expected['goal']['pixels'])
 need(value['raw_current'].dtype==np.uint8 and value['raw_current'].shape==(224,224,3),'actual fresh native image')
 need(value['proposal_rng_before_environment'].tobytes()==value['proposal_rng_after_environment'].tobytes(),'environment must not consume proposal randomness')
 need(value['render_calls']<=64,'actual renderer bound including preparation/auxiliary goals')
 need(value['initial']['initial_success']==checker.native_success(value['task'],value['initial_endpoint'],value['goal_endpoint']),'independent native initial predicate')
 check_calls(value['calls'],value['arm'],1 if technical else 2)
 if technical:technical_trace(value['task'],value['goal_endpoint'],value['initial'],value['trace'],checker)
 else:checker.validate_episode(value['task'],value['goal_endpoint'],value['initial_endpoint'],value['initial'],checker.digest(value['initial']),value['trace'],value['post_action_success'])
 return checker.initial_category(value['initial'],checker.digest(value['initial']))

def paired_repeat(a,b,repeat):
 # Cross-arm canonical state/image/stream evidence is exact. The model/arm and
 # first plan legitimately differ; only same-arm repeat compares the plan.
 for key in ('actual_numeric','goal_numeric','raw_current','raw_goal','processed_images','default_integration','assigned_integration','initial','environment_rng'):
  same(a[key],b[key])
 same(a['trace'],b['trace'],False)
 if repeat:
  same(a['calls'],b['calls'])
  same(a['proposal_rng_before_environment'],b['proposal_rng_before_environment'])
  same(a['proposal_rng_after_environment'],b['proposal_rng_after_environment'])
