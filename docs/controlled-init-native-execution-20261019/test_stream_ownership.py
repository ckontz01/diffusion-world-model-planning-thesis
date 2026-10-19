"""Focused original-generator-constructor and source-composition regressions."""
import ast,hashlib,json,types,unittest
from pathlib import Path
import native_models
ROOT=Path(__file__).resolve().parent
class Focused(unittest.TestCase):
 def test_original_generator_factory_exactly_once_per_block(self):
  constructed=[];stream=object()
  def factory(*args,**kwargs):constructed.append(kwargs);return types.SimpleNamespace(proposal_gen=stream)
  owner=object.__new__(native_models.Templates);owner.arm='velocity';owner.gdp=types.SimpleNamespace(ProposalCEMSolver=factory)
  job=dict(planner_seed=123,proposal_seeds={'velocity':456})
  self.assertIs(owner.prepare_stream(job),stream)
  with self.assertRaises(ValueError):owner.prepare_stream(job)
  self.assertEqual(len(constructed),1);self.assertEqual(constructed[0]['proposal_seed'],456)
  self.assertEqual(constructed[0]['num_samples'],300);self.assertEqual(constructed[0]['n_steps'],1)
 def test_no_per_lane_constructor_or_generator(self):
  tree=ast.parse((ROOT/'native_models.py').read_bytes())
  lane=next(node for node in tree.body if isinstance(node,ast.ClassDef) and node.name=='Lane')
  for node in ast.walk(lane):
   if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute):self.assertNotIn(node.func.attr,('ProposalCEMSolver','Generator','manual_seed'))
  worker=ast.parse((ROOT/'native_worker.py').read_bytes())
  for node in ast.walk(worker):
   if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute):self.assertNotIn(node.func.attr,('Generator',))
 def test_runtime_guard_copies_byte_identical_to_accepted_CPU_sources(self):
  for name in ('content_guard_v2.py','runtime_bind.py'):
   self.assertEqual((ROOT/name).read_bytes(),(ROOT.parent/'cpu-stage/scaler-exec'/name).read_bytes())
 def test_native_entry_and_dispatch_parse_as_login_python36(self):
  for name in ('native_entry.py','owned_child.py','scheduler_contract.py','dispatch_native.py','cgroup_gate64.py'):
   ast.parse((ROOT/name).read_bytes(),filename=name,feature_version=(3,6))
 def test_main_submission_not_in_technical_dispatcher(self):
  text=(ROOT/'dispatch_native.py').read_text()
  self.assertIn("for index,technical in enumerate(grid['ordered_technical_jobs'])",text)
  self.assertNotIn("for index,technical in enumerate(grid['ordered_jobs'])",text)
  self.assertIn('main_submitted=False',text)
if __name__=='__main__':
 result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Focused));assert result.testsRun==5
 value=dict(tests=result.testsRun,passed=result.wasSuccessful(),native_GPU_model_dataset_calls=0,sources={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in ROOT.glob('*.py')})
 with (ROOT/'ARTIFICIAL-STREAM-OWNERSHIP-001.json').open('x') as file:json.dump(value,file,sort_keys=True)
 raise SystemExit(0 if result.wasSuccessful() else 1)
