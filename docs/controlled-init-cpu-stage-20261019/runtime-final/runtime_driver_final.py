"""One scheduler-backed runtime replacement, independent SSD whole readback.
Neither CONTENT001 nor SCALER002 is invoked by this program.
"""
import base64,datetime,hashlib,json,os,shlex,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT/'recovery'))
import runtime_native as native
sys.path.insert(0,str(ROOT/'review2'));sys.path.insert(0,str(ROOT))
from journal_v4 import receive_direct
from stage_ops import put,sha,BASE,RUNTIME,SIF

def ssh(code,seconds):
    remote=['timeout','-k','3s',str(seconds)+'s','python3','-I','-B','-c',code]
    return ['wsl.exe','-d','Thesis-Ubuntu','-u','chris','--','timeout','-k','3s',str(seconds+5)+'s',
        'ssh','-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ConnectionAttempts=1','prometheus',
        ' '.join(shlex.quote(v) for v in remote)]

def boot(digest):
    return "import sys,hashlib,base64,json,importlib.abc,importlib.util\nraw=sys.stdin.buffer.readline(1048577)\nif hashlib.sha256(raw).hexdigest()!="+repr(digest)+":raise ValueError('external source/control digest')\nd=json.loads(raw);mods=d['host_modules']\nclass L(importlib.abc.MetaPathFinder,importlib.abc.Loader):\n def find_spec(self,n,path=None,target=None):return importlib.util.spec_from_loader(n,self) if n in mods else None\n def create_module(self,s):return None\n def exec_module(self,m):exec(compile(base64.b64decode(mods[m.__name__]),'<frozen:'+m.__name__+'>','exec'),m.__dict__)\nsys.meta_path.insert(0,L());import dispatch_control;dispatch_control.main(d['control'])"

def main():
    start=time.monotonic();deadline=start+1800;limit=native.native_limit();pipe=None;summary=None
    pub=json.loads((HERE/'publication/PUBLICATION.json').read_text());ssd=json.loads((HERE/'publication/SSD-VERIFIED.json').read_text())
    frozen=json.loads((HERE/'FREEZE-RUNTIME.json').read_text())
    if pub['commit']!=ssd['commit'] or not ssd['whole_and_every_member_verified']:raise ValueError('source Git/SSD chain')
    for item in frozen['members']:
        p=ROOT/item['path']
        if len(p.read_bytes())!=item['bytes'] or sha(p.read_bytes())!=item['sha256']:raise ValueError('frozen source identity')
    for item in frozen['trusted_inputs']:
        p=Path(item['path'])
        if p.stat().st_size!=item['bytes'] or sha(p.read_bytes())!=item['sha256']:raise ValueError('exact named authority/input chain')
    if not Path('D:/WSL/Thesis-Ubuntu/ext4.vhdx').is_file():raise OSError('existing WSL path unavailable')
    label='RUNTIME002'
    for folder in (ROOT/'operations',ROOT/'recovery/operations',ROOT/'recovery-slurm/operations',HERE/'operations'):
        if (folder/(label+'.started')).exists():raise ValueError('started/ambiguous label; never retry')
    put('runtime-final/operations/'+label+'.started',dict(replacement_for='RUNTIME001',source_commit=pub['commit'],
        started=datetime.datetime.now(datetime.timezone.utc).isoformat(),CPU=4,RAM_bytes=8*1024**3,GPU=0,
        wall_seconds=1800,route='existing scheduler CPU-only allocation; no configuration changes',
        native_metric='separate256MiB Windows Job committed memory',no_automatic_retry=True))
    try:
        volume=native.volume(min(deadline-30,time.monotonic()+25))
        destination=Path('D:/THESIS-BACKUPS/controlled-init-cpu-recovery-20261019-RUNTIME002-CPU')
        if destination.exists():raise ValueError('existing SSD runtime target; preserve/no overwrite')
        modules={name:base64.b64encode((ROOT/path).read_bytes()).decode() for name,path in frozen['runtime_modules'].items()}
        req=native.request();req['request_sha256']=sha(json.dumps(req,sort_keys=True).encode())
        req['manifest']='/lustreFS/data/superworld/ckontzias/thesis/manifests/controlled-init-cpu-recovery-20261019-RUNTIME002-CPU/runtime.ndjson'
        bundle=sha(json.dumps(modules,sort_keys=True).encode())
        execution=dict(modules=modules,request=req,source_bundle_sha256=bundle,BASE=BASE,SIF=SIF,runtime=RUNTIME)
        data=(json.dumps(dict(host_modules=modules,control=dict(execution=execution)),sort_keys=True)+'\n').encode()
        if len(data)>1024**2:raise ValueError('bounded source/request transport')
        pipe=native.Pipe(ssh(boot(sha(data)),1335),data,min(deadline-430,time.monotonic()+1340))
        try:raw=native.bounded(pipe,65536)
        finally:pipe.close();pipe=None
        if len(raw)>32768:raise ValueError('complete small runtime control cap')
        put('runtime-final/operations/'+label+'.summary.json',raw)
        summary=json.loads(raw)
        if not(summary['owned_group_closed'] and summary['CPU_allocation_terminal_independently_authenticated']
            and summary['actual_allocated_scheduler']['JobId']==summary['job_id']
            and summary['source_bundle_sha256']==bundle and summary['request_sha256']==req['request_sha256']
            and summary['resource_enforcement']['job_id']==summary['job_id'] and summary['manifest_bytes']<=26*1024**2):
            raise ValueError('real exact dispatch/runtime/resource closure')
        destination.mkdir();target=destination/'runtime.ndjson'
        # Exactly ONE direct full-file transfer, no captured/staged host copy.
        transfer="import os,sys,hashlib,stat\np="+repr(summary['remote_manifest'])+"\nf=os.open(p,os.O_RDONLY|os.O_NOFOLLOW);s=os.fstat(f);h=hashlib.sha256();n=0\nif not stat.S_ISREG(s.st_mode) or s.st_size!="+str(summary['manifest_bytes'])+":raise ValueError('exact bounded manifest')\nwhile True:\n b=os.read(f,65536)\n if not b:break\n n+=len(b)\n if n>s.st_size:raise ValueError('manifest grew')\n h.update(b);sys.stdout.buffer.write(b)\nsys.stdout.buffer.flush();a=os.fstat(f);x=os.lstat(p)\ndef pin(s):return(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)\nif pin(s)!=pin(a) or pin(s)!=pin(x) or h.hexdigest()!="+repr(summary['manifest_sha256'])+":raise ValueError('same opened manifest changed')\nos.close(f)"
        pipe=native.Pipe(ssh(transfer,390),b'',deadline-30)
        try:readback=receive_direct(pipe.chunks(),target,summary['manifest_bytes'],summary['manifest_sha256'],summary['roots'])
        finally:pipe.close();pipe=None
        result=dict(status='ACTUAL_SCHEDULER_STATIC_RUNTIME_AND_SSD_VERIFIED',summary=summary,SSD_readback=readback,
            source_commit=pub['commit'],volume=volume,SSD_path=str(target),elapsed_seconds=time.monotonic()-start,
            actual_column_values_read=0,whole_dataset_hash_passes=0,models_deserialized=0,GPU=0,
            header_ABI_gate=summary['ABI']['definitions_authenticated'],native_simulator_campaign_compatible=False,
            CONTENT001_started=False,SCALER002_started=False)
        b=(json.dumps(result,sort_keys=True)+'\n').encode()
        if len(b)>40960:raise ValueError('complete runtime sidecar cap')
        with (destination/'CONTROL.json').open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
        if (destination/'CONTROL.json').read_bytes()!=b:raise ValueError('SSD control readback')
        put('runtime-final/operations/'+label+'.json',result)
        print(json.dumps(dict(status=result['status'],job_id=summary['job_id'],manifest_bytes=summary['manifest_bytes'],header_ABI_gate=result['header_ABI_gate'])))
    except BaseException as error:
        if pipe is not None:pipe.close()
        control=HERE/'operations'/(label+'.summary.json')
        put('runtime-final/operations/'+label+'.failure.json',dict(error=repr(error)[:2048],elapsed_seconds=time.monotonic()-start,
            summary_path=str(control) if control.exists() else None,summary_sha256=sha(control.read_bytes()) if control.exists() else None,
            no_automatic_retry=True,scientific_column_values_not_read=True))
        raise

if __name__=='__main__':main()
