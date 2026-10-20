"""Actual Linux no-follow paging + independent fresh reader; no model/data runs."""
import base64,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;FOLLOW=HERE.parent/'native-followthrough-20261019'
sys.path.insert(0,str(FOLLOW))
from ops import run,sha
from transport import ssh
raw=(HERE/'runtime_evidence.py').read_bytes();payload=dict(source=base64.b64encode(raw).decode(),sha256=sha(raw))
reader=r'''import json,hashlib,sys,os,resource
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(1024**3,1024**3));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
root=Path(sys.argv[1]);manifest=json.loads((root/'PAGE-MANIFEST.json').read_text());old=Path(manifest['original_manifest']);raw=old.read_bytes()
if hashlib.sha256(raw).hexdigest()!=manifest['original_manifest_sha256']:raise ValueError('exact independent original metadata')
original=json.loads(raw);counts=[]
for item in manifest['proofs']:
 parts=[]
 for row in item['summary']['pages']:
  raw=(root/row['path']).read_bytes()
  if len(raw)!=row['bytes'] or hashlib.sha256(raw).hexdigest()!=row['sha256']:raise ValueError('independent complete page identity')
  parts.append(raw)
 raw=b''.join(parts)
 if len(raw)!=item['summary']['bytes'] or hashlib.sha256(raw).hexdigest()!=item['summary']['sha256']:raise ValueError('independent whole complete-proof identity')
 value=json.loads(raw)
 if value!=original[item['original_field']]:raise ValueError('independent all-fields/all-members equality')
 counts.append(len(value['actual_bound_members']))
print(json.dumps(dict(status='FRESH_READER_LOSSLESS_NATIVE_METADATA_REPRODUCTION_PASSED',production_reader_imported=False,member_counts=counts,model_native_dataset_calls=0)))
'''
code=r'''import os,sys,json,base64,hashlib,types,resource,subprocess,copy,time
from pathlib import Path
start=time.monotonic();os.sched_setaffinity(0,set(sorted(os.sched_getaffinity(0))[:4]));resource.setrlimit(resource.RLIMIT_AS,(1024**3,1024**3));resource.setrlimit(resource.RLIMIT_FSIZE,(1000000,1000000));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
sys.path.insert(0,'/lustreFS/data/superworld/ckontzias/thesis/manifests/controlled-init-native-source-80576d5ad4cd3a1f')
data=json.load(sys.stdin);raw=base64.b64decode(data['source'])
if hashlib.sha256(raw).hexdigest()!=data['sha256']:raise ValueError('literal bounded metadata producer source')
module=types.ModuleType('fixed_runtime_evidence');exec(compile(raw,'<fixed-runtime-evidence>','exec'),module.__dict__)
root=Path('/lustreFS/data/superworld/ckontzias/thesis/manifests/controlled-init-r7-runtime-evidence-ARTIFICIAL-ONE')
if root.exists():raise ValueError('exclusive actual metadata fixture; never repeat')
root.mkdir();old=Path('/lustreFS/data/superworld/ckontzias/thesis/results/controlled-init-native-r6-7c92ae220be03507/live/technical-00/records/block-0.json');raw=old.read_bytes()
if len(raw)!=6602494 or hashlib.sha256(raw).hexdigest()!='9ccbac024a96535393fb6c443606a8bdbb1811fdf87bee94c16c11a2bb47cf1d':raise ValueError('complete exact retained metadata, no experiment rerun')
original=json.loads(raw);proofs=[]
for field,phase in [('runtime_before_decode','before_decode'),('runtime_before_first_forward','before_first_forward'),('runtime_at_closure','at_closure')]:
 summary=module.save(original[field],str(root),0,phase);restored=module.read(summary,str(root),0,phase)
 if restored!=original[field]:raise ValueError('native no-follow page loss')
 proofs.append(dict(original_field=field,summary=summary))
bad=copy.deepcopy(proofs[0]['summary']);bad['pages'][0]['sha256']='0'*64;refused=False
try:module.read(bad,str(root),0,'before_decode')
except ValueError:refused=True
if not refused:raise ValueError('negative corrupt reference accepted')
negative=root/'oversize-refused';negative.mkdir();huge=copy.deepcopy(original['runtime_before_decode']);huge['actual_bound_members']=[dict(path='x'*600001,bytes=1,sha256='0'*64)];refused=False
try:module.save(huge,str(negative),1,'before_decode')
except ValueError:refused=True
if not refused or list(negative.iterdir()):raise ValueError('oversize did not stop before writes')
manifest=dict(original_manifest=str(old),original_manifest_sha256=hashlib.sha256(raw).hexdigest(),proofs=proofs)
with (root/'PAGE-MANIFEST.json').open('x') as file:json.dump(manifest,file,sort_keys=True)
proc=subprocess.run(['python3','-B','-c',READER,str(root)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=12)
if proc.returncode or len(proc.stdout)+len(proc.stderr)>65536:sys.stderr.buffer.write(proc.stderr);raise ValueError('fresh independent metadata reproduction failed')
total=sum(path.stat().st_size for path in root.rglob('*') if path.is_file())
if total>8000000:raise ValueError('bounded complete artificial metadata root')
print(json.dumps(dict(status='ACTUAL_LINUX_METADATA_PAGING_PASSED',root=str(root),bytes=total,all_copy_reservation=16000000,source_sha256=data['sha256'],corrupt_reference_refused=True,oversize_refused_before_files=True,independent=json.loads(proc.stdout),model_native_simulation_dataset_calls=0,CPU_affinity=sorted(os.sched_getaffinity(0)),peak_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,elapsed_seconds=time.monotonic()-start)))
'''.replace('READER',repr(reader))
out,rc=run('R7LINUXEVIDENCE001',ssh(code,30),43,input=(json.dumps(payload)+'\n').encode())
if rc:raise RuntimeError('native metadata fixture failed; preserve no retry')
value=json.loads(out)
with (HERE/'ARTIFICIAL-LINUX-EVIDENCE-001.json').open('x') as file:json.dump(value,file,sort_keys=True)
print(json.dumps(value))
