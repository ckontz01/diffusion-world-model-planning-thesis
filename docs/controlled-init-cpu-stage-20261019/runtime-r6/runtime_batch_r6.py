"""CPU allocation wrapper: scheduler/cgroup gate precedes container/inventory."""
import base64,hashlib,json,os,resource,selectors,signal,subprocess,sys,time
import cgroup_gate
from abi_inventory_v2 import inspect as ABI_inventory

def main(payload):
    started=time.monotonic();deadline=started+1000;proc=None;result=None
    job=os.environ['SLURM_JOB_ID']
    if os.environ.get('SLURM_JOB_NAME')!='controlled-init-cpu-runtime006':raise ValueError('fixed owned CPU job name')
    if os.environ.get('SLURM_RESTART_COUNT','0')!='0':raise ValueError('unexpected restart/requeue refused')
    with open(payload['ops']+'/ALLOCATION.started','xb') as f:
        f.write((json.dumps(dict(job_id=job,pid=os.getpid(),hostname=os.uname().nodename,source_bundle_sha256=payload['source_bundle_sha256']))+'\n').encode());f.flush();os.fsync(f.fileno())
    if os.environ.get('SLURM_CLUSTER_NAME')!=payload['cluster']:raise ValueError('actual allocation cluster differs from submission')
    proof=cgroup_gate.inspect(job)
    initial_memory=cgroup_gate.peak(proof)
    cgroup_gate.no_OOM(initial_memory,initial_memory)
    from dispatch_control import validate
    from bounded_child import child
    raw,_=child(['scontrol','--clusters='+payload['cluster'],'show','job',job,'-o'],b'',time.monotonic()+12,time.monotonic()+15,payload['ops']+'/allocated-scheduler.log')
    allocated=validate(raw.decode('utf8'),job,pending=False)
    if allocated.get('JobState')!='RUNNING':raise ValueError('actual running CPU allocation required')
    with open(payload['ops']+'/ALLOCATED.json','xb') as f:
        f.write((json.dumps(dict(job_id=job,resources=allocated,cgroup=proof,initial_memory=initial_memory))+'\n').encode());f.flush();os.fsync(f.fileno())
    cpus=proof['SAME_four_CPU_ids'];os.sched_setaffinity(0,set(cpus))
    resource.setrlimit(resource.RLIMIT_AS,(512*1024**2,6*1024**3))
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    request=dict(payload['request'],job_id=job,CPUs=cpus,ABI=ABI_inventory(payload['ops']),runtime_work_seconds=900,
        source_bundle_sha256=payload['source_bundle_sha256'])
    if time.monotonic()+930>deadline:raise TimeoutError('full remaining collection and cleanup do not fit; no inventory launch')
    raw=(json.dumps(dict(modules=payload['modules'],request=request),sort_keys=True)+'\n').encode()
    digest=hashlib.sha256(raw).hexdigest()
    boot="import sys,json,hashlib,base64,types,importlib.abc,importlib.util\nraw=sys.stdin.buffer.readline(1048577)\nif hashlib.sha256(raw).hexdigest()!="+repr(digest)+":raise ValueError('frozen input digest')\nd=json.loads(raw);mods=d['modules']\nclass L(importlib.abc.MetaPathFinder,importlib.abc.Loader):\n def find_spec(self,n,path=None,target=None):return importlib.util.spec_from_loader(n,self) if n in mods else None\n def create_module(self,s):return None\n def exec_module(self,m):exec(compile(base64.b64decode(mods[m.__name__]),'<frozen:'+m.__name__+'>','exec'),m.__dict__)\nsys.meta_path.insert(0,L());import runtime_entry_cgroup;runtime_entry_cgroup.main(d['request'])"
    argv=['apptainer','exec','--cleanenv','--bind',payload['BASE']+':'+payload['BASE']+':ro',
        '--bind',payload['ops']+':'+payload['ops']+':rw',
        '--env','CUDA_VISIBLE_DEVICES=,OMP_NUM_THREADS=4,OPENBLAS_NUM_THREADS=4,MKL_NUM_THREADS=4,PYTHONDONTWRITEBYTECODE=1',
        payload['SIF'],payload['runtime']+'/bin/python','-I','-B','-c',boot]
    def launch():resource.setrlimit(resource.RLIMIT_AS,(6*1024**3,6*1024**3))
    try:
        proc=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
            preexec_fn=launch,start_new_session=True)
        proc.stdin.write(raw);proc.stdin.flush()
        resource.setrlimit(resource.RLIMIT_AS,(512*1024**2,512*1024**2))
        selector=selectors.DefaultSelector();selector.register(proc.stdout,selectors.EVENT_READ,'out');selector.register(proc.stderr,selectors.EVENT_READ,'err')
        buffers={'out':bytearray(),'err':bytearray()};ready=None;eof=set()
        while len(eof)<2:
            if time.monotonic()>=deadline:raise TimeoutError('runtime work incl startup/owned cleanup')
            for key,_ in selector.select(.1):
                b=os.read(key.fileobj.fileno(),8192)
                if not b:eof.add(key.data);selector.unregister(key.fileobj);continue
                if len(buffers[key.data])+len(b)>65536:raise ValueError('bounded runtime control output; no full manifest capture')
                buffers[key.data].extend(b)
            if ready is None and b'\n' in buffers['out']:
                line,rest=buffers['out'].split(b'\n',1);ready=json.loads(line);buffers['out']=bytearray(rest)
                if not(ready['ready'] and ready['CPU_affinity']==cpus and ready['AS_limit']==2*1024**3):raise ValueError('fixed limited collector readiness')
                if cgroup_gate.inspect(job)!=proof:raise ValueError('job cgroup changed before work permission')
                proc.stdin.write(b'RUNTIME006-PERMIT\n');proc.stdin.close()
        code=proc.wait(timeout=max(.01,deadline-time.monotonic()))
        if code:raise RuntimeError('runtime process nonzero '+str(code)+': '+buffers['err'].decode('utf8','replace'))
        result=json.loads(buffers['out'])
        if result['resource_enforcement']!=proof:raise ValueError('same actual resource binding across wrapper/collector')
    finally:
        if proc is not None:
            try:os.killpg(proc.pid,signal.SIGKILL)
            except ProcessLookupError:pass
            if proc.poll() is None:proc.wait(timeout=3)
            from runtime_host import process
            for name in os.listdir('/proc'):
                if not name.isdigit():continue
                try:item=process(int(name))
                except (OSError,ValueError):continue
                if item['group']==proc.pid and not open('/proc/'+name+'/stat').read().split(') ',1)[1].startswith('Z '):
                    raise RuntimeError('owned runtime child cleanup unresolved')
    if cgroup_gate.inspect(job)!=proof:raise ValueError('job cgroup changed after owned cleanup')
    final_memory=cgroup_gate.peak(proof);cgroup_gate.no_OOM(initial_memory,final_memory)
    result.update(owned_group_closed=True,job_memory_observation=cgroup_gate.peak(proof),
        initial_job_memory_observation=initial_memory,actual_allocated_scheduler=allocated,
        batch_wrapper_CPU_seconds=time.process_time(),batch_wrapper_peak_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        batch_elapsed_seconds=time.monotonic()-started)
    raw=(json.dumps(result,sort_keys=True,allow_nan=False)+'\n').encode()
    if len(raw)>32768:raise ValueError('small runtime result')
    with open(payload['ops']+'/RESULT.json','xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())

def execute(payload):
    try:main(payload)
    except BaseException as error:
        record=dict(status='STOPPED_NO_RETRY',error=repr(error),GPU=0,columns_read=0)
        with open(payload['ops']+'/FAILURE.json','xb') as f:
            f.write((json.dumps(record,sort_keys=True)+'\n').encode());f.flush();os.fsync(f.fileno())
        raise
