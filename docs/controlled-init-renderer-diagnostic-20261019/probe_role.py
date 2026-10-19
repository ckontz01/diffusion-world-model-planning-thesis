"""One EGL context, own executable mapping evidence only. No model/simulation."""
import hashlib,json,os,re,resource,stat,sys,time
from pathlib import Path

def need(value,text):
 if not value:raise ValueError(text)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def validate_mapping(row):
 need(row['path']=='/memfd:/.glXXXXXX (deleted)' and row['permissions'] in ('r-xp','r-xs') and type(row['inode']) is int and row['inode']>0,'diagnostic limited to exact observed read-execute memfd only')
 need(type(row['start']) is int and type(row['end']) is int and type(row['offset']) is int and row['start']>0 and row['offset']>=0 and all(value%4096==0 for value in (row['start'],row['end'],row['offset'])),'ordinary exact finite page-aligned own mapping range')
 size=row['end']-row['start'];need(0<size<=16000000,'finite OWN executable-memory diagnostic range')
 return size
def put(path,raw):
 need(len(raw)<=1000000,'pre-write evidence page cap')
 with path.open('xb') as file:file.write(raw);file.flush();os.fsync(file.fileno())
 return dict(path=path.name,bytes=len(raw),sha256=sha(raw))
def maps():
 with open('/proc/self/maps','rb') as file:raw=file.read(2000001)
 need(len(raw)<=2000000,'bounded OWN process mapping table')
 result=[]
 for line in raw.decode().splitlines():
  fields=line.split(None,5)
  if len(fields)!=6:continue
  lo,hi=(int(part,16) for part in fields[0].split('-'))
  result.append(dict(start=lo,end=hi,permissions=fields[1],offset=int(fields[2],16),device=fields[3],inode=int(fields[4]),path=fields[5]))
 return raw,result

def main():
 raw=sys.stdin.buffer.read(1048577);need(len(raw)<=1048576 and sha(raw)==sys.argv[1],'parent fixed diagnostic payload');request=json.loads(raw)
 for row in request['own_sources']:
  content=Path(row['path']).read_bytes();need(len(content)==row['bytes'] and sha(content)==row['sha256'],'exact reviewed diagnostic source before numerical import')
 os.sched_setaffinity(0,set(request['CPUs']));resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_FSIZE,(1000000,1000000))
 need(os.environ.get('TMPDIR')==request['temporary_root'],'owned fixed temporary root')
 sys.path[:0]=[request['runtime_prefix']+'/lib/python3.11/site-packages'];sys.path.extend(['/opt/conda/lib/python3.11/site-packages'])
 def audit(event,args):
  if event in ('socket.connect','socket.getaddrinfo'):raise PermissionError('diagnostic network forbidden')
  if event=='import' and args[0].split('.')[0] in ('torch','h5py','stable_worldmodel'):raise ImportError('no model, dataset or policy import')
 sys.addaudithook(audit)
 root=Path(request['output']);ordinal=request['ordinal'];before_raw,before=maps()
 import mujoco
 from mujoco.egl import GLContext
 context=GLContext(224,224);context.make_current()
 try:
  current_raw,current=maps();directory=root/('role-'+str(ordinal));directory.mkdir()
  table=[put(directory/'maps-before.txt',before_raw),put(directory/'maps-current.txt',current_raw)]
  executable=[row for row in current if 'x' in row['permissions'] and row['path'].endswith(' (deleted)')]
  # Read only the exact OWN executable mapping ranges. Never another PID,
  # arbitrary process memory, writable/data mappings, credentials or /dev/mem.
  memory=os.open('/proc/self/mem',os.O_RDONLY);proofs=[];total=0
  try:
   for index,row in enumerate(executable):
    size=validate_mapping(row);total+=size;need(total<=16000000,'finite OWN executable-memory diagnostic total')
    content=os.pread(memory,size,row['start']);need(len(content)==size and content==os.pread(memory,size,row['start']),'same complete OWN executable bytes twice')
    pages=[]
    for part,offset in enumerate(range(0,size,1000000)):pages.append(put(directory/('mapping-'+str(index)+'-'+str(part)+'.bin.evidence'),content[offset:offset+1000000]))
    proofs.append(dict(mapping=row,bytes=size,sha256=sha(content),pages=pages,evidence_copy_never_executed=True,all_inode_aliases=[item for item in current if item['device']==row['device'] and item['inode']==row['inode']]))
  finally:os.close(memory)
  libraries=[];seen=set();all_bytes=0
  for row in current:
   path=row['path']
   if 'x' not in row['permissions'] or not path.startswith('/') or path.endswith(' (deleted)'):continue
   if not any(name in os.path.basename(path).lower() for name in ('nvidia','libegl','libglx','libgldispatch','libopengl')):continue
   path=os.path.realpath(path)
   if path in seen:continue
   seen.add(path);need(len(seen)<=32,'named mapped renderer libraries only')
   fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW);digest=hashlib.sha256();count=0;offset=0;tail=b'';needles=[]
   with os.fdopen(fd,'rb') as file:
    first=os.fstat(file.fileno());major,minor=(int(value,16) for value in row['device'].split(':'))
    need(stat.S_ISREG(first.st_mode) and (first.st_dev,first.st_ino)==(os.makedev(major,minor),row['inode']) and first.st_size<=512000000,'actual mapped named renderer binary inode')
    while True:
     need(time.monotonic()<request['deadline'],'complete diagnostic library hash inside owned phase')
     part=file.read(4000000)
     if not part:break
     digest.update(part);search=tail+part;start=0
     while True:
      at=search.find(b'.glXXXXXX',start)
      if at<0:break
      needles.append(offset-len(tail)+at);need(len(needles)<=256,'bounded literal-name offsets');start=at+1
     tail=search[-16:];offset+=len(part);count+=len(part)
    last=os.fstat(file.fileno())
   def pin(value):return(value.st_dev,value.st_ino,value.st_size,value.st_mtime_ns,value.st_ctime_ns)
   need(pin(first)==pin(last)==pin(os.lstat(path)) and count==first.st_size,'same whole actual mapped library bytes')
   all_bytes+=count;need(all_bytes<=1500000000,'bounded named renderer bytes, not a runtime-wide scan')
   libraries.append(dict(path=path,bytes=count,sha256=digest.hexdigest(),literal_glXXXXXX_offsets=needles,mapping=row))
  final_raw,final=maps();need(all(row['mapping'] in final for row in proofs),'all exact captured mappings still present at closure')
  memory=os.open('/proc/self/mem',os.O_RDONLY)
  try:
   for row in proofs:
    content=os.pread(memory,row['bytes'],row['mapping']['start']);need(len(content)==row['bytes'],'complete own code closure snapshot')
    row['closure_sha256']=sha(content);row['stable_over_diagnostic']=row['closure_sha256']==row['sha256']
  finally:os.close(memory)
  result=dict(status='OWN_EGL_EXECUTABLE_MAPPING_DIAGNOSTIC_COMPLETE',ordinal=ordinal,PID=os.getpid(),job_id=request['job_id'],mujoco_version=mujoco.__version__,renderer_contexts=1,render_calls=0,model_deserializations=0,neural_forwards=0,simulation_constructions=0,physics_steps=0,dataset_reads=0,mapping_evidence=proofs,named_current_renderer_libraries=libraries,maps=table,raw_memory_bytes=sum(row['bytes'] for row in proofs),CPU_seconds=time.process_time(),max_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  encoded=(json.dumps(result,sort_keys=True)+'\n').encode();put(root/('DIAGNOSTIC-'+str(ordinal)+'.json'),encoded)
 finally:context.free()

if __name__=='__main__':main()
