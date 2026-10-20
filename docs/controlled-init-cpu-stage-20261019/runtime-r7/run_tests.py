"""Real tiny Linux original-prefix/tail/receiver regression; no research input."""
import base64,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT));from stage_ops import run,put,sha
mapping=dict(segmented=HERE/'segmented.py',runtime_collect=HERE/'completion.py',original_collect=ROOT/'recovery/runtime_collect.py',journal_v4=ROOT/'review2/journal_v4.py',reader_v5=ROOT/'review2/reader_v5.py',strict_json=ROOT/'review2/strict_json.py')
mods={k:base64.b64encode(v.read_bytes()).decode() for k,v in mapping.items()}
CODE="""import os,sys,json,base64,hashlib,tempfile,importlib.abc,importlib.util,copy
m=json.loads(sys.stdin.buffer.read(262145))
class L(importlib.abc.MetaPathFinder,importlib.abc.Loader):
 def find_spec(self,n,path=None,target=None):return importlib.util.spec_from_loader(n,self) if n in m else None
 def create_module(self,s):return None
 def exec_module(self,o):exec(compile(base64.b64decode(m[o.__name__]),'<tested:'+o.__name__+'>','exec'),o.__dict__)
sys.meta_path.insert(0,L())
from journal_v4 import Journal
from segmented import BASE_ROOTS,TAIL_ROOTS,verify,receive
import runtime_collect
with tempfile.TemporaryDirectory(prefix='segmented-runtime-artificial-') as folder:
 names=[]
 for index in range(10):
  p=folder+'/named'+str(index);b=('artificial-'+str(index)).encode()
  with open(p,'xb') as f:f.write(b)
  names.append(dict(path=p,sha256=hashlib.sha256(b).hexdigest()))
 base=folder+'/original';writer=Journal(base,BASE_ROOTS)
 for i in range(9):
  n=os.stat(names[i]['path']).st_size
  writer.append('member','named/'+str(i),dict(root='named',path=str(i),bytes=n,mode=420,sha256=names[i]['sha256']))
  writer.append('summary','named-reference:'+str(i),dict(index=i,reference=names[i],actual_sha256=names[i]['sha256']))
 writer.abort('ValueError: all regular logical bytes, no dedup discount')
 old=open(base,'rb').read();expected=dict(path=base,bytes=len(old),sha256=hashlib.sha256(old).hexdigest())
 previous=dict(request=dict(named=names),runtime='artificial',modules={'fixed':base64.b64encode(b'FIXTURE=True').decode()})
 payload=folder+'/old-payload'
 with open(payload,'x') as f:json.dump(previous,f)
 expected.update(payload_path=payload,module_sha256={'fixed':hashlib.sha256(b'FIXTURE=True').hexdigest()})
 named=[dict(n,bytes=os.stat(n['path']).st_size) for n in names]
 request=dict(inventory_prefix=expected,original_named=names,named=named,runtime='artificial',all_named_bytes=sum(n['bytes'] for n in named),request_sha256='artificial')
 tail=folder+'/tail';result=runtime_collect.collect(request,tail)
 assert result['composite']['composite_inventory_complete'] and result['composite']['original_partial_remains_incomplete']
 assert open(base,'rb').read()==old and result['composite']['named_members']==10
 tb=open(tail,'rb').read()
 rb=receive([old],folder+'/SSD-fixture-base',len(old),expected['sha256'],BASE_ROOTS,False)
 rt=receive([tb],folder+'/SSD-fixture-tail',len(tb),hashlib.sha256(tb).hexdigest(),TAIL_ROOTS,True)
 assert not rb['complete_structure'] and rt['complete_structure']
 assert verify(folder+'/SSD-fixture-base',folder+'/SSD-fixture-tail',expected,names)['composite_inventory_complete']
 try:verify(base,tail,dict(expected,sha256='0'*64),names);raise AssertionError('wrong prefix accepted')
 except ValueError:pass
 bad=copy.deepcopy(names);bad[0]['sha256']='0'*64
 try:verify(base,tail,expected,bad);raise AssertionError('changed supplier accepted')
 except ValueError:pass
 try:verify(base,tail,expected,names[:-1]);raise AssertionError('coverage omission accepted')
 except ValueError:pass
 assert not any(n in sys.modules for n in ('numpy','h5py','torch','mujoco'))
print(json.dumps(dict(actual_Linux_tiny_segment_composition_and_readback_passed=True,negative_cases=3,original_failure_bytes_unchanged=True,research_inputs_opened=0)))
"""
if __name__=='__main__':
 b,rc=run('R7SEGMENTTEST001',['wsl.exe','-d','Thesis-Ubuntu','-u','chris','--','python3','-I','-S','-B','-c',CODE],25,input=json.dumps(mods).encode())
 if rc:raise ValueError('segmented test failed; retain')
 put('runtime-r7/ARTIFICIAL-SEGMENTED.json',dict(result=json.loads(b),source_members={k:sha(v.read_bytes()) for k,v in mapping.items()},ordinary_artificial_files_not_actual_SSD=True))
 print(b.decode())
