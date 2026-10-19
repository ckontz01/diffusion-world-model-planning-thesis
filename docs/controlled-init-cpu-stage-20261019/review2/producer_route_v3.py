"""Streaming metadata traversal and two-full-file route. SOURCE ONLY.
No stdout capture/staging/archive API; no native/model/library execution.
Production CLI remains disabled pending explicitly authorized replacement lease.
"""
import ast,hashlib,json,os,stat,struct
from pathlib import Path
from journal_v3 import Journal,receive_direct
def helpers():
    p=Path(__file__).resolve().parent.parent/'runtime_inventory.py'
    if hashlib.sha256(p.read_bytes()).hexdigest()!='997203ab03515d5796c9c932d257d85877dc82b863369960267fe66850a6745a':raise ValueError('preserved static-helper identity')
    t=ast.parse(p.read_bytes());functions=[x for x in t.body if isinstance(x,ast.FunctionDef) and x.name in ('hfile','elf_info')]
    class Explicit(ast.NodeTransformer):
        def visit_Assert(self,n):return ast.copy_location(ast.If(test=ast.UnaryOp(op=ast.Not(),operand=n.test),body=[ast.Raise(exc=ast.Call(func=ast.Name(id='ValueError',ctx=ast.Load()),args=[n.msg or ast.Constant('static helper rejection')],keywords=[]),cause=None)],orelse=[]),n)
    tree=Explicit().visit(ast.Module(body=functions,type_ignores=[]));ast.fix_missing_locations(tree)
    env=dict(os=os,stat=stat,struct=struct,hashlib=hashlib);exec(compile(tree,'<hash-pinned-pure-static-helpers>','exec'),env)
    return env['hfile'],env['elf_info']
def records(roots,named,search_dirs,byte_cap=8*10**9,artificial_helpers=None):
    """Only trusted frozen caller supplies exact roots/references, never artifact
    commands or code. Paths are read opaquely, symlink targets never traversed as
    directories. Resolutions are STATIC candidates, NOT observed loaded DSOs.
    """
    if type(byte_cap) is not int or byte_cap<=0 or byte_cap>8*10**9:raise ValueError('existing runtime cap')
    if artificial_helpers is None:
        if os.name!='posix':raise PermissionError('native no-follow collector is POSIX only; no silent Windows downgrade')
        hfile,elf=helpers()
    else:
        if getattr(artificial_helpers,'ARTIFICIAL_ONLY',False) is not True:raise PermissionError('explicit artificial fixture seam only')
        hfile,elf=artificial_helpers.hfile,artificial_helpers.elf
    queue=[];queued=set();total=0;elfs=[]
    def file_record(path,root,rel,count=True):
        nonlocal total
        s=os.lstat(path)
        if not stat.S_ISREG(s.st_mode):raise ValueError('ordinary no-follow member only')
        if count:
            total+=s.st_size
            if total>byte_cap:raise ValueError('runtime logical byte cap; no omission/dedup')
        s,d=hfile(path)
        yield ('member',root+'/'+rel,dict(root=root,path=rel,bytes=s.st_size,sha256=d,mode=stat.S_IMODE(s.st_mode)))
        try:
            info=elf(path)
            if info:elfs.append((path,info))
        except Exception as e:yield ('gap','elf:'+root+'/'+rel,dict(code='STATIC_ELF_PARSE',detail=str(e)[:500],path=path))
    for root,path in roots.items():
        if root in ('external','named'):raise ValueError('reserved virtual roots')
        if not stat.S_ISDIR(os.lstat(path).st_mode):raise ValueError('explicit ordinary root directory')
        def walk(directory):
            for e in sorted(os.scandir(directory),key=lambda e:e.name):
                s=e.stat(follow_symlinks=False);rel=os.path.relpath(e.path,path).replace(os.sep,'/')
                if stat.S_ISDIR(s.st_mode):
                    yield ('summary','directory:'+root+'/'+rel,dict(directory=True,root=root,path=rel,mode=stat.S_IMODE(s.st_mode)));yield from walk(e.path)
                elif stat.S_ISLNK(s.st_mode):
                    target=os.readlink(e.path);resolved=os.path.realpath(e.path)
                    yield ('alias',root+'/'+rel,dict(root=root,path=rel,target=target))
                    if not any(resolved==p or resolved.startswith(p+os.sep) for p in roots.values()):
                        if os.path.isfile(resolved):queue.append(resolved)
                        else:yield ('gap','alias:'+root+'/'+rel,dict(code='EXTERNAL_OR_BROKEN_DIRECTORY_ALIAS',detail=target,path=e.path))
                elif stat.S_ISREG(s.st_mode):yield from file_record(e.path,root,rel)
                else:yield ('gap','special:'+root+'/'+rel,dict(code='SPECIAL_ENTRY',detail=oct(s.st_mode),path=e.path))
        yield from walk(path)
    processed=0;depcount=0
    while queue or processed<len(elfs):
        while queue:
            path=os.path.realpath(queue.pop())
            if path in queued:continue
            queued.add(path)
            if any(path==r or path.startswith(r+os.sep) for r in roots.values()):continue
            if not any(path.startswith(r+os.sep) for r in search_dirs):
                yield ('gap','external:'+path,dict(code='EXTERNAL_PATH_NOT_APPROVED',detail=path,path=path));continue
            yield from file_record(path,'external',path.lstrip('/'))
        pending=elfs[processed:];processed=len(elfs)
        for path,info in pending:
            origin=os.path.dirname(path);search=[p.replace('${ORIGIN}',origin).replace('$ORIGIN',origin) for p in info['paths']]+list(search_dirs)
            for needed in info['needed']:
                found=next((os.path.realpath(os.path.join(p,needed)) for p in search if os.path.isfile(os.path.join(p,needed))),None);depcount+=1
                yield ('dependency',str(depcount),dict(source=path,needed=needed,resolved=found,static_candidate_only=True))
                if found:queue.append(found)
                else:yield ('gap','dependency:'+str(depcount),dict(code='UNRESOLVED_STATIC_DT_NEEDED',detail=needed,path=path))
    for i,r in enumerate(named):
        p=r['path'];s,d=hfile(p)
        yield ('member','named/'+str(i),dict(root='named',path=str(i),bytes=s.st_size,sha256=d,mode=stat.S_IMODE(s.st_mode)))
        if d!=r['sha256']:yield ('gap','named:'+str(i),dict(code='NAMED_CONTENT_MISMATCH',detail=p,path=p))
    yield ('summary','logical-runtime-bytes',dict(runtime_regular_path_bytes=total,hardlink_or_compression_discounts=False,loaded_library_observation=False))
def produce(records_iterator,remote_destination,expected_roots,cap=None):
    w=Journal(remote_destination,expected_roots,**({'cap':cap} if cap is not None else {}))
    try:
        for kind,key,data in records_iterator:w.append(kind,key,data)
        return w.complete(expected_roots)
    except BaseException as e:
        w.abort(type(e).__name__+': '+str(e));raise
def transfer_from_existing_pipe(pipe,SSD_destination,expected_bytes,expected_sha256,roots):
    def chunks():
        while True:
            b=pipe.read(1024**2)
            if not b:break
            yield b
    return receive_direct(chunks(),SSD_destination,expected_bytes,expected_sha256,roots)
def execute(*args,**kwargs):raise PermissionError('DISABLED: no new runtime operation/remote dispatcher/volume lease authorized; no captured stdout fallback')
if __name__=='__main__':execute()
