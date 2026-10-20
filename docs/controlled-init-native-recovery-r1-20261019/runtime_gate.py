"""Bound actual native loaded code to the accepted inventory plus GPU drivers.

No new full runtime scan. Only this process's imported files/executable mappings
are read. Newly loaded host GPU/renderer libraries are an explicit current-
interface supplement, not a claim that they were in the CPU inventory.
"""
import hashlib,os,re,stat,sys,time
from runtime_bind import inventory
from sealed_records import need

def supplement_allowed(path,mapped):
 if mapped is None:return False
 if path.startswith(('/usr/lib64/','/usr/lib/','/lib64/','/lib/')) and '.so' in os.path.basename(path):return True
 # Apptainer --nv exposes the actual host driver through this container-only
 # bind directory. Accept executable mappings ONLY, then still require exact
 # opened inode, SHA256, size and continuity below. No Python/source whitelist.
 prefix='/.singularity.d/libs/'
 return path.startswith(prefix) and '/' not in path[len(prefix):] and re.fullmatch(r'lib[A-Za-z0-9_+.-]+\.so(?:\.[0-9]+)*',path[len(prefix):]) is not None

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
 for line in raw.decode().splitlines():
  fields=line.split(None,5)
  if len(fields)!=6 or 'x' not in fields[1] or not fields[5].startswith('/'):continue
  path=re.sub(r'\\([0-7]{3})',lambda m:chr(int(m.group(1),8)),fields[5])
  need(not path.endswith(' (deleted)'),'no deleted actual executable mapping')
  major,minor=(int(part,16) for part in fields[3].split(':'))
  paths[os.path.realpath(path)]=(os.makedev(major,minor),int(fields[4]))
 rows=[];supplement=[]
 for path,mapped in sorted(paths.items()):
  need(time.monotonic()<deadline,'actual loaded-code authentication deadline')
  known=expected.get(path)
  # Relevant system libraries that static DT_NEEDED resolution could not bind
  # are authenticated from their actual executable mappings. This is an
  # explicit current-runtime supplement, never imported arbitrary Python code
  # or evidence of historical-runtime equivalence.
  driver=supplement_allowed(path,mapped)
  need(known is not None or driver,'actual code absent from accepted inventory/current GPU-driver supplement: '+path)
  fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
  with os.fdopen(fd,'rb') as file:
   before=os.fstat(file.fileno());need(stat.S_ISREG(before.st_mode) and before.st_size<=4*1024**3,'bounded actual source/library')
   if mapped is not None:need((before.st_dev,before.st_ino)==mapped,'actual mapped code inode')
   digest=hashlib.sha256();count=0
   while True:
    need(time.monotonic()<deadline,'loaded-code hash deadline')
    chunk=file.read(4*1024**2)
    if not chunk:break
    digest.update(chunk);count+=len(chunk)
   def pin(s):return(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
   need(pin(before)==pin(os.fstat(file.fileno()))==pin(os.lstat(path)) and count==before.st_size,'same exact opened code at closure')
  row=dict(path=path,bytes=count,sha256=digest.hexdigest())
  if known is not None:need(row['sha256']==known['sha256'] and known['bytes'] in (None,count),'accepted runtime/source bytes changed')
  else:supplement.append(row)
  rows.append(row)
 need(os.uname().release==binding['kernel_release'] and os.uname().nodename in ('gpu09','gpu09.cluster'),'accepted kernel/node')
 return dict(accepted_inventory_sha256=binding['manifest_sha256'],actual_bound_members=rows,current_GPU_renderer_supplement=supplement,
  historical_runtime_equivalence=False,whole_runtime_rescan=False)
