"""Tiny artificial nine-job scheduler composition, never actual job execution."""
import ast,base64,contextlib,hashlib,importlib.util,io,json,os,sys,tempfile,types,unittest
from pathlib import Path
from unittest.mock import patch
HERE=Path(__file__).resolve().parent
fake_resource=types.SimpleNamespace(RLIMIT_AS=1,RLIMIT_CORE=2,setrlimit=lambda *args:None)
with patch.dict(sys.modules,{'resource':fake_resource}):
 spec=importlib.util.spec_from_file_location('_artificial_dispatch',HERE/'dispatch_native.py')
 dispatch=importlib.util.module_from_spec(spec);spec.loader.exec_module(dispatch)

class Final(unittest.TestCase):
 def test_exact_nine_held_requests_before_any_release_and_serial_chain(self):
  grid=json.loads((HERE/'inputs/GRID.json').read_text());inputs=json.loads((HERE/'inputs/INPUTS.json').read_text())
  contents={'inputs/GRID.json':json.dumps(grid).encode(),'inputs/INPUTS.json':json.dumps(inputs).encode(),'scheduler_contract.py':(HERE/'scheduler_contract.py').read_bytes(),
   'INPUT-EVIDENCE.json':json.dumps(dict(external_sources=[],SIF_sha256='artificial',runtime_binding={},runtime_binding_sha256='artificial',content_proof={},coefficient_reference={},gdp_source={},fresh_helper_sha256='artificial')).encode(),
   'native_initialization.py':b'# inert artificial member only\n'}
  frozen=dict(status='FROZEN_FOR_CONDITIONAL_NATIVE_TECHNICAL_TESTS',main_jobs_authorized_before_technical_acceptance=False,
   members=[dict(path=name,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()) for name,raw in contents.items()])
  frozen_raw=json.dumps(frozen).encode();identifier=hashlib.sha256(frozen_raw).hexdigest()[:16]
  data=dict(freeze=base64.b64encode(frozen_raw).decode(),files={name:base64.b64encode(raw).decode() for name,raw in contents.items()})
  commands=[];submitted=[];released=[]
  def run(argv,**kwargs):
   commands.append(argv)
   if argv[0]=='sbatch':
    index=len(submitted);self.assertIn('--hold',argv);self.assertIn('--no-requeue',argv);self.assertIn('--gres=gpu:1',argv)
    self.assertNotIn('--kill-on-invalid-dep=yes',argv)
    if index:self.assertIn('--dependency=afterok:'+str(9000+index-1),argv)
    submitted.append(argv);text=str(9000+index)+';artificial\n'
   elif 'show' in argv and 'config' in argv:text='ClusterName = artificial\n'
   elif 'show' in argv:
    index=int(argv[-2])-9000 if argv[-1]=='-o' else -1
    text='JobId='+str(9000+index)+' JobName=controlled-init-tech-'+str(index).zfill(2)+' Partition=a6000 QOS=normal-a6000 UserId=user(1201) NumCPUs=8 NumNodes=1 MinMemoryNode=64G Requeue=0 TimeLimit=00:15:00 ReqNodeList=gpu09 ReqTRES=cpu=8,mem=64G,node=1,gres/gpu=1 JobState=PENDING Reason=JobHeldUser NodeList=(null)'
   elif 'release' in argv:
    self.assertEqual(len(submitted),9);released.append(argv[-1]);text=''
   else:raise AssertionError('unapproved artificial command '+repr(argv))
   return types.SimpleNamespace(returncode=0,stdout=text.encode(),stderr=b'')
  with tempfile.TemporaryDirectory() as folder:
   base=Path(folder);(base/'manifests').mkdir();(base/'results').mkdir()
   with patch.object(dispatch,'BASE',str(base)),patch.object(dispatch.subprocess,'run',side_effect=run),patch.object(os,'getuid',return_value=1201,create=True),patch.object(os,'sched_getaffinity',return_value=set(range(4)),create=True),patch.object(os,'sched_setaffinity',return_value=None,create=True),contextlib.redirect_stdout(io.StringIO()) as out:
    dispatch.stage(data)
   result=json.loads(out.getvalue());self.assertFalse(result['main_submitted']);self.assertEqual(len(result['jobs']),9)
   self.assertEqual(released,[str(9000+index) for index in range(9)])
   for index in range(9):
    request=json.loads((base/'results'/('controlled-init-native-'+identifier)/'dispatch'/('request-'+str(index)+'.json')).read_text())
    self.assertEqual(len(request['sources']),50);self.assertEqual(len(request['episodes']),100)
    self.assertEqual(request['arm_order'],grid['ordered_technical_jobs'][index]['arm_order'])
 def test_latest_login_side_sources_parse_as_python36(self):
  for name in ('dispatch_native.py','native_entry.py','scheduler_contract.py','owned_child.py','cgroup_gate64.py','observe_native.py'):
   ast.parse((HERE/name).read_bytes(),filename=name,feature_version=(3,6))
 def test_SIF_opened_object_continuity_and_original_renderer_route(self):
  text=(HERE/'native_entry.py').read_text()
  self.assertIn("os.O_RDONLY|os.O_NOFOLLOW",text);self.assertIn("pin(before)==pin(after)==pin(os.lstat(request['SIF']))",text)
  self.assertIn("asset_path+':'+asset_path+':ro'",text)
  self.assertIn("--cleanenv",text)
 def test_all_own_python_sources_compile_and_no_inherited_coefficient_fetch(self):
  for path in HERE.rglob('*.py'):ast.parse(path.read_bytes(),filename=str(path))
  text=(HERE/'publish_native.py').read_text();self.assertIn("--filter=blob:none",text);self.assertIn("for row in members",text)
  self.assertNotIn('176ff17d866844b188236478cc154d8ff76fcd58',text)

if __name__=='__main__':
 result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Final))
 value=dict(tests=result.testsRun,passed=result.wasSuccessful(),scope='artificial scheduler/owned temporary files; production scheduler validator used; resource/affinity/subprocess replaced explicitly',actual_native_GPU_model_dataset_scheduler_calls=0,
  sources={path.relative_to(HERE).as_posix():hashlib.sha256(path.read_bytes()).hexdigest() for path in HERE.rglob('*.py')})
 with (HERE/'ARTIFICIAL-FINAL-COMPOSITION-003.json').open('x') as file:json.dump(value,file,sort_keys=True)
 raise SystemExit(0 if result.wasSuccessful() and result.testsRun==4 else 1)
