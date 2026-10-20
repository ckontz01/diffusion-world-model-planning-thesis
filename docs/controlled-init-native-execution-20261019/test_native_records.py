"""New artificial-only focused tests. No dataset/model/native imports."""
import ast,hashlib,io,json,tempfile,unittest,zipfile
from pathlib import Path
import numpy as np
import sealed_records as records
ROOT=Path(__file__).resolve().parent
class Focused(unittest.TestCase):
 def test_unsorted_nested_keys_lossless(self):
  item={'z':np.arange(7,dtype='<f8'),'a':{'z':np.arange(4,dtype='<f4'),'b':[np.array([True]),np.zeros((224,224,3),dtype=np.uint8)]}}
  saved=records.decode(records.encode(item))
  for before,after in ((item['z'],saved['z']),(item['a']['z'],saved['a']['z']),(item['a']['b'][0],saved['a']['b'][0])):
   self.assertEqual(before.dtype.str,after.dtype.str);self.assertEqual(before.tobytes(),after.tobytes())
 def test_exclusive_and_changed_closed_record(self):
  with tempfile.TemporaryDirectory() as directory:
   path=Path(directory)/'record.zip';expected=records.write(path,{'v':np.arange(6)})
   self.assertEqual(records.read(path,expected)['v'].tolist(),list(range(6)))
   with self.assertRaises(FileExistsError):records.write(path,{'v':0})
   with path.open('ab') as file:file.write(b'x')
   with self.assertRaises(ValueError):records.read(path,expected)
 def test_caps_and_forbidden_values_before_write(self):
  for item in (np.zeros(1500001,dtype='u1'),np.array([object()]),np.array([float('nan')]),{'x':float('inf')},{0:'bad'}):
   with self.assertRaises((ValueError,TypeError)):records.encode(item)
 def test_corruption_and_extra_members(self):
  good=records.encode({'value':np.array([1.])})
  with zipfile.ZipFile(io.BytesIO(good)) as source:
   members=[(name,source.read(name)) for name in source.namelist()]
  for extra,mutate in ((True,False),(False,True)):
   stream=io.BytesIO()
   with zipfile.ZipFile(stream,'w') as target:
    for name,raw in members:target.writestr(name,raw[:-1]+bytes([raw[-1]^1]) if mutate and name.endswith('.npy') else raw)
    if extra:target.writestr('unreferenced',b'x')
   with self.assertRaises(ValueError):records.decode(stream.getvalue())
 def test_duplicate_json_rejected(self):
  stream=io.BytesIO()
  with zipfile.ZipFile(stream,'w') as archive:archive.writestr('record.json',b'{"v":1,"v":2}')
  with self.assertRaises(ValueError):records.decode(stream.getvalue())
 def test_npy_shape_bomb_refused_before_load(self):
  stream=io.BytesIO();np.lib.format.write_array_header_1_0(stream,dict(descr='<f8',fortran_order=False,shape=(10**12,)))
  raw=stream.getvalue();name='array-0000.npy'
  doc={'__array__':name,'bytes':len(raw),'sha256':records.sha(raw),'dtype':'<f8','shape':[10**12]}
  output=io.BytesIO()
  with zipfile.ZipFile(output,'w') as archive:archive.writestr('record.json',json.dumps(doc));archive.writestr(name,raw)
  original=np.load
  try:
   np.load=lambda *a,**k:(_ for _ in ()).throw(AssertionError('must not allocate'))
   with self.assertRaises(ValueError):records.decode(output.getvalue())
  finally:np.load=original
 def test_reacher_hooks_owned_recompiled_env(self):
  tree=ast.parse((ROOT/'native_initialization.py').read_text())
  cls=next(node for node in ast.walk(tree) if isinstance(node,ast.ClassDef) and node.name=='ObservedReacher')
  compile_method=next(node for node in cls.body if isinstance(node,ast.FunctionDef) and node.name=='compile_model')
  text=ast.get_source_segment((ROOT/'native_initialization.py').read_text(),compile_method)
  self.assertLess(text.index('super().compile_model'),text.index('actual_reset='))
  self.assertIn('this.dmc_env.reset=reset;this.dmc_env.step=repeat',text)
 def test_selected_reader_no_full_column_or_outcomes(self):
  tree=ast.parse((ROOT/'selected_inputs.py').read_text())
  names={node.attr for node in ast.walk(tree) if isinstance(node,ast.Attribute)}
  self.assertNotIn('verify_once',names);self.assertNotIn('read_column',names)
  self.assertNotIn('fit',names)
if __name__=='__main__':
 suite=unittest.defaultTestLoader.loadTestsFromTestCase(Focused);result=unittest.TextTestRunner(verbosity=2).run(suite)
 evidence=dict(schema='native-record-focused-artificial-v1',tests=result.testsRun,passed=result.wasSuccessful(),native_data_model_calls=0,
  sources={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in ('sealed_records.py','native_initialization.py','selected_inputs.py','test_native_records.py')})
 with (ROOT/'ARTIFICIAL-NATIVE-RECORDS-001.json').open('x') as file:json.dump(evidence,file,sort_keys=True)
 raise SystemExit(0 if result.wasSuccessful() else 1)
