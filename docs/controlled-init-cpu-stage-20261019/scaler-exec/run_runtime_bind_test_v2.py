"""Linux ordinary-file byte binding, on artificial files only."""
import base64,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT));from stage_ops import run,put,sha
source=(HERE/'runtime_bind.py').read_bytes()
code="""import sys,base64,types,tempfile,json,hashlib,time,os
m=types.ModuleType('binding');exec(compile(base64.b64decode(sys.stdin.buffer.read()),'<binding>','exec'),m.__dict__)
with tempfile.TemporaryDirectory(prefix='runtime-bind-artificial-') as folder:
 p=folder+'/library.bin';b=b'not a real binary or model'
 with open(p,'xb') as f:f.write(b)
 rows=[dict(kind='summary',id='request',data=dict(roots={'runtime':folder})),dict(kind='member',id='runtime/library.bin',data=dict(root='runtime',path='library.bin',bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))]
 raw=b''.join((json.dumps(r)+'\\n').encode() for r in rows);path=folder+'/manifest'
 with open(path,'xb') as f:f.write(raw)
 tail=folder+'/tail';tail_bytes=(json.dumps(dict(kind='summary',id='completion',data={}))+'\\n').encode()
 with open(tail,'xb') as f:f.write(tail_bytes)
 segments=[dict(path=path,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),dict(path=tail,bytes=len(tail_bytes),sha256=hashlib.sha256(tail_bytes).hexdigest())]
 spec=dict(segments=segments,manifest_sha256=hashlib.sha256(json.dumps(segments,sort_keys=True).encode()).hexdigest())
 expected=m.inventory(spec);good=m.verify_file(p,expected,time.monotonic()+2)
 assert good['sha256']==hashlib.sha256(b).hexdigest()
 s=os.stat(p);m.verify_file(p,expected,time.monotonic()+2,(s.st_dev,s.st_ino))
 try:m.verify_file(p,expected,time.monotonic()+2,(s.st_dev,s.st_ino+1));raise AssertionError('wrong mapped inode accepted')
 except ValueError:pass
 try:m.inventory(dict(spec,manifest_sha256='0'*64));raise AssertionError('wrong journal SHA accepted')
 except ValueError:pass
 with open(p,'wb') as f:f.write(b'changed')
 try:m.verify_file(p,expected,time.monotonic()+2);raise AssertionError('changed library accepted')
 except ValueError:pass
print(json.dumps(dict(artificial_byte_mapping_identity_cases=5,real_libraries_datasets_models_opened=0)))
"""
if __name__=='__main__':
 b,rc=run('SCALEREXECRUNTIMEBIND002',['wsl.exe','-d','Thesis-Ubuntu','-u','chris','--','python3','-I','-S','-B','-c',code],20,input=base64.b64encode(source))
 if rc:raise RuntimeError('runtime binding fixture failed')
 put('scaler-exec/ARTIFICIAL-RUNTIME-BIND-002.json',dict(result=json.loads(b),source_sha256=sha(source)))
 print(b.decode())
