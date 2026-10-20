"""Exact opened-object content verification with Lustre data-version guards.

NOT an immutable snapshot/lease. Equality checks follow Lustre's documented
before/after data-management protocol; unsupported or changed versions STOP.
Only ONE whole-file hash is performed. HDF5 later uses inherited FDs.
"""
import fcntl,hashlib,os,platform,stat,struct,time
LL_IOC_DATA_VERSION=(2<<30)|(16<<16)|(ord('f')<<8)|218
LL_DV_RD_FLUSH=1

def need(condition,text):
    if not condition:raise ValueError(text)

def pin(value):
    return dict(device=value.st_dev,inode=value.st_ino,bytes=value.st_size,
                mtime_ns=value.st_mtime_ns,ctime_ns=value.st_ctime_ns)

def data_version(fd):
    need(platform.machine()=='x86_64' and struct.calcsize('=QII')==16,'reviewed x86_64 Lustre ioctl ABI')
    request=bytearray(struct.pack('=QII',0,0,LL_DV_RD_FLUSH))
    fcntl.ioctl(fd,LL_IOC_DATA_VERSION,request,True)
    version,layout,flags=struct.unpack('=QII',request)
    need(version>0,'initialized nonzero Lustre data version required; no stat-only fallback')
    return dict(data_version=version,layout_version=layout,flush_flag=LL_DV_RD_FLUSH)

class Guard:
    def __init__(self,task,reference,fd=None,verified=None,version_reader=data_version):
        self.task=task;self.reference=reference;self.version_reader=version_reader;self.owned=fd is None
        self.fd=os.open(reference['path'],os.O_RDONLY|os.O_NOFOLLOW) if fd is None else fd
        need(fcntl.fcntl(self.fd,fcntl.F_GETFL)&os.O_ACCMODE==os.O_RDONLY,'read-only descriptor')
        before=os.fstat(self.fd)
        need(stat.S_ISREG(before.st_mode) and before.st_size==reference['bytes'],'exact ordinary dataset size')
        need(pin(os.lstat(reference['path']))==pin(before),'exact path-to-opened-object binding')
        self.base_pin=pin(before);self.base_version=version_reader(self.fd);self.checks=0
        need(pin(os.fstat(self.fd))==self.base_pin,'dataset changed during initial version flush')
        self.verified=verified;self.column_reads=set();self.hash_started=False;self.hash_bytes=0
        if verified is not None:
            need(type(verified.get('whole_file_read_passes')) is int and verified['whole_file_read_passes']==1 and type(verified.get('bytes')) is int and verified['bytes']==reference['bytes'] and verified.get('measured_sha256')==reference['sha256'],'complete measured whole-file proof, no boolean/cast substitute')
            need(verified['task']==task and verified['path']==reference['path'] and verified['expected_sha256']==reference['sha256'], 'external exact verified association')
            need(verified['opened_object']==self.base_pin and verified['data_version']==self.base_version,'inherited SAME verified object/version')
        self.check()
    def check(self):
        need(pin(os.fstat(self.fd))==self.base_pin and pin(os.lstat(self.reference['path']))==self.base_pin,'opened dataset/path mutated')
        need(self.version_reader(self.fd)==self.base_version,'Lustre data/layout version changed; stop, no retry')
        need(pin(os.fstat(self.fd))==self.base_pin,'metadata changed during version query')
        self.checks+=1
    def verify_once(self,deadline):
        need(self.verified is None and not self.hash_started,'no second whole-file pass, including a failed start')
        self.hash_started=True
        self.check();os.lseek(self.fd,0,os.SEEK_SET);h=hashlib.sha256();count=0
        while count<self.reference['bytes']:
            need(time.monotonic()<deadline,'whole-file phase deadline')
            chunk=os.read(self.fd,min(4*1024**2,self.reference['bytes']-count))
            need(bool(chunk),'short dataset hash read');h.update(chunk);count+=len(chunk);self.hash_bytes=count
        need(not os.read(self.fd,1),'dataset grew during hash')
        self.check();digest=h.hexdigest()
        need(digest==self.reference['sha256'],'historical whole-file SHA mismatch; never replace dataset or retry')
        self.verified=dict(task=self.task,path=self.reference['path'],bytes=count,expected_sha256=self.reference['sha256'],
            measured_sha256=digest,opened_object=self.base_pin,data_version=self.base_version,whole_file_read_passes=1,
            protocol='LUSTRE_DATA_VERSION_EQUALITY_WITH_RD_FLUSH_NOT_IMMUTABLE_SNAPSHOT',
            immutable_snapshot_claim=False,raw_disk_copies=0)
        return self.verified
    def read_column(self,column,spec):
        need(self.verified is not None,'current whole-file identity before ANY column access')
        need(column not in self.column_reads,'one column pass per fixed role, no automatic reread')
        self.column_reads.add(column) # A started/failed read also counts; never retry.
        self.check()
        import h5py
        with os.fdopen(os.dup(self.fd),'rb') as stream:
            stream.seek(0)
            with h5py.File(stream,'r',driver='fileobj',rdcc_nbytes=0) as handle:
                need(isinstance(handle.get(column,getlink=True),h5py.HardLink),'no soft/external dataset links')
                dataset=handle[column]
                need(not dataset.is_virtual and not dataset.external,'no virtual/external column payloads')
                need(list(dataset.shape)==spec['shape'] and dataset.dtype.str==spec['dtype'] and list(dataset.chunks)==spec['chunks'] and dataset.compression==spec['compression'],'exact selected column header/dtype/chunk binding')
                result=dataset[:]
        self.check();return result
    def close(self):
        if self.owned:os.close(self.fd)
