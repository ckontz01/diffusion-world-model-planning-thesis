"""Disabled source-level public-interface recipes, exercised ONLY with fakes.
No native package import, model, renderer or physics call is made by this module.
Artificial access is deliberately not a production authorization mechanism.
A future reviewed driver must bind constructors, reset/step instrumentation,
whole runtime/assets, observations/history, native lifecycle and closed evidence.
"""
import numpy as np
from baseline import require
from streams_v2 import environment_subseed
def production(*args,**kwargs):raise PermissionError('PREPARATION ONLY: native execution disabled, no launch authority')
def artificial_only(*objects):
    require(all(getattr(o,'ARTIFICIAL_ONLY',False) is True for o in objects),'only artificial objects permitted in this preparation')
def integration_snapshot(api,model,data):
    artificial_only(api)
    sig=api.mjtState.mjSTATE_INTEGRATION
    v=np.empty(api.mj_stateSize(model,sig),dtype=np.float64)
    api.mj_getState(model,data,v,sig)
    return {'signature':int(sig),'values':v.tolist(),'dtype':'<f8','schema':'bound MuJoCo mjSTATE_INTEGRATION, including history/plugin/user/warmstart'}
def cube_reset_class(native_cube,native_parent,reset_variation_space,api):
    """Source-compatible fresh subclass; the persistent Box fixes a getter that
    otherwise returns a NEW unseeded Box each access. Native task info and all
    variation values must be selected-record-bound before future construction.
    """
    artificial_only(native_cube,native_parent,api)
    class CanonicalCube(native_cube):
        def __init__(self,record,**kwargs):
            self.canonical_record=record;self.canonical_reset_used=False
            self.canonical_action_space=None
            super().__init__(**kwargs)
            self.canonical_action_space=native_parent.action_space.fget(self)
        @property
        def action_space(self):
            if self.canonical_action_space is None:return native_parent.action_space.fget(self)
            return self.canonical_action_space
        def reset(self,seed=None,options=None):
            require(not self.canonical_reset_used,'fresh environment for EVERY episode; no implicit reuse')
            self.canonical_reset_used=True;r=self.canonical_record
            require(seed==r['environment_seed'] and options in (None,{}),'bound canonical reset only')
            reset_variation_space(self.variation_space,environment_subseed(seed,'cube-variation'),r['variation_options'])
            self.action_space.seed(environment_subseed(seed,'cube-action'))
            # Direct public parent reset preserves native Cube.initialize_episode
            # and its TWO pre-assignment steps, avoids Cube's dropped seed.
            native_parent.reset(self,seed=environment_subseed(seed,'cube-env'),options={'task_info':r['native_task_info'],'render_goal':False})
            api.mj_resetData(self.model,self.data)
            self.set_target_pos(0,np.asarray(r['target_pos']),np.asarray(r['target_quat']))
            self.set_state(np.asarray(r['qpos']),np.asarray(r['qvel']))
            # Public non-integrating controller refresh, NOT env.step(zeros).
            # Native solve starts from supplied current qpos on EVERY call.
            self.set_control(np.zeros(5))
            api.mj_forward(self.model,self.data)
            self.pre_step();self.post_step()
            require(self.data.time==0,'no physical advance after canonical assignment')
            snap=integration_snapshot(api,self.model,self.data)
            obs=self.compute_observation();info=dict(self.get_reset_info())
            # Native target is an auxiliary goal observation, NOT policy goal.
            auxiliary=info.pop('target',None);info['goal']=r['historical_goal_image']
            info['canonical_audit']={'integration':snap,'auxiliary_native_target':auxiliary,'pre_assignment_commands_expected':2,'controller_refreshes':1,'native_reset_terminated':bool(self.terminate_episode())}
            return obs,info
    return CanonicalCube
def reacher_reset(env,record):
    artificial_only(env)
    # Fresh native reset initializes task RNG, compile/options, native lifecycle
    # FIRST, reward and step counters. Target and all variations remain fixed.
    options=dict(record['variation_options'],target_qpos=np.asarray(record['target_qpos']))
    env.reset(seed=record['environment_seed'],options=options)
    physics=env.dmc_env.physics
    # Public explicit reset raises on errors; reset_context's suppressed initial
    # PhysicsError is NOT an acceptable silent canonical reset mechanism.
    physics.reset()
    env.set_state(np.asarray(record['qpos']),np.asarray(record['qvel']))
    env.set_target_qpos(np.asarray(record['target_qpos']))
    physics.after_reset()
    require(physics.time()==0,'Reacher full reset clock')
    obs=env.dmc_env.task.get_observation(physics)
    actual=np.concatenate([v.flatten() for v in obs.values()],dtype=np.float32)
    info=dict(env.info);info['goal']=record['historical_goal_image']
    # Full compiled-model/physics public state snapshot remains a separate
    # production gate; generic fake fields never certify a native lifecycle.
    return actual,info
def pusht_reset(env,record):
    artificial_only(env)
    require('instantaneous_record' in record and 'historical_goal_image' in record,'no legacy fallback')
    obs,info=env.reset(seed=record['environment_seed'],options=dict(record['variation_options'],instantaneous_record=record['instantaneous_record']))
    info=dict(info);auxiliary=info.get('goal');info['goal']=record['historical_goal_image']
    info['canonical_audit']={'auxiliary_helper_goal':auxiliary,'goal_policy':'original selected historical image; no substitution'}
    return obs,info
def fresh_history(frame,history_length=1):
    require(type(history_length) is int and history_length==1,'original World history_size=1, NOT JEPA context limit=3')
    return [np.array(frame,copy=True)]
