"""One exact failed Reacher prefix; bounded diagnostic only, no planning."""
import hashlib,json,os,subprocess,sys,time,traceback
from pathlib import Path
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,text):
 if not value:raise ValueError(text)
def put(path,value):
 raw=(json.dumps(value,sort_keys=True)+'\n').encode();need(len(raw)<=1000000,'small finite diagnostic control')
 with path.open('xb') as file:file.write(raw);file.flush();os.fsync(file.fileno())
def guard_request(request):
 technical=request['technical_request'];temporary=list(technical['all_tmp_roots'])+request.get('additional_retained_tmp_roots',[])+[request['temporary_root']];controls=list(technical['all_control_roots'])+request.get('additional_retained_control_roots',[])+[request['controls']]
 need(len(temporary)==len(set(temporary)) and len(controls)==len(set(controls)),'all retained plus new distinct aggregate roots')
 return dict(technical,all_tmp_roots=temporary,all_tmp_root=request['temporary_root'],all_control_roots=controls,controls=request['controls'])

def main():
 start=time.monotonic();raw=Path(sys.argv[1]).read_bytes();need(sha(raw)==sys.argv[2],'fixed diagnostic request');request=json.loads(raw);job=os.environ['SLURM_JOB_ID'];controls=Path(request['controls'])
 permit=json.loads(Path(request['permit']).read_text());need(permit['job_id']==job and permit['request_sha256']==sha(raw),'independent held diagnostic permit')
 need(os.environ['SLURM_JOB_NAME']=='controlled-init-prefix-diagnostic' and os.environ.get('SLURM_RESTART_COUNT','0')=='0','exact single diagnostic allocation, no requeue')
 for row in request['own_sources']:
  content=Path(row['path']).read_bytes();need(len(content)==row['bytes'] and sha(content)==row['sha256'],'frozen diagnostic and preserved common owner sources')
 sys.path[:0]=request['technical_request']['overlay_roots']+[request['base_code']];from owned_child import child
 from native_entry import measure,measure_all_tmp,measure_all_controls
 import cgroup_gate64
 binding=cgroup_gate64.inspect(job);memory=cgroup_gate64.peak(binding)
 request=dict(request,job_id=job,CPUs=binding['SAME_eight_CPU_ids'])
 put(controls/'ALLOCATED.json',dict(job_id=job,binding=binding,memory=memory))
 try:
  groups=[];aggregate=guard_request(request);last=[0.]
  def guard():
   if time.monotonic()-last[0]<.25:return
   last[0]=time.monotonic();measure(request['output'],24000000);measure_all_tmp(aggregate);measure_all_controls(aggregate)
  for ordinal in range(1):
   deadline=min(time.monotonic()+100,start+105);need(deadline-time.monotonic()>=20,'both fresh diagnostics within fixed allocation')
   role=dict(request,ordinal=ordinal,deadline=deadline);payload=(json.dumps(role,sort_keys=True)+'\n').encode()
   env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',TMPDIR=request['temporary_root'],MUJOCO_GL='egl',PYOPENGL_PLATFORM='egl',OMP_NUM_THREADS='8')
   settings=','.join(key+'='+env[key] for key in ('PYTHONDONTWRITEBYTECODE','TMPDIR','MUJOCO_GL','PYOPENGL_PLATFORM','OMP_NUM_THREADS'))
   argv=['apptainer','exec','--nv','--cleanenv','--bind',request['BASE']+':'+request['BASE']+':ro','--bind','/usr/share/glvnd/egl_vendor.d/10_nvidia.json:/usr/share/glvnd/egl_vendor.d/10_nvidia.json:ro','--bind',request['output']+':'+request['output']+':rw','--bind',request['temporary_root']+':'+request['temporary_root']+':rw','--env',settings,request['SIF'],request['runtime_prefix']+'/bin/python','-I','-S','-B',request['probe_role'],sha(payload)]
   _,proof=child(argv,payload,deadline,deadline+3,str(controls/('role-'+str(ordinal)+'.log')),log_cap=65536,env=env,abort=guard);groups.append(proof)
  values=[]
  for ordinal in range(1):
   path=Path(request['output'])/'PREFIX-DIAGNOSTIC.json';value=json.loads(path.read_text());need(value['status']=='EXACT_REACHER_PREFIX_CAPTURED_STOPPED_BEFORE_PLANNING' and value['job_id']==job and value['actual_NN_forward_calls']==value['actual_planning_calls']==value['actual_native_commands']==0,'both complete fresh process evidence')
   values.append(dict(ordinal=ordinal,sha256=sha(path.read_bytes()),bytes=path.stat().st_size,PID=value['PID'],mapping_count=len(value['observed']['mappings']),memory_bytes=value['observed']['raw_executable_bytes']))
  need(cgroup_gate64.inspect(job)==binding,'same original job enforcement at closure');guard()
  after=cgroup_gate64.peak(binding);cgroup_gate64.no_OOM(memory,after)
  put(controls/'CLOSED.json',dict(status='ONE_EXACT_REACHER_PREFIX_DIAGNOSTIC_CLOSED',job_id=job,proofs=values,owned_groups=groups,elapsed=time.monotonic()-start,memory=after,actual_NN_planning_physical_command_calls=0,named_model_loads=2,approved_selected_source_reads=50))
 except BaseException as error:
  put(controls/'DIAGNOSTIC-FAILURE.json',dict(job_id=job,error=repr(error),traceback=traceback.format_exc()[-16000:],no_retry=True));raise
if __name__=='__main__':main()
