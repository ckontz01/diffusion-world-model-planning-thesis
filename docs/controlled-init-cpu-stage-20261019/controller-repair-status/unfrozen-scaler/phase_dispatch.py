"""One exclusive held CPU allocation, exact ID checks, no automatic retry.

No site/facility search or cgroup configuration. Only the newly owned job can be
released/cancelled. Runtime values are never read by this login-node controller.
"""
import base64,hashlib,json,os,re,resource,selectors,shlex,subprocess,sys,time
from bounded_child import child,stop_owned
from controller_startup import Prepared
from dispatch_guards import clean_environment, local_context, submission, terminal_state, cleanup_both

PARTITION='a6000';QOS='normal-a6000';NODE='gpu09'
NAME='controlled-init-cpu-scaler002';OPS='/lustreFS/data/superworld/ckontzias/thesis/manifests/controlled-init-CONTENT001-SCALER002-CPU'

def need(value,message):
    if not value:raise ValueError(message)

def fields(text):
    return {p.split('=',1)[0]:p.split('=',1)[1] for p in text.split() if '=' in p}

def memory(value):
    match=re.fullmatch(r'(\d+)([KMGT]?)',value)
    need(match is not None,'bounded scheduler memory unit')
    return int(match.group(1))*1024**('KMGT'.index(match.group(2))+1 if match.group(2) else 0)

def validate(text,job,pending=True):
    f=fields(text)
    need(not any(k.startswith(('Array','HetJob')) or k in ('PackJobId','PackJobOffset') for k in f),'no array/heterogeneous allocation')
    need(f.get('JobId')==job and f.get('JobName')==NAME,'exact owned new dispatch/name')
    need(f.get('Partition')==PARTITION and f.get('QOS')==QOS,'existing explicit partition/QoS')
    need(f.get('NumCPUs')=='4' and f.get('NumNodes') in (('1','1-1') if pending else ('1',)),'exact CPU-only allocation shape')
    need(f.get('Requeue')=='0','no automatic requeue')
    need('UserId' in f and f['UserId'].endswith('('+str(os.getuid())+')'),'actual current job owner')
    need(memory(f.get('MinMemoryNode',''))==6*1024**3,'exact scheduler memory allocation')
    need(f.get('ReqNodeList')==NODE,'exact existing node restriction')
    need(f.get('TimeLimit')=='02:50:00','bounded new CPU allocation time')
    tres_fields=[f[k] for k in ('TRES','ReqTRES','AllocTRES','TresPerNode','Gres') if k in f]
    need(bool(tres_fields),'scheduler resource detail required')
    need(any(f.get(k) not in (None,'','(null)','N/A') for k in (('TRES','ReqTRES') if pending else ('AllocTRES','TRES'))),'complete requested/allocated TRES evidence, not empty GPU environment')
    for text in tres_fields:
        for item in text.split(','):
            if not any(token in item.lower() for token in ('gpu','mps','shard')):continue
            suffix=re.search(r'[:=](\d+)$',item)
            need(suffix is not None and int(suffix.group(1))==0,'ZERO GPU requested/allocated; never release nonzero GPU job')
    if pending:
        need(f.get('JobState')=='PENDING' and f.get('Reason') in ('JobHeldUser','JobHeldAdmin'),'held, unallocated pre-release dispatch')
        need(f.get('NodeList') in ('(null)','None',''),'no actual nodes allocated while held')
    if not pending:
        need(f.get('JobState')=='RUNNING' and f.get('NodeList')==NODE,'actual running node must be exact gpu09')
        alloc=dict(item.split('=',1) for item in f.get('AllocTRES',f.get('TRES','')).split(',') if '=' in item)
        need(alloc.get('cpu')=='4' and memory(alloc.get('mem',''))==6*1024**3 and alloc.get('node')=='1','actual allocated CPU/memory/node TRES')
    return f

def put(path,value):
    raw=(json.dumps(value,sort_keys=True,allow_nan=False)+'\n').encode()
    need(len(raw)<=1024**2,'bounded source/control record')
    with open(path,'xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())

def loader(entry,expected):
    # All source bytes are authenticated BEFORE import; executable entry is
    # fixed reviewed source, not chosen by the payload.
    return "import sys,json,base64,hashlib,importlib.abc,importlib.util\nraw=open(sys.argv[1],'rb').read(1048577)\nif hashlib.sha256(raw).hexdigest()!="+repr(expected)+":raise ValueError('exact request/source payload')\nd=json.loads(raw);mods=d['modules']\nclass L(importlib.abc.MetaPathFinder,importlib.abc.Loader):\n def find_spec(self,n,path=None,target=None):return importlib.util.spec_from_loader(n,self) if n in mods else None\n def create_module(self,s):return None\n def exec_module(self,m):exec(compile(base64.b64decode(mods[m.__name__]),'<frozen:'+m.__name__+'>','exec'),m.__dict__)\nsys.meta_path.insert(0,L());import "+entry+";"+entry+".execute(d)"

def main(payload):
    start=time.monotonic();deadline=start+6600;job=None;released=False;terminal=False;submit=None;cluster=None
    os.sched_setaffinity(0,set(sorted(os.sched_getaffinity(0))[:4]))
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    startup=Prepared(OPS)
    def command(label,args,stdin=b'',seconds=12,log_cap=4096):
        work=min(deadline-10,time.monotonic()+seconds)
        return child(args,stdin,work,work+3,OPS+'/'+label+'.log',log_cap=log_cap,env=clean_environment(os.environ))[0].decode('utf8')
    try:
        cluster=local_context(command,OPS)
        # Hash-bound execution payload is fixed before submission. The real job
        # ID is kernel/scheduler-bound in the allocation, then independently
        # compared with the single submission response by the native caller.
        payload_path=OPS+'/payload.json';runner_path=OPS+'/runner.py'
        execution=dict(payload['execution'],ops=OPS,cluster=cluster)
        raw=(json.dumps(execution,sort_keys=True)+'\n').encode();need(len(raw)<=1024**2,'small frozen source/input payload')
        boot=loader('phase_batch',hashlib.sha256(raw).hexdigest())
        with open(runner_path,'xb') as f:f.write(boot.encode());f.flush();os.fsync(f.fileno())
        put(payload_path,execution)
        script='#!/bin/sh\nexec python3 -I -S -B '+shlex.quote(runner_path)+' '+shlex.quote(payload_path)+'\n'
        args=['sbatch','--parsable','--wait','--hold','--no-requeue','--job-name='+NAME,'--partition='+PARTITION,'--qos='+QOS,
            '--nodelist='+NODE,'--nodes=1','--ntasks=1','--cpus-per-task=4','--mem=6144M',
            '--clusters='+cluster,'--hint=multithread','--propagate=NONE','--time=170','--chdir='+OPS,'--output='+OPS+'/batch-%j.log','--error='+OPS+'/batch-%j.log']
        # No GPU option is requested. Clear per-invocation inherited request
        # variables; do not modify global environment, site config or credentials.
        env=clean_environment(os.environ)
        submit=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,env=env)
        submit.stdin.write(script.encode());submit.stdin.close()
        selector=selectors.DefaultSelector();selector.register(submit.stdout,selectors.EVENT_READ,'out');selector.register(submit.stderr,selectors.EVENT_READ,'err')
        buffers={'out':bytearray(),'err':bytearray()}
        def pump(until):
            need(time.monotonic()<until,'owned sbatch control deadline')
            for key,_ in selector.select(.1):
                b=os.read(key.fileobj.fileno(),4096)
                if not b:selector.unregister(key.fileobj);continue
                need(len(buffers[key.data])+len(b)<=1024,'bounded scheduler CLI control')
                buffers[key.data].extend(b)
        until=time.monotonic()+20
        while b'\n' not in buffers['out'] and submit.poll() is None:pump(until)
        response=bytes(buffers['out']).decode('utf8')
        put(OPS+'/SUBMIT.json',dict(argv=args,response=response,stderr=bytes(buffers['err']).decode('utf8'),GPU_request_options=[],inherited_GPU_options_removed=True))
        need(re.fullmatch(r'\d+(?:;[A-Za-z0-9_.-]+)?\s*',response) is not None,'ambiguous submission response: retain/no retry')
        job,returned_cluster=submission(response,cluster)
        if returned_cluster!=cluster:
            cluster=returned_cluster
            raise ValueError('unrequested cluster context; held job cleanup only, no release')
        held=command('held',['scontrol','--clusters='+cluster,'show','job',job,'-o']);parsed=validate(held,job)
        put(OPS+'/HELD.json',dict(raw=held,parsed=parsed))
        put(OPS+'/DISPATCH.json',dict(job_id=job,cluster=cluster,held=parsed,payload_sha256=hashlib.sha256(raw).hexdigest(),GPU=0,CPUs=4,RAM_bytes=6*1024**3))
        print(json.dumps(dict(event='OWNED_HELD_DISPATCH',job_id=job,cluster=cluster,source_bundle_sha256=execution['source_bundle_sha256']),sort_keys=True),flush=True)
        command('release',['scontrol','--clusters='+cluster,'release',job]);released=True
        queue_deadline=time.monotonic()+110;running=False;content_sent=False
        # Bounded wait for this operation's control files, NOT a recurring
        # experiment monitor or a query of any historical job/controller.
        while submit.poll() is None and time.monotonic()<deadline-80:
            pump(deadline-80)
            if not content_sent and os.path.isfile(OPS+'/CONTENT.ready'):
                with open(OPS+'/CONTENT-VERIFIED.json','rb') as file:content_raw=file.read(32769)
                need(len(content_raw)<=32768,'finite technical content proof')
                content=json.loads(content_raw)
                need(content['job_id']==job and content['source_bundle_sha256']==execution['source_bundle_sha256'],'content live exact job/source')
                print(json.dumps(dict(event='CONTENT_VERIFIED',content=content,job_id=job,cluster=cluster),sort_keys=True),flush=True)
                content_sent=True;deadline=time.monotonic()+3090
            if not running and os.path.isfile(OPS+'/ALLOCATED.json'):running=True
            if not running and time.monotonic()>queue_deadline:raise TimeoutError('owned CPU allocation queue/startup allowance')
        need(submit.poll() is not None,'owned CPU allocation inclusive deadline')
        submit_code=submit.wait(timeout=1)
        while selector.get_map():pump(deadline-20)
        put(OPS+'/SBATCH-WAIT.json',dict(returncode=submit_code,stdout=bytes(buffers['out']).decode('utf8'),stderr=bytes(buffers['err']).decode('utf8')))
        # A result file alone is NOT proof that batch/container descendants exit.
        terminal_rows=command('terminal',['sacct','--clusters='+cluster,'-n','-P','-j',job,'--format=JobIDRaw,State%64,ExitCode,ElapsedRaw,TotalCPU,MaxRSS,AllocTRES'],seconds=15)
        rows=[line.split('|') for line in terminal_rows.splitlines() if line]
        exact=[row for row in rows if row[0]==job]
        need(len(exact)==1 and terminal_state(exact[0][1]) is not None,'exact terminal CPU allocation must reconcile')
        terminal=True
        result_path=OPS+'/CLOSED.json'
        if not os.path.isfile(result_path):raise RuntimeError('actual CPU stage failed: '+open(OPS+'/BATCH-FAILURE.json').read(65536))
        need(submit_code==0 and terminal_state(exact[0][1])=='COMPLETED' and exact[0][1]=='COMPLETED' and exact[0][2]=='0:0','successful complete CPU allocation required')
        result=json.loads(open(result_path).read(65536))
        result.update(job_id=job,terminal_scheduler_rows=rows,remote_coefficients=OPS+'/COEFFICIENT-EVIDENCE.json',
            CPU_allocation_terminal_independently_authenticated=True,controller_elapsed_seconds=time.monotonic()-start,controller_startup=startup.before)
        need(len(json.dumps(result,sort_keys=True).encode())<=32768,'complete small runtime control cap')
        print(json.dumps(dict(event='CPU_PHASES_TERMINAL',result=result),sort_keys=True),flush=True)
    except MemoryError:
        startup.allocation_failure()
        raise
    finally:
        def scheduler_cleanup():
            if job is None or terminal:return {'needed':False}
            raw=command('cleanup-owned-check',['scontrol','--clusters='+cluster,'show','job',job,'-o'])
            f=fields(raw)
            need(f.get('JobId')==job and f.get('JobName')==NAME and f.get('UserId','').endswith('('+str(os.getuid())+')'),'exact owned CPU cleanup identity unresolved; no wider cancellation')
            if terminal_state(f.get('JobState','')) is None:
                command('cleanup-owned-cancel',['scancel','--clusters='+cluster,job])
            for attempt in range(32):
                need(time.monotonic()<deadline-15,'owned cleanup reconciliation deadline')
                raw=command('cleanup-terminal-'+str(attempt),['sacct','--clusters='+cluster,'-n','-P','-j',job,'--format=JobIDRaw,State%64'],seconds=5,log_cap=256)
                rows=[line.split('|') for line in raw.splitlines() if line]
                exact=[row for row in rows if row[0]==job]
                if len(exact)==1 and terminal_state(exact[0][1]) is not None:
                    put(OPS+'/CLEANUP-TERMINAL.json',dict(job_id=job,cluster=cluster,raw=raw,terminal=terminal_state(exact[0][1]),success_inferred=False))
                    return {'scheduler_terminal_authenticated':True}
                time.sleep(1)
            raise RuntimeError('owned CPU allocation terminal accounting absent/delayed; unresolved, no retry')
        try:cleanup_both(lambda:stop_owned(submit) if submit is not None else None,scheduler_cleanup)
        finally:startup.close()

if __name__=='__main__':raise PermissionError('UNFROZEN phase dispatcher draft; no native/cluster entry authority')
