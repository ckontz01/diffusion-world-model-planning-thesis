"""Actual CPU allocation gate, container ownership and post-phase OOM closure."""
import base64,hashlib,json,os,resource,selectors,signal,subprocess,sys,time
import cgroup_gate
from abi_inventory_v3 import inspect as installed_ABI
from dispatch_control import validate
from bounded_child import child,stop_owned

def put(path,value,cap=32768):
    raw=(json.dumps(value,sort_keys=True,allow_nan=False)+'\n').encode()
    if len(raw)>cap:raise ValueError('finite CPU control')
    with open(path,'xb') as file:file.write(raw);file.flush();os.fsync(file.fileno())

def main(payload):
    job=os.environ['SLURM_JOB_ID'];ops=payload['ops'];begin=time.monotonic();deadline=begin+10000;proc=None
    if os.environ.get('SLURM_JOB_NAME')!='controlled-init-cpu-scaler002' or os.environ.get('SLURM_RESTART_COUNT','0')!='0':raise ValueError('fixed once-only CPU operation, restart refused')
    if os.environ.get('SLURM_CLUSTER_NAME')!=payload['cluster']:raise ValueError('exact cluster')
    with open(ops+'/ALLOCATION.started','xb'):pass
    proof=cgroup_gate.inspect(job);memory=cgroup_gate.peak(proof);cgroup_gate.no_OOM(memory,memory)
    raw,_=child(['scontrol','--clusters='+payload['cluster'],'show','job',job,'-o'],b'',time.monotonic()+12,time.monotonic()+15,ops+'/allocated.log')
    allocated=validate(raw.decode(),job,pending=False)
    abi=installed_ABI(ops)
    if not abi['definitions_authenticated']:raise ValueError('installed ABI before dataset payload access')
    put(ops+'/ALLOCATED.json',dict(job_id=job,resources=allocated,cgroup=proof))
    request=dict(payload['request'],job_id=job,ops=ops,CPUs=proof['SAME_four_CPU_ids'],ABI=abi,source_bundle_sha256=payload['source_bundle_sha256'])
    data=(json.dumps(dict(modules=payload['modules'],request=request),sort_keys=True)+'\n').encode()
    if len(data)>1048576:raise ValueError('small trusted phase bundle')
    boot="import sys,hashlib,json,base64,importlib.abc,importlib.util\nb=sys.stdin.buffer.readline(1048577)\nif hashlib.sha256(b).hexdigest()!="+repr(hashlib.sha256(data).hexdigest())+":raise ValueError('phase source identity')\nd=json.loads(b);m=d['modules']\nclass L(importlib.abc.MetaPathFinder,importlib.abc.Loader):\n def find_spec(self,n,path=None,target=None):return importlib.util.spec_from_loader(n,self) if n in m else None\n def create_module(self,s):return None\n def exec_module(self,o):exec(compile(base64.b64decode(m[o.__name__]),'<frozen:'+o.__name__+'>','exec'),o.__dict__)\nsys.meta_path.insert(0,L());import phase_node;phase_node.main(d['request'],m)"
    args=['apptainer','exec','--cleanenv','--bind',payload['BASE']+':'+payload['BASE']+':ro',
        '--bind',ops+':'+ops+':rw','--env','CUDA_VISIBLE_DEVICES=,OMP_NUM_THREADS=4,OPENBLAS_NUM_THREADS=4,MKL_NUM_THREADS=4,PYTHONDONTWRITEBYTECODE=1',
        payload['SIF'],payload['runtime']+'/bin/python','-I','-S','-B','-c',boot]
    # Hard limit is8GiB before creating the container. Its parent can then lower
    # its own AS; the common job cgroup remains the aggregate enforcement.
    resource.setrlimit(resource.RLIMIT_AS,(512*1024**2,6*1024**3))
    def configure():resource.setrlimit(resource.RLIMIT_AS,(6*1024**3,6*1024**3))
    try:
        proc=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,preexec_fn=configure)
        proc.stdin.write(data);proc.stdin.close();resource.setrlimit(resource.RLIMIT_AS,(512*1024**2,512*1024**2))
        select=selectors.DefaultSelector();select.register(proc.stdout,selectors.EVENT_READ,'out');select.register(proc.stderr,selectors.EVENT_READ,'err')
        logs={'out':bytearray(),'err':bytearray()}
        while select.get_map():
            if time.monotonic()>=deadline:raise TimeoutError('one CPU content/scaler allocation deadline')
            for key,_ in select.select(.1):
                b=os.read(key.fileobj.fileno(),4096)
                if not b:select.unregister(key.fileobj);continue
                if len(logs[key.data])+len(b)>16384:raise ValueError('bounded phase diagnostic bytes')
                logs[key.data].extend(b)
        code=proc.wait(timeout=max(.01,deadline-time.monotonic()))
        for name,raw in logs.items():
            with open(ops+'/container-'+name+'.log','xb') as file:file.write(raw);file.flush();os.fsync(file.fileno())
        if code:raise RuntimeError('fixed phase child failed; see retained bounded diagnostics, no retry')
    finally:
        if proc is not None:stop_owned(proc)
    after=cgroup_gate.inspect(job)
    if after!=proof:raise ValueError('same common resource binding at closure')
    final=cgroup_gate.peak(proof);cgroup_gate.no_OOM(memory,final)
    path=ops+'/COEFFICIENT-EVIDENCE.json'
    with open(path,'rb') as file:
        before=os.fstat(file.fileno());raw=file.read(262145);last=os.fstat(file.fileno())
    def pin(s):return (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    if len(raw)>262144 or pin(before)!=pin(last):raise ValueError('closed finite coefficient artifact')
    put(ops+'/CLOSED.json',dict(status='OWNED_PHASES_CLOSED_SCHEDULER_TERMINAL_STILL_REQUIRED',job_id=job,
        coefficient_file=path,coefficient_bytes=len(raw),coefficient_sha256=hashlib.sha256(raw).hexdigest(),
        resources=proof,allocated=allocated,initial_memory=memory,final_memory=final,
        batch_CPU_seconds=time.process_time(),batch_elapsed_seconds=time.monotonic()-begin,
        batch_peak_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        source_bundle_sha256=payload['source_bundle_sha256'],runtime_receipt_sha256=request['runtime_receipt_sha256']))

def execute(payload):
    try:main(payload)
    except BaseException as error:
        put(payload['ops']+'/BATCH-FAILURE.json',dict(error_type=type(error).__name__,error=repr(error)[:2048],no_retry=True,GPU=0))
        raise
