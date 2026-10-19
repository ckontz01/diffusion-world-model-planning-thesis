"""Fixed runtime-only container entry, permission handshake before inventory."""
import hashlib,json,os,resource,signal,sys,time
from runtime_collect import collect
from reader_v5 import inspect

def main(request):
    cpus=request['CPUs'];os.sched_setaffinity(0,set(cpus))
    resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
    resource.setrlimit(resource.RLIMIT_FSIZE,(26*1024**2,26*1024**2))
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    # Host installs helper limits and authenticates this exact process first.
    print(json.dumps(dict(ready=True,pid=os.getpid(),start_ticks=open('/proc/self/stat').read().split(') ',1)[1].split()[19],AS_limit=resource.getrlimit(resource.RLIMIT_AS)[1],CPU_affinity=sorted(os.sched_getaffinity(0)))),flush=True)
    if sys.stdin.buffer.readline(100)!=b'RUNTIME007-PERMIT\n':raise PermissionError('fixed one-use runtime phase permit')
    start=time.monotonic();signal.alarm(request['runtime_work_seconds'])
    result=collect(request,request['manifest'])
    parsed=inspect(request['manifest'],result['roots'])
    if not(parsed['complete_structure'] and parsed['bytes']<=26*1024**2):raise ValueError('independent bounded complete runtime journal')
    result.update(manifest_sha256=parsed['whole_sha256'],counts=parsed['counts'],
        CPU_affinity=sorted(os.sched_getaffinity(0)),CPU_seconds=time.process_time(),
        peak_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        measurement_scope='runtime collector process only; host/helper records separate',
        elapsed_seconds=time.monotonic()-start,source_bundle_sha256=request['source_bundle_sha256'],
        request_sha256=request['request_sha256'],ABI=request['ABI'],GPU=0)
    signal.alarm(0);print(json.dumps(result,sort_keys=True,allow_nan=False),flush=True)
