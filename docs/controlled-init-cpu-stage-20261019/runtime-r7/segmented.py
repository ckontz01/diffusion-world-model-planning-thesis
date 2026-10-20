"""Independent inventory composition. Never turns an incomplete end into success."""
import hashlib,json,os,stat
from reader_v5 import inspect as read_journal,inspect_stream,pin,ordinary,same_open_object
BASE_ROOTS=['runtime','base_stdlib','external','named']
TAIL_ROOTS=['named_remaining','completion_controls']
def need(value,text):
 if not value:raise ValueError(text)
def rows(path):
 with open(path,'rb') as f:
  for raw in f:
   need(len(raw)<=65536,'bounded inventory row');yield json.loads(raw)
def verify(base,tail,expected,named):
 b=read_journal(base,BASE_ROOTS);t=read_journal(tail,TAIL_ROOTS)
 need(not b['complete_structure'] and b['disposition']=='incomplete','retain original failed status')
 need(b['bytes']==expected['bytes'] and b['whole_sha256']==expected['sha256'],'exact externally bound failed journal')
 need(t['complete_structure'] and t['bytes']<=262144,'complete separately bounded missing-member tail')
 found={};refs={};totals={};end=None
 for r in rows(base):
  d=r.get('data',{})
  if r['kind']=='member':
   totals[d['root']]=totals.get(d['root'],0)+d['bytes']
   if d['root']=='named':found[int(d['path'])]=d
  if r['kind']=='summary' and r['id'].startswith('named-reference:'):refs[d['index']]=d
  if r['kind']=='end':end=r
 need(end is not None and end['error']=='ValueError: all regular logical bytes, no dedup discount','exact diagnosed terminal guard')
 need(set(found)==set(range(9))==set(refs),'exact successful named prefix, no missing/extra rows')
 need(sum(v for k,v in totals.items() if k!='named')<=8000000000,'original runtime-only bound unchanged')
 for r in rows(tail):
  d=r.get('data',{})
  if r['kind']=='member':
   need(d['root']=='named_remaining','no new unapproved runtime/input roots')
   index=int(d['path']);need(index not in found,'no duplicate accepted member');found[index]=d
  if r['kind']=='summary' and r['id'].startswith('named-reference:'):
   need(d['index'] not in refs,'no duplicate named reference');refs[d['index']]=d
 need(set(found)==set(refs)==set(range(len(named))),'ALL fixed named identities, no omission')
 for index,item in enumerate(named):
  need(refs[index]['reference']==item,'externally supplied source-bound named list/order')
  need(refs[index]['actual_sha256']==found[index]['sha256'],'member/reference content association')
  if item.get('sha256') is not None:need(found[index]['sha256']==item['sha256'],'exact named source/model digest')
  if item.get('bytes') is not None:need(found[index]['bytes']==item['bytes'],'exact named source/model byte size')
 return dict(composite_inventory_complete=True,original_partial_remains_incomplete=True,
  original_prefix=b,completion_tail=t,runtime_logical_bytes=sum(v for k,v in totals.items() if k!='named'),
  complete_named_logical_bytes=sum(d['bytes'] for d in found.values()),named_members=len(named),
  loaded_library_or_native_compatibility=False,temporal_scope='original runtime content observations plus separately executed missing-named completion; NOT atomic filesystem snapshot')
def receive(chunks,target,expected_bytes,expected_sha,roots,complete):
 need(0<expected_bytes<=26*1024**2,'bounded segment')
 fd=os.open(target,os.O_RDWR|os.O_CREAT|os.O_EXCL|getattr(os,'O_BINARY',0),0o600)
 with os.fdopen(fd,'w+b') as f:
  before=os.fstat(f.fileno());ordinary(before);h=hashlib.sha256();n=0
  for b in chunks:
   need(type(b) is bytes and len(b)<=1048576 and n+len(b)<=expected_bytes,'pre-write segment bound')
   need(f.write(b)==len(b),'complete segment write');h.update(b);n+=len(b)
  f.flush();os.fsync(f.fileno());opened=os.fstat(f.fileno())
  need(n==expected_bytes and h.hexdigest()==expected_sha,'whole incoming segment identity')
  result=inspect_stream(f,roots)
  need(result['bytes']==n and result['whole_sha256']==expected_sha and result['complete_structure']==complete,'independent faithful segment readback')
  need(pin(os.fstat(f.fileno()))==pin(opened),'same stored segment');same_open_object(os.lstat(target),opened)
  return result
