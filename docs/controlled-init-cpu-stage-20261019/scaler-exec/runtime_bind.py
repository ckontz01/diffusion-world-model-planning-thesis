"""Bind actual numerical modules/ELF mappings to the accepted full inventory.

No dataset/model decode, dynamic linker execution, or environment repair.
The inventory is streamed into bounded RAM, never copied to another file.
"""
import hashlib,json,os,re,stat,sys,time

def need(value,text):
 if not value:raise ValueError(text)

def pin(s):return (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)

def inventory(binding):
 expected={};roots={};count=0;digest=hashlib.sha256()
 segments=binding['segments']
 need(len(segments)==2 and hashlib.sha256(json.dumps(segments,sort_keys=True).encode()).hexdigest()==binding['manifest_sha256'],'externally bound inventory composition')
 for segment in segments:
  count=0;digest=hashlib.sha256()
  fd=os.open(segment['path'],os.O_RDONLY|os.O_NOFOLLOW)
  with os.fdopen(fd,'rb') as file:
   before=os.fstat(file.fileno())
   need(stat.S_ISREG(before.st_mode) and before.st_size==segment['bytes']<=26*1024**2,'exact accepted runtime segment')
   for line in file:
    count+=len(line);need(count<=before.st_size and len(line)<=65536,'bounded complete inventory rows')
    digest.update(line);row=json.loads(line);data=row.get('data',{})
    if row['kind']=='summary' and row['id']=='request':roots=data['roots']
    if row['kind']=='member':
     root=data['root']
     path=('/'+data['path']) if root=='external' else (roots[root]+'/'+data['path'] if root in roots else None)
     if path is not None:expected[os.path.realpath(path)]=dict(bytes=data['bytes'],sha256=data['sha256'])
    if row['kind']=='summary' and row['id'].startswith('named-reference:'):
     ref=data['reference'];expected[os.path.realpath(ref['path'])]=dict(sha256=data['actual_sha256'],bytes=None)
   need(pin(os.fstat(file.fileno()))==pin(before)==pin(os.lstat(segment['path'])),'same runtime journal object')
  need(count==segment['bytes'] and digest.hexdigest()==segment['sha256'],'whole accepted runtime segment SHA')
 return expected

def verify_file(path,expected,deadline,mapped=None):
 need(time.monotonic()<deadline,'numerical binding deadline')
 path=os.path.realpath(path);need(path in expected,'actual numerical dependency absent from accepted runtime inventory: '+path)
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 with os.fdopen(fd,'rb') as file:
  before=os.fstat(file.fileno());need(stat.S_ISREG(before.st_mode),'ordinary loaded/source file')
  if mapped is not None:need((before.st_dev,before.st_ino)==mapped,'actual mapping inode differs from opened library')
  need(before.st_size<=256*1024**2,'bounded relevant numerical/source member')
  digest=hashlib.sha256();count=0
  while True:
   need(time.monotonic()<deadline,'loaded-library binding deadline')
   b=file.read(1048576)
   if not b:break
   count+=len(b);need(count<=before.st_size,'loaded source/library grew');digest.update(b)
  need(count==before.st_size and pin(os.fstat(file.fileno()))==pin(before)==pin(os.lstat(path)),'same opened loaded/source content')
 need(digest.hexdigest()==expected[path]['sha256'] and expected[path]['bytes'] in (None,count),'actual loaded/source bytes differ from frozen runtime inventory')
 return dict(path=path,bytes=count,sha256=digest.hexdigest())

def verify(binding,deadline):
 expected=inventory(binding);need(os.uname().release==binding['kernel_release'],'same inventoried node kernel')
 need(os.uname().nodename in ('gpu09','gpu09.cluster'),'exact approved compute node')
 sources={}
 for module in list(sys.modules.values()):
  for field in ('__file__','__cached__'):
   path=getattr(module,field,None)
   if type(path) is str and not path.startswith('<') and os.path.isfile(path):sources[os.path.realpath(path)]=None
 maps=open('/proc/self/maps','rb').read(1048577);need(len(maps)<=1048576,'bounded own mappings')
 binaries={}
 for line in maps.decode().splitlines():
  parts=line.split(None,5)
  if len(parts)!=6 or not parts[5].startswith('/') or 'x' not in parts[1]:continue
  path=re.sub(r'\\([0-7]{3})',lambda m:chr(int(m.group(1),8)),parts[5])
  need(not path.endswith(' (deleted)'),'deleted actual code mapping')
  major,minor=(int(x,16) for x in parts[3].split(':'))
  binaries[os.path.realpath(path)]=(os.makedev(major,minor),int(parts[4]))
 verified={}
 for path in sorted(set(sources)|set(binaries)):
  verified[path]=verify_file(path,expected,deadline,binaries.get(path))
 rows=[verified[p] for p in sorted(verified)]
 cpu=open('/proc/cpuinfo','rb').read(1048577);need(len(cpu)<=1048576,'bounded actual CPU identity')
 versions={}
 for name in ('numpy','scipy','sklearn','h5py'):
  module=sys.modules.get(name)
  if module is not None:versions[name]=getattr(module,'__version__','unavailable')
 return dict(accepted_inventory_sha256=binding['manifest_sha256'],all_loaded_code_and_imported_source_members_match=True,
  bound_member_count=len(rows),bound_members_commitment=hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest(),
  actual_loaded_binary_members=[verified[p] for p in sorted(binaries)],actual_versions=versions,
  CPU_affinity=sorted(os.sched_getaffinity(0)),CPU_model_names=sorted({value.decode() for value in re.findall(rb'^model name\s*:\s*(.+)$',cpu,re.M)[:256]}),
  CPU_info_sha256=hashlib.sha256(cpu).hexdigest(),kernel_release=os.uname().release,
  Python=sys.version,byteorder=sys.byteorder,whole_runtime_inventory_reused_no_third_disk_copy=True)
