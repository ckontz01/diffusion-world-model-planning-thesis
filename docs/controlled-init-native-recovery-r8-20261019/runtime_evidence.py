"""Lossless bounded runtime-proof pages, separate from episode/block manifests."""
import hashlib,json,os,stat,time
from pathlib import Path
from sealed_records import need
CAPS={'before_decode':600000,'before_first_forward':3300000,'at_closure':3300000}
PAGE=1000000
from renderer_binding import validate_proofs as validate_renderer,authenticate_saved_pin
ORIGINAL_FIELDS={'accepted_inventory_sha256','actual_bound_members','current_GPU_renderer_supplement','pinned_generated_source_supplement','historical_runtime_equivalence','whole_runtime_rescan'}
FIELDS=ORIGINAL_FIELDS|{'pinned_renderer_memfd_supplement'}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def names(ordinal,phase,count):
 need(type(ordinal) is int and 0<=ordinal<4 and phase in CAPS and type(count) is int and 1<=count<=4,'fixed runtime-proof namespace')
 return ['block-'+str(ordinal)+'-'+phase+'-'+str(i).zfill(2)+'.json.part' for i in range(count)]
def ordinary(path):
 need(stat.S_ISDIR(os.lstat(path).st_mode),'ordinary externally bound runtime evidence root')
def save(value,root,ordinal,phase):
 need(set(value) in (ORIGINAL_FIELDS,FIELDS) and phase in CAPS,'original complete runtime-proof schema')
 raw=(json.dumps(value,sort_keys=True,allow_nan=False)+'\n').encode()
 need(len(raw)<=CAPS[phase],'complete runtime-proof cap BEFORE first page write')
 ordinary(root);parts=[raw[i:i+PAGE] for i in range(0,len(raw),PAGE)];rows=[]
 for name,part in zip(names(ordinal,phase,len(parts)),parts):
  target=Path(root)/name;fd=os.open(str(target),os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
  with os.fdopen(fd,'wb') as file:need(file.write(part)==len(part),'complete bounded runtime page');file.flush();os.fsync(file.fileno())
  rows.append(dict(path=name,bytes=len(part),sha256=sha(part)))
 return dict(schema='lossless-runtime-proof-pages-v1',ordinal=ordinal,phase=phase,bytes=len(raw),sha256=sha(raw),pages=rows,accepted_inventory_sha256=value['accepted_inventory_sha256'])
def read(summary,root,ordinal,phase):
 need(set(summary)=={'schema','ordinal','phase','bytes','sha256','pages','accepted_inventory_sha256'} and summary['schema']=='lossless-runtime-proof-pages-v1','exact lossless runtime reference schema')
 need(summary['ordinal']==ordinal and summary['phase']==phase and 0<summary['bytes']<=CAPS[phase],'exact runtime phase/ordinal/byte cap')
 ordinary(root);rows=summary['pages'];expected=names(ordinal,phase,len(rows));parts=[]
 for name,row in zip(expected,rows):
  need(set(row)=={'path','bytes','sha256'} and row['path']==name and type(row['bytes']) is int and 0<row['bytes']<=PAGE,'ordered bounded page references')
  path=Path(root)/name;fd=os.open(str(path),os.O_RDONLY|os.O_NOFOLLOW)
  with os.fdopen(fd,'rb') as file:
   before=os.fstat(file.fileno());raw=file.read(PAGE+1);after=os.fstat(file.fileno())
  def pin(s):return(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
  need(stat.S_ISREG(before.st_mode) and pin(before)==pin(after)==pin(os.lstat(path)) and len(raw)==row['bytes'] and sha(raw)==row['sha256'],'whole unchanged runtime page')
  parts.append(raw)
 raw=b''.join(parts);need(len(raw)==summary['bytes'] and sha(raw)==summary['sha256'],'complete lossless runtime proof SHA/length')
 def unique(items):
  result={}
  for key,value in items:need(key not in result,'duplicate runtime JSON key');result[key]=value
  return result
 value=json.loads(raw,object_pairs_hook=unique,parse_constant=lambda value:need(False,'finite runtime JSON'))
 need(set(value) in (ORIGINAL_FIELDS,FIELDS) and value['accepted_inventory_sha256']==summary['accepted_inventory_sha256'],'whole original runtime-proof structure')
 return value
def authenticate(value,request,expected,owner_tmp,deadline):
 need(set(value) in (ORIGINAL_FIELDS,FIELDS) and value['accepted_inventory_sha256']==request['runtime_binding']['manifest_sha256'] and value['historical_runtime_equivalence'] is False and value['whole_runtime_rescan'] is False,'external accepted current-runtime association')
 from runtime_gate import original
 renderer=validate_renderer(value.get('pinned_renderer_memfd_supplement',[]),value['actual_bound_members'])
 if renderer:authenticate_saved_pin()
 policy=original();drivers={row['path']:row for row in value['current_GPU_renderer_supplement']};generated={row['path']:row for row in value['pinned_generated_source_supplement']};seen=set()
 for row in value['actual_bound_members']:
  need(time.monotonic()<deadline and set(row)=={'path','bytes','sha256'} and row['path'] not in seen,'complete finite unique actual code proof');seen.add(row['path']);path=os.path.realpath(row['path'])
  if path in expected:
   need(row['sha256']==expected[path]['sha256'] and expected[path]['bytes'] in (None,row['bytes']),'exact accepted runtime/own-source member')
  elif path in renderer:
   need(row==renderer[path],'exact independently pinned renderer executable bytes')
  elif path in drivers:
   need(row==drivers[path] and policy.supplement_allowed(path,(0,0)),'unchanged mapped current-driver path policy; original owned producer checked actual mapping/inode')
  elif path in generated:
   item=generated[path];ref=item['retained_evidence'];need(row['sha256']==policy.GENERATED_SHA and row['bytes']==policy.GENERATED_BYTES and os.path.basename(path)==policy.GENERATED_NAME,'exact generated Torch helper')
   target=str(Path(owner_tmp)/'generated-source-evidence'/(policy.GENERATED_SHA+'.py.txt'));need(ref['path']==target and ref['sha256']==policy.GENERATED_SHA and ref['bytes']==policy.GENERATED_BYTES,'externally bound retained helper, not new executable source')
   fd=os.open(target,os.O_RDONLY|os.O_NOFOLLOW)
   with os.fdopen(fd,'rb') as file:copy=file.read(policy.GENERATED_BYTES+1)
   policy.validate_generated(copy)
   need(len(item['authenticated_producers'])==2,'both exact pinned formatter producer bindings')
   for producer in item['authenticated_producers']:
    need(producer['path'] in expected and expected[producer['path']]['sha256']==producer['sha256'],'accepted generator producer source')
  else:raise ValueError('unrecognized actual code member; no widened whitelist')
 need(set(drivers)|set(generated)|set(renderer)<=seen,'complete supplement membership')
 return dict(members=len(seen),sha256=sha(json.dumps(value,sort_keys=True).encode()))
