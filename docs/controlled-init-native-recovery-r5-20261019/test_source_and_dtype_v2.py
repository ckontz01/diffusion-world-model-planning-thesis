import ast,hashlib,importlib.util,json,sys,tempfile,time,types,unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
HERE=Path(__file__).resolve().parent;OLD=HERE.parent/'native-execution'
sys.path.append(str(OLD))
import native_models as models
import evidence_checks as checks
class Bindings(unittest.TestCase):
 def test_exact_source_import_order_no_cache_deletion_or_model_forward(self):
  root='/lustreFS/data/superworld/ckontzias/thesis/src/hi-lewm/third_party/lewm/'
  request=dict(BASE='/lustreFS/data/superworld/ckontzias/thesis',own_sources=[dict(path=root+name+'.py',sha256=digest,bytes=1) for name,digest in models.WORLD_SOURCE_SHA.items()])
  calls=[]
  with patch.object(models,'source_module',side_effect=lambda *args:calls.append(args) or types.SimpleNamespace()):
   models.bind_world_sources(request)
  self.assertEqual([row[0] for row in calls],['utils','module','jepa'])
  for row in calls:self.assertEqual(row[2],models.WORLD_SOURCE_SHA[row[0]])
  with patch.dict(sys.modules,{'jepa':types.ModuleType('not-pinned')}),patch.object(models,'source_module',return_value=types.SimpleNamespace()):
   with self.assertRaises(ValueError):models.bind_world_sources(request)
 def test_native_PushT_F64_is_exact_recorded_F32_conversion_not_result_repair(self):
  requested={'state':np.array([1.1,2,3,4,1.5,6,7],dtype=np.float32),'proprio':np.array([1.1,2,6,7],dtype=np.float32)}
  actual={key:value.astype(np.float64) for key,value in requested.items()}
  checks.assigned_numeric('pusht',actual,requested)
  bad={key:value.copy() for key,value in actual.items()};bad['state'][0]=np.nextafter(bad['state'][0],np.inf)
  with self.assertRaises(ValueError):checks.assigned_numeric('pusht',bad,requested)
  with self.assertRaises(ValueError):checks.assigned_numeric('pusht',requested,requested)
  self.assertEqual(requested['state'].dtype,np.float32);self.assertEqual(actual['state'].dtype,np.float64)
 def test_other_task_dtype_threshold_and_source_semantics_stay_strict(self):
  request={'qpos':np.array([1.,2.],dtype=np.float64)}
  checks.assigned_numeric('reacher',request,request)
  with self.assertRaises(ValueError):checks.assigned_numeric('reacher',{'qpos':request['qpos'].astype(np.float32)},request)
  old=ast.parse((OLD/'evidence_checks.py').read_bytes());new=ast.parse((HERE/'evidence_checks.py').read_bytes())
  for name in ('same','check_calls','technical_trace','paired_repeat'):
   a=next(node for node in old.body if isinstance(node,ast.FunctionDef) and node.name==name);b=next(node for node in new.body if isinstance(node,ast.FunctionDef) and node.name==name)
   self.assertEqual(ast.dump(a,include_attributes=False),ast.dump(b,include_attributes=False))
 def test_neural_lane_unchanged_and_single_parent_metered_publication(self):
  old=ast.parse((OLD/'native_models.py').read_bytes());new=ast.parse((HERE/'native_models.py').read_bytes())
  a=next(node for node in old.body if isinstance(node,ast.ClassDef) and node.name=='Lane');b=next(node for node in new.body if isinstance(node,ast.ClassDef) and node.name=='Lane')
  self.assertEqual(ast.dump(a,include_attributes=False),ast.dump(b,include_attributes=False))
  frozen=json.loads((OLD/'FREEZE-NATIVE.json').read_text());rows={row['path']:row for row in frozen['members']}
  for name in ('native_worker.py','native_initialization.py','native_validator.py'):
   self.assertFalse((HERE/name).exists());self.assertEqual(hashlib.sha256((OLD/name).read_bytes()).hexdigest(),rows[name]['sha256'])
  for path in HERE.glob('*.py'):ast.parse(path.read_bytes(),filename=str(path))
  ast.parse((HERE/'dispatch_r5.py').read_bytes(),feature_version=(3,6))
 def test_parent_metered_child_controls_are_valid_JSON(self):
  sys.path.insert(0,str(HERE.parent/'cpu-stage'))
  spec=importlib.util.spec_from_file_location('_publisher_fixture',HERE/'publish_r5.py');publisher=importlib.util.module_from_spec(spec);spec.loader.exec_module(publisher)
  with tempfile.TemporaryDirectory() as folder:
   publisher.HERE=Path(folder);publisher.DEADLINE=time.monotonic()+10
   raw=publisher.command('INERTFIXTURE',[sys.executable,'-I','-S','-B','-c','print("inert")'],3)
   self.assertEqual(raw.strip(),b'inert')
   control=json.loads((Path(folder)/'publication-controls/CINATIVER5PUBINERTFIXTURE.json').read_text())
   self.assertEqual(control['returncode'],0);self.assertTrue(control['parent_metered_not_separately_recharged'])

if __name__=='__main__':
 result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Bindings))
 value=dict(tests=result.testsRun,passed=result.wasSuccessful(),actual_Torch_model_native_dataset_scheduler_calls=0,source_preload_and_exact_numeric_dtype_bridge_only=True,
  sources={path.name:hashlib.sha256(path.read_bytes()).hexdigest() for path in HERE.glob('*.py')})
 with (HERE/'ARTIFICIAL-SOURCE-DTYPE-002.json').open('x') as file:json.dump(value,file,sort_keys=True)
 raise SystemExit(0 if result.wasSuccessful() and result.testsRun==5 else 1)
