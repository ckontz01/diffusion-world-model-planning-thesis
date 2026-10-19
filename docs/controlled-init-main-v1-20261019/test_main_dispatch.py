"""Artificial fixed-grid/held scheduler tests. No native/model/data execution."""
import ast,contextlib,copy,hashlib,importlib.util,io,json,os,sys,tempfile,types,unittest
from pathlib import Path
from unittest.mock import patch
HERE=Path(__file__).resolve().parent;V1=HERE.parent
sys.path.insert(0,str(HERE))
from main_contract import grid_from_bytes,request_for,gpu_bound,sha
from main_gate import terminal_rows,IDS
fake_resource=types.SimpleNamespace(RLIMIT_AS=1,RLIMIT_CORE=2,setrlimit=lambda *args:None)
with patch.dict(sys.modules,{'resource':fake_resource}):
 spec=importlib.util.spec_from_file_location('synthetic_main_dispatch',HERE/'dispatch_main.py');dispatch=importlib.util.module_from_spec(spec);spec.loader.exec_module(dispatch)

class Main(unittest.TestCase):
 def setUp(self):self.grid=grid_from_bytes((V1/'native-execution/inputs/GRID.json').read_bytes())
 def template(self):
  return dict(overlay_roots=[str(V1/'native-recovery-r6')],code_root=str(V1/'native-execution'),adapter_sha256='fixed-adapter',coefficient_reference={'sha256':'same-coefficients'},runtime_binding_sha256='same-runtime',inputs={'models':'same-18-fixed-proposers-3-world-models'},job_id='OLD',CPUs=[1],work_deadline=1,validation_deadline=2,prior_initial_rng=[9])
 def paths(self,index):
  root='/synthetic/main-'+str(index);return dict(root=root,output=root+'/records',controls=root+'/controls',tmp='/synthetic/tmp/'+str(index),all_tmp='/synthetic/tmp',permit='/synthetic/permit-'+str(index))
 def test_all_72_requests_preserve_full_integer_seeds_and_original_grid(self):
  before=copy.deepcopy(self.grid);template=self.template();old=copy.deepcopy(template)
  controls=[self.paths(i)['controls'] for i in range(72)];episodes=[]
  for index in range(72):
   value=request_for(self.grid,template,index,self.paths(index),'new-bundle',[],['/old/tmp','/synthetic/tmp'],controls,'/synthetic/code')
   self.assertEqual(value['job'],self.grid['ordered_jobs'][index]);self.assertFalse(value['job']['execution_enabled'])
   self.assertEqual(value['arm_order'],self.grid['ordered_jobs'][index]['arm_order']);self.assertIsNone(value['resume_block']);self.assertEqual(value['wall_seconds'],900)
   self.assertNotIn('job_id',value);self.assertNotIn('prior_initial_rng',value);self.assertEqual(value['kind'],'main');episodes+=value['episodes']
   self.assertTrue(all(type(seed) is int for seed in value['job']['proposal_seeds'].values()))
  self.assertEqual(len(episodes),7200);self.assertEqual(len({row['episode_index'] for row in episodes}),7200)
  self.assertEqual(self.grid,before);self.assertEqual(template,old)
 def test_changed_grid_bytes_or_invalid_job_refused(self):
  raw=(V1/'native-execution/inputs/GRID.json').read_bytes()
  with self.assertRaisesRegex(ValueError,'GRID'):grid_from_bytes(raw+b' ')
  for index in (True,-1,72):
   with self.assertRaises(ValueError):request_for(self.grid,self.template(),index,self.paths(0),'x',[],[],[],'x')
 def test_full_future_time_includes_every_failed_second(self):
  self.assertEqual(gpu_bound(390,[840]*9),72750)
  for prior,durations in ((0,[840]*9),(390,[841]*9),(390,[True]*9),(390,[1]*8)):
   with self.assertRaises(ValueError):gpu_bound(prior,durations)
 def account(self,states=None):
  return '\n'.join(job+'|controlled-init-r7-tech-'+str(index).zfill(2)+'|'+(states or {}).get(job,'COMPLETED')+'|0:0|300|8|cpu=8,mem=64G,node=1,gres/gpu=1|gpu09' for index,job in enumerate(IDS))+'\n'
 def test_terminal_coverage_live_failed_missing_duplicate_and_resource_mismatch_stop(self):
  rows=terminal_rows(self.account(),IDS);self.assertEqual(len(rows),9)
  variants=[self.account({IDS[0]:'RUNNING'}),self.account({IDS[0]:'FAILED'}),'\n'.join(self.account().splitlines()[:-1]),self.account()+self.account().splitlines()[0],self.account().replace('mem=64G','mem=8G'),self.account().replace('gres/gpu=1','gres/gpu=2'),self.account().replace('|0:0|','|1:0|')]
  for value in variants:
   with self.assertRaises(ValueError):terminal_rows(value,IDS)
 def test_all_72_held_before_first_release_serial_across_every_batch(self):
  with tempfile.TemporaryDirectory() as folder:
   root=Path(folder);(root/'dispatch').mkdir();plan=dict(source_bundle_sha256='artificial',cluster='artificial',entry_path='/fixed/r7/native_entry.py',study_root=str(root),code_root=str(root),jobs=[])
   controls=[self.paths(i)['controls'] for i in range(72)];bundle='artificial';submitted=[];released=[]
   for index in range(72):
    paths=self.paths(index);paths['permit']=str(root/'dispatch'/('PERMIT-'+str(index)+'.json'))
    value=request_for(self.grid,self.template(),index,paths,bundle,[],['/synthetic/tmp'],controls,str(root));raw=(json.dumps(value,sort_keys=True)+'\n').encode();path=root/'dispatch'/('request-'+str(index)+'.json');path.write_bytes(raw)
    plan['jobs'].append(dict(index=index,job_name=value['job_name'],request_path=str(path),request_sha256=sha(raw),controls=value['controls'],root=value['run_root']))
   def run(argv,**kwargs):
    if argv[0]=='sbatch':
     index=len(submitted);self.assertIn('--hold',argv);self.assertIn('--no-requeue',argv);self.assertIn('--time=15',argv)
     if index:self.assertIn('--dependency=afterok:'+str(900000+index-1),argv)
     submitted.append(argv);text=str(900000+index)+';artificial\n'
    elif argv[0]=='scontrol' and 'show' in argv:
     job=argv[-2];index=int(job)-900000;text='JobId='+job+' JobName=controlled-init-main-'+str(index).zfill(2)+' Partition=a6000 QOS=normal-a6000 UserId=user(1201) NumCPUs=8 NumNodes=1 MinMemoryNode=64G Requeue=0 TimeLimit=00:15:00 ReqNodeList=gpu09 ReqTRES=cpu=8,mem=64G,node=1,gres/gpu=1 JobState=PENDING Reason=JobHeldUser NodeList=(null)'
    elif argv[0]=='squeue':text='\n'.join(job+'|PENDING|(JobHeldUser)' for job in argv[argv.index('-j')+1].split(','))+'\n'
    elif argv[0]=='scontrol' and 'release' in argv:
     self.assertEqual(len(submitted),72);self.assertTrue((root/'dispatch/DISPATCH.json').exists());released.append(argv[-1]);text=''
    else:raise AssertionError('unexpected synthetic scheduler command '+repr(argv))
    return types.SimpleNamespace(returncode=0,stdout=text.encode(),stderr=b'')
   with patch.object(dispatch,'configure',return_value=None),patch.object(dispatch,'load',return_value=(root,root,plan)),patch.object(dispatch.subprocess,'run',side_effect=run),patch.object(os,'getuid',return_value=1201,create=True),contextlib.redirect_stdout(io.StringIO()):
    with self.assertRaises(FileNotFoundError):dispatch.release_batch(dict(bundle=bundle,batch=0))
    for batch in range(9):dispatch.submit_batch(dict(bundle=bundle,batch=batch))
    self.assertEqual(released,[]);dispatch.seal(dict(bundle=bundle))
    for batch in range(9):dispatch.release_batch(dict(bundle=bundle,batch=batch))
   self.assertEqual(released,[str(900000+i) for i in range(72)]);self.assertTrue((root/'dispatch/RELEASED.json').is_file())
   final=json.loads((root/'dispatch/DISPATCH.json').read_text());self.assertTrue(final['main_submitted']);self.assertFalse(final['main_released'])
 def test_all_new_login_sources_parse_python36_and_no_technical_pro_call(self):
  for name in ('main_contract.py','main_gate.py','dispatch_main.py'):
   raw=(HERE/name).read_bytes();ast.parse(raw,filename=name,feature_version=(3,6));self.assertNotIn(b'lfs quota -U',raw)
  text=(HERE/'dispatch_main.py').read_text();self.assertNotIn('scancel',text);self.assertNotIn('manual_seed',text);self.assertNotIn('torch.load',text)

if __name__=='__main__':
 result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Main))
 value=dict(tests=result.testsRun,passed=result.wasSuccessful(),scope='actual unchanged public GRID control bytes; synthetic scheduler/subprocess/affinity/resource/load bindings only; no real native/model/data/scheduler operation',native_GPU_model_dataset_calls=0,source_hashes={name:sha((HERE/name).read_bytes()) for name in ('main_contract.py','main_gate.py','dispatch_main.py','test_main_dispatch.py')})
 with (HERE/'ARTIFICIAL-MAIN-DISPATCH-001.json').open('x') as file:json.dump(value,file,sort_keys=True)
 raise SystemExit(0 if result.wasSuccessful() and result.testsRun==6 else 1)
