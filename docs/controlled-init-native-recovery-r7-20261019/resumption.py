"""ONLY the named, immutable R6 block0. No arbitrary resume flag/path or rerun."""
import hashlib,json,os,stat
from pathlib import Path
from sealed_records import need
BASE='/lustreFS/data/superworld/ckontzias/thesis'
ROOT=BASE+'/results/controlled-init-native-r6-7c92ae220be03507'
BUNDLE='7c92ae220be035079ea2175afba91a23793efb6389c85d56eda09fc48dd58dfe'
REQUEST_SHA='afcb42bfbb331818968e2a3e468227ae69c0a14ffc2ee57c835eff2df0482f91'
MANIFEST_SHA='9ccbac024a96535393fb6c443606a8bdbb1811fdf87bee94c16c11a2bb47cf1d'
MANIFEST_BYTES=6602494
FAILURE_SHA='c493673365470dd81b1e0aaef937ade4963cccc3ca9007ebdefe361c308b825c'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def exact(path,expected_bytes,expected_sha):
 fd=os.open(str(path),os.O_RDONLY|os.O_NOFOLLOW)
 with os.fdopen(fd,'rb') as file:
  before=os.fstat(file.fileno());need(stat.S_ISREG(before.st_mode) and before.st_size==expected_bytes,'ordinary exact saved input')
  raw=file.read(expected_bytes+1);after=os.fstat(file.fileno())
 def pin(s):return(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(pin(before)==pin(after)==pin(os.lstat(path)) and len(raw)==expected_bytes and sha(raw)==expected_sha,'unchanged whole saved evidence')
 return raw
def legacy(request):
 resume=request['resume_block'];need(request['kind']=='technical' and request['task']=='pusht' and request['block']==6101,'only the named interrupted technical job')
 need(resume['record_root']==ROOT+'/live/technical-00/records' and resume['old_source_bundle_sha256']==BUNDLE and resume['old_job_id']=='318544','fixed externally bound saved block scope')
 old_path=Path(ROOT)/'dispatch/request-0.json';old_raw=old_path.read_bytes();need(sha(old_raw)==REQUEST_SHA,'exact original request bytes')
 old=json.loads(old_raw)
 for key in ('kind','task','block','job','arm_order','sources','episodes','inputs','coefficient_reference','runtime_binding_sha256','adapter_sha256'):
  need(old[key]==request[key],'unchanged saved execution scientific association: '+key)
 raw=exact(Path(resume['record_root'])/'block-0.json',MANIFEST_BYTES,MANIFEST_SHA);block=json.loads(raw)
 need(block['ordinal']==0 and block['arm']==request['arm_order'][0]=='velocity' and len(block['records'])==50,'exact completed original arm/block')
 failure=Path(ROOT)/'live/technical-00/controls/NATIVE-FAILURE.json';failure_raw=failure.read_bytes()
 need(sha(failure_raw)==FAILURE_SHA and 'bounded actual block manifest' in failure_raw.decode(),'source-bound post-owned-child-return failure retained')
 for row in resume['closed_log_bindings']:exact(row['path'],row['bytes'],row['sha256'])
 need(resume['records']==block['records'] and resume['first_generator_initial']==block['first_generator_initial'],'externally bound original record manifest and complete proposal RNG state')
 for lane,row in enumerate(block['records']):
  need(row['path']==f'block-0-lane-{lane:02}.zip' and 0<row['bytes']<=2500000,'all fifty exact preserved record names')
  exact(Path(resume['record_root'])/row['path'],row['bytes'],row['sha256'])
 return block
def group_binding(request,group,ordinal):
 if request.get('resume_block') is not None and ordinal==0:
  block=legacy(request);root=request['resume_block']['record_root'];source=BUNDLE
  need(group['manifest_ref']==dict(path='block-0.json',bytes=MANIFEST_BYTES,sha256=MANIFEST_SHA),'exact saved manifest reference')
 else:
  root=request['output'];source=request['source_bundle_sha256'];ref=group['manifest_ref'];need(ref['path']==f'block-{ordinal}.json' and 0<ref['bytes']<=350000,'new compact block-manifest namespace/cap')
  block=json.loads(exact(Path(root)/ref['path'],ref['bytes'],ref['sha256']))
 need(group['record_root']==root and group['execution_source_bundle_sha256']==source and block['records']==group['records'] and block['ordinal']==ordinal and block['arm']==request['arm_order'][ordinal],'externally bound per-block execution/source/root')
 return block,root,source
