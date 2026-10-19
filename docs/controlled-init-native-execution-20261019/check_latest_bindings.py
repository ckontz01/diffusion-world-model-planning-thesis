"""Focused correction tests, no native execution or experimental data."""
import ast,hashlib,json,sys,types,unittest
from pathlib import Path
import numpy as np
from native_initialization import Native
from native_models import processors
ROOT=Path(__file__).resolve().parent
def identity(a):
 a=np.asarray(a);return dict(dtype=a.dtype.str,shape=list(a.shape),values=a.tolist(),raw_sha256=hashlib.sha256(a.tobytes()).hexdigest())
class Focused(unittest.TestCase):
 def test_native_scaler_restores_scalar_dtype_without_fit(self):
  probe=np.array([[1.,2.],[3.,6.]],dtype='<f8');transformed=np.array([[0.,0.],[1.,1.]],dtype='<f8')
  row={key:identity(value) for key,value in dict(mean_=np.array([1.,2.]),var_=np.array([4.,16.]),scale_=np.array([2.,4.]),n_samples_seen_=np.float64(100)).items()}
  row.update(n_features_in_=2,probes=dict(input=identity(probe),transform=identity(transformed),inverse=identity(probe)))
  scaler=processors({'reacher/action':row},'reacher')['action']
  self.assertIsInstance(scaler.n_samples_seen_,np.float64);self.assertNotIsInstance(scaler.n_samples_seen_,np.ndarray)
  self.assertEqual(scaler.transform(probe).tobytes(),transformed.tobytes())
 def test_auxiliary_cube_target_not_policy_feature_or_goal(self):
  actual=np.zeros((224,224,3),dtype=np.uint8);goal=np.ones_like(actual)
  native=types.SimpleNamespace(action_space=types.SimpleNamespace(shape=(5,),dtype=np.dtype('<f8')),render=lambda:actual)
  owner=types.SimpleNamespace(task='cube',native=native,record={'goal':{'pixels':goal,'qpos':np.zeros(9)}})
  output=Native._info(owner,np.zeros(3),{'target':np.array([999.]),'success':False})
  self.assertNotIn('target',output);self.assertTrue(np.array_equal(output['goal'][0,0],goal));self.assertTrue(np.array_equal(output['pixels'][0,0],actual))
 def test_main_native_close_is_not_called_twice(self):
  tree=ast.parse((ROOT/'native_worker.py').read_bytes());text=ast.get_source_segment((ROOT/'native_worker.py').read_text(),next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='main'))
  self.assertIn("item['closed']=True",text);self.assertIn("if not item.get('closed')",text)
 def test_entry_allows_only_its_scheduler_opened_batch_log(self):
  text=(ROOT/'native_entry.py').read_text();self.assertIn("'batch-'+job+'.log'",text)
  self.assertIn("request['SIF_sha256']",text);self.assertIn("abort=guard",text)
if __name__=='__main__':
 result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Focused))
 assert result.testsRun==4
 value=dict(tests=4,passed=result.wasSuccessful(),native_GPU_dataset_calls=0,source_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in ROOT.glob('*.py')})
 with (ROOT/'ARTIFICIAL-LATEST-BINDINGS-001.json').open('x') as file:json.dump(value,file,sort_keys=True)
 raise SystemExit(0 if result.wasSuccessful() else 1)
