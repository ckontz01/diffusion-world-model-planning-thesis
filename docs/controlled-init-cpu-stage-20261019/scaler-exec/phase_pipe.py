"""Exclusive native RUNTIME002 with direct designated-SSD manifest readback.

Does not execute content/scaler operations. No full host manifest file/capture.
"""
import base64,ctypes,datetime,hashlib,json,os,queue,shlex,subprocess,sys,threading,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
V1=ROOT.parent;V2=V1/'v2'
BASE='/lustreFS/data/superworld/ckontzias/thesis'
RUNTIME=BASE+'/envs/hi-lewm-artifact-py311-cu121-swm006'
SIF=BASE+'/containers/pytorch-2.5.1-cuda12.1-cudnn9-runtime.sif'

class Pipe:
    def __init__(self,argv,payload,deadline):
        self.deadline=deadline;self.q=queue.Queue(2);self.err=bytearray();self.stop=threading.Event();self.error=None
        self.proc=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        def reader():
            try:
                while not self.stop.is_set():
                    b=self.proc.stdout.read1(65536)
                    while not self.stop.is_set():
                        try:self.q.put(b,timeout=.05);break
                        except queue.Full:pass
                    if not b:return
            except BaseException as e:self.error=repr(e)
        def stderr():
            while not self.stop.is_set():
                b=self.proc.stderr.read(4096)
                if not b:return
                if len(self.err)+len(b)>65536:self.error='bounded transport stderr';self.proc.kill();return
                self.err.extend(b)
        def writer():
            try:self.proc.stdin.write(payload);self.proc.stdin.close()
            except BaseException as e:self.error='transport stdin: '+repr(e)
        self.threads=[threading.Thread(target=f,daemon=True) for f in (reader,stderr,writer)]
        for t in self.threads:t.start()
    def chunks(self):
        while True:
            if time.monotonic()>=self.deadline:raise TimeoutError('native inclusive operation deadline')
            if self.error:raise OSError(self.error)
            try:b=self.q.get(timeout=.1)
            except queue.Empty:continue
            if not b:break
            yield b
        code=self.proc.wait(timeout=max(.01,self.deadline-time.monotonic()))
        if code:raise RuntimeError('transport nonzero '+str(code)+': '+self.err.decode('utf8','replace'))
    def close(self):
        self.stop.set()
        if self.proc.poll() is None:self.proc.kill()
        self.proc.wait(timeout=3)
        for s in (self.proc.stdin,self.proc.stdout,self.proc.stderr):
            try:s.close()
            except OSError:pass
        for t in self.threads:t.join(.1)

def ssh(code,seconds):
    remote=['timeout','-k','3s',str(seconds)+'s','python3','-B','-c',code]
    return ['wsl.exe','-d','Thesis-Ubuntu','-u','chris','--','timeout','-k','3s',str(seconds+5)+'s',
        'ssh','-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ConnectionAttempts=1','prometheus',
        ' '.join(shlex.quote(v) for v in remote)]

def bounded(pipe,cap):
    raw=bytearray()
    for b in pipe.chunks():
        if len(raw)+len(b)>cap:raise ValueError('bounded small control output; never manifest capture')
        raw.extend(b)
    return bytes(raw)

def volume(deadline):
    argv=['powershell','-NoProfile','-Command','Get-Volume -DriveLetter D | Select-Object FileSystemLabel,UniqueId,HealthStatus,OperationalStatus,SizeRemaining | ConvertTo-Json -Compress']
    p=Pipe(argv,b'',deadline)
    try:v=json.loads(bounded(p,8192).decode('utf-8-sig'))
    finally:p.close()
    if not(v['FileSystemLabel']=='THESIS_SSD' and '0a2f1ba9-0000-0000-0000-100000000000' in v['UniqueId'].lower()
           and v['HealthStatus']=='Healthy' and v['OperationalStatus']=='OK' and v['SizeRemaining']>=40000000000):
        raise ValueError('designated SSD identity/health/free-space gate')
    return v

def request():
    inputs=json.loads((V1/'INPUTS.json').read_text());named=[]
    for m in inputs['models']:
        named.append(dict(path=m['checkpoint_path'],sha256=m['checkpoint_sha256'],kind='proposer opaque hash only'))
    for task,item in inputs['tasks'].items():
        model=item['world_model'];named.append(dict(path=model['path'],sha256=model['sha256'],kind=task+' world model opaque hash only'))
    if len(named)!=21:raise ValueError('exact18 proposers plus3 world models')
    for r in json.loads((V2/'BINDING-SOURCES.json').read_text())['sources']:
        if r['path'].startswith(BASE+'/'):named.append(dict(path=r['path'],sha256=r['sha256'],kind='reviewed named source reference'))
    named.append(dict(path=SIF,kind='current SIF opaque identity, not historical equivalence'))
    return dict(runtime=RUNTIME,named=named,runtime_work_seconds=1150,
        historical_runtime_equivalence_proved=False,model_deserialization=False,GPU=0)
