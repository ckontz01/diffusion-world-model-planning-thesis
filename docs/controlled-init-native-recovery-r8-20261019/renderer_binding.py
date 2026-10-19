"""Exact independently reproduced EGL memfd pin; never a deleted-code bypass."""
import hashlib,json,os,re,stat,time
from pathlib import Path
PATH='/memfd:/.glXXXXXX (deleted)'
SIZE=8192
SHA='05ff7781d1f7e72d201f8210e91fa4002a35b8c8f75d26157d92b623a570a80d'
DRIVER=dict(path='/.singularity.d/libs/libnvidia-eglcore.so.535.161.08',bytes=43907464,sha256='699ff9083ba37c5cd6c163d4cd1a9a14bf6f7d8d3cac7339603e53bf39cee724')
ROOT='/lustreFS/data/superworld/ckontzias/thesis/results/controlled-init-egl-diagnostic-33b37bf87b2e07e6'
DIAGNOSTICS=[('DIAGNOSTIC-0.json','0633630d78d4e16521d3bd3ab8f83f957171469487c2dbe5672db84a4cb910e4'),('DIAGNOSTIC-1.json','9d6a370e4889a5a01ec2db59ff4c367b1c682bb9e93a12f210bf756abda898ba')]
PARENT_SHA='7d9f32bab25ad886c42ecc1ef3703dfa2eec703186e175d050a86fb5568f0774'
def need(value,text):
 if not value:raise ValueError(text)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def validate_code(raw):
 need(type(raw) is bytes and len(raw)==SIZE and sha(raw)==SHA,'exact independently repeated 8192-byte renderer code, not arbitrary deleted executable')
def parse(raw):
 need(type(raw) is bytes and len(raw)<=2000000,'bounded own mapping table')
 rows=[]
 for line in raw.decode().splitlines():
  fields=line.split(None,5)
  if len(fields)!=6:continue
  lo,hi=(int(value,16) for value in fields[0].split('-'))
  rows.append(dict(start=lo,end=hi,permissions=fields[1],offset=int(fields[2],16),device=fields[3],inode=int(fields[4]),path=fields[5]))
 return rows
def scope(mapping,aliases):
 need(set(mapping)=={'start','end','permissions','offset','device','inode','path'} and mapping['path']==PATH and mapping['permissions']=='r-xs' and mapping['device']=='00:01' and type(mapping['inode']) is int and mapping['inode']>0,'only exact observed shared read-execute renderer memfd')
 need(type(mapping['start']) is int and type(mapping['end']) is int and mapping['start']>0 and mapping['start']%4096==0 and mapping['end']-mapping['start']==SIZE and mapping['offset']==0,'exact bounded whole renderer mapping')
 need(type(aliases) is list and len(aliases)==2 and mapping in aliases,'same exact two-alias renderer allocation')
 writable=[row for row in aliases if row['permissions']=='rw-s']
 need(len(writable)==1,'exact observed separate non-executable writable alias')
 row=writable[0]
 need(set(row)==set(mapping) and row['path']==PATH and row['device']==mapping['device'] and row['inode']==mapping['inode'] and row['offset']==0 and row['end']-row['start']==SIZE and row['start']%4096==0 and row['start']!=mapping['start'],'exact same memfd object, not another executable/writable mapping')
def collect(raw,deadline):
 rows=parse(raw);deleted=[row for row in rows if 'x' in row['permissions'] and row['path'].endswith(' (deleted)')]
 need(len(deleted)<=1,'at most the single source-bound renderer memfd, never arbitrary deleted mappings')
 if not deleted:return []
 mapping=deleted[0];aliases=[row for row in rows if row['device']==mapping['device'] and row['inode']==mapping['inode']];scope(mapping,aliases)
 need(time.monotonic()<deadline,'own renderer-code authentication deadline')
 fd=os.open('/proc/self/mem',os.O_RDONLY)
 try:
  raw_code=os.pread(fd,SIZE,mapping['start']);validate_code(raw_code);need(os.pread(fd,SIZE,mapping['start'])==raw_code,'unchanged own renderer executable bytes twice')
 finally:os.close(fd)
 with open('/proc/self/maps','rb') as file:after=parse(file.read(2000001))
 need(all(row in after for row in aliases),'same mapped renderer object/ranges at readback')
 return [dict(path=PATH,bytes=SIZE,sha256=SHA,mapping=mapping,all_inode_aliases=aliases,driver=DRIVER,diagnostic_job_id='318562',same_bytes_reproduced_in_two_fresh_processes=True,no_historical_runtime_equivalence_claim=True)]
def validate_proofs(proofs,members):
 need(type(proofs) is list and len(proofs)<=1,'only single diagnosed pinned renderer memfd supplement')
 result={}
 for row in proofs:
  need(set(row)=={'path','bytes','sha256','mapping','all_inode_aliases','driver','diagnostic_job_id','same_bytes_reproduced_in_two_fresh_processes','no_historical_runtime_equivalence_claim'},'complete exact pinned renderer proof')
  need(row['path']==PATH and row['bytes']==SIZE and row['sha256']==SHA and row['driver']==DRIVER and row['diagnostic_job_id']=='318562' and row['same_bytes_reproduced_in_two_fresh_processes'] is True and row['no_historical_runtime_equivalence_claim'] is True,'exact externally authenticated renderer code/driver pin')
  scope(row['mapping'],row['all_inode_aliases'])
  need(sum(item==DRIVER for item in members)==1,'same whole actual mapped renderer producer library authenticated by original inode/hash policy')
  member=dict(path=PATH,bytes=SIZE,sha256=SHA);need(sum(item==member for item in members)==1,'same complete actual renderer code member')
  result[PATH]=member
 return result
def authenticate_saved_pin():
 def read(path,cap,digest):
  fd=os.open(str(path),os.O_RDONLY|os.O_NOFOLLOW)
  with os.fdopen(fd,'rb') as file:
   before=os.fstat(file.fileno());raw=file.read(cap+1);after=os.fstat(file.fileno())
  def pin(value):return(value.st_dev,value.st_ino,value.st_size,value.st_mtime_ns,value.st_ctime_ns)
  need(stat.S_ISREG(before.st_mode) and len(raw)<=cap and sha(raw)==digest and pin(before)==pin(after)==pin(os.lstat(path)),'ordinary exact preserved renderer binding evidence')
  return raw
 parent=json.loads(read(Path(ROOT)/'controls/CLOSED.json',65536,PARENT_SHA))
 need(parent['job_id']=='318562' and parent['status']=='TWO_FRESH_RENDERER_DIAGNOSTICS_CLOSED' and all(row['owned_group_closed'] is True for row in parent['owned_groups']),'real fresh renderer process cleanup evidence')
 pids=[]
 for index,(name,digest) in enumerate(DIAGNOSTICS):
  raw=read(Path(ROOT)/'output'/name,65536,digest);value=json.loads(raw);pids.append(value['PID'])
  need(parent['proofs'][index]['sha256']==digest and value['ordinal']==index and value['job_id']=='318562' and value['raw_memory_bytes']==SIZE and value['model_deserializations']==value['neural_forwards']==value['simulation_constructions']==value['physics_steps']==value['dataset_reads']==0,'source-bound independently reproduced code pin, not scientific output')
  proof=value['mapping_evidence'][0];need(proof['sha256']==proof['closure_sha256']==SHA and proof['stable_over_diagnostic'] is True,'same renderer code before and after each independent diagnostic')
  validate_code(read(Path(ROOT)/'output'/('role-'+str(index))/'mapping-0-0.bin.evidence',SIZE,SHA))
  driver=[row for row in value['named_current_renderer_libraries'] if row['path']==DRIVER['path']]
  need(len(driver)==1 and {key:driver[0][key] for key in DRIVER}==DRIVER and driver[0]['literal_glXXXXXX_offsets']==[30516921],'exact repeated actual mapped driver/name-template evidence')
 need(len(set(pids))==2,'two genuinely separate recorded process identities')
