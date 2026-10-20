"""Remote stdlib-only exact runtime/content inventory. NEVER import a model,
native simulator, renderer or numerical package. Opaque hashing is not loading.
Output is bounded uncompressed metadata; no runtime/model/archive is recopied.
"""
import collections,hashlib,json,os,resource,signal,stat,struct,sys,sysconfig,time
START=time.monotonic();signal.alarm(1680)
os.sched_setaffinity(0,sorted(os.sched_getaffinity(0))[:4]);resource.setrlimit(resource.RLIMIT_AS,(8*1024**3,8*1024**3))
os.environ['CUDA_VISIBLE_DEVICES']=''
MAX_OUTPUT=8*1024**2;MAX_TREE=8*10**9
def hfile(path):
    before=os.lstat(path);assert stat.S_ISREG(before.st_mode)
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
    with os.fdopen(fd,'rb') as f:
        now=os.fstat(f.fileno());assert (before.st_dev,before.st_ino)==(now.st_dev,now.st_ino)
        h=hashlib.sha256()
        while True:
            b=f.read(1024*1024)
            if not b:break
            h.update(b)
        after=os.fstat(f.fileno())
    assert (now.st_size,now.st_mtime_ns,now.st_ctime_ns)==(after.st_size,after.st_mtime_ns,after.st_ctime_ns),'mutating input'
    return before,h.hexdigest()
def elf_info(path):
    # Static ELF64 little-endian PT_DYNAMIC reader, never ldd/dlopen/execute.
    with open(path,'rb') as f:
        e=f.read(64)
        if len(e)<64 or e[:4]!=b'\x7fELF' or e[4]!=2 or e[5]!=1:return None
        off=struct.unpack_from('<Q',e,32)[0];size,num=struct.unpack_from('<HH',e,54);assert size>=56 and num<10000
        f.seek(off);ph=f.read(size*num);loads=[];dyn=None
        for n in range(num):
            t,flags,po,va,pa,fs,ms,al=struct.unpack_from('<IIQQQQQQ',ph,n*size)
            if t==1:loads.append((va,po,fs))
            elif t==2:dyn=(po,fs)
        if not dyn:return None
        assert dyn[1]<16*1024**2;f.seek(dyn[0]);raw=f.read(dyn[1]);tags=[]
        for k in range(0,len(raw)-15,16):
            tag,val=struct.unpack_from('<qQ',raw,k)
            if tag==0:break
            tags.append((tag,val))
        tab=next((v for t,v in tags if t==5),None);length=next((v for t,v in tags if t==10),0)
        if tab is None:return None
        assert length<32*1024**2
        offsets=[po+tab-va for va,po,fs in loads if va<=tab<va+fs];assert len(offsets)==1
        f.seek(offsets[0]);strings=f.read(length)
        def string(i):assert 0<=i<len(strings);return strings[i:strings.index(b'\0',i)].decode()
        return {'needed':[string(v) for t,v in tags if t==1],'paths':[x for t,v in tags if t in (15,29) for x in string(v).split(':') if x]}
def main():
    request=json.load(sys.stdin);runtime=request['runtime'];sif=request['sif']
    assert sys.prefix==runtime and os.path.isdir(runtime)
    roots=[runtime];stdlib=sysconfig.get_path('stdlib')
    if not os.path.realpath(stdlib).startswith(os.path.realpath(runtime)+os.sep):roots.append(stdlib)
    actual_sys_path=[os.path.realpath(x) for x in sys.path if x]
    entries=[];gaps=[];elfs={};external=collections.deque();seen_external=set();size=0;treebytes=0
    def add(row):
        nonlocal size
        size+=len(json.dumps(row,separators=(',',':')).encode())+1
        if size>MAX_OUTPUT-300000:raise ValueError('manifest output bound; preserve partial, do not omit members')
        entries.append(row)
    def ordinary(path,root_index,rel,tree=True):
        nonlocal treebytes
        s=os.lstat(path)
        if tree:
            treebytes+=s.st_size
            if treebytes>MAX_TREE:raise ValueError('full runtime 8GB prospective bound exceeded')
        s,d=hfile(path);add(['F',root_index,rel,s.st_size,d,stat.S_IMODE(s.st_mode)])
        try:
            deps=elf_info(path)
            if deps:elfs[path]=deps
        except Exception as e:gaps.append(['STATIC_ELF_PARSE',path,type(e).__name__,str(e)[:300]])
        return d
    exclusions=[]
    for ix,root in enumerate(roots):
        def walk(path):
            for e in sorted(os.scandir(path),key=lambda x:x.name):
                s=e.stat(follow_symlinks=False);rel=os.path.relpath(e.path,root)
                if stat.S_ISDIR(s.st_mode):
                    # A base interpreter's unrelated site-packages are not on
                    # this venv's sys.path; whole SIF hash still binds the image.
                    if ix>0 and e.name=='site-packages' and os.path.realpath(e.path) not in actual_sys_path:
                        exclusions.append([ix,rel,'not on actual sys.path; no import substitution']);continue
                    add(['D',ix,rel,stat.S_IMODE(s.st_mode)]);walk(e.path)
                elif stat.S_ISLNK(s.st_mode):
                    target=os.readlink(e.path);resolved=os.path.realpath(e.path);add(['L',ix,rel,target,resolved])
                    if not any(resolved==r or resolved.startswith(r+os.sep) for r in roots):
                        if os.path.isfile(resolved):external.append(resolved)
                        else:gaps.append(['EXTERNAL_OR_BROKEN_DIRECTORY_ALIAS',e.path,target,resolved])
                elif stat.S_ISREG(s.st_mode):ordinary(e.path,ix,rel)
                else:gaps.append(['SPECIAL_ENTRY',e.path,oct(s.st_mode)])
        walk(root)
    external.append(os.path.realpath(sys.executable))
    def allowed(path):return path.startswith(('/opt/conda/','/usr/lib/','/lib/','/usr/bin/','/.singularity.d/'))
    dependency_edges=[];processed=set()
    while external or set(elfs)-processed:
        while external:
            path=external.popleft()
            if path in seen_external:continue
            seen_external.add(path)
            if any(path==r or path.startswith(r+os.sep) for r in roots):continue
            if not allowed(path):gaps.append(['EXTERNAL_PATH_NOT_IN_APPROVED_RUNTIME_LOCATIONS',path]);continue
            if os.path.isfile(path):ordinary(path,-1,path)
            else:gaps.append(['EXTERNAL_LIBRARY_MISSING',path])
        for path in sorted(set(elfs)-processed):
            processed.add(path);d=elfs[path];origin=os.path.dirname(path)
            search=[p.replace('${ORIGIN}',origin).replace('$ORIGIN',origin) for p in d['paths']]
            search+=['/opt/conda/lib','/lib/x86_64-linux-gnu','/usr/lib/x86_64-linux-gnu','/lib64','/usr/lib64','/.singularity.d/libs']
            for needed in d['needed']:
                found=next((os.path.realpath(os.path.join(p,needed)) for p in search if os.path.isfile(os.path.join(p,needed))),None)
                dependency_edges.append([path,needed,found])
                if found:external.append(found)
                else:gaps.append(['UNRESOLVED_STATIC_DT_NEEDED',path,needed])
    named=[]
    for r in request['named_files']:
        try:
            s,d=hfile(r['path']);match=d==r.get('sha256',d)
            named.append({'path':r['path'],'bytes':s.st_size,'sha256':d,'expected_sha256':r.get('sha256'),'match':match,'kind':r['kind']})
            if not match:gaps.append(['NAMED_CONTENT_MISMATCH',r['path']])
        except Exception as e:gaps.append(['NAMED_REFERENCE_UNAVAILABLE',r['path'],str(e)[:200]])
    s,sifhash=hfile(sif)
    out={'status':'INVENTORIED_WITH_COMPATIBILITY_GAPS' if gaps else 'INVENTORIED_STATIC_CONTENT','runtime_roots':roots,'schema':'entry tuple F/root/relative_path/logical_bytes/SHA256/mode; D/root/path/mode; L/root/path/link_text/resolved_path','entries':entries,'runtime_logical_bytes_counting_all_regular_paths':treebytes,'regular_path_hardlink_dedup_discounts':False,'base_site_packages_exclusions':exclusions,'actual_sys_path':sys.path,'python':sys.version,'python_executable':sys.executable,'SIF':{'path':sif,'bytes':s.st_size,'sha256':sifhash},'named_references':named,'static_dependencies':dependency_edges,'gaps':gaps,'CPU_affinity':sorted(os.sched_getaffinity(0)),'RAM_limit':resource.getrlimit(resource.RLIMIT_AS)[0],'GPU':0,'models_deserialized':False,'native_constructed':False,'renderer_used':False,'dataset_values_read':False,'elapsed_seconds':time.monotonic()-START,'CPU_seconds':time.process_time(),'peak_RSS_KiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'all_copy_limit_bytes':67108864,'copies_max':8,'per_copy_output_cap':MAX_OUTPUT}
    b=(json.dumps(out,separators=(',',':'),allow_nan=False)+'\n').encode();assert len(b)<=MAX_OUTPUT
    sys.stdout.buffer.write(b)
if __name__=='__main__':
    try:main()
    except Exception as e:
        # No blind retry. A failure is not a claimed complete inventory.
        b=json.dumps({'status':'INVENTORY_STOPPED','error':repr(e),'elapsed_seconds':time.monotonic()-START,'native_or_model_execution':False}).encode();sys.stdout.buffer.write(b);raise
