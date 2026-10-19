"""Independent native deadline around ALL blocking worker/SSD operations.

Only provisional worker output is possible. Acceptance requires worker exit and
parent deadline checks. A fatal watchdog closes the owned Windows Job handle;
arbitrary uninterruptible kernel I/O may remain unresolved, never accepted.
"""
import base64,ctypes,datetime,hashlib,json,os,queue,subprocess,sys,threading,time,types
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
HELPER=Path('C:/Users/Chris/thesis-recovery/world-model-diagnostic-preparation-20261004/wm_diag0/windows_limits.py')
HELPER_SHA='5d50091560d8c2a1da069d459619687e6fe7e85935b6317c36903753c97d1bff'

def digest(b):return hashlib.sha256(b).hexdigest()

def arm_watchdog(deadline,done):
    def fatal():
        if not done.wait(max(0,deadline-time.monotonic())):os._exit(125)
    threading.Thread(target=fatal,daemon=True).start()

def bound_helper(path=HELPER,expected=HELPER_SHA):
    raw=path.read_bytes()
    if digest(raw)!=expected:raise ValueError('native-limit helper identity mismatch BEFORE import')
    module=types.ModuleType('_bound_windows_limits');exec(compile(raw,str(path),'exec'),module.__dict__)
    return module

def write_local(path,obj):
    b=(json.dumps(obj,sort_keys=True,allow_nan=False)+'\n').encode()
    if len(b)>40960:raise ValueError('finite native CPU control')
    with path.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())

def wait_before_accept(proc,deadline,clock=time.monotonic):
    left=deadline-clock()
    if left<=0:raise TimeoutError('native work deadline before wait')
    try:code=proc.wait(timeout=left)
    except subprocess.TimeoutExpired:
        proc.kill()
        try:proc.wait(timeout=2)
        except subprocess.TimeoutExpired:pass
        raise TimeoutError('stalled worker/sink/readback: unresolved timeout, no acceptance')
    if clock()>=deadline:raise TimeoutError('worker finished after native acceptance deadline')
    if code:raise RuntimeError('supervised worker nonzero '+str(code)+'; preserve/no retry')
    return code

def main():
    start=time.monotonic();deadline=start+1800;done=threading.Event();proc=None;limits=None
    # This independent thread never performs disk/network I/O before stopping
    # the process. It remains effective while the worker OR parent blocks in I/O.
    arm_watchdog(deadline,done)
    folder=HERE/'operations';folder.mkdir(exist_ok=True)
    for location in (ROOT/'operations',ROOT/'recovery/operations',ROOT/'recovery-slurm/operations',ROOT/'runtime-final/operations',ROOT/'control-v3/operations',folder):
        if any(location.glob('RUNTIME007.*')):raise ValueError('started/completed/ambiguous RUNTIME007; no retry')
    write_local(folder/'RUNTIME007.started',dict(component='runtime_replacement',replacement_for='RUNTIME006',
        started=datetime.datetime.now(datetime.timezone.utc).isoformat(),CPU=4,remote_RAM_bytes=8*1024**3,GPU=0,
        wall_seconds=1800,independent_native_deadline=True,no_automatic_retry=True))
    try:
        freeze=json.loads((HERE/'FREEZE-RUNTIME.json').read_text())
        for item in freeze['members']+freeze['trusted_inputs']:
            path=Path(item['path']);path=path if path.is_absolute() else ROOT/path
            raw=path.read_bytes()
            if len(raw)!=item['bytes'] or digest(raw)!=item['sha256']:raise ValueError('frozen source/input identity: '+str(path))
        if not any(Path(x['path'])==HELPER and x['sha256']==HELPER_SHA for x in freeze['trusted_inputs']):raise ValueError('helper absent from external freeze')
        helper=bound_helper();k,h,x=helper.limits();limits=(k,h,x)
        x.job_memory=256*1024**2;x.basic.flags|=0x2000 # KILL_ON_JOB_CLOSE, entire native owned graph
        if not k.SetInformationJobObject(h,9,ctypes.byref(x),ctypes.sizeof(x)):raise ctypes.WinError()
        modules={name:dict(path=str(ROOT/path),source=base64.b64encode((ROOT/path).read_bytes()).decode()) for name,path in freeze['native_modules'].items()}
        payload=(json.dumps(dict(modules=modules,start=start,deadline=deadline),sort_keys=True)+'\n').encode()
        if len(payload)>1024**2:raise ValueError('bounded authenticated native source bundle')
        boot="import sys,json,base64,hashlib,importlib.abc,importlib.util\nb=sys.stdin.buffer.readline(1048577)\nif hashlib.sha256(b).hexdigest()!="+repr(digest(payload))+":raise ValueError('native bundle identity')\nd=json.loads(b);m=d['modules']\nclass L(importlib.abc.MetaPathFinder,importlib.abc.Loader):\n def find_spec(self,n,path=None,target=None):return importlib.util.spec_from_loader(n,self) if n in m else None\n def create_module(self,s):return None\n def exec_module(self,o):\n  o.__file__=m[o.__name__]['path'];exec(compile(base64.b64decode(m[o.__name__]['source']),o.__file__,'exec'),o.__dict__)\nsys.meta_path.insert(0,L());import runtime_worker;runtime_worker.main(d['start'],d['deadline'])"
        proc=subprocess.Popen([sys.executable,'-I','-X','utf8','-B','-c',boot],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        buffers={'out':bytearray(),'err':bytearray()};overflow=[]
        def pump(name,stream):
            while True:
                b=stream.read(4096)
                if not b:return
                if len(buffers[name])+len(b)>8192:
                    overflow.append(name);proc.kill();return
                buffers[name].extend(b)
        threads=[threading.Thread(target=pump,args=(n,s),daemon=True) for n,s in [('out',proc.stdout),('err',proc.stderr)]]
        for t in threads:t.start()
        proc.stdin.write(payload);proc.stdin.close()
        try:wait_before_accept(proc,deadline-60)
        finally:
            for t in threads:t.join(1)
            for name,raw in buffers.items():
                with (folder/('RUNTIME007.native-'+name)).open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
        if overflow:raise ValueError('bounded native worker output overflow')
        result=json.loads((folder/'RUNTIME007.provisional.json').read_text())
        if time.monotonic()>=deadline-20:raise TimeoutError('no acceptance after final native deadline')
        result.update(independent_native_supervision=True,native_worker_exited=True,elapsed_seconds=time.monotonic()-start,
            native_job_metric='256MiB Windows Job committed memory, separate from remote6GiB collective cgroup inside approved8GiB ceiling')
        write_local(folder/'RUNTIME007.json',result)
        if time.monotonic()>=deadline-10:raise TimeoutError('late local receipt: not accepted')
        print(json.dumps(dict(status=result['status'],job_id=result['summary']['job_id'],header_ABI_gate=result['header_ABI_gate'])),flush=True)
    except BaseException as error:
        if proc is not None and proc.poll() is None:proc.kill()
        write_local(folder/'RUNTIME007.supervisor-failure.json',dict(error=repr(error),elapsed_seconds=time.monotonic()-start,
            no_automatic_retry=True,acceptance=False,remote_cleanup_may_be_unresolved=True))
        raise
    finally:
        done.set()

if __name__=='__main__':main()
