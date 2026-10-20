"""Supervised worker: no allocation outside RUNTIME007; no content/scaler."""
import base64,datetime,hashlib,json,os,shlex,sys,time
from pathlib import Path
import native_pipe as native
from native_io import Parent,write_control
from segmented import receive,verify
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
BASE=native.BASE;RUNTIME=native.RUNTIME;SIF=native.SIF
sha=lambda b:hashlib.sha256(b).hexdigest()
def put(name,obj):
    path=ROOT/name;path.parent.mkdir(parents=True,exist_ok=True)
    raw=obj if type(obj) is bytes else (json.dumps(obj,sort_keys=True,allow_nan=False)+'\n').encode()
    with path.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())

def ssh(code,seconds):
    remote=['timeout','-k','3s',str(seconds)+'s','python3','-I','-S','-B','-c',code]
    return ['wsl.exe','-d','Thesis-Ubuntu','-u','chris','--','timeout','-k','3s',str(seconds+5)+'s',
        'ssh','-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ConnectionAttempts=1','prometheus',
        ' '.join(shlex.quote(v) for v in remote)]

def boot(digest):
    return "import sys,hashlib,base64,json,importlib.abc,importlib.util\nraw=sys.stdin.buffer.readline(1048577)\nif hashlib.sha256(raw).hexdigest()!="+repr(digest)+":raise ValueError('external source/control digest')\nd=json.loads(raw);mods=d['host_modules']\nclass L(importlib.abc.MetaPathFinder,importlib.abc.Loader):\n def find_spec(self,n,path=None,target=None):return importlib.util.spec_from_loader(n,self) if n in mods else None\n def create_module(self,s):return None\n def exec_module(self,m):exec(compile(base64.b64decode(mods[m.__name__]),'<frozen:'+m.__name__+'>','exec'),m.__dict__)\nsys.meta_path.insert(0,L());import dispatch_control;dispatch_control.main(d['control'])"

def main(start,deadline):
    pipe=None;summary=None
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
    label='RUNTIME007'
    try:
        volume=native.volume(min(deadline-30,time.monotonic()+25))
        destination=Path('D:/THESIS-BACKUPS/controlled-init-cpu-recovery-20261019-RUNTIME007-CPU')
        if destination.exists():raise ValueError('existing SSD runtime target; preserve/no overwrite')
        modules={name:base64.b64encode((ROOT/path).read_bytes()).decode() for name,path in frozen['runtime_modules'].items()}
        req=native.request()
        req['original_named']=[dict(x) for x in req['named']]
        inputs=json.loads((ROOT.parent/'INPUTS.json').read_text())
        sizes={m['checkpoint_path']:m['current_stat']['bytes'] for m in inputs['models']}
        sizes.update({v['world_model']['path']:v['world_model']['current_stat']['bytes'] for v in inputs['tasks'].values()})
        sizes.update({v['path']:v['bytes'] for v in json.loads((ROOT.parent/'v2/BINDING-SOURCES.json').read_text())['sources']})
        sizes[SIF]=3139002368
        for item in req['named']:item['bytes']=sizes[item['path']]
        req['all_named_bytes']=sum(v['bytes'] for v in req['named'])
        auth=json.loads((HERE/'PREFIX-AUTHORITY.json').read_text())
        original=json.loads((ROOT/'runtime-r6/FREEZE-RUNTIME.json').read_text())
        req['inventory_prefix']=dict(path=auth['original_partial_path'],bytes=auth['original_partial_bytes'],sha256=auth['original_partial_sha256'],
            payload_path=auth['original_partial_path'].rsplit('/',1)[0]+'/payload.json',
            module_sha256={name:sha((ROOT/path).read_bytes()) for name,path in original['runtime_modules'].items()})
        req['request_sha256']=sha(json.dumps(req,sort_keys=True).encode())
        req['manifest']='/lustreFS/data/superworld/ckontzias/thesis/manifests/controlled-init-cpu-recovery-20261019-RUNTIME007-CPU/runtime.ndjson'
        bundle=sha(json.dumps(modules,sort_keys=True).encode())
        execution=dict(modules=modules,request=req,source_bundle_sha256=bundle,BASE=BASE,SIF=SIF,runtime=RUNTIME)
        data=(json.dumps(dict(host_modules=modules,control=dict(execution=execution)),sort_keys=True)+'\n').encode()
        if len(data)>1024**2:raise ValueError('bounded source/request transport')
        pipe=native.Pipe(ssh(boot(sha(data)),1170),data,min(deadline-470,time.monotonic()+1175))
        try:raw=native.bounded(pipe,32768)
        finally:
            transport=pipe
            try:transport.close()
            finally:
                put('runtime-r7/operations/'+label+'.transport-stderr',bytes(transport.err))
                pipe=None
        if len(raw)>32768:raise ValueError('complete small runtime control cap')
        put('runtime-r7/operations/'+label+'.summary.json',raw)
        summary=json.loads(raw)
        if not(summary['owned_group_closed'] and summary['CPU_allocation_terminal_independently_authenticated']
            and summary['actual_allocated_scheduler']['JobId']==summary['job_id']
            and summary['source_bundle_sha256']==bundle and summary['request_sha256']==req['request_sha256']
            and summary['resource_enforcement']['job_id']==summary['job_id'] and summary['manifest_bytes']<=26*1024**2):
            raise ValueError('real exact dispatch/runtime/resource closure')
        segments=summary['segments']
        if len(segments)!=2 or segments[0]!=dict(path=req['inventory_prefix']['path'],bytes=req['inventory_prefix']['bytes'],sha256=req['inventory_prefix']['sha256'],roots=['runtime','base_stdlib','external','named'],complete=False):raise ValueError('exact external original segment binding')
        if not(segments[1]['path']==req['manifest'] and 0<segments[1]['bytes']<=262144 and segments[1]['roots']==['named_remaining','completion_controls'] and segments[1]['complete'] is True):raise ValueError('exact bounded owned completion segment')
        if summary['named_identity_list']!=req['original_named']:raise ValueError('source-bound named identity list')
        destination.mkdir();readbacks=[];stored=[]
        for index,segment in enumerate(summary['segments']):
            target=destination/('original-incomplete.ndjson' if index==0 else 'completion-tail.ndjson')
            transfer="import os,sys,hashlib,stat\np="+repr(segment['path'])+"\nf=os.open(p,os.O_RDONLY|os.O_NOFOLLOW);s=os.fstat(f);h=hashlib.sha256();n=0\nif not stat.S_ISREG(s.st_mode) or s.st_size!="+str(segment['bytes'])+":raise ValueError('exact segment')\nwhile True:\n b=os.read(f,65536)\n if not b:break\n n+=len(b)\n if n>s.st_size:raise ValueError('segment grew')\n h.update(b);sys.stdout.buffer.write(b)\nsys.stdout.buffer.flush();a=os.fstat(f);x=os.lstat(p)\ndef pin(s):return(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)\nif pin(s)!=pin(a) or pin(s)!=pin(x) or h.hexdigest()!="+repr(segment['sha256'])+":raise ValueError('same segment changed')\nos.close(f)"
            parent=Parent(destination);pipe=native.Pipe(ssh(transfer,390 if index==0 else 20),b'',deadline-60)
            try:
                parent.check();readbacks.append(receive(pipe.chunks(),target,segment['bytes'],segment['sha256'],segment['roots'],segment['complete']));parent.check()
            finally:pipe.close();pipe=None;parent.close()
            stored.append(str(target))
        composite=verify(stored[0],stored[1],req['inventory_prefix'],req['original_named'])
        result=dict(status='ACTUAL_COMPOSITE_RUNTIME_AND_SSD_VERIFIED',summary=summary,SSD_readback=composite,
            source_commit=pub['commit'],volume=volume,SSD_paths=stored,elapsed_seconds=time.monotonic()-start,
            actual_column_values_read=0,whole_dataset_hash_passes=0,models_deserialized=0,GPU=0,
            header_ABI_gate=summary['ABI']['definitions_authenticated'],native_simulator_campaign_compatible=False,
            CONTENT001_started=False,SCALER002_started=False)
        b=(json.dumps(result,sort_keys=True)+'\n').encode()
        if len(b)>40960:raise ValueError('complete runtime sidecar cap')
        if time.monotonic()>=deadline-30:raise TimeoutError('SSD closure deadline; no success')
        result['SSD_opened_control_binding']=write_control(destination/'CONTROL.json',b,deadline-20,time.monotonic)
        if time.monotonic()>=deadline-20:raise TimeoutError('end-to-end deadline after control; no success')
        put('runtime-r7/operations/'+label+'.provisional.json',result)
        print(json.dumps(dict(status=result['status'],job_id=summary['job_id'],manifest_bytes=summary['manifest_bytes'],header_ABI_gate=result['header_ABI_gate'])))
    except BaseException as error:
        if pipe is not None:pipe.close()
        control=HERE/'operations'/(label+'.summary.json')
        put('runtime-r7/operations/'+label+'.failure.json',dict(error=repr(error)[:2048],elapsed_seconds=time.monotonic()-start,
            summary_path=str(control) if control.exists() else None,summary_sha256=sha(control.read_bytes()) if control.exists() else None,
            no_automatic_retry=True,scientific_column_values_not_read=True))
        raise
