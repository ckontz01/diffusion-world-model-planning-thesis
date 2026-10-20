import ast,hashlib,importlib.util,json,sys,tempfile,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import scheduler_contract as scheduler
spec=importlib.util.spec_from_file_location('fixed_new_parent',HERE/'native_entry.py');parent=importlib.util.module_from_spec(spec);spec.loader.exec_module(parent)
class Control(unittest.TestCase):
 def test_exact_duration_binding_without_resource_or_retry_relaxation(self):
  base='JobId=123 JobName=fixed UserId=ckontzias(1201) Partition=a6000 QOS=normal-a6000 NumCPUs=8 NumNodes=1 MinMemoryNode=64G Requeue=0 ReqNodeList=gpu09 TRES=cpu=8,mem=64G,node=1,gres/gpu=1 JobState=PENDING Reason=JobHeldUser NodeList=(null) '
  for wall,text in ((840,'00:14:00'),(900,'00:15:00')):
   scheduler.validate(base+'TimeLimit='+text,'123','fixed',True,uid=1201,wall_seconds=wall)
   with self.assertRaises(ValueError):scheduler.validate(base+'TimeLimit='+text,'123','fixed',True,uid=1201,wall_seconds=900 if wall==840 else 840)
  for edit in ('Requeue=1','NumCPUs=4','MinMemoryNode=8G'):
   key=edit.split('=')[0];bad=' '.join(edit if word.startswith(key+'=') else word for word in base.split())+' TimeLimit=00:15:00'
   with self.assertRaises(ValueError):scheduler.validate(bad,'123','fixed',True,uid=1201)
  with self.assertRaises(ValueError):scheduler.validate(base+'TimeLimit=00:15:00','123','fixed',True,uid=1201,wall_seconds=True)
 def test_retained_global_tmp_is_one_inclusive_cap_not_one_cap_per_root(self):
  with tempfile.TemporaryDirectory() as folder:
   roots=[]
   for index in range(3):
    root=Path(folder)/str(index);root.mkdir();(root/'inert').write_bytes(b'ab');roots.append(str(root))
   request=dict(all_tmp_roots=roots,all_tmp_root=roots[-1])
   self.assertEqual(parent.measure_all_tmp(request,6),6)
   with self.assertRaises(ValueError):parent.measure_all_tmp(request,5)
   with self.assertRaises(ValueError):parent.measure_all_tmp(dict(request,all_tmp_roots=roots+[roots[0]]),100)
 def test_dispatch_coverage_science_and_permission_boundary_remain_explicit(self):
  text=(HERE/'dispatch_r6.py').read_text();ast.parse(text,feature_version=(3,6))
  self.assertIn("len(all_ids)==54",text);self.assertIn("'318509' not in all_ids",text)
  self.assertNotIn("['lfs','quota','-U'",text);self.assertIn('STORAGE-DISPOSITION-002.json',text)
  self.assertIn("wall_seconds=840",text);self.assertIn("all_tmp_roots=tmp_roots+[str(temporary)]",text)
  self.assertEqual(283+9*840+72*900,72643);self.assertLessEqual(72643,72900)
  self.assertIn("work_seconds=wall-180",(HERE/'native_entry.py').read_text());self.assertIn("validation_deadline=start+wall-65",(HERE/'native_entry.py').read_text())
  for path in HERE.glob('*.py'):ast.parse(path.read_bytes(),filename=str(path))
if __name__=='__main__':
 result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Control))
 value=dict(tests=result.testsRun,passed=result.wasSuccessful(),actual_scheduler_native_GPU_calls=0,sources={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in HERE.glob('*.py')})
 with (HERE/'ARTIFICIAL-CONTROL-002.json').open('x') as file:json.dump(value,file,sort_keys=True)
 raise SystemExit(0 if result.wasSuccessful() and result.testsRun==3 else 1)
