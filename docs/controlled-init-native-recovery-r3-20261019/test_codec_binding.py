import ast,hashlib,json,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent;OLD=HERE.parent/'native-execution'
class Codec(unittest.TestCase):
 def test_existing_codec_probe_actual_identity_and_fixed_row(self):
  proof=json.loads((HERE/'CODEC-001.json').read_text());self.assertEqual(proof['status'],'EXISTING_PINNED_CODEC_ONE_FIXED_GOAL_ROW_VERIFIED')
  self.assertEqual(proof['exposure']['source_key'],'pusht:000');self.assertEqual(proof['exposure']['goal_global_row'],433128)
  self.assertEqual(proof['exposure']['selected_goal_sha256'],'30b0e87c28fafdf84bdb066e5388e438b1795f36079dd5e7616e295a23d97067')
  self.assertTrue(proof['codec_bound_members']);self.assertFalse(proof['dependency_or_environment_changes']);self.assertEqual(proof['GPU'],0)
 def test_codec_registration_is_imported_before_any_data_decode_and_bound_before_load(self):
  tree=ast.parse((HERE/'selected_inputs.py').read_bytes())
  self.assertTrue(any(isinstance(node,ast.Import) and any(alias.name=='hdf5plugin' for alias in node.names) for node in tree.body))
  worker=ast.parse((OLD/'native_worker.py').read_bytes());main=next(node for node in worker.body if isinstance(node,ast.FunctionDef) and node.name=='main')
  runtime=[node.lineno for node in ast.walk(main) if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id=='runtime_verify']
  load=[node.lineno for node in ast.walk(main) if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id=='load']
  self.assertLess(min(runtime),min(load))
  self.assertIn('decoder_logical_bytes_upper_bound',(HERE/'selected_inputs.py').read_text());self.assertIn('only_requested_row_returned_to_policy=True',(HERE/'selected_inputs.py').read_text())
 def test_all_scientific_worker_model_init_checker_bytes_still_unchanged(self):
  frozen=json.loads((OLD/'FREEZE-NATIVE.json').read_text());rows={row['path']:row for row in frozen['members']}
  for name in ('native_worker.py','native_models.py','native_initialization.py','native_validator.py','evidence_checks.py'):
   self.assertFalse((HERE/name).exists());self.assertEqual(hashlib.sha256((OLD/name).read_bytes()).hexdigest(),rows[name]['sha256'])
  ast.parse((HERE/'dispatch_r3.py').read_bytes(),feature_version=(3,6))
  for path in HERE.glob('*.py'):ast.parse(path.read_bytes(),filename=str(path))
if __name__=='__main__':
 result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Codec))
 value=dict(tests=result.testsRun,passed=result.wasSuccessful(),artificial_tests_actual_GPU_native_dataset_calls=0,separate_actual_one_selected_goal_CPU_codec_probe_retained=True,sources={path.name:hashlib.sha256(path.read_bytes()).hexdigest() for path in HERE.glob('*.py')})
 with (HERE/'ARTIFICIAL-CODEC-BINDING-001.json').open('x') as file:json.dump(value,file,sort_keys=True)
 raise SystemExit(0 if result.wasSuccessful() and result.testsRun==3 else 1)
