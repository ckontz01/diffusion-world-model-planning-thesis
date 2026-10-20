"""Own-mapping namespace/range guards only; no actual context or memory read."""
import ast,copy,hashlib,importlib.util,json,sys,types,unittest
from pathlib import Path
from unittest.mock import patch
HERE=Path(__file__).resolve().parent
with patch.dict(sys.modules,{'resource':types.SimpleNamespace()}):
 spec=importlib.util.spec_from_file_location('fixed_probe_role',HERE/'probe_role.py');probe=importlib.util.module_from_spec(spec);spec.loader.exec_module(probe)
class Focused(unittest.TestCase):
 def row(self):return dict(path='/memfd:/.glXXXXXX (deleted)',permissions='r-xp',inode=99,start=4096,end=8192,offset=0)
 def test_exact_finite_own_readexecute_mapping(self):self.assertEqual(probe.validate_mapping(self.row()),4096)
 def test_unrelated_writable_zero_boolean_and_huge_ranges_refused(self):
  changes=[('path','/other (deleted)'),('path','/memfd:arbitrary (deleted)'),('permissions','rwxp'),('permissions','rw-p'),('inode',0),('inode',True),('start',True),('offset',1),('start',1),('end',4096),('end',4096+4096*4096)]
  for key,value in changes:
   row=self.row();row[key]=value
   with self.assertRaises(ValueError):probe.validate_mapping(row)
 def test_self_only_no_models_dataset_simulator_or_permission_changes(self):
  text=(HERE/'probe_role.py').read_text();self.assertIn("'/proc/self/mem'",text);self.assertNotIn('/dev/mem',text.replace('or /dev/mem',''))
  tree=ast.parse(text);calls=[node for node in ast.walk(tree) if isinstance(node,ast.Call)]
  self.assertFalse(any(isinstance(node.func,ast.Attribute) and node.func.attr in ('MjModel','Renderer','step','chmod','chown','setuid') for node in calls))
  self.assertNotIn('torch.load',text);self.assertNotIn('h5py.File',text)
 def test_host_entry_python36_and_two_owned_fresh_roles(self):
  text=(HERE/'probe_entry.py').read_text();ast.parse(text,feature_version=(3,6));self.assertIn('for ordinal in range(2)',text);self.assertIn('deadline+3',text);self.assertIn('no_OOM',text)
if __name__=='__main__':
 result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Focused))
 value=dict(tests=result.testsRun,passed=result.wasSuccessful(),actual_native_model_GPU_memory_reads=0,source_hashes={name:hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in ('probe_role.py','probe_entry.py','test_probe.py')})
 with (HERE/'ARTIFICIAL-PROBE-001.json').open('x') as file:json.dump(value,file,sort_keys=True)
 raise SystemExit(0 if result.wasSuccessful() and result.testsRun==4 else 1)
