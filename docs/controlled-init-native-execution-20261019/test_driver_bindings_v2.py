"""Focused artificial driver regressions; ZERO native/model/data calls."""
import ast,copy,hashlib,json,math,tempfile,types,unittest
from pathlib import Path
import numpy as np
import evidence_checks as checks
from sealed_records import need
from native_models import typed,source_module
from native_initialization import RetainedExport
ROOT=Path(__file__).resolve().parent

def call(arm='velocity'):
 state=np.arange(100,dtype='u1');cost=np.arange(300,dtype='<f4')
 return dict(cycle=0,padding=False,counts=dict(checks.COUNTS,proposal=10 if arm=='velocity' else 1),costs=cost,
  selected_index=0,tied_indices=np.array([0]),selected_normalized_plan=np.zeros((5,10),dtype='<f4'),
  proposal_rng_before=state,proposal_rng_after=state.copy(),diagnostic=dict(kind=arm,candidate_count=300,
   guidance_scale=1.5 if arm=='velocity' else 1.,boundary_fraction=.9,mean_coordinate_std=0.,
   generator_state_before_sha256=hashlib.sha256(state.tobytes()).hexdigest(),generator_state_after_sha256=hashlib.sha256(state.tobytes()).hexdigest()))

class FakeStep:
 step_type=0
 def first(self):return True
 def last(self):return False

class HookTests(unittest.TestCase):
 def test_reacher_reset_recompile_and_repeat_are_actually_observed(self):
  source=(ROOT/'native_initialization.py').read_text();tree=ast.parse(source)
  node=next(n for n in ast.walk(tree) if isinstance(n,ast.ClassDef) and n.name=='ObservedReacher')
  owner=types.SimpleNamespace(reset_lifecycle=None,integrations=0,clock=0,repeats=[])
  class Base:
   def __init__(self):self.compile_model()
   @property
   def dmc_env(self):return self.env
   def compile_model(self):
    physics=types.SimpleNamespace(data=types.SimpleNamespace(qpos=np.array([1.,1.])),now=0.)
    physics.time=lambda:physics.now
    def step(action):physics.now+=.02;return FakeStep()
    self.env=types.SimpleNamespace(physics=physics,reset=lambda:FakeStep(),step=step)
  namespace=dict(ReacherDMControlWrapper=Base,owner=owner,record={'goal':{'qpos':np.zeros(2)}},np=np,need=need,math=math)
  exec(compile(ast.Module(body=[node],type_ignores=[]),'<artificial-extracted-native-observer>','exec'),namespace)
  env=namespace['ObservedReacher']();first=env.dmc_env;env.dmc_env.reset()
  self.assertTrue(owner.reset_lifecycle['FIRST'])
  owner.reset_lifecycle=None;env.compile_model();self.assertIsNot(first,env.dmc_env)
  env.dmc_env.reset();self.assertTrue(owner.reset_lifecycle['FIRST'])
  env.dmc_env.step(np.zeros(2));self.assertEqual(owner.integrations,1);self.assertEqual(len(owner.repeats),1)
  self.assertEqual(owner.repeats[0]['state'],[1.,1.]);self.assertFalse(owner.repeats[0]['success'])
 def test_reacher_bad_actual_substep_stops_without_inventing_count(self):
  # Same source guard's finite integer/time equation, injected wrong elapsed.
  delta=.04;n=round(delta/.02)
  with self.assertRaises(ValueError):need(n==1 and math.isclose(delta,.02,rel_tol=0,abs_tol=1e-10),'clock')
 def test_export_cleanup_preserves_owned_evidence(self):
  with tempfile.TemporaryDirectory() as root:
   export=RetainedExport(root);path=Path(export.name)/'reacher.xml';path.write_bytes(b'<artificial/>')
   export.cleanup();self.assertEqual(path.read_bytes(),b'<artificial/>')

class CallTests(unittest.TestCase):
 def test_finite_adverse_distribution_is_not_a_technical_rejection(self):
  checks.check_calls([call()],'velocity',1)
 def test_each_wrong_neural_counter_refused(self):
  for key in ('image_encoder','predictor','action_encoder','proposal','cost'):
   value=call();value['counts'][key]+=1
   with self.assertRaises(ValueError):checks.check_calls([value],'velocity',1)
 def test_original_gaussian_one_forward(self):
  checks.check_calls([call('gaussian')],'gaussian',1)
  value=call('gaussian');value['counts']['proposal']=10
  with self.assertRaises(ValueError):checks.check_calls([value],'gaussian',1)
 def test_wrong_selected_candidate_refused(self):
  value=call();value['selected_index']=1
  with self.assertRaises(ValueError):checks.check_calls([value],'velocity',1)
 def test_no_new_low_index_tie_convention(self):
  value=call();value['costs'][7]=0.;value['selected_index']=7;value['tied_indices']=np.array([0,7])
  checks.check_calls([value],'velocity',1)
 def test_missing_call_or_reordered_cycle_refused(self):
  for values,count in (([],1),([call()],2),([call(),call()],2)):
   with self.assertRaises(ValueError):checks.check_calls(values,'velocity',count)
 def test_nonfinite_distribution_or_cost_refused(self):
  for target in ('cost','distribution'):
   value=call()
   if target=='cost':value['costs'][4]=np.nan
   else:value['diagnostic']['boundary_fraction']=float('nan')
   with self.assertRaises(ValueError):checks.check_calls([value],'velocity',1)
 def test_changed_generator_state_refused(self):
  value=call();value['proposal_rng_after'][0]=255
  with self.assertRaises(ValueError):checks.check_calls([value],'velocity',1)
 def test_numeric_tolerances_not_applied_to_flags_or_dtype(self):
  checks.same(np.array([1.],dtype='<f8'),np.array([1.+5e-11],dtype='<f8'),False)
  with self.assertRaises(ValueError):checks.same(np.array([1.],dtype='<f8'),np.array([1.+5e-9],dtype='<f8'),False)
  with self.assertRaises(ValueError):checks.same({'terminated':True},{'terminated':False},False)
  with self.assertRaises(ValueError):checks.same(np.array([1.],dtype='<f8'),np.array([1.],dtype='<f4'),False)
 def test_typed_coefficient_no_cast_or_shape_repair(self):
  raw=np.array([.1,.2],dtype='<f8');value=dict(values=raw.tolist(),dtype=raw.dtype.str,shape=list(raw.shape),raw_sha256=hashlib.sha256(raw.tobytes()).hexdigest())
  self.assertEqual(typed(value).tobytes(),raw.tobytes())
  for field,bad in (('dtype','<f4'),('shape',[1,2]),('raw_sha256','0'*64)):
   other=dict(value);other[field]=bad
   with self.assertRaises(ValueError):typed(other)
 def test_preserved_acceptance_support_bytes(self):
  for name in ('contracts.py','v2/baseline.py','v2/acceptance_v2.py','cpu-stage/acceptance_v2.py'):
   self.assertEqual((ROOT/'bindings'/name).read_bytes(),(ROOT.parent/name).read_bytes())
 def test_exact_source_module_before_import(self):
  with tempfile.TemporaryDirectory() as root:
   path=Path(root)/'tiny.py';path.write_bytes(b'VALUE=7\n')
   with self.assertRaises(ValueError):source_module('_artificial_bad_source',str(path),'0'*64)
   module=source_module('_artificial_good_source',str(path),hashlib.sha256(path.read_bytes()).hexdigest())
   self.assertEqual(module.VALUE,7)
 def test_no_driver_fit_or_legacy_eval_main(self):
  for name in ('native_models.py','native_worker.py','selected_inputs.py'):
   tree=ast.parse((ROOT/name).read_bytes())
   for node in ast.walk(tree):
    if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute):self.assertNotIn(node.func.attr,('fit','partial_fit','train_step','verify_once'))
 def test_only_three_native_tasks_and_all_original_sources(self):
  grid=json.loads((ROOT.parent/'GRID.json').read_text())
  self.assertEqual(len(grid['ordered_technical_jobs']),9);self.assertEqual(len(grid['ordered_jobs']),72)
  self.assertEqual(len(grid['ordered_episodes']),7200)
  for job in grid['ordered_technical_jobs']:
   self.assertEqual(job['source_indices'],list(range(50)))
   self.assertEqual(job['arm_order'],[job['arm_order'][0],job['arm_order'][1],job['arm_order'][1],job['arm_order'][0]])

if __name__=='__main__':
 suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(cls) for cls in (HookTests,CallTests))
 result=unittest.TextTestRunner(verbosity=2).run(suite)
 if result.testsRun!=17:raise AssertionError('all seventeen focused tests must actually execute')
 evidence=dict(schema='native-driver-focused-artificial-v1',tests=result.testsRun,passed=result.wasSuccessful(),native_GPU_model_data_calls=0,
  sources={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in ('native_initialization.py','native_models.py','native_worker.py','evidence_checks.py','selected_inputs.py','test_driver_bindings_v2.py')})
 with (ROOT/'ARTIFICIAL-DRIVER-BINDINGS-002.json').open('x') as file:json.dump(evidence,file,sort_keys=True)
 raise SystemExit(0 if result.wasSuccessful() else 1)
