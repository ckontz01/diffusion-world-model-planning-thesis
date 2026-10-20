"""Bound actual native loaded code to the accepted inventory plus GPU drivers.

No new full runtime scan. Only this process's imported files/executable mappings
are read. Newly loaded host GPU/renderer libraries are an explicit current-
interface supplement, not a claim that they were in the CPU inventory.
"""
import hashlib,os,re,stat,sys,time
from runtime_bind import inventory,verify_file
from sealed_records import need
from renderer_binding import collect as collect_renderer,validate_proofs as validate_renderer

def supplement_allowed(path,mapped):
 if mapped is None:return False
 if path.startswith(('/usr/lib64/','/usr/lib/','/lib64/','/lib/')) and '.so' in os.path.basename(path):return True
 # Apptainer --nv exposes the actual host driver through this container-only
 # bind directory. Accept executable mappings ONLY, then still require exact
 # opened inode, SHA256, size and continuity below. No Python/source whitelist.
 prefix='/.singularity.d/libs/'
 return path.startswith(prefix) and '/' not in path[len(prefix):] and re.fullmatch(r'lib[A-Za-z0-9_+.-]+\.so(?:\.[0-9]+)*',path[len(prefix):]) is not None


GENERATED_SHA='8205b16956fb264841ecd8644784a0d157f87df79b17c16825dc1163433ce5d8'
GENERATED_BYTES=2355
GENERATED_NAME='_remote_module_non_scriptable.py'
PRODUCERS=[
 ('/opt/conda/lib/python3.11/site-packages/torch/distributed/nn/jit/instantiator.py','440a619c764e4133564d7956ba060a7223e94664854b94a4a2074d095756db7e'),
 ('/opt/conda/lib/python3.11/site-packages/torch/distributed/nn/jit/templates/remote_module_template.py','0ff1856bbd031b5298d46c06c0502abc20bd804f42c1949ed4127e8c773660cc')]

def generated_scope(path,mapped):
 if mapped is not None or os.path.basename(path)!=GENERATED_NAME:return False
 root=os.environ.get('TMPDIR','')
 if not root or os.path.realpath(root)!=root or not root.startswith('/lustreFS/data/superworld/ckontzias/thesis/results/controlled-init-native-'):return False
 if any(part in ('.','..') for part in path.split('/')):return False
 if not path.startswith(root+'/'):return False
 return stat.S_ISDIR(os.lstat(root).st_mode)

def validate_generated(raw):
 need(len(raw)==GENERATED_BYTES and hashlib.sha256(raw).hexdigest()==GENERATED_SHA,'exact pinned Torch formatter output, not arbitrary temporary code')

def producer_proofs(expected,deadline):
 rows=[]
 for path,digest in PRODUCERS:
  need(path in expected and expected[path]['sha256']==digest,'producer source must be in accepted full runtime inventory')
  rows.append(verify_file(path,expected,deadline))
 return rows

def retain_generated(raw):
 validate_generated(raw);root=os.environ['TMPDIR'];folder=os.path.join(root,'generated-source-evidence')
 try:os.mkdir(folder,0o700)
 except FileExistsError:need(stat.S_ISDIR(os.lstat(folder).st_mode),'ordinary owned source-evidence directory')
 path=os.path.join(folder,GENERATED_SHA+'.py.txt')
 try:
  fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 except FileExistsError:pass
 else:
  with os.fdopen(fd,'wb') as file:
   need(file.write(raw)==len(raw),'complete source-evidence write');file.flush();os.fsync(file.fileno())
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 with os.fdopen(fd,'rb') as file:
  before=os.fstat(file.fileno());copy=file.read(65537);after=os.fstat(file.fileno())
  need(stat.S_ISREG(before.st_mode) and (before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),'unchanged owned source-evidence file')
  validate_generated(copy)
 return dict(path=path,bytes=len(copy),sha256=GENERATED_SHA,no_execution_of_evidence_copy=True)

def verify(binding,own_sources,deadline):
 expected=inventory(binding)
 for row in own_sources:expected[os.path.realpath(row['path'])]=dict(bytes=row['bytes'],sha256=row['sha256'])
 paths={}
 for module in list(sys.modules.values()):
  for field in ('__file__','__cached__'):
   path=getattr(module,field,None)
   if type(path) is str and not path.startswith('<') and os.path.isfile(path):paths[os.path.realpath(path)]=None
 with open('/proc/self/maps','rb') as file:raw=file.read(2*1024**2+1)
 need(len(raw)<=2*1024**2,'bounded own native mappings')
 renderer=collect_renderer(raw,deadline)
 for line in raw.decode().splitlines():
  fields=line.split(None,5)
  if len(fields)!=6 or 'x' not in fields[1] or not fields[5].startswith('/'):continue
  path=re.sub(r'\\([0-7]{3})',lambda m:chr(int(m.group(1),8)),fields[5])
  if path.endswith(' (deleted)'):
   need(len(renderer)==1 and path==renderer[0]['path'],'only exact authenticated renderer code; all other deleted mappings refused')
   continue
  major,minor=(int(part,16) for part in fields[3].split(':'))
  paths[os.path.realpath(path)]=(os.makedev(major,minor),int(fields[4]))
 rows=[];supplement=[];generated_rows=[]
 generators=producer_proofs(expected,deadline) if any(generated_scope(path,mapped) for path,mapped in paths.items()) else []
 for path,mapped in sorted(paths.items()):
  need(time.monotonic()<deadline,'actual loaded-code authentication deadline')
  known=expected.get(path)
  # Relevant system libraries that static DT_NEEDED resolution could not bind
  # are authenticated from their actual executable mappings. This is an
  # explicit current-runtime supplement, never imported arbitrary Python code
  # or evidence of historical-runtime equivalence.
  driver=supplement_allowed(path,mapped);generated=generated_scope(path,mapped)
  need(known is not None or driver or generated,'actual code absent from accepted inventory/current GPU-driver supplement: '+path)
  fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
  with os.fdopen(fd,'rb') as file:
   before=os.fstat(file.fileno());need(stat.S_ISREG(before.st_mode) and before.st_size<=4*1024**3,'bounded actual source/library')
   if mapped is not None:need((before.st_dev,before.st_ino)==mapped,'actual mapped code inode')
   digest=hashlib.sha256();count=0;retained=bytearray()
   while True:
    need(time.monotonic()<deadline,'loaded-code hash deadline')
    chunk=file.read(4*1024**2)
    if not chunk:break
    digest.update(chunk);count+=len(chunk)
    if generated:
     retained.extend(chunk);need(len(retained)<=GENERATED_BYTES,'bounded generated Torch helper')
   def pin(s):return(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
   need(pin(before)==pin(os.fstat(file.fileno()))==pin(os.lstat(path)) and count==before.st_size,'same exact opened code at closure')
  row=dict(path=path,bytes=count,sha256=digest.hexdigest())
  if known is not None:need(row['sha256']==known['sha256'] and known['bytes'] in (None,count),'accepted runtime/source bytes changed')
  elif generated:
   validate_generated(bytes(retained));generated_rows.append(dict(row,retained_evidence=retain_generated(bytes(retained)),authenticated_producers=generators))
  else:supplement.append(row)
  rows.append(row)
 rows.extend(dict(path=row['path'],bytes=row['bytes'],sha256=row['sha256']) for row in renderer)
 validate_renderer(renderer,rows)
 need(os.uname().release==binding['kernel_release'] and os.uname().nodename in ('gpu09','gpu09.cluster'),'accepted kernel/node')
 return dict(accepted_inventory_sha256=binding['manifest_sha256'],actual_bound_members=rows,current_GPU_renderer_supplement=supplement,pinned_generated_source_supplement=generated_rows,
  historical_runtime_equivalence=False,whole_runtime_rescan=False,pinned_renderer_memfd_supplement=renderer)
