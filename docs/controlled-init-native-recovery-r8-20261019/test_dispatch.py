"""Tiny synthetic complete R8 composition; no real scheduler/native operation."""
import ast,base64,contextlib,copy,hashlib,importlib.util,io,json,os,sys,tempfile,types,unittest
from pathlib import Path
from unittest.mock import patch
HERE=Path(__file__).resolve().parent;V1=HERE.parent
sys.path[:0]=[str(HERE),str(V1/'native-recovery-r6'),str(V1/'native-execution')]
import renderer_binding
resource=types.SimpleNamespace(RLIMIT_AS=1,RLIMIT_CORE=2,setrlimit=lambda *args:None)
with patch.dict(sys.modules,{'resource':resource}):
 spec=importlib.util.spec_from_file_location('synthetic_r8_dispatch',HERE/'dispatch_r8.py');dispatch=importlib.util.module_from_spec(spec);spec.loader.exec_module(dispatch)
class Focused(unittest.TestCase):
 def fixture(self,base):
  (base/'results').mkdir();(base/'manifests').mkdir();old_code=base/'parent-code';old_code.mkdir()
  raw=(V1/'native-recovery-r7/FREEZE-R7.json').read_bytes();frozen=json.loads(raw)
  for row in frozen['members']:(old_code/row['path']).write_bytes((V1/'native-recovery-r7'/row['path']).read_bytes())
  (old_code/'FREEZE-R7.json').write_bytes(raw)
  roots=[V1/'native-execution']+[V1/('native-recovery-r'+str(i)) for i in range(1,8)]
  roots.append(V1/'renderer-mapping-diagnostic');plans=[];grid=json.loads((V1/'native-execution/inputs/GRID.json').read_text())
  fake_base=base/'base-code';fake_base.mkdir();(fake_base/'STORAGE-DISPOSITION-002.json').write_bytes((V1/'native-execution/STORAGE-DISPOSITION-002.json').read_bytes())
  for number,local in enumerate(roots):
   plan=json.loads((local/'publication/DISPATCH-001.json').read_text());root=base/'results'/('old-'+str(number));root.mkdir();(root/'dispatch').mkdir();(root/'tmp').mkdir();plan['study_root']=str(root)
   if number==7:plan['code_root']=str(old_code)
   for position,job in enumerate(plan['jobs']):
    folder=root/('job-'+str(position));folder.mkdir();(folder/'controls').mkdir();(folder/'records').mkdir();job.update(root=str(folder),controls=str(folder/'controls'),request_path=str(root/'dispatch'/('request-'+str(position)+'.json')))
    if number==7 and position>=3:
     technical=grid['ordered_technical_jobs'][position];seed=technical['original_seed_record'];request=dict(task=technical['task'],block=technical['block'],job=seed,kind='technical',resume_block=None,own_sources=[],overlay_roots=[str(V1/'native-recovery-r6'),str(V1/'native-execution')],code_root=str(fake_base),arm_order=technical['arm_order'],sources=[row for row in grid['ordered_sources'] if row['task']==technical['task'] and row['eval_index']<50],episodes=[row for row in grid['ordered_episodes'] if row['job_index']==seed['job_index']],wall_seconds=840,adapter_sha256='same-unchanged-adapter')
     raw=(json.dumps(request,sort_keys=True)+'\n').encode();Path(job['request_path']).write_bytes(raw);job['request_sha256']=hashlib.sha256(raw).hexdigest()
   (root/'dispatch/DISPATCH.json').write_text(json.dumps(plan));plans.append(plan)
  diagnostic=json.loads((V1/'native-followthrough-20261019/R7-REACHER-FAILURE-001.json').read_text());failed=Path(plans[7]['jobs'][3]['controls'])
  for name in ('NATIVE-FAILURE.json','writer-0.log'):(failed/name).write_bytes(diagnostic[name]['text'].encode())
  files={'inert.py':b'# inert synthetic source only\n'};frozen=dict(status='FROZEN_SIX_REMAINING_NATIVE_CHECKS',parent_bundle_sha256=dispatch.PARENT,members=[dict(path=name,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()) for name,raw in files.items()]);raw=json.dumps(frozen).encode()
  return dict(freeze=base64.b64encode(raw).decode(),files={name:base64.b64encode(raw).decode() for name,raw in files.items()},parent_plan=plans[7],diagnostic_plan=plans[8],historical_plans=plans[:8]),plans
 def test_only_six_remaining_indices_and_only_five_unallocated_cancellations(self):
  with tempfile.TemporaryDirectory() as folder:
   base=Path(folder);data,plans=self.fixture(base);submitted=[];released=[];cancelled=[];commands=[]
   failed={'318476':31,'318485':38,'318494':38,'318505':53,'318524':53,'318533':70,'318544':107,'318556':63};accepted={'318553':290,'318554':366,'318555':366,'318562':10};pending=[str(i) for i in range(318557,318562)]
   def run(argv,**kwargs):
    commands.append(argv)
    if argv[0]=='squeue':text='' if cancelled else '\n'.join(job+'|PENDING' for job in pending)+'\n'
    elif argv[0]=='sacct':
     rows=[]
     for plan in plans:
      for row in plan['jobs']:
       job=row['job_id']
       if job in failed:fields=[job,'FAILED','1:0',str(failed[job]),'cpu=8,mem=64G,node=1,gres/gpu=1','gpu09']
       elif job in accepted:fields=[job,'COMPLETED','0:0',str(accepted[job]),'cpu=8,mem=64G,node=1,gres/gpu=1','gpu09']
       else:fields=[job,'PENDING' if job in pending else 'CANCELLED','0:0','0','','None assigned']
       rows.append('|'.join(fields))
     text='\n'.join(rows)+'\n'
    elif argv[0]=='lfs':self.assertEqual(argv[1:4],['quota','-u','1201']);text='synthetic ordinary own-user quota default0, not unlimited proof\n'
    elif argv[0]=='scancel':cancelled.extend(argv[2:]);self.assertEqual(cancelled,pending);text=''
    elif argv[0]=='sbatch':
     index=3+len(submitted);self.assertIn('--hold',argv);self.assertIn('--no-requeue',argv);self.assertIn('--job-name=controlled-init-r8-tech-'+str(index).zfill(2),argv)
     if submitted:self.assertIn('--dependency=afterok:'+str(910000+len(submitted)-1),argv)
     submitted.append(argv);text=str(910000+len(submitted)-1)+';cluster\n'
    elif argv[0]=='scontrol' and 'show' in argv:
     job=argv[-2];index=3+int(job)-910000;text='JobId='+job+' JobName=controlled-init-r8-tech-'+str(index).zfill(2)+' Partition=a6000 QOS=normal-a6000 UserId=user(1201) NumCPUs=8 NumNodes=1 MinMemoryNode=64G Requeue=0 TimeLimit=00:14:00 ReqNodeList=gpu09 ReqTRES=cpu=8,mem=64G,node=1,gres/gpu=1 JobState=PENDING Reason=JobHeldUser NodeList=(null)'
    elif argv[0]=='scontrol' and 'release' in argv:self.assertEqual(len(submitted),6);released.append(argv[-1]);text=''
    else:raise AssertionError('unexpected artificial command '+repr(argv))
    return types.SimpleNamespace(returncode=0,stdout=text.encode(),stderr=b'')
   with patch.object(dispatch,'BASE',str(base)),patch.object(dispatch.subprocess,'run',side_effect=run),patch.object(renderer_binding,'authenticate_saved_pin',return_value=None),patch.object(os,'sched_getaffinity',return_value=set(range(4)),create=True),patch.object(os,'sched_setaffinity',return_value=None,create=True),patch.object(os,'getuid',return_value=1201,create=True),patch('shutil.disk_usage',return_value=types.SimpleNamespace(free=10**12)),contextlib.redirect_stdout(io.StringIO()) as out:
    dispatch.stage(data)
   value=json.loads(out.getvalue());self.assertEqual([row['index'] for row in value['jobs']],list(range(3,9)));self.assertFalse(value['main_submitted']);self.assertEqual(len(released),6)
   self.assertEqual([row['job_id'] for row in value['accepted_original_PushT_jobs']],['318553','318554','318555'])
   for row in value['jobs']:
    request=json.loads(Path(row['request_path']).read_text());old=json.loads(Path(plans[7]['jobs'][row['index']]['request_path']).read_text())
    for key in ('task','block','job','arm_order','sources','episodes','adapter_sha256'):self.assertEqual(request[key],old[key])
    self.assertIsNone(request['resume_block']);self.assertEqual(len(request['sources']),50);self.assertEqual(len(request['episodes']),100)
 def test_login_sources_parse36_and_no_scientific_source_replacement(self):
  for name in ('dispatch_r8.py','renderer_binding.py','runtime_gate.py','runtime_policy_r8.py','runtime_evidence.py'):ast.parse((HERE/name).read_bytes(),filename=name,feature_version=(3,6))
  text=(HERE/'dispatch_r8.py').read_text();self.assertIn('range(3,9)',text);self.assertNotIn("'native_worker.py'",text);self.assertNotIn('lfs quota -U',text)
if __name__=='__main__':
 result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Focused))
 value=dict(tests=result.testsRun,passed=result.wasSuccessful(),scope='ordinary temporary synthetic dispatch/source/control fixtures; scheduler, resource/affinity, saved-pin authentication and free-space call substituted explicitly; no actual native/data/model/scheduler calls',actual_native_model_GPU_dataset_calls=0,sources={name:hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in ('dispatch_r8.py','test_dispatch.py')})
 with (HERE/'ARTIFICIAL-R8-DISPATCH-001.json').open('x') as file:json.dump(value,file,sort_keys=True)
 raise SystemExit(0 if result.wasSuccessful() and result.testsRun==2 else 1)
