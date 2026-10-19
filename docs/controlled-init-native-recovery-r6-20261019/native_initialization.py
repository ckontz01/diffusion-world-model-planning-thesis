"""Source-bound canonical native adapters. No model fitting or policy search.

Imports and constructors occur only inside the approved owned job. Old fake-only
adapters are preserved. Native methods delegate unchanged; observer hooks do not
replace action values, flags, integrators or native predicates.
"""
import copy,hashlib,json,math,tempfile,types
import numpy as np
from sealed_records import need,sha
from precision_binding import validate_state

def subseed(seed,domain):
 need(type(seed) is int and domain in ('cube-env','cube-variation','cube-action'),'fixed environment namespace')
 return int.from_bytes(hashlib.sha256(f'controlled-init-env-v2|{domain}|{seed}'.encode()).digest()[:4],'little')

def public_snapshot(task,env,bind_model=True):
 if task=='pusht':
  def number(value):
   value=float(value);return value if math.isfinite(value) else value.hex()
  bodies=[]
  for name in ('agent','block'):
   body=getattr(env,name)
   bodies.append(dict(name=name,body_type=body.body_type,position=np.asarray(body.position),velocity=np.asarray(body.velocity),
    angle=body.angle,angular_velocity=body.angular_velocity,force=np.asarray(body.force),torque=body.torque,
    mass=number(body.mass),moment=number(body.moment),center_of_gravity=np.asarray(body.center_of_gravity),rotation_vector=np.asarray(body.rotation_vector)))
  if not bind_model:return dict(engine='Pymunk',bodies=bodies,simulation_time=None,latest_action=None if env.latest_action is None else np.asarray(env.latest_action))
  shapes=[]
  for shape in env.space.shapes:
   name='agent' if shape.body is env.agent else ('block' if shape.body is env.block else 'static')
   record=dict(body=name,type=type(shape).__name__,friction=shape.friction,elasticity=shape.elasticity,sensor=shape.sensor,
    collision_type=shape.collision_type,filter=[shape.filter.group,shape.filter.categories,shape.filter.mask])
   if hasattr(shape,'get_vertices'):record['vertices']=np.array([tuple(v) for v in shape.get_vertices()])
   if hasattr(shape,'radius'):record['radius']=shape.radius
   if hasattr(shape,'offset'):record['offset']=np.asarray(shape.offset)
   if hasattr(shape,'a'):record.update(a=np.asarray(shape.a),b=np.asarray(shape.b))
   shapes.append(record)
  # Stable geometry order, never Python set/address order.
  def sortable(record):return json.dumps({k:(v.tolist() if isinstance(v,np.ndarray) else v) for k,v in record.items()},sort_keys=True)
  shapes.sort(key=sortable)
  need(not env.space.constraints,'no unbound native constraints')
  return dict(engine='Pymunk fresh Space, no inherited arbiters',bodies=bodies,shapes=shapes,
   space=dict(gravity=list(env.space.gravity),damping=env.space.damping,iterations=env.space.iterations,
    collision_slop=env.space.collision_slop,collision_bias=env.space.collision_bias,collision_persistence=env.space.collision_persistence),
   controller=dict(dt=env.dt,control_hz=env.control_hz,k_p=env.k_p,k_v=env.k_v,relative=env.relative,action_scale=env.action_scale))
 import mujoco
 physics=env.dmc_env.physics if task=='reacher' else None
 model=physics.model.ptr if physics is not None else env.model
 data=physics.data.ptr if physics is not None else env.data
 need(model.nplugin==0,'unbound external plugin state is not certified by a generic integration vector')
 signature=mujoco.mjtState.mjSTATE_INTEGRATION
 values=np.empty(mujoco.mj_stateSize(model,signature),dtype=np.float64)
 mujoco.mj_getState(model,data,values,signature)
 result=dict(engine='MuJoCo',version=mujoco.__version__,signature=int(signature),integration=values,
  qpos=np.array(data.qpos),qvel=np.array(data.qvel),control=np.array(data.ctrl),time=float(data.time),
  model=dict(nq=model.nq,nv=model.nv,na=model.na,nu=model.nu,nplugin=model.nplugin,
   timestep=float(model.opt.timestep),integrator=int(model.opt.integrator),
   solver=int(model.opt.solver),iterations=int(model.opt.iterations),gravity=np.array(model.opt.gravity)))
 if task=='cube' and hasattr(env,'_target_effector_pose'):
  result['controller_target']=dict(translation=np.array(env._target_effector_pose.translation()),rotation_wxyz=np.array(env._target_effector_pose.rotation().wxyz),actuator_control=np.array(data.ctrl))
 if bind_model:
  # Only at reset/closure, not every command. Every command still carries the
  # complete integration vector; the fixed model association is external.
  size=mujoco.mj_sizeModel(model);need(0<size<=16*1024**2,'bounded compiled model identity')
  image=np.empty(size,dtype=np.uint8);mujoco.mj_saveModel(model,None,image)
  result['state_enum']={k:int(v) for k,v in mujoco.mjtState.__members__.items()}
  result['model'].update(compiled_bytes=size,compiled_sha256=sha(image.tobytes()))
 return result

class RetainedExport:
 """Reacher's public export-directory lifetime, retained rather than deleted.

 This is a scoped adapter for its tempfile producer, not a physics/state edit.
 Every exported byte remains inside the job's bounded owned temporary root.
 """
 def __init__(self,root):self.name=tempfile.mkdtemp(prefix='reacher-export-',dir=root)
 def cleanup(self):pass
 def __enter__(self):return self.name
 def __exit__(self,*args):pass

class Native:
 def __init__(self,task,record,fresh_helper,temporary_root):
  self.task=task;self.record=record;self.render_calls=0;self.integrations=0;self.clock=0.;self.repeats=[];self.commands=0
  self.default_state=None;self.reset_lifecycle=None;self.preparation=False;self.precision_report=None
  self.control_calls=0;self.canonical_refresh=False;self.canonical_refresh_calls=0
  seed=record['environment_seed'];variation=record['variation_options']
  if task=='pusht':
   from stable_worldmodel.envs.pusht.env import PushT
   native=fresh_helper.fresh_type(PushT)(render_mode='rgb_array',correct_velocity_space=False)
   # Fresh helper explicitly rejects variation options. It is permitted only
   # when its constructor template equals EVERY selected variation value.
   for key,value in variation['variation_values'].items():
    actual=native.variation_space.value
    for part in key.split('.'):actual=actual[part]
    need(np.array_equal(np.asarray(actual),np.asarray(value)),'fresh helper selected variation differs from documented native template: '+key)
   self.native=native;self._watch_render()
   obs,info=native.reset(seed=seed,options={'instantaneous_record':dict(state=record['start']['state'],goal_state=record['goal']['state'],proprio=record['start']['proprio'])})
   original=native.space.step
   def integrate(dt):
    need(dt==.01,'source-bound Pymunk integration dt');self.integrations+=1;self.clock+=dt
    return original(dt)
   native.space.step=integrate
   self.reset_lifecycle=dict(kind='Gymnasium reset return without terminal flag',terminated=False,truncated=False)
   self.default_state=public_snapshot(task,native)
  elif task=='reacher':
   import stable_worldmodel.envs.dmcontrol.reacher as reacher_source
   # Only this imported source's tempfile provider is adapted, inside the owned
   # worker. Standard-library/global configuration and native physics are intact.
   reacher_source.tempfile=types.SimpleNamespace(TemporaryDirectory=lambda:RetainedExport(temporary_root))
   from stable_worldmodel.envs.dmcontrol.reacher import ReacherDMControlWrapper
   owner=self
   class ObservedReacher(ReacherDMControlWrapper):
    def compile_model(this,*args,**kwargs):
     super().compile_model(*args,**kwargs)
     # Native variation application can recompile during reset. Install on
     # EACH newly constructed public env, not on the discarded constructor env.
     actual_reset=this.dmc_env.reset;actual_step=this.dmc_env.step
     def reset(*args,**kwargs):
      step=actual_reset(*args,**kwargs)
      owner.reset_lifecycle=dict(kind='dm_control native TimeStep',FIRST=bool(step.first()),LAST=bool(step.last()),step_type=int(step.step_type))
      return step
     def repeat(action):
      before=this.dmc_env.physics.time();step=actual_step(action);after=this.dmc_env.physics.time()
      n=round((after-before)/.02);need(n==1 and math.isclose(after-before,.02,rel_tol=0,abs_tol=1e-10),'exact compiled dm_control substep')
      owner.integrations+=n;owner.clock=after
      state=np.array(this.dmc_env.physics.data.qpos);success=bool(np.all(np.abs(state-record['goal']['qpos'])<.05))
      owner.repeats.append(dict(state=state.tolist(),success=success,time=after,step_type=int(step.step_type),last=bool(step.last())))
      return step
     this.dmc_env.reset=reset;this.dmc_env.step=repeat
   native=ObservedReacher(task='qpos_match',seed=seed);self.native=native;self._watch_render()
   native.reset(seed=seed,options=dict(variation,target_qpos=record['goal']['qpos']))
   need(self.reset_lifecycle is not None and self.reset_lifecycle['FIRST'] and not self.reset_lifecycle['LAST'],'authentic native FIRST reset')
   native.dmc_env.physics.reset();self.default_state=public_snapshot(task,native)
   native.set_state(record['start']['qpos'],record['start']['qvel']);native.set_target_qpos(record['goal']['qpos']);native.dmc_env.physics.after_reset()
   obs=native._obs_to_array(native.dmc_env.task.get_observation(native.dmc_env.physics));info=native.info
   self.reset_lifecycle.update(terminated=False,truncated=False)
  else:
   need(task=='cube','bound task')
   import mujoco
   from stable_worldmodel.envs.ogbench.cube_env import CubeEnv
   from ogbench.manipspace.envs.manipspace_env import ManipSpaceEnv
   from stable_worldmodel.spaces import reset_variation_space
   owner=self
   class CanonicalCube(CubeEnv):
    def __init__(self):
     self.canonical_box=None;self.used=False
     super().__init__(env_type='single',ob_type='states',multiview=False,width=224,height=224,visualize_info=False,
      terminate_at_goal=True,success_timing='post',reward_task_id=None)
     self.canonical_box=ManipSpaceEnv.action_space.fget(self)
    @property
    def action_space(self):return self.canonical_box if self.canonical_box is not None else ManipSpaceEnv.action_space.fget(self)
    def set_control(self,action):
     owner.control_calls+=1
     if owner.canonical_refresh:owner.canonical_refresh_calls+=1
     return super().set_control(action)
    def reset(self,seed=None,options=None):
     need(not self.used and seed==record['environment_seed'],'one exact canonical fresh reset');self.used=True
     reset_variation_space(self.variation_space,subseed(seed,'cube-variation'),variation)
     self.action_space.seed(subseed(seed,'cube-action'))
     task_info=dict(task_name='selected-original-target',init_xyzs=np.asarray(record['start']['privileged_block_0_pos'])[None],goal_xyzs=np.asarray(record['goal']['privileged_block_0_pos'])[None])
     owner.preparation=True;owner.preparation_steps=0
     ManipSpaceEnv.reset(self,seed=subseed(seed,'cube-env'),options={'task_info':task_info,'render_goal':False})
     owner.preparation=False;need(owner.preparation_steps==2,'exact two retained native preparation commands')
     mujoco.mj_resetData(self.model,self.data);owner.default_state=public_snapshot('cube',self)
     self.set_target_pos(0,record['goal']['privileged_block_0_pos'],record['goal']['privileged_block_0_quat'])
     self.set_state(record['start']['qpos'],record['start']['qvel'])
     owner.canonical_refresh=True
     try:self.set_control(np.zeros(5))
     finally:owner.canonical_refresh=False
     need(owner.canonical_refresh_calls==1,'one nonintegrating native canonical controller refresh')
     mujoco.mj_forward(self.model,self.data);self.pre_step();self.post_step()
     need(self.data.time==0,'canonical assignment must not advance physical time')
     owner.reset_lifecycle=dict(kind='source-bound native terminate_episode after canonical post_step',terminated=bool(self.terminate_episode()),truncated=False)
     return self.compute_observation(),dict(self.get_reset_info())
    def step(self,action):
     if owner.preparation:owner.preparation_steps+=1
     before=float(self.data.time);value=super().step(action);after=float(self.data.time)
     n=round((after-before)/float(self.model.opt.timestep))
     need(n==25 and self.model.opt.timestep==.002 and math.isclose(after-before,.05,rel_tol=0,abs_tol=1e-10),'source-bound compiled Cube clock/count')
     owner.integrations+=n;owner.clock=after;return value
   native=CanonicalCube();self.native=native;self._watch_render();obs,info=native.reset(seed=seed)
   self.clock=float(native.data.time)
  self.assigned=public_snapshot(task,self.native)
  self.initial_integrations=self.integrations
  need(self.clock==0,'all canonical task clocks zero')
  for key in (('state',) if task=='pusht' else ('qpos','qvel')):
   actual=obs[key] if task=='pusht' else (self.native.dmc_env.physics.data if task=='reacher' else self.native.data).__getattribute__(key)
   if task=='pusht':self.precision_report=validate_state(actual,record['start'][key],self.assigned)
   else:need(np.array_equal(actual,record['start'][key]),'exact canonical assignment: '+key)
  self.goal_state=np.array(record['goal']['state'] if task=='pusht' else (record['goal']['qpos'] if task=='reacher' else record['goal']['privileged_block_0_pos']))
  self.initial_endpoint=self.endpoint()
  self.raw_initial_obs=obs
  self.auxiliary_target=copy.deepcopy(info.get('target')) if task=='cube' else None
  self.initial_info=self._info(obs,info)

 def _watch_render(self):
  original=self.native.render
  def render(*args,**kwargs):
   self.render_calls+=1;need(self.render_calls<=64,'actual per-instance renderer call bound')
   return original(*args,**kwargs)
  self.native.render=render

 def _info(self,obs,info):
  from PIL import Image
  value=dict(info)
  if self.task=='cube':value.pop('target',None) # Auxiliary target is audit-only, never a policy goal/feature.
  if isinstance(obs,dict):
   for key,item in obs.items():need(key not in value,'native observation/info overlap');value[key]=item
  else:value['observation']=obs
  # Identical native AddPixelsWrapper resize, without a second reset/autoreset.
  render=getattr(self.native,'render_multiview',None)
  image=render() if callable(render) else self.native.render()
  need(isinstance(image,np.ndarray) and image.dtype==np.uint8 and image.ndim==3 and image.shape[2]==3,'one bound RGB view')
  value['pixels']=np.asarray(Image.fromarray(image).resize((224,224),Image.BILINEAR))
  value['goal']=self.record['goal']['pixels']
  for key in ('state','proprio','qpos','qvel','privileged_block_0_pos','privileged_block_0_quat'):
   if key in self.record['goal']:value['goal_'+key]=self.record['goal'][key]
  # Action is required by the unchanged native JEPA cost and popped by it.
  value['action']=np.full(self.native.action_space.shape,np.nan,dtype=self.native.action_space.dtype)
  return {key:np.asarray(item)[None,None] if isinstance(item,(np.ndarray,np.generic)) else item for key,item in value.items() if key not in ('canonical_audit',)}

 def endpoint(self):
  if self.task=='pusht':return np.array(self.native._get_obs())
  if self.task=='reacher':return np.array(self.native.dmc_env.physics.data.qpos)
  return np.asarray(self.native.compute_ob_info()['privileged/block_0_pos'])

 def step(self,action,index):
  self.commands+=1;self.repeats=[];before=self.integrations
  obs,_,terminal,truncated,info=self.native.step(action)
  if self.task=='pusht':need(self.integrations-before==10,'exact native Pymunk integrations per command')
  state=self.endpoint();target=self.goal_state
  from original_contracts import native_success
  success=native_success(self.task,state,target)
  need(type(bool(terminal)) is bool and bool(terminal)==success and not truncated,'source-bound native termination flags; no repair')
  row=dict(command=index,planning_cycle=(index-1)//25,action=np.array(action).tolist(),endpoint_state=state.tolist(),
   native_success=success,terminated=bool(terminal),truncated=bool(truncated),internal_steps=self.integrations-before,
   simulation_time=self.clock,repeat_evidence=list(self.repeats),integration_snapshot=public_snapshot(self.task,self.native,False))
  return self._info(obs,info),row

 def close(self):self.native.close()
