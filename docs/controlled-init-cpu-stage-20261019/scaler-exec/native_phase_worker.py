"""One approved content/scaler CPU route. No host coefficient evidence file.

Complete coefficient copies: remote CPU file, own Git object, GitHub blob,
direct SSD member. API readback stays in bounded RAM; no fifth cached blob.
"""
import base64,hashlib,json,os,shlex,subprocess,sys,time,zipfile
from pathlib import Path
import native_pipe as native
from native_io import Parent,bind_fd,write_control
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
REPO='ckontz01/diffusion-world-model-planning-thesis'
OPS='/lustreFS/data/superworld/ckontzias/thesis/manifests/controlled-init-CONTENT001-SCALER002-CPU'
NAME='controlled-init-cpu-scaler002';BRANCH='controlled-init-cpu-coefficients-20261019'
PREFIX='docs/controlled-init-cpu-stage-20261019/coefficients/'

def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,text):
    if not value:raise ValueError(text)
def record(name,value):
    path=HERE/'operations'/name;path.parent.mkdir(exist_ok=True)
    raw=(json.dumps(value,sort_keys=True,allow_nan=False)+'\n').encode();need(len(raw)<=65536,'bounded non-payload native receipt')
    with path.open('xb') as file:file.write(raw);file.flush();os.fsync(file.fileno())
def ssh(code,seconds):
    remote=['timeout','-k','3s',str(seconds)+'s','python3','-I','-S','-B','-c',code]
    return ['wsl.exe','-d','Thesis-Ubuntu','-u','chris','--','timeout','-k','3s',str(seconds+5)+'s','ssh',
        '-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ConnectionAttempts=1','prometheus',' '.join(shlex.quote(v) for v in remote)]
def command(args,data=b'',cap=1048576,deadline=None):
    pipe=native.Pipe(args,data,min(deadline,time.monotonic()+60))
    try:return native.bounded(pipe,cap)
    finally:pipe.close()
def git(args,data=b'',deadline=None):
    return command(['git','--git-dir='+str(ROOT/'publication.git')]+args,data,1048576,deadline)

def publish(raw,closed,sourcepub,deadline):
    need(time.monotonic()+240<deadline,'full remaining Git/SSD closure allowance')
    need(len(raw)<=262144 and sha(raw)==closed['coefficient_sha256'],'one complete coefficient blob')
    old=command(['git','ls-remote','--heads','https://github.com/'+REPO+'.git','refs/heads/'+BRANCH],deadline=deadline)
    need(not old.strip(),'existing result branch: no overwrite/no re-publication')
    blob=git(['hash-object','-w','--stdin'],raw,deadline).decode().strip()
    need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==blob,'coefficient Git raw identity')
    # Own already-generated index reused; never stage a raw host evidence copy.
    env=dict(os.environ,GIT_INDEX_FILE=str(ROOT/'recovery.index'))
    def index(args,data=b''):
        p=subprocess.run(['git','--git-dir='+str(ROOT/'publication.git')]+args,input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,timeout=min(30,max(1,deadline-time.monotonic())))
        need(p.returncode==0 and len(p.stdout)<=65536 and len(p.stderr)<=8192,'bounded owned Git index operation');return p.stdout
    index(['read-tree',sourcepub['commit']])
    index(['update-index','--index-info'],('100644 '+blob+'\t'+PREFIX+'COEFFICIENT-EVIDENCE.json\n').encode())
    metadata=(json.dumps(dict(classification='RECONSTRUCTED_PREPROCESSING',coefficient_blob=blob,bytes=len(raw),sha256=sha(raw),closed=closed),sort_keys=True)+'\n').encode()
    meta_blob=git(['hash-object','-w','--stdin'],metadata,deadline).decode().strip()
    index(['update-index','--index-info'],('100644 '+meta_blob+'\t'+PREFIX+'CLOSURE.json\n').encode())
    tree=index(['write-tree']).decode().strip()
    commit=git(['commit-tree',tree,'-p',sourcepub['commit']],b'Preserve CPU-only reconstructed native normalization and independent fresh-process reproduction; NO campaign\n',deadline).decode().strip()
    git(['update-ref','refs/heads/'+BRANCH,commit,'0'*40],deadline=deadline)
    git(['push','origin',commit+':refs/heads/'+BRANCH],deadline=deadline)
    # Configured gh credentials are used normally, never extracted or replayed.
    response=command(['C:/Program Files/GitHub CLI/gh.exe','api','repos/'+REPO+'/git/blobs/'+blob],cap=1048576,deadline=deadline)
    remote=json.loads(response)
    need(remote['encoding']=='base64' and remote['sha']==blob and remote['size']==len(raw),'actual remote blob identity')
    decoded=base64.b64decode(''.join(remote['content'].split()),validate=True)
    need(decoded==raw and sha(decoded)==sha(raw),'implementation-independent full GitHub byte readback, no disk cache')
    commit_raw=command(['C:/Program Files/GitHub CLI/gh.exe','api','repos/'+REPO+'/git/commits/'+commit],deadline=deadline)
    actual=json.loads(commit_raw)
    need(actual['sha']==commit and actual['tree']['sha']==tree and actual['parents'][0]['sha']==sourcepub['commit'],'remote actual commit/tree/parent')
    reference=json.loads(command(['C:/Program Files/GitHub CLI/gh.exe','api','repos/'+REPO+'/git/ref/heads/'+BRANCH],cap=8192,deadline=deadline))
    need(reference['ref']=='refs/heads/'+BRANCH and reference['object']['type']=='commit' and reference['object']['sha']==commit,'actual published GitHub branch reference')
    volume=native.volume(min(deadline-30,time.monotonic()+25))
    dest=Path('D:/THESIS-BACKUPS')/BRANCH
    need(not dest.exists(),'exclusive new coefficient package')
    dest.mkdir();target=dest/('cpu-evidence-'+commit+'.zip')
    manifest=(json.dumps(dict(commit=commit,source_commit=sourcepub['commit'],members=[
        dict(path='COEFFICIENT-EVIDENCE.json',bytes=len(raw),sha256=sha(raw)),
        dict(path='CLOSURE.json',bytes=len(metadata),sha256=sha(metadata))],coefficient_full_logical_disk_copies=4,
        runtime_native_technical_gate_or_campaign_run=False),sort_keys=True)+'\n').encode()
    with Parent(dest) as parent,target.open('x+b') as file:
        bound=bind_fd(file.fileno());parent.check()
        with zipfile.ZipFile(file,'w',compression=zipfile.ZIP_STORED) as archive:
            archive.writestr('COEFFICIENT-EVIDENCE.json',raw);archive.writestr('CLOSURE.json',metadata);archive.writestr('PACKAGE-MANIFEST.json',manifest)
        file.flush();os.fsync(file.fileno());file.seek(0);stored=file.read(1048577)
        need(len(stored)<=1048576,'one MiB coefficient package cap, no compression discount')
        whole=sha(stored);file.seek(0)
        with zipfile.ZipFile(file) as archive:
            need(archive.namelist()==['COEFFICIENT-EVIDENCE.json','CLOSURE.json','PACKAGE-MANIFEST.json'],'exact SSD membership')
            need(archive.read('COEFFICIENT-EVIDENCE.json')==raw and archive.read('CLOSURE.json')==metadata and archive.read('PACKAGE-MANIFEST.json')==manifest,'every-member same-opened SSD readback')
        file.seek(0);need(sha(file.read(1048577))==whole and bind_fd(file.fileno())==bound,'complete stored ZIP readback and actual GUID binding')
        parent.check()
    result=dict(commit=commit,coefficient_sha256=sha(raw),coefficient_blob=blob,coefficient_bytes=len(raw),SSD_path=str(target),
        archive_sha256=whole,archive_bytes=len(stored),whole_every_member_verified=True,remote_full_blob_readback_verified=True,
        volume=volume,coefficient_full_disk_copies=4,no_host_coefficient_file_or_host_ZIP=True)
    sidecar=(json.dumps(result,sort_keys=True)+'\n').encode();write_control(dest/'SSD-VERIFIED.json',sidecar,deadline-20,time.monotonic)
    return result

def main(start,overall_deadline):
    deadline=start+7200;pipe=None;dispatch=None;closed=None;phase='CONTENT001'
    try:
        sourcepub=json.loads((HERE/'publication/PUBLICATION.json').read_text());sourceSSD=json.loads((HERE/'publication/SSD-VERIFIED.json').read_text())
        need(sourcepub['commit']==sourceSSD['commit'] and sourceSSD['whole_and_every_member_verified'],'source publication/SSD before dispatch')
        freeze=json.loads((HERE/'FREEZE-PHASES.json').read_text())
        for member in freeze['members']+freeze['trusted_inputs']:
            path=Path(member['path']);path=path if path.is_absolute() else ROOT/path
            raw=path.read_bytes();need(len(raw)==member['bytes'] and sha(raw)==member['sha256'],'frozen source/input')
        runtime_path=ROOT/'runtime-r7/operations/RUNTIME007.json';runtime_bytes=runtime_path.read_bytes();runtime=json.loads(runtime_bytes)
        need(runtime['status']=='ACTUAL_COMPOSITE_RUNTIME_AND_SSD_VERIFIED'
            and runtime['summary']['CPU_allocation_terminal_independently_authenticated'],'actual runtime and designatedSSD prerequisites')
        identity=json.loads((ROOT/'runtime-r7/UPSTREAM-ABI-IDENTITY.json').read_text())
        need(identity['exact_installed_header_bytes_match'] and identity['commit']=='aa90d9a8c96a9683d033456666e00f5065c0aaeb'
            and identity['sha256']=='afc7cef2a4030dba2708a8e68ef757d77ef6d0393a27f3af227cf898f8e8ccdb','frozen supplemental source identity; fresh phase ABI inspection still mandatory')
        spec=json.loads((ROOT.parent/'v2/SCALER-RECOVERY.json').read_text());spec['runtime_prefix']=native.RUNTIME
        datasets={}
        for column in spec['exact_columns']:
            ref=column['dataset_historical_identity'];datasets[column['task']]=dict(path=ref['path'],bytes=ref['historical_bytes'],sha256=ref['sha256'])
        need(len(datasets)==3 and len(spec['exact_columns'])==5 and sum(r['bytes'] for r in datasets.values())==247149363200,'exact approved three whole files and five columns')
        volume=native.volume(min(deadline-30,time.monotonic()+25))
        modules={name:base64.b64encode((ROOT/path).read_bytes()).decode() for name,path in freeze['runtime_modules'].items()}
        bundle=sha(json.dumps(modules,sort_keys=True).encode());runtime_sha=sha(runtime_bytes)
        execution=dict(modules=modules,source_bundle_sha256=bundle,BASE=native.BASE,SIF=native.SIF,runtime=native.RUNTIME,
            request=dict(datasets=datasets,spec=spec,runtime_receipt_sha256=runtime_sha,
                runtime_binding=dict(segments=runtime['summary']['segments'],manifest_sha256=sha(json.dumps(runtime['summary']['segments'],sort_keys=True).encode()),kernel_release=runtime['summary']['ABI']['kernel_release'])))
        payload=(json.dumps(dict(host_modules=modules,control=dict(execution=execution)),sort_keys=True)+'\n').encode()
        boot="import sys,hashlib,json,base64,importlib.abc,importlib.util\nb=sys.stdin.buffer.readline(1048577)\nif hashlib.sha256(b).hexdigest()!="+repr(sha(payload))+":raise ValueError('frozen CPU phase source')\nd=json.loads(b);m=d['host_modules']\nclass L(importlib.abc.MetaPathFinder,importlib.abc.Loader):\n def find_spec(self,n,path=None,target=None):return importlib.util.spec_from_loader(n,self) if n in m else None\n def create_module(self,s):return None\n def exec_module(self,o):exec(compile(base64.b64decode(m[o.__name__]),'<frozen:'+o.__name__+'>','exec'),o.__dict__)\nsys.meta_path.insert(0,L());import dispatch_control;dispatch_control.main(d['control'])"
        pipe=native.Pipe(ssh(boot,10500),payload,deadline-60);buffer=bytearray();transcript=[]
        for chunk in pipe.chunks():
            buffer.extend(chunk);need(len(buffer)<=65536,'small complete phase event line')
            while b'\n' in buffer:
                line,rest=bytes(buffer).split(b'\n',1);buffer[:]=rest;message=json.loads(line);transcript.append(message)
                if message['event']=='OWNED_HELD_DISPATCH':
                    need(message['source_bundle_sha256']==bundle,'exact owned held job event');dispatch=message
                    record('OWNED-DISPATCH.json',message)
                elif message['event']=='CONTENT_VERIFIED':
                    need(phase=='CONTENT001' and dispatch is not None and message['job_id']==dispatch['job_id'],'one exact content completion')
                    content=message['content'];need(content['runtime_receipt_sha256']==runtime_sha and content['source_bundle_sha256']==bundle,'content exact runtime/source')
                    for task,ref in datasets.items():
                        proof=content['verified'][task]
                        need(proof['path']==ref['path'] and proof['measured_sha256']==ref['sha256'] and proof['bytes']==ref['bytes'] and proof['whole_file_read_passes']==1,'all exact full-file identities')
                    record('CONTENT001.json',content);phase='SCALER002';phase_start=time.monotonic();deadline=min(overall_deadline,phase_start+3600)
                    record('SCALER002.intent.started',dict(started_monotonic=phase_start,job_id=dispatch['job_id'],no_retry=True))
                    print(json.dumps(dict(event='SCALER_CLOCK_REQUEST',started_monotonic=phase_start)),flush=True)
                    need(sys.stdin.buffer.readline(100)==b'SCALER-PARENT-CLOCK-ARMED\n','independent native scaler clock armed before permit')
                    pipe.deadline=deadline-540
                    permit=dict(nonce=content['nonce'],phase='SCALER002',job_id=dispatch['job_id'],source_bundle_sha256=bundle,runtime_receipt_sha256=runtime_sha)
                    code="import os,json;from pathlib import Path;p=Path("+repr(OPS+'/SCALER.PERMIT.json')+");b="+repr((json.dumps(permit,sort_keys=True)+'\n').encode())+"\nf=p.open('xb');f.write(b);f.flush();os.fsync(f.fileno());f.close();print('PERMIT_WRITTEN')"
                    need(command(ssh(code,20),cap=4096,deadline=deadline).strip()==b'PERMIT_WRITTEN','one native phase permit; ambiguous failure never retried')
                elif message['event']=='CPU_PHASES_TERMINAL':closed=message['result']
                else:raise ValueError('unexpected phase event')
        need(closed is not None and phase=='SCALER002' and closed['CPU_allocation_terminal_independently_authenticated'],'actual successful CPU terminal before evidence transfer')
        need(closed['source_bundle_sha256']==bundle and closed['runtime_receipt_sha256']==runtime_sha and closed['job_id']==dispatch['job_id'],'closed exact source/runtime/job')
        record('CLOSED-CPU.json',closed)
        path=closed['remote_coefficients'];size=closed['coefficient_bytes'];expected=closed['coefficient_sha256']
        need(path==OPS+'/COEFFICIENT-EVIDENCE.json' and 0<size<=262144,'fixed coefficient source file/cap')
        transfer="import os,sys,hashlib,stat\np="+repr(path)+"\nf=os.open(p,os.O_RDONLY|os.O_NOFOLLOW);s=os.fstat(f);b=os.read(f,262145);a=os.fstat(f);x=os.lstat(p)\ndef pin(s):return(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)\nif not stat.S_ISREG(s.st_mode) or len(b)!="+str(size)+" or pin(s)!=pin(a) or pin(s)!=pin(x) or hashlib.sha256(b).hexdigest()!="+repr(expected)+":raise ValueError('closed coefficient bytes')\nos.close(f);sys.stdout.buffer.write(b)"
        raw=command(ssh(transfer,60),cap=262144,deadline=deadline);need(len(raw)==size and sha(raw)==expected,'complete authenticated coefficient transfer')
        evidence=json.loads(raw);need(evidence['exact_typed_fit_state_and_artificial_probe_bits_agree'] and evidence['selected_column_read_passes']==2,'complete independent typed scaler closure')
        publication=publish(raw,closed,sourcepub,deadline-60)
        result=dict(status='APPROVED_CPU_STAGE_COMPLETE_RECONSTRUCTED_PREPROCESSING',publication=publication,closed=closed,
            CONTENT001_complete=True,SCALER002_complete=True,selected_column_bytes=387740544,selected_column_passes=2,
            protected_nonselected_rows_exposed=True,raw_column_disk_copies=0,model_policy_simulator_campaign_executed=False,
            native_elapsed_seconds=time.monotonic()-start,SCALER_native_elapsed_seconds=time.monotonic()-phase_start)
        record('CPU-STAGE.provisional.json',result);print(json.dumps(dict(event='CPU_STAGE_COMPLETE',commit=publication['commit'])),flush=True)
    except BaseException as error:
        record('CPU-STAGE.failure.json',dict(phase=phase,error=repr(error)[:2048],owned_dispatch=dispatch,
            no_retry=True,exposure='unknown if phase permitted and complete event missing; do not infer zero',elapsed_seconds=time.monotonic()-start))
        raise
    finally:
        if pipe is not None:
            try:pipe.close()
            finally:
                record('TRANSPORT-IDENTITY.json',dict(stderr_bytes=len(pipe.err),stderr_sha256=sha(bytes(pipe.err))))
