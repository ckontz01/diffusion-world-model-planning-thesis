"""Focused artificial absence/mutation tests; no actual HDF5 payload read."""
import ast,hashlib,importlib.util,json,os,sys,tempfile,types,unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
HERE=Path(__file__).resolve().parent;OLD=HERE.parent/'native-execution';R1=HERE.parent/'native-recovery-r1'
sys.path.insert(0,str(OLD))
with patch.dict(sys.modules,{'content_guard_v2':types.SimpleNamespace(Guard=None)}):
 spec=importlib.util.spec_from_file_location('_new_schema_reader',HERE/'selected_inputs.py');reader=importlib.util.module_from_spec(spec);spec.loader.exec_module(reader)
class Schema(unittest.TestCase):
 def exercise(self,changed=None):
  schema=json.loads((HERE/'DATASET-SCHEMA-001.json').read_text())['tasks']['pusht'];fields={row['name']:row for row in schema['fields']};reads=[]
  class HardLink:pass
  class Column:
   is_virtual=False;external=False
   def __init__(self,key):self.key=key;self.shape=fields[key]['shape'];self.dtype=np.dtype(fields[key]['dtype'])
   def __getitem__(self,index):
    if type(index) is not int:raise AssertionError('no slices/full columns')
    reads.append((self.key,index))
    if self.key=='ep_offset':return np.array(index*30,dtype=self.dtype)
    if self.key=='ep_len':return np.array(30,dtype=self.dtype)
    if self.key not in ('state','proprio','pixels'):raise AssertionError('no other values')
    return np.zeros(self.shape[1:],dtype=self.dtype)
  class Handle:
   def __enter__(self):return self
   def __exit__(self,*args):pass
   def keys(self):return changed if changed is not None else fields.keys()
   def __getitem__(self,key):return Column(key)
   def get(self,key,getlink=False):return HardLink()
  with tempfile.TemporaryDirectory() as folder:
   path=Path(folder)/'inert';path.write_bytes(b'inert')
   class Guard:
    def __init__(self,*args,**kwargs):self.fd=os.open(path,os.O_RDONLY);self.base_pin={};self.base_version={}
    def check(self):pass
    def close(self):os.close(self.fd)
   sources=[dict(task='pusht',source_key=str(i),source_global_row=i*30,goal_global_row=i*30+24,episode_id=i,start_step=0) for i in range(50)]
   episodes=[dict(task='pusht',source_key=str(i),lane=i,environment_seed=i) for i in range(50)]
   with patch.object(reader,'Guard',Guard),patch.dict(sys.modules,{'h5py':types.SimpleNamespace(HardLink=HardLink,File=lambda *args,**kwargs:Handle())}):
    values,exposure=reader.load('pusht',sources,episodes,{'path':schema['path']},{'expected_sha256':schema['expected_content_sha256']})
   return values,exposure,reads
 def test_authenticated_empty_map_no_invented_values_or_extra_columns(self):
  values,exposure,reads=self.exercise();self.assertEqual(len(values),50)
  self.assertEqual(exposure['recorded_variation_columns'],[]);self.assertEqual(exposure['whole_file_passes'],0)
  for value in values:self.assertEqual(value['variation_options'],dict(variation=[],variation_values={}))
  self.assertEqual({key for key,index in reads},{'ep_len','ep_offset','state','proprio','pixels'})
  self.assertEqual([index for key,index in reads if key=='pixels'],[i*30+24 for i in range(50)])
 def test_missing_required_schema_or_unbound_variation_is_not_silently_ignored(self):
  schema=json.loads((HERE/'DATASET-SCHEMA-001.json').read_text())['tasks']['pusht'];keys=[row['name'] for row in schema['fields']]
  for changed in ([key for key in keys if key!='state'],keys+['variation.agent.color']):
   with self.assertRaisesRegex(ValueError,'complete exact'):self.exercise(changed)
 def test_actual_schema_has_no_recorded_variations_and_no_payload_exposure(self):
  evidence=json.loads((HERE/'DATASET-SCHEMA-001.json').read_text())
  self.assertEqual(evidence['outcome_pixel_or_column_values_read'],0)
  for task in ('cube','pusht','reacher'):
   self.assertEqual(evidence['tasks'][task]['recorded_variation_columns'],[]);self.assertEqual(evidence['tasks'][task]['whole_file_passes'],0)
 def test_bound_native_construction_models_worker_and_checker_unchanged(self):
  frozen=json.loads((OLD/'FREEZE-NATIVE.json').read_text());rows={row['path']:row for row in frozen['members']}
  for name in ('native_initialization.py','native_models.py','native_worker.py','native_validator.py','evidence_checks.py'):
   self.assertFalse((HERE/name).exists());self.assertEqual(hashlib.sha256((OLD/name).read_bytes()).hexdigest(),rows[name]['sha256'])
 def test_overlay_chain_keeps_the_tested_R1_driver_binding(self):
  self.assertEqual((HERE/'role_boot.py').read_text(),(R1/'role_boot.py').read_text().replace("sys.path[:0]=[request['overlay_root'],str(root),request['runtime_prefix']+'/lib/python3.11/site-packages']","sys.path[:0]=request['overlay_roots']+[str(root),request['runtime_prefix']+'/lib/python3.11/site-packages']"))
  ast.parse((HERE/'dispatch_r2.py').read_bytes(),feature_version=(3,6))
if __name__=='__main__':
 result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Schema))
 value=dict(tests=result.testsRun,passed=result.wasSuccessful(),actual_GPU_native_model_dataset_scheduler_calls=0,sources={path.name:hashlib.sha256(path.read_bytes()).hexdigest() for path in HERE.glob('*.py')})
 with (HERE/'ARTIFICIAL-SCHEMA-READER-002.json').open('x') as file:json.dump(value,file,sort_keys=True)
 raise SystemExit(0 if result.wasSuccessful() and result.testsRun==5 else 1)
