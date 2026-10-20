"""NEW tiny artificial suite; no native libraries, datasets, checkpoints or fits.
Test fixtures are deliberately nonphysical. They cannot certify native readiness.
"""
import copy,hashlib,itertools,json,math,types,unittest
from pathlib import Path
import numpy as np
import acceptance_v2 as ac
import analysis_design as ad
import native_adapters as na
from streams_v2 import ShardStream,native_topk_first,environment_subseed
from baseline import original

def calls():
    return [dict(shard=s,cycle=c,lane=l,boundary_fraction=.1,call_mean_coordinate_std=.2,candidate_count=300,finite_proposals=True) for s,c,l in itertools.product(range(8),range(2),range(50))]
def diagnostics():return [dict(task=t,block=b,arm=a,calls=calls()) for t,b,a in itertools.product(ad.TASKS,ad.BLOCKS,ad.ARMS)]
def initial(success=True,terminal=False):
    return dict(initialization_complete=True,crashed=False,terminated=terminal,truncated=False,initial_success=success,native_success_terminal=terminal,simulation_time=0.,native_reset_source_sha256='1'*64,reset_evidence_sha256='2'*64)
def trace(success=False,terminal=False):
    n=1 if terminal else 50
    return [dict(command=i,planning_cycle=(i-1)//25,action=[0.,0.],endpoint_state=[0.,0.] if success else [1.,1.],native_success=success,terminated=terminal,truncated=False,internal_steps=1 if terminal else 2,simulation_time=i*(.02 if terminal else .04),repeat_evidence=[dict(state=[0.,0.] if success else [1.,1.],success=success)] if terminal else [dict(state=[1.,1.],success=False),dict(state=[1.,1.],success=False)]) for i in range(1,n+1)]

class Distribution(unittest.TestCase):
    def test_mean_pass_but_one_call_exceeds(self):
        d=diagnostics();d[0]['calls'][123]['boundary_fraction']=.4
        r=ad.integrity_interpretation(d)
        self.assertLess(r['summaries'][0]['mean_boundary_fraction'],.25)
        self.assertEqual(r['summaries'][0]['maximum_call_boundary_fraction'],.4)
        self.assertFalse(r['distribution_qualified_both_arms']);self.assertFalse(r['exclude_or_retune'])
    def test_strict_threshold_and_both_arm_new(self):
        d=diagnostics();self.assertTrue(ad.integrity_interpretation(d)['distribution_qualified_both_arms'])
        d[-1]['calls'][0]['boundary_fraction']=.25;r=ad.integrity_interpretation(d)
        self.assertFalse(r['distribution_qualified_both_arms']);self.assertTrue(r['both_arm_application_is_new'])
        self.assertEqual(r['historical_scope'],'original analyzer treatment arm only')
    def test_diversity_and_nonfinite(self):
        d=diagnostics();d[0]['calls'][0]['call_mean_coordinate_std']=0
        self.assertFalse(ad.integrity_interpretation(d)['distribution_qualified_both_arms'])
        d[0]['calls'][0]['boundary_fraction']=float('nan')
        with self.assertRaises(ValueError):ad.integrity_interpretation(d)
    def test_complete_unique_call_and_report_schema(self):
        d=diagnostics();d[0]['calls'].pop()
        with self.assertRaises(ValueError):ad.integrity_interpretation(d)
        d=diagnostics();d[0]['calls'][-1]=d[0]['calls'][0]
        with self.assertRaises(ValueError):ad.integrity_interpretation(d)
        with self.assertRaises(ValueError):ad.integrity_interpretation(diagnostics()[:-1])

class Lifecycle(unittest.TestCase):
    def test_valid_success_terminal_empty_not_goal_failure(self):
        r=initial(terminal=True);out=ac.validate_episode('reacher',[0,0],[0,0],r,ac.digest(r),[],False)
        self.assertEqual(out['delivered_commands'],0);self.assertFalse(out['post_action_success'])
        self.assertIn('NOT failure',out['classification'])
    def test_initial_success_nonterminal_executes(self):
        r=initial();out=ac.validate_episode('reacher',[0,0],[0,0],r,ac.digest(r),trace(False),False)
        self.assertTrue(out['initial_success']);self.assertFalse(out['post_action_success']);self.assertEqual(out['delivered_commands'],50)
        with self.assertRaises(ValueError):ac.validate_episode('reacher',[0,0],[0,0],r,ac.digest(r),[],False)
    def test_normal_post_action_success_and_one_repeat(self):
        r=initial(False);out=ac.validate_episode('reacher',[0,0],[1,1],r,ac.digest(r),trace(True,True),True)
        self.assertTrue(out['post_action_success']);self.assertEqual(out['internal_steps'],1)
    def test_empty_rejections_missing_crash_truncation_failure_terminal(self):
        base=initial(terminal=True)
        for key,value in [('initialization_complete',False),('crashed',True),('truncated',True),('initial_success',False),('native_success_terminal',False)]:
            r=dict(base,**{key:value})
            with self.assertRaises(ValueError):ac.validate_episode('reacher',[0,0],[0,0],r,ac.digest(r),[],False)
        with self.assertRaises(ValueError):ac.initial_category(base,None)
        with self.assertRaises(ValueError):ac.initial_category(base,'0'*64)
        r=dict(base);del r['reset_evidence_sha256']
        with self.assertRaises((KeyError,ValueError)):ac.initial_category(r,ac.digest(r))
    def test_no_forced_command_or_initial_postcredit(self):
        r=initial(terminal=True)
        with self.assertRaises(ValueError):ac.validate_episode('reacher',[0,0],[0,0],r,ac.digest(r),trace(True,True),True)
        with self.assertRaises(ValueError):ac.validate_episode('reacher',[0,0],[0,0],r,ac.digest(r),[],True)
    def test_crash_truncation_and_bad_clock_rejected(self):
        r=initial(False)
        for mutate in ('short','truncated','clock','repeat'):
            rows=trace(False)
            if mutate=='short':rows.pop()
            elif mutate=='truncated':rows[0]['truncated']=True
            elif mutate=='clock':rows[0]['simulation_time']=.5
            else:rows[0]['repeat_evidence'].pop()
            with self.assertRaises(ValueError):ac.validate_episode('reacher',[0,0],[1,1],r,ac.digest(r),rows,False)
    def test_paired_lifecycle_must_match(self):
        grid={'ordered_episodes':[dict(task='cube',eval_index=0,block=6101,arm=a) for a in ad.ARMS]}
        r=initial();records=[dict(e,initial=copy.deepcopy(r),externally_authenticated_initial_sha256=ac.digest(r)) for e in grid['ordered_episodes']]
        self.assertEqual(ac.validate_pairs(records,grid)['pairs'],1)
        records[1]['initial']=initial(terminal=True);records[1]['externally_authenticated_initial_sha256']=ac.digest(records[1]['initial'])
        with self.assertRaises(ValueError):ac.validate_pairs(records,grid)

class Box:
    def __init__(self):self.seed_value=None;self.draws=0
    def seed(self,value):self.seed_value=value
    def sample(self):
        assert self.seed_value is not None;self.draws+=1;return np.zeros(5)
class Parent:
    ARTIFICIAL_ONLY=True
    @property
    def action_space(self):return Box()
    def reset(self,seed=None,options=None):
        self.events.append(('parent-reset',seed,options));self.data.time=999.;self.controller_target=999.
        for _ in range(2):self.action_space.sample();self.preparation_steps+=1
        return None,{}
class Cube(Parent):
    ARTIFICIAL_ONLY=True
    def __init__(self):
        self.events=[];self.model=object();self.data=types.SimpleNamespace(time=0.,qpos=None,qvel=None,ctrl=999.);self.variation_space={};self.preparation_steps=0
    def set_target_pos(self,i,pos,quat):self.events.append(('target',i));self.target=(pos,quat)
    def set_state(self,qpos,qvel):self.data.qpos=qpos.copy();self.data.qvel=qvel.copy();self.events.append(('assign',))
    def set_control(self,action):
        self.controller_target=float(self.data.qpos[0]+action[0]);self.data.ctrl=self.controller_target;self.events.append(('control',action.tolist()))
    def pre_step(self):self.events.append(('pre',))
    def post_step(self):self.events.append(('post',))
    def compute_observation(self):self.events.append(('observation',));return self.data.qpos.copy()
    def get_reset_info(self):return {'target':'auxiliary-not-policy-goal'}
    def terminate_episode(self):return False
class API:
    ARTIFICIAL_ONLY=True
    mjtState=types.SimpleNamespace(mjSTATE_INTEGRATION=16383)
    @staticmethod
    def mj_resetData(model,data):data.time=0.;data.ctrl=0.
    @staticmethod
    def mj_forward(model,data):pass
    @staticmethod
    def mj_stateSize(model,sig):return 3
    @staticmethod
    def mj_getState(model,data,v,sig):v[:]=[data.time,data.qpos[0],data.ctrl]
class Physics:
    def __init__(self):self.t=999.;self.ctrl=999.;self.reset_count=0
    def reset(self):self.t=0.;self.ctrl=0.;self.reset_count+=1
    def after_reset(self):pass
    def time(self):return self.t
class Reacher:
    ARTIFICIAL_ONLY=True
    def __init__(self):
        self.dmc_env=types.SimpleNamespace(physics=Physics(),task=types.SimpleNamespace(get_observation=lambda p:{'a':np.array(self.qpos),'b':np.array(self.qvel)}));self.info={};self.resets=0
    def reset(self,**kwargs):self.resets+=1;self.reset_kwargs=kwargs
    def set_state(self,qpos,qvel):self.qpos=qpos;self.qvel=qvel
    def set_target_qpos(self,q):self.target=q
class Push:
    ARTIFICIAL_ONLY=True
    def reset(self,seed=None,options=None):self.options=options;return np.array(options['instantaneous_record']['state']),{'goal':'auxiliary-render'}

class AdapterInterfaces(unittest.TestCase):
    def test_cube_rng_preparation_full_reset_controller_order(self):
        events=[]
        def variation(space,seed,opts):events.append((seed,opts))
        cls=na.cube_reset_class(Cube,Parent,variation,API)
        r=dict(environment_seed=123,variation_options={'variation':[],'variation_values':{}},native_task_info={'goal':[1,2,3]},qpos=[3.,4.],qvel=[.1,.2],target_pos=[1,2,3],target_quat=[1,0,0,0],historical_goal_image='saved-goal')
        env=cls(r);obs,info=env.reset(seed=123)
        self.assertEqual(env.preparation_steps,2);self.assertEqual(env.action_space.draws,2)
        self.assertEqual(env.action_space.seed_value,environment_subseed(123,'cube-action'))
        self.assertEqual(events[0][0],environment_subseed(123,'cube-variation'))
        self.assertEqual(env.data.time,0.);self.assertEqual(env.controller_target,3.)
        self.assertEqual(env.data.ctrl,3.);self.assertEqual(info['goal'],'saved-goal');self.assertNotIn('target',info)
        self.assertEqual(info['canonical_audit']['integration']['values'],[0.,3.,3.])
        self.assertLess([e[0] for e in env.events].index('control'),[e[0] for e in env.events].index('observation'))
        env.set_control(np.array([.5,0,0,0,0]));self.assertEqual(env.controller_target,3.5)
        with self.assertRaises(ValueError):env.reset(seed=123)
    def test_no_native_objects_or_production_entry(self):
        with self.assertRaises(ValueError):na.reacher_reset(object(),{})
        with self.assertRaises(PermissionError):na.production()
    def test_reacher_public_full_reset_and_goal(self):
        env=Reacher();r=dict(environment_seed=12,variation_options={},qpos=[1.,2.],qvel=[.1,.2],target_qpos=[3,4],historical_goal_image='saved')
        obs,info=na.reacher_reset(env,r)
        self.assertEqual(env.dmc_env.physics.ctrl,0.);self.assertEqual(env.dmc_env.physics.time(),0.)
        self.assertEqual(env.resets,1);self.assertEqual(env.dmc_env.physics.reset_count,1);self.assertEqual(info['goal'],'saved');self.assertEqual(obs.dtype,np.float32)
    def test_pusht_forces_instantaneous_record_preserves_original_goal(self):
        env=Push();r=dict(environment_seed=2,variation_options={},instantaneous_record={'state':[1,2,3,4,0,0,0]},historical_goal_image='original')
        obs,info=na.pusht_reset(env,r)
        self.assertEqual(info['goal'],'original');self.assertEqual(info['canonical_audit']['auxiliary_helper_goal'],'auxiliary-render')
        with self.assertRaises(ValueError):na.pusht_reset(env,{'environment_seed':2})
    def test_history_fresh_frame_not_predictor_context(self):
        frame=np.array([1.,2.]);history=na.fresh_history(frame);frame[0]=99
        self.assertEqual(history[0][0],1.)
        with self.assertRaises(ValueError):na.fresh_history(frame,3)

class StreamsAndScaling(unittest.TestCase):
    def test_owned_shard_generator_once_dense_padding_is_charged(self):
        made=[]
        def factory(seed):made.append(seed);return np.random.default_rng(seed)
        def backend(g,obs,goal):return float(g.random())
        outputs=[]
        for _ in range(2):
            st=ShardStream('cube',6101,'velocity',0,99,factory)
            outputs.append([st.call(c,l,l%2==0,backend,None,None)['result'] for c,l in itertools.product(range(2),range(50))])
            self.assertEqual(st.close(),{'sampler_calls':100,'cost_calls':100,'padding_calls':50,'generator_instances':1})
        self.assertEqual(len(made),2);self.assertEqual(outputs[0],outputs[1]);self.assertNotEqual(outputs[0][0],outputs[0][50])
    def test_layout_reorder_rejects_and_no_tie_sort(self):
        st=ShardStream('pusht',6101,'gaussian',0,12,lambda s:object())
        with self.assertRaises(ValueError):st.call(0,1,True,lambda *a:None,None,None)
        seen=[]
        def topk(c,**kw):seen.append(kw);return [0.]*30,[7,2]+list(range(28))
        self.assertEqual(native_topk_first([0.]*300,topk)[1],7);self.assertEqual(seen,[{'k':30,'largest':False}])
    def test_proposer_and_native_scalers_are_not_interchangeable(self):
        z=np.array([0.]);planner=z*2+5;physical=planner*10+100
        self.assertEqual(float(physical[0]),150.);self.assertNotEqual(float(planner[0]),float(physical[0]))
        # Header-bound Reacher is float64; transition-cache's float32 cast
        # loses bits, so native and cache coefficients cannot be assumed equal.
        raw=np.array([1.+2**-30,2.],dtype=np.float64)
        self.assertFalse(np.array_equal(raw,raw.astype(np.float32).astype(np.float64)))
    def test_disabled_scaler_entry(self):
        import scaler_recovery
        with self.assertRaises(PermissionError):scaler_recovery.execute()
    def test_original_grid_and_baseline_unchanged(self):
        root=Path(__file__).resolve().parent.parent
        grid=json.loads((root/'GRID.json').read_text());self.assertEqual(original.validate_grid(grid),{'sources':1200,'episodes':7200,'jobs':72})

if __name__=='__main__':
    suite=unittest.defaultTestLoader.loadTestsFromModule(__import__(__name__))
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    from v2_ops import put,sha
    sources={p.name:sha(p.read_bytes()) for p in Path(__file__).resolve().parent.glob('*.py')}
    receipt={'schema':'controlled-init-v2-artificial-only-v1','tests_run':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'passed':result.wasSuccessful(),'source_sha256':sources,'fixture_scope':'NEW tiny ordinary Python/NumPy model-free fake objects only; no old suite rerun','native_physics_render_model_checkpoint_dataset_array_fit_scheduler_calls':0,'native_readiness_claim':False,'retained_failures':[str(x[0])+': '+x[1] for x in result.failures+result.errors]}
    put('ARTIFICIAL-V2-001.json',receipt)
    raise SystemExit(0 if result.wasSuccessful() else 1)
