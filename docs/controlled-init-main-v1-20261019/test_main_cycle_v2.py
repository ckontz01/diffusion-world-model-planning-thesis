"""Exercise frozen R7 main two-cycle control flow with inert CPU-only doubles."""
import copy,hashlib,importlib.util,io,json,sys,tempfile,time,types,unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
HERE=Path(__file__).resolve().parent;V1=HERE.parent
WORKER=V1/'native-recovery-r7/native_worker.py'
frozen=json.loads((V1/'native-recovery-r7/FREEZE-R7.json').read_text())
reference=next(row for row in frozen['members'] if row['path']=='native_worker.py')
if hashlib.sha256(WORKER.read_bytes()).hexdigest()!=reference['sha256']:raise ValueError('exact executed R7 worker source')

class Cycle(unittest.TestCase):
 def test_original_dense_cycles_padding_terminal_stops_and_shared_block_stream(self):
  events=[];saved={};natives=[];streams=[]
  def need(value,text):
   if not value:raise ValueError(text)
  def sha(raw):return hashlib.sha256(raw).hexdigest()
  class State:
   def __init__(self,value):self.value=value
   def cpu(self):return self
   def numpy(self):return np.array([self.value],dtype=np.uint8)
  class Stream:
   def __init__(self):self.value=0
   def get_state(self):return State(self.value)
  class Templates:
   def __init__(self,request,arm):self.model_ref=dict(checkpoint_sha256='fixed-model')
   def prepare_stream(self,job):
    stream=Stream();streams.append(stream);return stream
  class Native:
   def __init__(self,task,selected,helper,temporary):
    self.lane=selected['lane'];self.native=types.SimpleNamespace(goal_state=np.zeros(2));self.initial_endpoint=np.array([self.lane]);self.goal_state=np.zeros(2)
    self.reset_lifecycle=dict(terminated=self.lane==1);self.clock=0.;self.precision_report={};self.default_state={};self.assigned={};self.initial_integrations=0;self.canonical_refresh_calls=0
    self.initial_info=dict(pixels=np.zeros((1,1,1),dtype='u1'));self.render_calls=0;self.auxiliary_target={};self.steps=[];self.closed=False;natives.append(self)
   def step(self,action,step):
    if self.lane==1 or (self.lane==0 and self.steps and self.steps[-1]==3):raise AssertionError('no physical command after terminal')
    self.steps.append(step);events.append(('step',self.lane,step));self.render_calls+=1
    return self.initial_info,dict(terminated=self.lane==0 and step==3,native_success=False)
   def close(self):self.closed=True
  class Lane:
   def __init__(self,templates,native,generator,job):self.native=native;self.generator=generator;self.calls=[];self.initial_images={};self.closed=False
   def plan(self,info,cycle,padding=False):
    events.append(('plan',self.native.lane,cycle,padding,self.generator.value));self.calls.append(dict(proposal_rng_before=np.array([self.generator.value],dtype=np.uint8)));self.generator.value+=1;return np.zeros(2)
   def action(self,info):return np.zeros(2)
   def close(self):self.closed=True
  def write(path,value):saved[path.name]=copy.deepcopy(value);return dict(path=path.name,bytes=1,sha256='synthetic')
  def source_module(name,path,digest):return types.SimpleNamespace(native_success=lambda task,endpoint,goal:int(endpoint[0])==1)
  coefficients=dict(status='RECONSTRUCTED_PREPROCESSING_INDEPENDENT_REPEAT_VERIFIED',roles={'producer':{'coefficients':{}}})
  models=types.SimpleNamespace(Templates=Templates,Lane=Lane,pinned=lambda *args:(io.StringIO(json.dumps(coefficients)),None),source_module=source_module)
  fake_torch=types.SimpleNamespace(__version__='2.5.1+cu121',cuda=types.SimpleNamespace(is_available=lambda:True,device_count=lambda:1,get_device_name=lambda index:'NVIDIA RTX 6000 Ada Generation',manual_seed_all=lambda value:None),set_num_threads=lambda value:None,manual_seed=lambda value:None,use_deterministic_algorithms=lambda value:None,backends=types.SimpleNamespace(cudnn=types.SimpleNamespace(benchmark=None,deterministic=None)))
  modules={'torch':fake_torch,'resource':types.SimpleNamespace(RUSAGE_SELF=0,getrusage=lambda value:types.SimpleNamespace(ru_maxrss=1)),
   'sealed_records':types.SimpleNamespace(need=need,sha=sha,write=write,read=lambda path,row:saved[path.name]),'native_models':models,
   'native_initialization':types.SimpleNamespace(Native=Native,public_snapshot=lambda *args:{}),
   'selected_inputs':types.SimpleNamespace(load=lambda *args:([dict(lane=i,source={'source_key':'fixed:'+str(i)},environment_seed=i,start={},goal={'state':np.zeros(2),'pixels':np.zeros((1,),dtype='u1')}) for i in range(50)],{})),
   'runtime_gate':types.SimpleNamespace(verify=lambda *args,**kwargs:{'synthetic-only':True})}
  with tempfile.TemporaryDirectory() as folder,patch.dict(sys.modules,modules),patch.object(np,'__version__','2.2.6'):
   spec=importlib.util.spec_from_file_location('inert_main_worker',WORKER);worker=importlib.util.module_from_spec(spec);spec.loader.exec_module(worker)
   request=dict(work_deadline=time.monotonic()+30,task='pusht',job={'planner_seed':123},kind='main',arm_order=['velocity','gaussian'],runtime_binding={},own_sources=[],runtime_evidence_root='synthetic',contracts_source={'path':'inert','sha256':'inert'},coefficient_reference={'path':'inert','sha256':'inert'},episodes=[dict(arm='velocity')],inputs={'tasks':{'pusht':{'dataset':{'historical_bytes':0}}}},sources=[],content_proof={'verified':{'pusht':{}}},fresh_helper={'path':'inert','sha256':'inert'},temporary_root='inert',block=6101,runtime_binding_sha256='fixed',source_bundle_sha256='fixed',adapter_sha256='fixed',output=folder)
   with patch.object(worker.sys,'version_info',(3,11,10)),patch.object(worker,'numeric',return_value={}),patch.object(worker,'rngs',return_value={}):worker.main(request,0)
  plans=[row for row in events if row[0]=='plan'];self.assertEqual(len(plans),100);self.assertEqual([row[2] for row in plans],[0]*50+[1]*50)
  self.assertEqual([row[4] for row in plans],list(range(100)));self.assertEqual(len(streams),1)
  self.assertEqual(natives[0].steps,[1,2,3]);self.assertEqual(natives[1].steps,[])
  for native in natives[2:]:self.assertEqual(native.steps,list(range(1,51)))
  self.assertTrue(all(native.closed for native in natives));self.assertTrue(plans[51][3]);self.assertTrue(plans[50][3]);self.assertFalse(plans[0][3])
  self.assertEqual(len(saved),50);self.assertTrue(all(len(value['calls'])==2 for value in saved.values()))

if __name__=='__main__':
 result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Cycle))
 value=dict(tests=result.testsRun,passed=result.wasSuccessful(),frozen_worker_sha256=reference['sha256'],scope='unchanged R7 main writer control flow only; synthetic Torch, NumPy version gate, models, sampler, native, data, runtime, record writer and process metrics explicitly substituted; zero actual native/model/GPU/data reads',actual_native_GPU_model_dataset_calls=0,test_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
 with (HERE/'ARTIFICIAL-MAIN-CYCLE-002.json').open('x') as file:json.dump(value,file,sort_keys=True)
 raise SystemExit(0 if result.wasSuccessful() else 1)
