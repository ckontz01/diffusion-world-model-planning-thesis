"""Owned actual GPU-job supervisor. No submission or campaign authorization.

The separately authenticated dispatcher must bind the single held job, source
and exact request before release. Every writer closes before independent reading.
"""
import hashlib,json,os,stat,subprocess,sys,time,traceback
from pathlib import Path

def need(value,message):
 if not value:raise ValueError(message)

def digest(raw):return hashlib.sha256(raw).hexdigest()

def put(path,value):
 raw=(json.dumps(value,sort_keys=True,allow_nan=False)+'\n').encode();need(len(raw)<=2500000,'finite parent control')
 with open(path,'xb') as file:file.write(raw);file.flush();os.fsync(file.fileno())

def measure(path,limit):
 need(stat.S_ISDIR(os.lstat(path).st_mode),'ordinary owned artifact root, not an alias')
 total=0;pending=[Path(path)]
 while pending:
  parent=pending.pop()
  for member in os.scandir(parent):
   try:value=member.stat(follow_symlinks=False)
   except FileNotFoundError:continue # Only own mutable temporary publication.
   if stat.S_ISDIR(value.st_mode):pending.append(Path(member.path))
   else:
    need(stat.S_ISREG(value.st_mode),'ordinary own artifact; aliases/specials refused')
    total+=value.st_size;need(total<=limit,'aggregate owned artifact sampled kill guard')
 return total

def measure_all_tmp(request,limit=2000000000):
 roots=request['all_tmp_roots']
 need(type(roots) is list and all(type(path) is str for path in roots) and len(roots)==len(set(roots)) and request['all_tmp_root'] in roots,'explicit retained global tmp roots')
 total=0
 for old_tmp in roots:total+=measure(old_tmp,limit-total)
 return total

def measure_all_controls(request,limit=1500000000):
 roots=request['all_control_roots'];need(type(roots) is list and len(roots)==len(set(roots)) and request['controls'] in roots,'explicit retained control roots')
 total=0
 for root in roots:total+=measure(root,limit-total)
 return total

def main():
 start=time.monotonic();request_path=Path(sys.argv[1]);raw=request_path.read_bytes()
 need(len(raw)<=1048576 and digest(raw)==sys.argv[2],'dispatcher-fixed request bytes')
 request=json.loads(raw);root=Path(request['code_root']);job=os.environ['SLURM_JOB_ID']
 wall=request['wall_seconds'];need(type(wall) is int and wall in (840,900),'reviewed finite job duration')
 work_seconds=wall-180
 permit=json.loads(Path(request['permit']).read_text())
 need(permit['job_id']==job and permit['request_sha256']==digest(raw) and permit['source_bundle_sha256']==request['source_bundle_sha256'],'independent exact held-dispatch permit')
 need(os.environ.get('SLURM_RESTART_COUNT','0')=='0' and os.environ.get('SLURM_JOB_NAME')==request['job_name'],'no requeue or wrong owned job')
 need(os.environ.get('SLURM_CLUSTER_NAME')==permit['cluster'],'actual dispatch cluster')
 for row in request['own_sources']:
  b=Path(row['path']).read_bytes();need(len(b)==row['bytes'] and digest(b)==row['sha256'],'published frozen source before imports')
 sys.path[:0]=request['overlay_roots']+[str(root)]
 import cgroup_gate64
 from owned_child import child
 controls=Path(request['controls']);output=Path(request['output']);temporary=Path(request['temporary_root'])
 for path in (output,temporary):need(path.is_dir() and not list(path.iterdir()),'new exclusive empty owned output/tmp root')
 need(controls.is_dir() and {p.name for p in controls.iterdir()}<=set(['batch-'+job+'.log']),'only the scheduler-opened own batch log may preexist')
 for path in controls.iterdir():need(path.is_file() and not path.is_symlink() and path.stat().st_size<=65536,'bounded own initial scheduler log')
 need(request['runtime_evidence_root']==str(controls/'runtime-evidence') and not Path(request['runtime_evidence_root']).exists(),'exclusive restricted writer runtime-evidence subtree')
 Path(request['runtime_evidence_root']).mkdir()
 put(controls/'ALLOCATION.started',dict(job_id=job,source_bundle_sha256=request['source_bundle_sha256']))
 binding=cgroup_gate64.inspect(job);memory=cgroup_gate64.peak(binding);cgroup_gate64.no_OOM(memory,memory)
 raw_job,_=child(['scontrol','--clusters='+permit['cluster'],'show','job',job,'-o'],b'',time.monotonic()+10,time.monotonic()+13,str(controls/'allocation.log'))
 from scheduler_contract import validate
 actual=validate(raw_job.decode(),job,request['job_name'],False,wall_seconds=wall)
 # Authenticate the actual runtime container again without copying it. This is
 # a named executable input, NOT another dataset/content or scaler operation.
 fd=os.open(request['SIF'],os.O_RDONLY|os.O_NOFOLLOW)
 with os.fdopen(fd,'rb') as file:
  h=hashlib.sha256();before=os.fstat(file.fileno())
  need(stat.S_ISREG(before.st_mode),'ordinary actual runtime container')
  while True:
   need(time.monotonic()<start+work_seconds,'actual runtime container hash inside work')
   chunk=file.read(4*1024**2)
   if not chunk:break
   h.update(chunk)
  after=os.fstat(file.fileno())
 def pin(value):return(value.st_dev,value.st_ino,value.st_size,value.st_mtime_ns,value.st_ctime_ns)
 need(h.hexdigest()==request['SIF_sha256'] and before.st_size==3139002368 and pin(before)==pin(after)==pin(os.lstat(request['SIF'])),'exact accepted current runtime container and opened-object continuity')
 asset_path='/usr/share/glvnd/egl_vendor.d/10_nvidia.json'
 with open(asset_path,'rb') as file:asset_raw=file.read(65537)
 need(0<len(asset_raw)<=65536,'bounded actual original-route EGL vendor asset')
 renderer_asset=dict(path=asset_path,bytes=len(asset_raw),sha256=digest(asset_raw))
 request=dict(request,job_id=job,CPUs=binding['SAME_eight_CPU_ids'],work_deadline=start+work_seconds,validation_deadline=start+wall-65,renderer_asset=renderer_asset)
 put(controls/'ALLOCATED.json',dict(actual=actual,cgroup=binding,memory=memory,renderer_asset=renderer_asset))
 blocks=[];closed=[]
 from resumption import legacy
 if request.get('resume_block') is not None:
  old=legacy(request);row=request['prior_terminal_accounting'];need(row[:4]==['318544','FAILED','1:0','107'] and 'gres/gpu=1' in row[4] and row[5]=='gpu09','source-bound saved writer terminal allocation')
  prior_group=Path('/sys/fs/cgroup/cpuset/slurm/uid_'+str(os.getuid())+'/job_318544/tasks')
  if prior_group.exists():need(not prior_group.read_text().strip(),'no remaining task in the old exact Slurm group')
  old['_record_root']=request['resume_block']['record_root'];old['_execution_source']=request['resume_block']['old_source_bundle_sha256'];old['_manifest_ref']=dict(path='block-0.json',bytes=6602494,sha256='9ccbac024a96535393fb6c443606a8bdbb1811fdf87bee94c16c11a2bb47cf1d');blocks.append(old)
  closed.append(dict(kind='SAVED_WRITER_POST_RETURN_FAILURE_CLOSURE_AUTHENTICATED',old_job_id='318544',old_failed_allocation_not_rewritten=True,proof_basis='frozen old owned-child cleanup returned before the exact retained parent failure; complete block/logs/terminal allocation independently authenticated',original_missing_receipt_not_invented=True))
 def role(name,ordinal=None,closure=None):
  payload=dict(role=name,request=request)
  if ordinal is not None:payload['ordinal']=ordinal
  if closure is not None:payload['closed']=closure
  data=(json.dumps(payload,sort_keys=True)+'\n').encode();need(len(data)<=1048576,'bounded role control; no coefficient file copies')
  env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONHASHSEED='0',OMP_NUM_THREADS='8' if name=='writer' else '4',OPENBLAS_NUM_THREADS='8' if name=='writer' else '4',MKL_NUM_THREADS='8' if name=='writer' else '4',
   CUBLAS_WORKSPACE_CONFIG=':4096:8',MUJOCO_GL='egl',PYOPENGL_PLATFORM='egl',SDL_VIDEODRIVER='dummy',MPLBACKEND='Agg',HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',TMPDIR=str(temporary))
  if name=='validator':env['CUDA_VISIBLE_DEVICES']=''
  env['APPTAINER_TMPDIR']=str(temporary);env['APPTAINER_CACHEDIR']=str(temporary/'apptainer-cache')
  # Existing configured GPU allocation and cgroups are inherited, never changed.
  settings=','.join(key+'='+env[key] for key in ('PYTHONDONTWRITEBYTECODE','PYTHONHASHSEED','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','CUBLAS_WORKSPACE_CONFIG','MUJOCO_GL','PYOPENGL_PLATFORM','SDL_VIDEODRIVER','MPLBACKEND','HF_HUB_OFFLINE','TRANSFORMERS_OFFLINE','TMPDIR','CUDA_VISIBLE_DEVICES') if key in env)
  writable=[str(output),str(temporary),request['runtime_evidence_root']] if name=='writer' else [str(controls)]
  argv=['apptainer','exec','--nv','--cleanenv','--bind',request['BASE']+':'+request['BASE']+':ro','--bind',asset_path+':'+asset_path+':ro']
  for path in writable:argv+=['--bind',path+':'+path+':rw']
  argv+=['--env',settings,
   request['SIF'],request['runtime_prefix']+'/bin/python','-I','-S','-B',request['role_boot_path'],digest(data)]
  deadline=request['work_deadline']-4 if name=='writer' else request['validation_deadline']-4
  # Tiny independent scanner bounds the mutable owned output and private tmp
  # while the real writer runs; not a hard filesystem quota or capacity promise.
  last=[0.]
  def guard():
   if time.monotonic()-last[0]<.25:return
   last[0]=time.monotonic()
   measure(output,500000000 if request['kind']=='technical' else 250000000)
   measure_all_tmp(request)
   measure_all_controls(request)
  _,proof=child(argv,data,deadline,deadline+3,str(controls/(name+('-'+str(ordinal) if ordinal is not None else '')+'.log')),log_cap=65536,env=env,abort=guard)
  return proof
 try:
  for ordinal,arm in enumerate(request['arm_order']):
   if ordinal==0 and request.get('resume_block') is not None:continue # NEVER recompute the fifty completed original plans/traces
   need(time.monotonic()<request['work_deadline']-10,'all remaining writer phases within fixed work deadline')
   if request['kind']=='technical' and ordinal>=2:
    prior=next(value for value in blocks if value['arm']==arm)
    request['prior_initial_rng']=prior['first_generator_initial']
   proof=role('writer',ordinal);closed.append(proof)
   block_path=output/f'block-{ordinal}.json';b=block_path.read_bytes();need(len(b)<=350000,'bounded compact complete block manifest')
   block=json.loads(b);need(block['ordinal']==ordinal and block['arm']==arm and len(block['records'])==50,'exact closed original block')
   # Parent rehashes EVERY record after the owned writer group/log closes.
   for lane,record in enumerate(block['records']):
    need(record['path']==f'block-{ordinal}-lane-{lane:02}.zip' and 0<record['bytes']<=2500000,'fixed original record layout')
    path=output/record['path'];before=path.lstat();need(stat.S_ISREG(before.st_mode),'ordinary owned closed record')
    with path.open('rb') as file:content=file.read(2500001);after=os.fstat(file.fileno())
    need(before.st_size==after.st_size==len(content)==record['bytes'] and digest(content)==record['sha256'],'independent post-closure whole record identity')
   from runtime_evidence import read as read_runtime
   for field,phase in [('runtime_before_decode','before_decode'),('runtime_before_first_forward','before_first_forward'),('runtime_at_closure','at_closure')]:read_runtime(block[field],request['runtime_evidence_root'],ordinal,phase)
   block['_record_root']=str(output);block['_execution_source']=request['source_bundle_sha256'];block['_manifest_ref']=dict(path=block_path.name,bytes=len(b),sha256=digest(b));blocks.append(block)
  compact=[dict(ordinal=block['ordinal'],arm=block['arm'],records=block['records'],record_root=block['_record_root'],execution_source_bundle_sha256=block['_execution_source'],manifest_ref=block['_manifest_ref']) for block in blocks]
  closure=dict(all_owned_writer_groups_and_logs_closed=True,source_bundle_sha256=request['source_bundle_sha256'],blocks=compact,owned_groups=closed)
  closure['closed_identity']=digest(json.dumps(closure,sort_keys=True).encode());put(controls/'WRITERS-CLOSED.json',closure)
  role('validator',closure=closure)
  after=cgroup_gate64.inspect(job);need(after==binding,'same common job enforcement at closure')
  final=cgroup_gate64.peak(binding);cgroup_gate64.no_OOM(memory,final)
  result=dict(status='NATIVE_JOB_CLOSED_TERMINAL_ACCOUNTING_STILL_REQUIRED',job_id=job,source_bundle_sha256=request['source_bundle_sha256'],
   elapsed=time.monotonic()-start,final_memory=final,output_bytes=measure(output,500000000),temporary_bytes=measure(temporary,2000000000),
   independent_acceptance_sha256=digest((controls/'INDEPENDENT-ACCEPTANCE.json').read_bytes()))
  need(time.monotonic()<start+wall-60,'parent validation/receipt deadline');put(controls/'CLOSED.json',result)
 except BaseException as error:
  put(controls/'NATIVE-FAILURE.json',dict(error=repr(error),traceback=traceback.format_exc()[-16000:],no_retry=True,job_id=job,elapsed=time.monotonic()-start))
  raise

if __name__=='__main__':main()
