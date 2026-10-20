"""Independent native CONTENT7200 / SCALER3600 clocks; no campaign entry."""
import base64,ctypes,hashlib,json,os,subprocess,sys,threading,time,types
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
HELPER=Path('C:/Users/Chris/thesis-recovery/world-model-diagnostic-preparation-20261004/wm_diag0/windows_limits.py')
HELPER_SHA='5d50091560d8c2a1da069d459619687e6fe7e85935b6317c36903753c97d1bff'

def sha(b):return hashlib.sha256(b).hexdigest()
def put(path,obj):
    b=(json.dumps(obj,sort_keys=True,allow_nan=False)+'\n').encode()
    if len(b)>65536:raise ValueError('finite native control')
    with path.open('xb') as file:file.write(b);file.flush();os.fsync(file.fileno())

def main():
    if not (HERE/'FREEZE-PHASES.json').is_file() or not (ROOT/'runtime-r6/operations/RUNTIME006.json').is_file():
        raise PermissionError('UNFROZEN_OR_RUNTIME_PREREQUISITE_MISSING: ZERO content/scaler operations started')
    start=time.monotonic();overall=start+10800;deadline=[start+7200];done=threading.Event();phase=['CONTENT001'];errors=[];proc=None
    def fatal():
        while not done.wait(.05):
            if time.monotonic()>=deadline[0]:os._exit(125)
    threading.Thread(target=fatal,daemon=True).start()
    folder=HERE/'operations';folder.mkdir(exist_ok=True)
    for base in (ROOT/'operations',ROOT/'recovery/operations',ROOT/'recovery-slurm/operations',folder):
        if any(base.glob('CONTENT001.*')) or any(base.glob('SCALER002.*')):raise ValueError('started/ambiguous approved content or scaler label; no retry')
    put(folder/'CONTENT001.started',dict(started_monotonic=start,CPUs=4,RAM_bytes=8*1024**3,GPU=0,wall_seconds=7200,
        selected_whole_files=3,total_bytes=247149363200,opaque_only=True,no_retry=True))
    try:
        freeze=json.loads((HERE/'FREEZE-PHASES.json').read_text())
        for member in freeze['members']+freeze['trusted_inputs']:
            path=Path(member['path']);path=path if path.is_absolute() else ROOT/path
            raw=path.read_bytes()
            if len(raw)!=member['bytes'] or sha(raw)!=member['sha256']:raise ValueError('frozen CPU source/input identity')
        raw=HELPER.read_bytes()
        if sha(raw)!=HELPER_SHA or not any(Path(i['path'])==HELPER and i['sha256']==HELPER_SHA for i in freeze['trusted_inputs']):raise ValueError('native helper BEFORE import')
        helper=types.ModuleType('_same_source_windows_limits');exec(compile(raw,str(HELPER),'exec'),helper.__dict__)
        k,h,x=helper.limits();x.job_memory=256*1024**2;x.basic.flags|=0x2000
        if not k.SetInformationJobObject(h,9,ctypes.byref(x),ctypes.sizeof(x)):raise ctypes.WinError()
        modules={name:dict(path=str(ROOT/path),source=base64.b64encode((ROOT/path).read_bytes()).decode()) for name,path in freeze['native_modules'].items()}
        data=(json.dumps(dict(modules=modules,start=start,overall=overall),sort_keys=True)+'\n').encode()
        if len(data)>1048576:raise ValueError('bounded native source bundle')
        boot="import sys,json,base64,hashlib,importlib.abc,importlib.util\nb=sys.stdin.buffer.readline(1048577)\nif hashlib.sha256(b).hexdigest()!="+repr(sha(data))+":raise ValueError('CPU native source')\nd=json.loads(b);m=d['modules']\nclass L(importlib.abc.MetaPathFinder,importlib.abc.Loader):\n def find_spec(self,n,path=None,target=None):return importlib.util.spec_from_loader(n,self) if n in m else None\n def create_module(self,s):return None\n def exec_module(self,o):o.__file__=m[o.__name__]['path'];exec(compile(base64.b64decode(m[o.__name__]['source']),o.__file__,'exec'),o.__dict__)\nsys.meta_path.insert(0,L());import native_phase_worker;native_phase_worker.main(d['start'],d['overall'])"
        proc=subprocess.Popen([sys.executable,'-I','-S','-X','utf8','-B','-c',boot],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        buffers={'out':bytearray(),'err':bytearray()}
        def out():
            pending=bytearray()
            try:
                while True:
                    line=proc.stdout.readline(8193)
                    if not line:return
                    if len(buffers['out'])+len(line)>8192:raise ValueError('bounded native phase event output')
                    buffers['out'].extend(line);msg=json.loads(line)
                    if msg['event']=='SCALER_CLOCK_REQUEST':
                        began=msg['started_monotonic']
                        if phase[0]!='CONTENT001' or type(began) not in (int,float) or not start<=began<deadline[0] or began>time.monotonic():raise ValueError('one native phase clock request')
                        phase[0]='SCALER002';deadline[0]=min(overall,began+3600)
                        put(folder/'SCALER002.started',dict(started_monotonic=began,wall_seconds=3600,read_passes_max=2,GPU=0,
                            full_column_logical_bytes_max=387740544,no_retry=True,permit_intent_counts_even_if_transport_ambiguous=True))
                        proc.stdin.write(b'SCALER-PARENT-CLOCK-ARMED\n');proc.stdin.flush();proc.stdin.close()
                    elif msg['event']!='CPU_STAGE_COMPLETE':raise ValueError('unexpected native phase event')
            except BaseException as e:errors.append(repr(e));proc.kill()
        def err():
            while True:
                b=proc.stderr.read(4096)
                if not b:return
                if len(buffers['err'])+len(b)>8192:errors.append('bounded native phase stderr');proc.kill();return
                buffers['err'].extend(b)
        threads=[threading.Thread(target=f,daemon=True) for f in (out,err)]
        for t in threads:t.start()
        proc.stdin.write(data);proc.stdin.flush()
        while proc.poll() is None:
            if time.monotonic()>=deadline[0]-60:raise TimeoutError('phase work deadline including publication/SSD before native cleanup')
            try:proc.wait(timeout=.1)
            except subprocess.TimeoutExpired:pass
        for t in threads:t.join(1)
        for key,b in buffers.items():
            with (folder/('native-'+key+'.log')).open('xb') as file:file.write(b);file.flush();os.fsync(file.fileno())
        if errors or proc.returncode:raise RuntimeError('native CPU phase worker failed: '+repr(errors))
        result=json.loads((folder/'CPU-STAGE.provisional.json').read_text())
        if phase[0]!='SCALER002' or time.monotonic()>=deadline[0]-20:raise TimeoutError('no late/incomplete CPU acceptance')
        result.update(independent_native_two_phase_clock_supervision=True,end_to_end_elapsed_seconds=time.monotonic()-start,
            GPU=0,campaign_started=False)
        put(folder/'CPU-STAGE-COMPLETE.json',result)
        print(json.dumps(dict(status=result['status'],commit=result['publication']['commit'],SSD_verified=result['publication']['whole_every_member_verified'])),flush=True)
    except BaseException as e:
        if proc is not None and proc.poll() is None:proc.kill()
        put(folder/'SUPERVISOR-FAILURE.json',dict(phase=phase[0],error=repr(e)[:2048],no_retry=True,exposure_may_be_ambiguous=True,
            elapsed_seconds=time.monotonic()-start))
        raise
    finally:done.set()

if __name__=='__main__':main()
