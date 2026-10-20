"""Focused regression for the actual retained Apptainer driver rejection."""
import ast,difflib,hashlib,importlib.util,json,sys,types,unittest
from pathlib import Path
from unittest.mock import patch
HERE=Path(__file__).resolve().parent;PARENT=HERE.parent/'native-execution'
def need(value,text):
 if not value:raise ValueError(text)
with patch.dict(sys.modules,{'sealed_records':types.SimpleNamespace(need=need),'runtime_bind':types.SimpleNamespace(inventory=lambda binding:{})}):
 spec=importlib.util.spec_from_file_location('_driver_overlay',HERE/'runtime_gate.py');gate=importlib.util.module_from_spec(spec);spec.loader.exec_module(gate)
class Driver(unittest.TestCase):
 def test_actual_failing_path_and_relevant_mapped_driver_names(self):
  for name in ('libcuda.so.1','libnvidia-eglcore.so.535.183.01','libEGL_nvidia.so.0','libGLdispatch.so.0'):
   self.assertTrue(gate.supplement_allowed('/.singularity.d/libs/'+name,(1,2)))
 def test_unknown_source_unmapped_nested_or_special_paths_still_refused(self):
  for name in ('evil.py','libcuda.so.1/else','../libcuda.so.1','libcuda.so.1 (deleted)','libcuda.so.1;bad'):
   self.assertFalse(gate.supplement_allowed('/.singularity.d/libs/'+name,(1,2)))
  self.assertFalse(gate.supplement_allowed('/.singularity.d/libs/libcuda.so.1',None))
  self.assertFalse(gate.supplement_allowed('/tmp/libcuda.so.1',(1,2)))
 def test_both_original_and_overlay_keep_full_open_hash_inode_continuity(self):
  raw=(HERE/'runtime_gate.py').read_text()
  for text in ('os.O_RDONLY|os.O_NOFOLLOW','(before.st_dev,before.st_ino)==mapped','pin(before)==pin(os.fstat(file.fileno()))==pin(os.lstat(path))','digest.update(chunk)'):
   self.assertIn(text,raw)
 def test_entry_and_boot_only_add_authenticated_overlay_path(self):
  self.assertEqual((HERE/'native_entry.py').read_text(),(PARENT/'native_entry.py').read_text().replace("str(root/'role_boot.py')","request['role_boot_path']"))
  self.assertEqual((HERE/'role_boot.py').read_text(),(PARENT/'role_boot.py').read_text().replace("sys.path[:0]=[str(root),request['runtime_prefix']+'/lib/python3.11/site-packages']","sys.path[:0]=[request['overlay_root'],str(root),request['runtime_prefix']+'/lib/python3.11/site-packages']"))
 def test_no_scientific_worker_sampler_or_initialization_copy_or_edit(self):
  frozen=json.loads((PARENT/'FREEZE-NATIVE.json').read_text());rows={row['path']:row for row in frozen['members']}
  for name in ('native_worker.py','native_models.py','native_initialization.py','native_validator.py','selected_inputs.py','evidence_checks.py'):
   self.assertFalse((HERE/name).exists());self.assertEqual(hashlib.sha256((PARENT/name).read_bytes()).hexdigest(),rows[name]['sha256'])
  for name in ('native_entry.py','dispatch_r1.py'):ast.parse((HERE/name).read_bytes(),feature_version=(3,6))
if __name__=='__main__':
 result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Driver))
 value=dict(tests=result.testsRun,passed=result.wasSuccessful(),actual_GPU_native_model_dataset_scheduler_calls=0,sources={path.name:hashlib.sha256(path.read_bytes()).hexdigest() for path in HERE.glob('*.py')})
 with (HERE/'ARTIFICIAL-DRIVER-OVERLAY-001.json').open('x') as file:json.dump(value,file,sort_keys=True)
 raise SystemExit(0 if result.wasSuccessful() and result.testsRun==5 else 1)
