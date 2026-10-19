"""Capture exact failed Reacher prefix, abort BEFORE planning/physical commands."""
import hashlib,importlib.util,json,os,resource,stat,sys,time
from pathlib import Path
def need(value,text):
 if not value:raise ValueError(text)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def put(path,value):
 raw=value if isinstance(value,bytes) else (json.dumps(value,sort_keys=True,allow_nan=False)+'\n').encode()
 need(len(raw)<=1000000,'finite diagnostic evidence page/control')
 with path.open('xb') as file:file.write(raw);file.flush();os.fsync(file.fileno())
 return dict(path=path.name,bytes=len(raw),sha256=sha(raw))
def maps():
 with open('/proc/self/maps','rb') as file:raw=file.read(2000001)
 need(len(raw)<=2000000,'bounded OWN mapping table');rows=[]
 for line in raw.decode().splitlines():
  fields=line.split(None,5)
  if len(fields)!=6:continue
  start,end=(int(value,16) for value in fields[0].split('-'))
  rows.append(dict(start=start,end=end,permissions=fields[1],offset=int(fields[2],16),device=fields[3],inode=int(fields[4]),path=fields[5]))
 return raw,rows
def capture(root,deadline):
 raw,rows=maps();table=[]
 for part,offset in enumerate(range(0,len(raw),1000000)):table.append(put(root/('maps-'+str(part)+'.txt'),raw[offset:offset+1000000]))
 selected=[row for row in rows if 'x' in row['permissions'] and row['path'].endswith(' (deleted)')]
 put(root/'DELETED-EXECUTABLE-METADATA.json',selected)
 need(len(selected)<=128,'bounded actual OWN executable mapping count, complete metadata retained first')
 result=[];total=0;fd=os.open('/proc/self/mem',os.O_RDONLY)
 try:
  for index,row in enumerate(selected):
   size=row['end']-row['start'];total+=size
   need(time.monotonic()<deadline and 'r' in row['permissions'] and 0<size<=16000000 and total<=16000000,'only OWN readable executable ranges, finite16MB total')
   raw=os.pread(fd,size,row['start']);need(len(raw)==size and raw==os.pread(fd,size,row['start']),'same exact whole OWN executable memory twice')
   pages=[]
   for part,offset in enumerate(range(0,size,1000000)):pages.append(put(root/('mapping-'+str(index)+'-'+str(part)+'.bin.evidence'),raw[offset:offset+1000000]))
   result.append(dict(mapping=row,bytes=size,sha256=sha(raw),pages=pages,all_inode_aliases=[item for item in rows if item['device']==row['device'] and item['inode']==row['inode']],evidence_copy_never_executed=True))
 finally:os.close(fd)
 # Hash only actual mapped renderer/FFI producers, not models or datasets.
 libraries=[];seen=set();all_bytes=0
 for row in rows:
  path=row['path']
  if 'x' not in row['permissions'] or not path.startswith('/') or path.endswith(' (deleted)'):continue
  if not any(name in os.path.basename(path).lower() for name in ('nvidia','libegl','libglx','libgldispatch','libopengl','libffi','_ctypes','_cffi')):continue
  path=os.path.realpath(path)
  if path in seen:continue
  seen.add(path);need(len(seen)<=64,'named actual renderer/FFI library count');fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW);h=hashlib.sha256();count=0;tail=b'';offset=0;needles=[]
  with os.fdopen(fd,'rb') as file:
   first=os.fstat(file.fileno());major,minor=(int(value,16) for value in row['device'].split(':'))
   need(stat.S_ISREG(first.st_mode) and (first.st_dev,first.st_ino)==(os.makedev(major,minor),row['inode']) and first.st_size<=512000000,'actual mapped named producer library')
   while True:
    need(time.monotonic()<deadline,'producer binding inside owned prefix phase');chunk=file.read(4000000)
    if not chunk:break
    h.update(chunk);combined=tail+chunk
    for needle in (b'.glXXXXXX',b'libffi'):
     start=0
     while True:
      at=combined.find(needle,start)
      if at<0:break
      if len(needles)<256:needles.append(dict(literal=needle.decode(),offset=offset-len(tail)+at))
      start=at+len(needle)
    tail=combined[-16:];offset+=len(chunk);count+=len(chunk)
   after=os.fstat(file.fileno())
  def pin(value):return(value.st_dev,value.st_ino,value.st_size,value.st_mtime_ns,value.st_ctime_ns)
  need(pin(first)==pin(after)==pin(os.lstat(path)) and count==first.st_size,'unchanged mapped producer bytes')
  all_bytes+=count;need(all_bytes<=1500000000,'bounded named producer files, not runtime-wide scan')
  libraries.append(dict(path=path,bytes=count,sha256=h.hexdigest(),mapping=row,literal_offsets=needles))
 return dict(mappings=result,maps=table,named_actual_producer_libraries=libraries,raw_executable_bytes=total)

def prefix_scope(request,technical):
 need(request['kind']=='technical' and request['task']==technical['task']=='reacher' and request['block']==technical['block']==6101 and technical['technical_job_index']==3,'only exact failed original Reacher cell')
 need(request['job']==technical['original_seed_record'] and request['arm_order']==technical['arm_order'],'unchanged actual original grid arm order and integer seeds, not assumed velocity-first')

class PrefixClosed(Exception):pass
def main():
 raw=sys.stdin.buffer.read(1048577);need(len(raw)<=1048576 and sha(raw)==sys.argv[1],'fixed parent prefix diagnostic payload');outer=json.loads(raw)
 for row in outer['own_sources']:
  content=Path(row['path']).read_bytes();need(len(content)==row['bytes'] and sha(content)==row['sha256'],'unchanged original scientific and new diagnostic source')
 os.sched_setaffinity(0,set(outer['CPUs']));resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_FSIZE,(1000000,1000000))
 request=dict(outer['technical_request'],job_id=outer['job_id'],CPUs=outer['CPUs'],own_sources=outer['own_sources'],work_deadline=outer['deadline'],validation_deadline=outer['deadline'],temporary_root=outer['temporary_root'],output=outer['output'],runtime_evidence_root=outer['output']+'/runtime-before-decode')
 grid_raw=(Path(request['code_root'])/'inputs/GRID.json').read_bytes();need(sha(grid_raw)=='36a29dd80572f1e5ae1c96eb14a1a6e7891cab65531eb78949b59b79e5e05681','unchanged original source GRID identity')
 prefix_scope(request,json.loads(grid_raw)['ordered_technical_jobs'][3])
 Path(request['runtime_evidence_root']).mkdir();root=Path(outer['output'])
 sys.path[:0]=request['overlay_roots']+[request['code_root'],request['runtime_prefix']+'/lib/python3.11/site-packages'];sys.path.extend(['/opt/conda/lib/python3.11/site-packages',request['BASE']+'/src/hi-lewm',request['BASE']+'/src/hi-lewm/third_party/lewm'])
 def audit(event,args):
  if event in ('socket.connect','socket.getaddrinfo'):raise PermissionError('prefix diagnostic network forbidden')
 sys.addaudithook(audit)
 import torch,native_worker as worker
 need(torch.__version__=='2.5.1+cu121' and sha(Path(worker.__file__).read_bytes())=='673c02c3fb2977779168cdf071d359356ffe9f1db70db79c425ed80480420c12','unchanged actual R7 scientific prefix')
 calls=[];natives=[];owners=[];loaded=[];exposures=[];original_verify=worker.runtime_verify;original_native=worker.Native;original_lane=worker.Lane;original_load=worker.load
 original_template_load=worker.Templates.load
 def model_load(path,digest,torch_module,cap):
  value=original_template_load(path,digest,torch_module,cap);loaded.append(dict(path=path,sha256=digest));return value
 worker.Templates.load=staticmethod(model_load)
 def deny_forward(module,args):calls.append('forward');raise AssertionError('NO neural forward in prefix diagnostic')
 hook=torch.nn.modules.module.register_module_forward_pre_hook(deny_forward)
 def native(*args,**kwargs):
  value=original_native(*args,**kwargs);natives.append(value)
  def no_command(*args,**kwargs):calls.append('command');raise AssertionError('NO physical command in prefix diagnostic')
  value.step=no_command;return value
 def lane(*args,**kwargs):value=original_lane(*args,**kwargs);owners.append(value);return value
 def selected(*args,**kwargs):value,exposure=original_load(*args,**kwargs);exposures.append(exposure);return value,exposure
 def verify(binding,own_sources,deadline,store,ordinal,phase):
  if phase=='before_decode':return original_verify(binding,own_sources,deadline,store=store,ordinal=ordinal,phase=phase)
  need(phase=='before_first_forward' and ordinal==0 and len(natives)==len(owners)==1,'exact source-bound first model-forward boundary')
  observed=capture(root,deadline);need(not calls and natives[0].commands==0 and natives[0].initial_integrations==0 and natives[0].clock==0,'actual zero canonical commands/integrations/forwards')
  need(len(loaded)==2 and len(exposures)==1 and exposures[0]['selected_sources']==50,'exact original two pinned model loads and fifty approved selected sources')
  result=dict(status='EXACT_REACHER_PREFIX_CAPTURED_STOPPED_BEFORE_PLANNING',job_id=outer['job_id'],PID=os.getpid(),request_source_bundle_sha256=request['source_bundle_sha256'],frozen_worker_sha256='673c02c3fb2977779168cdf071d359356ffe9f1db70db79c425ed80480420c12',actual_NN_forward_calls=0,actual_planning_calls=0,actual_native_commands=0,canonical_integrations=0,canonical_clock=0,model_deserializations=len(loaded),models=loaded,selected_sources_read=exposures[0]['selected_sources'],native_initializations=len(natives),renderer_calls=natives[0].render_calls,extra_exposure=exposures,observed=observed)
  put(root/'PREFIX-DIAGNOSTIC.json',result);raise PrefixClosed()
 worker.Native=native;worker.Lane=lane;worker.load=selected;worker.runtime_verify=verify
 try:
  try:worker.main(request,0)
  except PrefixClosed:pass
  else:raise AssertionError('prefix diagnostic must never finish a writer block')
  need((root/'PREFIX-DIAGNOSTIC.json').is_file() and not calls,'complete before-planning proof')
 finally:
  hook.remove()
  worker.Templates.load=staticmethod(original_template_load)
  for owner in owners:owner.close()
  for value in natives:value.close()
if __name__=='__main__':main()
