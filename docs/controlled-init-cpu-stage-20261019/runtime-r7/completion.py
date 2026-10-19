"""Fixed actual runtime-prefix continuation; only missing named opaque hashes."""
import hashlib,json,os,stat,time
from original_collect import Collector
from journal_v4 import Journal
from reader_v5 import inspect as read_journal
from segmented import verify,BASE_ROOTS,TAIL_ROOTS,need,rows
def collect(request,target):
 prefix=request['inventory_prefix'];base=prefix['path']
 inspected=read_journal(base,BASE_ROOTS)
 need(not inspected['complete_structure'] and inspected['whole_sha256']==prefix['sha256'] and inspected['bytes']==prefix['bytes'],'externally authenticated original prefix')
 # Verify, never execute, the exact ORIGINAL frozen source/input payload.
 with open(prefix['payload_path'],'rb') as f:raw=f.read(1048577)
 need(len(raw)<=1048576,'original small payload')
 previous=json.loads(raw)
 need(previous['request']['named']==request['original_named'] and previous['runtime']==request['runtime'],'original exact runtime/named source request')
 import base64
 need(set(previous['modules'])==set(prefix['module_sha256']),'original frozen source closure coverage')
 for key,digest in prefix['module_sha256'].items():need(hashlib.sha256(base64.b64decode(previous['modules'][key],validate=True)).hexdigest()==digest,'original program bytes unchanged')
 # Current mode/size of the fixed named objects must match independently pinned
 # metadata before any missing object hash. No arbitrary path or dataset scan.
 total=0
 for item in request['named']:
  s=os.lstat(item['path']);need(stat.S_ISREG(s.st_mode) and s.st_size==item['bytes'],'named input bytes/type')
  total+=s.st_size
 need(total==request['all_named_bytes'],'finite separate named scope')
 writer=Journal(target,TAIL_ROOTS,cap=262144);collector=Collector(writer,byte_cap=total)
 try:
  writer.append('summary','continuation',dict(original_job='318401',original_journal_sha256=prefix['sha256'],original_end_unchanged='incomplete',first_missing_index=9,source_request_sha256=request['request_sha256']))
  for index,item in enumerate(request['named']):
   if index<9:continue
   digest,info=collector.absolute_file(item['path'],'named_remaining',str(index),item.get('sha256'))
   writer.append('summary','named-reference:'+str(index),dict(index=index,reference=request['original_named'][index],actual_sha256=digest))
  writer.complete(TAIL_ROOTS)
 except BaseException as error:
  if not writer.closed:writer.abort(type(error).__name__+': '+str(error))
  raise
 # Old named-reference records have the old bytes-free identity schema. Supply
 # that exact schema independently, and check the added byte pins separately.
 original=request['original_named']
 proof=verify(base,target,prefix,original)
 old_bytes={int(r['data']['path']):r['data']['bytes'] for r in rows(base) if r['kind']=='member' and r['data']['root']=='named'}
 for index in range(9):need(old_bytes[index]==request['named'][index]['bytes'],'old named bytes agree with pinned sizes')
 result=dict(roots=TAIL_ROOTS,manifest_bytes=os.stat(target).st_size,gaps=164,
  all_regular_logical_bytes=proof['runtime_logical_bytes']+proof['complete_named_logical_bytes'],
  complete_static_inventory=True,composite=proof,
  segments=[dict(path=base,bytes=prefix['bytes'],sha256=prefix['sha256'],roots=BASE_ROOTS,complete=False),
   dict(path=target,bytes=proof['completion_tail']['bytes'],sha256=proof['completion_tail']['whole_sha256'],roots=TAIL_ROOTS,complete=True)],
  named_identity_list=original,native_compatibility=False)
 return result
