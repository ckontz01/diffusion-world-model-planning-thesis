"""Exact retained model/sampler/policy bindings. No fit, search or warmup.

Every lane owns DEEP COPIES of the authenticated CPU templates: no mutable
neural module/tensor is shared between episodes or arms. Only the explicit
per-arm/shard proposal generator persists across ordered lanes and cycles.
"""
import copy,hashlib,importlib.util,os,stat,sys,time
from pathlib import Path
import numpy as np
from sealed_records import need,sha

def pinned(path,expected,cap):
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 file=os.fdopen(fd,'rb');before=os.fstat(fd)
 def pin(s):return(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 try:
  need(stat.S_ISREG(before.st_mode) and 0<before.st_size<=cap,'bounded ordinary exact retained input')
  h=hashlib.sha256()
  while True:
   raw=file.read(4*1024**2)
   if not raw:break
   h.update(raw)
  need(h.hexdigest()==expected and pin(os.fstat(fd))==pin(before)==pin(os.lstat(path)),'opened input exact SHA and continuity BEFORE load')
  file.seek(0);return file,pin(before)
 except BaseException:file.close();raise

def source_module(name,path,expected):
 file,_=pinned(path,expected,1024**2)
 with file:raw=file.read()
 spec=importlib.util.spec_from_loader(name,loader=None);module=importlib.util.module_from_spec(spec)
 module.__file__=path;sys.modules[name]=module;exec(compile(raw,path,'exec'),module.__dict__)
 return module

WORLD_SOURCE_SHA={
 'utils':'b3e5cfce6d0eecd9510f06a7adc178edde86074e1474b899ff739ed8a5355b08',
 'module':'0b258a9e8dc24c29fcb1e8c50a09ec78b8ea85aeb79e21dd8adf712396646620',
 'jepa':'41bad7fd21e0f14aea4c9c3d39a9c87037e787746d953ab62cdc0677e938ce96'}

def bind_world_sources(request):
 # Compile the already pinned source exactly, as done for gdp_cem_models.
 # Do not execute, delete or repair an unmanifested preexisting .pyc cache.
 root=request['BASE']+'/src/hi-lewm/third_party/lewm/'
 for name in ('utils','module','jepa'):
  refs=[row for row in request['own_sources'] if row['path']==root+name+'.py']
  need(len(refs)==1 and refs[0]['sha256']==WORLD_SOURCE_SHA[name],'one original pinned world-model source')
  need(name not in sys.modules,'world source must be bound before any other consumer')
  module=source_module(name,refs[0]['path'],refs[0]['sha256'])
  need(getattr(module,'__cached__',None) is None,'source-only world class import; no bytecode cache execution')

def typed(value):
 array=np.asarray(value['values'],dtype=np.dtype(value['dtype']))
 need(list(array.shape)==value['shape'] and sha(array.tobytes())==value['raw_sha256'],'typed coefficient identity')
 return array

def processors(coefficients,task):
 from sklearn.preprocessing import StandardScaler
 output={};columns=('action','proprio','state') if task=='pusht' else ('action',)
 for column in columns:
  row=coefficients[task+'/'+column];scaler=StandardScaler()
  for field in ('mean_','var_','scale_','n_samples_seen_'):
   value=typed(row[field]);setattr(scaler,field,value[()] if value.ndim==0 else value)
  scaler.n_features_in_=row['n_features_in_']
  need(type(scaler.n_features_in_) is int and scaler.n_features_in_>0 and bool((scaler.scale_>0).all()),'complete fixed scaler state')
  probe=typed(row['probes']['input']);transformed=scaler.transform(probe);inverse=scaler.inverse_transform(transformed)
  need(transformed.dtype==typed(row['probes']['transform']).dtype and sha(transformed.tobytes())==row['probes']['transform']['raw_sha256'],'actual native transform probe bits')
  need(inverse.dtype==typed(row['probes']['inverse']).dtype and sha(inverse.tobytes())==row['probes']['inverse']['raw_sha256'],'actual native inverse probe bits')
  output[column]=scaler
  if column!='action':output['goal_'+column]=scaler
 return output

class Templates:
 def __init__(self,request,arm):
  import torch
  self.torch=torch;self.request=request;self.arm=arm
  self.gdp=source_module('gdp_cem_models',request['gdp_source']['path'],request['gdp_source']['sha256'])
  model=next(m for m in request['inputs']['models'] if m['task']==request['task'] and m['block']==request['block'] and m['arm']==arm)
  self.model_ref=model
  self.payload=self.load(model['checkpoint_path'],model['checkpoint_sha256'],torch,100*1024**2)
  expected_kind='velocity_diffusion' if arm=='velocity' else 'gaussian'
  need(self.payload['proposal_kind']==expected_kind,'original frozen proposer kind')
  # The released constructor creates float32 weights. Refuse an implicit
  # load_state_dict conversion rather than silently recasting saved weights.
  need(all(v.dtype==torch.float32 for v in self.payload['ema_state_dict'].values() if v.is_floating_point()),'no implicit checkpoint dtype conversion')
  self.proposer=self.gdp.load_proposal_model(self.payload,device=torch.device('cpu'))
  need(sum(parameter.numel() for parameter in self.proposer.parameters())==model['parameter_count'],'exact declared retained proposer parameter count')
  need(self.proposer.primitive_action_dim=={'pusht':2,'reacher':2,'cube':5}[request['task']] and self.proposer.action_horizon==25,'unchanged native action dimension/horizon')
  bind_world_sources(request)
  world_ref=request['inputs']['tasks'][request['task']]['world_model']
  root=self.load(world_ref['path'],world_ref['sha256'],torch,128*1024**2)
  def scan(module):
   if hasattr(module,'get_cost') and isinstance(module,torch.nn.Module):return module
   for child in module.children():
    found=scan(child)
    if found is not None:return found
  self.world=scan(root);need(self.world is not None,'same original first get_cost module')
  self.world.eval().requires_grad_(False)
  if hasattr(self.world,'interpolate_pos_encoding'):self.world.interpolate_pos_encoding=True
  need(all(hasattr(self.world,key) for key in ('encoder','predictor','action_encoder')),'original JEPA dispatch required; no replacement')
  self.coefficients=request['coefficients']
 def prepare_stream(self,job):
  need(not hasattr(self,'prototype'),'one original solver/generator constructor per arm/shard block')
  # Original constructor runs ONCE. Fresh episode solvers below copy only its
  # initialized control fields, then receive their own cost/sampler/diagnostics.
  # Neither placeholder is ever forwarded or invoked.
  self.prototype=self.gdp.ProposalCEMSolver(None,proposal_sampler=object(),proposal_fraction=1.,refresh_mode='first',batch_size=1,
   num_samples=300,var_scale=1.,n_steps=1,topk=30,device='cuda',seed=job['planner_seed'],proposal_seed=job['proposal_seeds'][self.arm],
   return_mode='best',preserve_mean_candidate=False)
  return self.prototype.proposal_gen
 @staticmethod
 def load(path,digest,torch,cap):
  file,pin=pinned(path,digest,cap)
  with file:
   value=torch.load(file,map_location='cpu',weights_only=False)
   s=os.fstat(file.fileno());need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==pin,'same authenticated checkpoint after deserialization')
  return value

class Lane:
 def __init__(self,templates,native,generator,job):
  import torch
  from types import SimpleNamespace
  from gymnasium.spaces import Box
  from stable_worldmodel.policy import WorldModelPolicy,PlanConfig
  from torchvision.transforms import v2
  self.torch=torch;self.native=native;self.generator=generator;self.calls=[];self.latest=None;self.initial_images=None
  # Templates are never forwarded. Deepcopy creates separate episode-owned
  # parameters, buffers, attributes and caches, preserving their saved dtypes.
  self.world=copy.deepcopy(templates.world).to('cuda').eval().requires_grad_(False)
  self.proposer=copy.deepcopy(templates.proposer).to('cuda').eval().requires_grad_(False)
  need(all(a.data_ptr()!=b.data_ptr() for a,b in zip(self.world.parameters(),templates.world.parameters())),'independent episode-owned neural tensors')
  self.counters=dict(image_encoder=0,predictor=0,action_encoder=0,proposal=0,cost=0)
  self.hooks=[]
  for key,module in (('image_encoder',self.world.encoder),('predictor',self.world.predictor),('action_encoder',self.world.action_encoder),('proposal',self.proposer)):
   def hook(module,args,output,key=key):self.counters[key]+=1
   self.hooks.append(module.register_forward_hook(hook))
  payload=templates.payload
  sampler=templates.gdp.GoalConditionedProposalSampler(self.world,self.proposer,kind=templates.arm,
   **{name:payload[name] for name in ('latent_mean','latent_std','action_mean','action_std','robust_low','robust_high')},
   inference_steps=5 if templates.arm=='velocity' else 10,schedule_steps=100,guidance_scale=1.5 if templates.arm=='velocity' else 1.)
  owner=self
  class Cost:
   def get_cost(this,info,bank):
    owner.counters['cost']+=1;costs=owner.world.get_cost(info,bank)
    need(costs.shape==(1,300) and bool(torch.isfinite(costs).all()),'original complete finite candidate cost bank')
    indices=torch.topk(costs,k=30,dim=1,largest=False).indices;index=int(indices[0,0])
    owner.latest=dict(costs=costs[0].detach().cpu().numpy(),selected_index=index,
     tied_indices=torch.nonzero(costs[0]==costs[0].min()).flatten().cpu().numpy(),
     selected_normalized_plan=bank[0,index].detach().cpu().numpy())
    return costs
  solver=copy.copy(templates.prototype)
  solver.model=Cost();solver.proposal_sampler=sampler;solver.diagnostic_history=[]
  # The ONLY proposal stream is constructed by the block owner, ONCE per arm/
  # shard, then injected unchanged into each fresh lane solver. Never reseed.
  solver.proposal_gen=generator
  transform=v2.Compose([v2.ToImage(),v2.ToDtype(torch.float32,scale=True),v2.Normalize(mean=[.485,.456,.406],std=[.229,.224,.225]),v2.Resize((224,224))])
  self.policy=WorldModelPolicy(solver,PlanConfig(horizon=5,receding_horizon=5,action_block=5),process=processors(templates.coefficients,job['task']),transform={'pixels':transform,'goal':transform})
  space=native.native.action_space
  self.policy.set_env(SimpleNamespace(num_envs=1,action_space=Box(space.low[None],space.high[None],dtype=space.dtype)))
  need(len(self.policy._action_buffer)==0 and self.policy._next_init is None,'fresh policy/buffer/warmstart')
  prepare=self.policy._prepare_info
  def observed(info):
   result=prepare(info)
   if owner.initial_images is None:
    owner.initial_images={key:result[key].detach().cpu().numpy().copy() for key in ('pixels','goal')}
    need(all(value.dtype==np.float32 and value.shape==(1,1,3,224,224) for value in owner.initial_images.values()),'original exact transformed image layout/dtype')
   return result
  self.policy._prepare_info=observed
  self.sampler=sampler;self.solver=solver;self.arm=templates.arm

 def plan(self,info,cycle,padding=False):
  torch=self.torch;before=dict(self.counters);state_before=self.generator.get_state().cpu().numpy().copy()
  cem_before=self.solver.torch_gen.get_state().cpu().numpy().copy()
  need(not self.policy._action_buffer or padding,'no early replan while physical buffer active')
  with torch.inference_mode():
   if padding:
    processed=self.policy._prepare_info(copy.deepcopy(info));out=self.solver(processed,init_action=self.policy._next_init)
    actions=out['actions'].numpy().reshape(25,-1)
   else:
    first=self.policy.get_action(copy.deepcopy(info));actions=np.vstack([first,self.native_actions_from_buffer()])
  expected=dict(image_encoder=4,predictor=5,action_encoder=6,proposal=10 if self.arm=='velocity' else 1,cost=1)
  need({key:self.counters[key]-before[key] for key in before}==expected,'actual original neural dispatch counts; no warmup/cache/chunking')
  need(np.array_equal(cem_before,self.solver.torch_gen.get_state().cpu().numpy()),'full proposal bank must not consume unused CEM randomness')
  need(self.latest is not None and len(self.sampler.diagnostic_history)==cycle+1,'one actual source sampler call')
  selected=self.latest['selected_normalized_plan'].reshape(25,-1)
  need(selected.dtype==np.float32 and np.isfinite(actions).all(),'original selected plan dtype and finite native actions')
  # Compare every inverse-transformed row through the SAME pinned scaler path,
  # without another NN/sampler/score call and without consuming the buffer.
  expected_native=np.vstack([self.policy.process['action'].inverse_transform(row[None]) for row in selected])
  if not padding:need(np.array_equal(actions,expected_native),'original topk-selected plan must reach the native inverse transform unchanged')
  diagnostic=dict(self.sampler.diagnostic_history[-1]);need(diagnostic['candidate_count']==300 and np.isfinite(diagnostic['boundary_fraction']) and np.isfinite(diagnostic['mean_coordinate_std']),'complete finite per-call distribution evidence')
  call=dict(cycle=cycle,padding=padding,diagnostic=diagnostic,counts=expected,proposal_rng_before=state_before,
   proposal_rng_after=self.generator.get_state().cpu().numpy().copy(),cem_rng_before=cem_before,cem_rng_after=self.solver.torch_gen.get_state().cpu().numpy().copy(),**self.latest)
  self.calls.append(call)
  return expected_native[0] if padding else first[0]

 def native_actions_from_buffer(self):
  return np.vstack([self.policy.process['action'].inverse_transform(row.numpy()) for row in self.policy._action_buffer])

 def action(self,info):
  need(bool(self.policy._action_buffer),'one retained original 25-command buffer')
  before=dict(self.counters)
  with self.torch.inference_mode():value=self.policy.get_action(copy.deepcopy(info))[0]
  need(self.counters==before,'buffered primitive action may not add neural calls')
  return value

 def close(self):
  for hook in self.hooks:hook.remove()
  self.hooks=[]
