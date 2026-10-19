"""New focused ordinary artificial fixtures for job/closure/selected-row gates."""
import copy,hashlib,io,json,os,stat,sys,tempfile,time,types,unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
import scheduler_contract as scheduler
import native_entry
import selected_inputs
ROOT=Path(__file__).resolve().parent

def dispatch():
 return 'JobId=42 JobName=controlled-init-tech Partition=a6000 QOS=normal-a6000 UserId=user(1201) NumCPUs=8 NumNodes=1 MinMemoryNode=64G Requeue=0 TimeLimit=00:15:00 ReqNodeList=gpu09 ReqTRES=cpu=8,mem=64G,node=1,gres/gpu=1 JobState=PENDING Reason=JobHeldUser NodeList=(null)'

class DispatchTests(unittest.TestCase):
 def test_exact_held_and_running(self):
  scheduler.validate(dispatch(),'42','controlled-init-tech',uid=1201)
  text=dispatch().replace('ReqTRES=','AllocTRES=').replace('JobState=PENDING','JobState=RUNNING').replace('NodeList=(null)','NodeList=gpu09')
  scheduler.validate(text,'42','controlled-init-tech',False,uid=1201)
 def test_every_wrong_allocation_field(self):
  for old,new in (('JobId=42','JobId=43'),('user(1201)','user(999)'),('NumCPUs=8','NumCPUs=4'),('MinMemoryNode=64G','MinMemoryNode=128G'),('Requeue=0','Requeue=1'),('00:15:00','00:30:00'),('gres/gpu=1','gres/gpu=2'),('ReqNodeList=gpu09','ReqNodeList=gpu01'),('JobHeldUser','Priority')):
   with self.assertRaises(ValueError):scheduler.validate(dispatch().replace(old,new),'42','controlled-init-tech',uid=1201)
 def test_array_and_heterogeneous_expansion_refused(self):
  for extra in ('ArrayJobId=42','HetJobId=42','PackJobId=42'):
   with self.assertRaises(ValueError):scheduler.validate(dispatch()+' '+extra,'42','controlled-init-tech',uid=1201)
 def test_ordinary_artifact_measure_and_cap(self):
  with tempfile.TemporaryDirectory() as root:
   path=Path(root)/'ordinary';path.write_bytes(b'1234');self.assertEqual(native_entry.measure(root,4),4)
   with self.assertRaises(ValueError):native_entry.measure(root,3)
 def test_artifact_alias_is_not_followed(self):
  entry=types.SimpleNamespace(path='not-opened',stat=lambda follow_symlinks:types.SimpleNamespace(st_mode=stat.S_IFLNK,st_size=1))
  with patch.object(os,'scandir',return_value=[entry]):
   with self.assertRaises(ValueError):native_entry.measure('owned-root',9)
 def test_guard_abort_closes_the_owned_group(self):
  # Windows fixture for the POSIX primitive; no process/signal is actually used.
  resource=types.SimpleNamespace(RUSAGE_CHILDREN=0,getrusage=lambda value:types.SimpleNamespace(ru_utime=0.,ru_stime=0.,ru_maxrss=0))
  with patch.dict(sys.modules,{'resource':resource}):
   import importlib.util
   spec=importlib.util.spec_from_file_location('_artificial_owned_child',ROOT/'owned_child.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
  proc=types.SimpleNamespace(pid=999999,stdin=io.BytesIO(),stdout=io.BytesIO(b''),poll=lambda:0,wait=lambda timeout:0)
  closed=[];module.stop_owned=lambda item:closed.append(item)
  with tempfile.TemporaryDirectory() as root,patch.object(module.subprocess,'Popen',return_value=proc):
   def stop():raise ValueError('artificial output cap')
   with self.assertRaisesRegex(ValueError,'artificial output cap'):
    module.child(['fixed-child'],b'',time.monotonic()+10,time.monotonic()+15,str(Path(root)/'log'),abort=stop)
  self.assertEqual(closed,[proc])

class SelectedTests(unittest.TestCase):
 def test_only_fixed_selected_rows_without_caching_or_outcomes(self):
  reads=[];proof={'accepted':'artificial'}
  class HardLink:pass
  class Column:
   is_virtual=False;external=False
   def __init__(self,key,shape,dtype):self.key=key;self.shape=shape;self.dtype=np.dtype(dtype)
   def __getitem__(self,index):
    self_check=type(index) is int
    if not self_check:raise AssertionError('no full column/slice')
    reads.append((self.key,index))
    if self.key=='ep_offset':return np.array(index*30,dtype='<i8')
    if self.key=='ep_len':return np.array(30,dtype='<i8')
    if self.key in ('reward','success'):raise AssertionError('outcome payload forbidden')
    return np.zeros(self.shape[1:],dtype=self.dtype)
  columns={key:Column(key,(1500,)+shape,dtype) for key,shape,dtype in (('state',(7,),'<f8'),('proprio',(4,),'<f8'),('pixels',(224,224,3),'u1'),('variation.agent.color',(3,),'<f8'),('ep_len',(),'<i8'),('ep_offset',(),'<i8'),('reward',(),'<f8'),('success',(),'?'))}
  class Handle:
   def __enter__(self):return self
   def __exit__(self,*args):pass
   def keys(self):return columns.keys()
   def __getitem__(self,key):return columns[key]
   def get(self,key,getlink=False):return HardLink()
  with tempfile.TemporaryDirectory() as root:
   path=Path(root)/'artificial.h5';path.write_bytes(b'artificial only')
   guard_instance=[]
   class Guard:
    def __init__(self,task,reference,verified):
     if verified!=proof:raise ValueError('unverified identity')
     self.fd=os.open(path,os.O_RDONLY);self.base_pin={'artificial':True};self.base_version={'artificial':True};self.checked=False;guard_instance.append(self)
    def check(self):self.checked=True
    def close(self):os.close(self.fd)
   sources=[dict(task='pusht',source_key=str(i),source_global_row=i*30,goal_global_row=i*30+24,episode_id=i,start_step=0) for i in range(50)]
   episodes=[dict(task='pusht',source_key=str(i),lane=i,environment_seed=i) for i in range(50)]
   fake_h5=types.SimpleNamespace(HardLink=HardLink,File=lambda *args,**kwargs:Handle())
   with patch.object(selected_inputs,'Guard',Guard),patch.dict(sys.modules,{'h5py':fake_h5}):
    result,exposure=selected_inputs.load('pusht',sources,episodes,{},proof)
   self.assertEqual(len(result),50);self.assertTrue(guard_instance[0].checked)
   self.assertFalse(any(key in ('reward','success') for key,index in reads))
   self.assertEqual([index for key,index in reads if key=='pixels'],[i*30+24 for i in range(50)])
   self.assertEqual(exposure['whole_file_passes'],0);self.assertEqual(exposure['full_column_reads'],0)

if __name__=='__main__':
 suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(cls) for cls in (DispatchTests,SelectedTests))
 result=unittest.TextTestRunner(verbosity=2).run(suite)
 if result.testsRun!=7:raise AssertionError('all seven new focused cases must run')
 value=dict(schema='native-dispatch-closure-artificial-v1',tests=result.testsRun,passed=result.wasSuccessful(),actual_native_GPU_dataset_calls=0,
  sources={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in ('native_entry.py','owned_child.py','scheduler_contract.py','selected_inputs.py','native_validator.py','runtime_gate.py','role_boot.py')})
 with (ROOT/'ARTIFICIAL-CLOSURE-DISPATCH-001.json').open('x') as file:json.dump(value,file,sort_keys=True)
 raise SystemExit(0 if result.wasSuccessful() else 1)
