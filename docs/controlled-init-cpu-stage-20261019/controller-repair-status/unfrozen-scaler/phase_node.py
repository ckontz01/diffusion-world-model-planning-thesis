"""ONE content pass then TWO fixed column roles; no model/policy/simulator.

Executed only by a separately frozen, authenticated CPU-only scheduler caller.
All files are exclusive in the caller's new operation directory. No dispatcher
or authority is inferred from this module being present.
"""
import base64,hashlib,json,os,resource,selectors,signal,socket,subprocess,sys,time
from content_bridge import Guard
from fit_protocol import compare
from bounded_child import stop_owned

def need(value,text):
    if not value:raise ValueError(text)

def put(path,value,cap=1048576):
    raw=(json.dumps(value,sort_keys=True,allow_nan=False)+'\n').encode()
    need(len(raw)<=cap,'bounded pre-write coefficient/control bytes')
    with open(path,'xb') as file:file.write(raw);file.flush();os.fsync(file.fileno())
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def send(sock,value):
    raw=(json.dumps(value,sort_keys=True,allow_nan=False)+'\n').encode()
    need(len(raw)<=65536,'finite role permission')
    sock.sendall(raw)

def receive(sock,buffer,deadline):
    while b'\n' not in buffer:
        left=deadline-time.monotonic();need(left>0,'finite role/cleanup deadline')
        sock.settimeout(min(1,left))
        try:chunk=sock.recv(4096)
        except socket.timeout:continue
        need(bool(chunk),'role closed without complete fixed result')
        buffer.extend(chunk);need(len(buffer)<=131072,'complete tiny coefficient event/result bound')
    line,rest=bytes(buffer).split(b'\n',1);buffer[:]=rest
    return json.loads(line)

def spawn_role(role,modules,guards,CPUs,ops):
    parent,child=socket.socketpair();fds={k:g.fd for k,g in guards.items()}
    allowed=('content_bridge','fit_protocol','independent_math','scaler_roles','finite_process','runtime_bind')
    selected={k:modules[k] for k in allowed}
    # Fixed module names, reviewed source bytes; no artifact-chosen callable.
    payload=json.dumps(dict(modules=selected,role=role,fd=child.fileno(),FDs=fds,CPUs=CPUs),sort_keys=True).encode()
    digest=hashlib.sha256(payload).hexdigest()
    boot="import sys,json,base64,hashlib,importlib.abc,importlib.util\nb=sys.stdin.buffer.read(65537)\nif len(b)>65536 or hashlib.sha256(b).hexdigest()!="+repr(digest)+":raise ValueError('fixed role source digest')\nd=json.loads(b);m=d['modules']\nclass L(importlib.abc.MetaPathFinder,importlib.abc.Loader):\n def find_spec(self,n,path=None,target=None):\n  if n.split('.')[0] in ('torch','mujoco','dm_control','stable_worldmodel','pygame'):raise ImportError('forbidden model/simulator import')\n  return importlib.util.spec_from_loader(n,self) if n in m else None\n def create_module(self,s):return None\n def exec_module(self,o):exec(compile(base64.b64decode(m[o.__name__]),'<frozen:'+o.__name__+'>','exec'),o.__dict__)\nsys.meta_path.insert(0,L());import scaler_roles;scaler_roles.main(d['role'],d['fd'],d['CPUs'],3*1024**3,d['FDs'])"
    need(len(payload)<=65536,'minimal fresh-role bundle')
    log=open(ops+'/'+role+'.log','xb')
    try:
        proc=subprocess.Popen([sys.executable,'-I','-S','-B','-c',boot],stdin=subprocess.PIPE,stdout=log,stderr=log,
            start_new_session=True,pass_fds=tuple(fds.values())+(child.fileno(),))
        proc.stdin.write(payload);proc.stdin.close();child.close()
        buffer=bytearray();ready=receive(parent,buffer,time.monotonic()+30)
        need(ready['ready']==role and ready['AS_limit']==3*1024**3 and ready['CPU_affinity']==CPUs and not ready['numerical_modules_loaded'],'precreated fresh limited-role readiness')
        return dict(role=role,proc=proc,socket=parent,buffer=buffer,log=log,ready=ready)
    except BaseException:
        child.close();parent.close();log.close()
        if 'proc' in locals():stop_owned(proc)
        raise

def close_role(item):
    try:proof=stop_owned(item['proc'])
    finally:item['socket'].close();item['log'].close()
    return proof

def main(request,modules):
    ops=request['ops'];begin=time.monotonic();content_deadline=begin+6250
    signal.alarm(6300);guards={};roles=[];exposure=[];verified={};phase='CONTENT001';results={};closed=[]
    os.sched_setaffinity(0,set(request['CPUs']))
    resource.setrlimit(resource.RLIMIT_AS,(512*1024**2,6*1024**3))
    resource.setrlimit(resource.RLIMIT_FSIZE,(1048576,1048576));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    with open(ops+'/CONTENT001.started','xb') as f:f.write(b'one opaque pass, exact named files, no retry\n')
    try:
        need(request['ABI']['definitions_authenticated'],'accepted installed ABI before ioctl/hash; no stat fallback')
        for task,reference in request['datasets'].items():guards[task]=Guard(task,reference)
        # Create BOTH fresh exec workers before lowering the parent's HARD AS.
        for role in ('producer','independent'):roles.append(spawn_role(role,modules,guards,request['CPUs'],ops))
        resource.setrlimit(resource.RLIMIT_AS,(512*1024**2,512*1024**2))
        for item in roles:
            send(item['socket'],dict(phase='PRECHECK',role=item['role'],spec=request['spec'],runtime_binding=request['runtime_binding'],content_deadline=content_deadline))
            precheck=receive(item['socket'],item['buffer'],min(content_deadline,time.monotonic()+120))
            need(precheck.get('event')=='RUNTIME_PRECHECK_COMPLETE' and precheck['role']==item['role'],'fresh numerical/loaded-runtime precheck BEFORE whole-file hash')
        for task,guard in guards.items():
            verified[task]=guard.verify_once(content_deadline)
            for other in guards.values():other.check()
        content=dict(status='CONTENT_VERIFIED_LUSTRE_VERSION_CONTINUITY',verified=verified,source_bundle_sha256=request['source_bundle_sha256'],
            runtime_receipt_sha256=request['runtime_receipt_sha256'],job_id=request['job_id'],nonce=os.urandom(16).hex(),
            whole_file_passes_per_dataset=1,opaque_payload_bytes=sum(v['bytes'] for v in verified.values()),
            immutable_snapshot_claim=False,raw_dataset_copies=0,elapsed_seconds=time.monotonic()-begin)
        put(ops+'/CONTENT-VERIFIED.json',content)
        with open(ops+'/CONTENT.ready','xb'):pass
        ready_deadline=time.monotonic()+30
        while not os.path.exists(ops+'/SCALER.PERMIT.json'):
            need(time.monotonic()<ready_deadline,'no timely native scaler permit; no column read')
            time.sleep(.05)
        with open(ops+'/SCALER.PERMIT.json','rb') as f:raw=f.read(4097)
        need(len(raw)<=4096,'bounded native phase permit');permit=json.loads(raw)
        need(time.monotonic()<ready_deadline and permit==dict(nonce=content['nonce'],phase='SCALER002',job_id=request['job_id'],
            source_bundle_sha256=request['source_bundle_sha256'],runtime_receipt_sha256=request['runtime_receipt_sha256']),
            'native permit exact nonce/job/runtime/source and arrival window')
        phase='SCALER002';scaler_begin=time.monotonic();deadline=scaler_begin+2940;signal.alarm(3000)
        with open(ops+'/SCALER002.started','xb'):pass
        for item in roles:
            role=item['role']
            send(item['socket'],dict(phase=phase,role=role,deadline=deadline,datasets=request['datasets'],verified=verified,spec=request['spec'],runtime_binding=request['runtime_binding']))
            while True:
                message=receive(item['socket'],item['buffer'],deadline)
                if 'event' in message:
                    exposure.append(message);put(ops+'/EXPOSURE-'+str(len(exposure)).zfill(2)+'.json',message,4096)
                    continue
                need(message.get('status')=='PROVISIONAL_COEFFICIENTS_NOT_ACCEPTED' and message['role']==role,'complete fixed role result')
                results[role]=message;break
            code=item['proc'].wait(timeout=max(.01,deadline-time.monotonic()))
            need(code==0,'fixed role zero exit')
            closed.append(dict(role=role,proof=close_role(item)));item['closed']=True
            for guard in guards.values():guard.check()
        expected={c['task']+'/'+c['column'] for c in request['spec']['exact_columns']}
        for role in ('producer','independent'):need(set(results[role]['coefficients'])==expected,'exact five-column result coverage')
        for key in sorted(expected):compare(results['producer']['coefficients'][key],results['independent']['coefficients'][key])
        for guard in guards.values():guard.check()
        result=dict(status='RECONSTRUCTED_PREPROCESSING_INDEPENDENT_REPEAT_VERIFIED',content=content,roles=results,
            exact_typed_fit_state_and_artificial_probe_bits_agree=True,closed_role_groups=closed,exposure_events=exposure,
            protected_nonselected_rows_exposed=True,selected_column_read_passes=2,raw_column_disk_copies=0,
            selected_column_logical_bytes=2*request['spec']['total_full_column_logical_bytes_once'],
            GPU=0,model_policy_simulator_neural_training=False,CPU_seconds=time.process_time(),
            own_peak_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,measurement_scope='container parent only; roles/cgroup separate',
            CONTENT_elapsed_seconds=content['elapsed_seconds'],SCALER_elapsed_seconds=time.monotonic()-scaler_begin,
            source_bundle_sha256=request['source_bundle_sha256'],runtime_receipt_sha256=request['runtime_receipt_sha256'],job_id=request['job_id'])
        put(ops+'/COEFFICIENT-EVIDENCE.json',result,262144)
        signal.alarm(0)
    except BaseException as error:
        put(ops+'/PHASE-FAILURE.json',dict(status='STOPPED_NO_RETRY',phase=phase,error=repr(error)[:2048],
            whole_file_reads={k:dict(started=g.hash_started,bytes_returned=g.hash_bytes,complete=g.verified is not None) for k,g in guards.items()},
            exposure_events=exposure,partial_column_exposure_may_exceed_completed_events=phase=='SCALER002',
            do_not_infer_zero_after_ambiguous_transport=True,raw_column_disk_copies=0))
        raise
    finally:
        for item in roles:
            if not item.get('closed'):close_role(item)
        for guard in guards.values():guard.close()
