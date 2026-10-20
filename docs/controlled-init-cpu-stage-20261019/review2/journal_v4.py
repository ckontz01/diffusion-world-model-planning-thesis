"""Incremental metadata stream, ALL record types charged. No runtime traversal.
26MiB * TWO full files +12MiB ALL retained controls/overhead =64MiB.
Source controller and independent input authentication remain external gates.
"""
import hashlib,json,os
from pathlib import Path
CAP=26*1024**2;TRAILER_RESERVE=8192;ROW_CAP=65536
KINDS={'member','alias','dependency','gap','summary'}
class Refused(ValueError):pass
class Journal:
    def __init__(self,path,roots,cap=CAP):
        if type(cap) is not int or not TRAILER_RESERVE+100<cap<=CAP:raise Refused('manifest capacity')
        if not roots or len(set(roots))!=len(roots) or any(type(r) is not str for r in roots):raise Refused('unique expected root labels')
        self.path=Path(path);self.f=self.path.open('xb');self.cap=cap;self.bytes=0;self.seq=0;self.counts={k:0 for k in KINDS};self.keys=set();self.hash=hashlib.sha256();self.roots=list(roots);self.closed=False
        self._line({'kind':'header','seq':0,'schema':'runtime-journal-v2','expected_roots':roots},False);self.checkpoint()
    def _line(self,row,trailer):
        b=(json.dumps(row,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n').encode()
        bound=self.cap if trailer else self.cap-TRAILER_RESERVE
        if len(b)>ROW_CAP or self.bytes+len(b)>bound:raise Refused('pre-write ALL-record byte guard; retain incomplete prefix')
        n=self.f.write(b)
        if n!=len(b):raise OSError('short write; retain partial')
        if not trailer:self.hash.update(b)
        self.bytes+=n;self.seq+=1
        # Every completed record is durable. Future native timing is NOT proved.
        self.checkpoint()
    def checkpoint(self):self.f.flush();os.fsync(self.f.fileno())
    def append(self,kind,identity,data):
        if self.closed or kind not in KINDS or type(identity) is not str or not identity:raise Refused('record identity/type/closed state')
        key=(kind,identity)
        if key in self.keys:raise Refused('duplicate record identity')
        self._line({'kind':kind,'seq':self.seq,'id':identity,'data':data},False)
        self.keys.add(key);self.counts[kind]+=1
    def _end(self,status,completed,error=None):
        if self.closed:raise Refused('already closed')
        row={'kind':'end','seq':self.seq,'status':status,'counts':self.counts,'prefix_sha256':self.hash.hexdigest(),'roots_completed':list(completed),'error':str(error)[:1000] if error is not None else None}
        self._line(row,True);self.f.close();self.closed=True
        return {'path':str(self.path),'bytes':self.bytes,'status':status,'complete_structure_only':status=='complete','native_compatibility_attested':False}
    def complete(self,roots_completed):
        if list(roots_completed)!=self.roots:raise Refused('incomplete/reordered traversal roots')
        return self._end('complete',roots_completed)
    def abort(self,error):return self._end('incomplete',[],error)
def receive_direct(chunks,target,expected_bytes,expected_sha256,expected_roots):
    """Stream and independently read back the SAME opened destination object.
    No host staging, third full copy, or pathname-only readback binding.
    Ordinary exceptions flush/sync the retained prefix where possible. This is
    not a promise of persistence after arbitrary process/storage failure.
    Destination-volume/parent-path authorization remains the trusted caller's job.
    """
    import re
    from reader_v5 import inspect_stream,ordinary,same_open_object,pin
    if type(expected_bytes) is not int or not 0<expected_bytes<=CAP:
        raise Refused('receiver finite bytes')
    if type(expected_sha256) is not str or re.fullmatch('[0-9a-f]{64}',expected_sha256) is None:
        raise Refused('authenticated expected complete digest')
    target=Path(target)
    flags=os.O_RDWR|os.O_CREAT|os.O_EXCL|getattr(os,'O_BINARY',0)|getattr(os,'O_NOFOLLOW',0)
    fd=os.open(target,flags,0o600)
    incoming=hashlib.sha256();count=0
    with os.fdopen(fd,'w+b') as stream:
        created=os.fstat(stream.fileno());ordinary(created)
        def bound_path():
            current=os.lstat(target);ordinary(current)
            opened=os.fstat(stream.fileno());ordinary(opened)
            if (opened.st_dev,opened.st_ino)!=(created.st_dev,created.st_ino):
                raise Refused('destination opened object changed')
            same_open_object(current,opened)
            return opened
        try:
            bound_path()
            for chunk in chunks:
                if type(chunk) is not bytes or len(chunk)>1024**2 or count+len(chunk)>expected_bytes:
                    raise Refused('receiver cap; retain exclusive partial')
                if stream.write(chunk)!=len(chunk):
                    raise OSError('short receiver write; retain partial')
                incoming.update(chunk);count+=len(chunk)
            stream.flush();os.fsync(stream.fileno())
            written=bound_path()
            if count!=expected_bytes or incoming.hexdigest()!=expected_sha256:
                raise Refused('incoming stream mismatch; retain partial')
            result=inspect_stream(stream,expected_roots)
            if not result['complete_structure']:
                raise Refused('independent reader rejects incomplete stream')
            if result['bytes']!=expected_bytes or result['whole_sha256']!=expected_sha256:
                raise Refused('stored COMPLETE file size/digest mismatch, including end record')
            after=bound_path()
            if pin(after)!=pin(written):
                raise Refused('stored destination changed during readback')
            return dict(result,stream_sha256=incoming.hexdigest(),
                stream_bytes=count,stored_file_sha256=result['whole_sha256'],
                stored_file_bytes=result['bytes'],stream_and_stored_agree=True,
                same_opened_destination_readback_verified=True,
                two_full_copy_route_only=True)
        except BaseException:
            try:
                stream.flush();os.fsync(stream.fileno())
            except OSError:
                pass
            raise
