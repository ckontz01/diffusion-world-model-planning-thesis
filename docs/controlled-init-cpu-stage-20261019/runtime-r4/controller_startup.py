"""Own-process startup compatibility, fixed512MiB AS, prepared failure channel."""
import json,os,re,resource
CAP=512*1024**2
FAILED=b'CONTROLLER_STOP_MEMORYERROR_NO_RETRY_NO_LIMIT_RELAXATION\n'
OVER=b'CONTROLLER_STARTUP_OVER_LIMIT_ZERO_CHILDREN_NO_RETRY\n'

def own_status():
    fd=os.open('/proc/self/status',os.O_RDONLY)
    try:raw=os.read(fd,16385)
    finally:os.close(fd)
    if len(raw)>16384:raise ValueError('bounded own-process status')
    result={}
    for name in ('VmSize','VmPeak','VmRSS'):
        found=re.findall(rb'^'+name.encode()+rb':\s*([0-9]+) kB$',raw,re.M)
        if len(found)!=1:raise ValueError('required own '+name+' unavailable')
        result[name+'_bytes']=int(found[0])*1024
    return result

class Prepared:
    def __init__(self,ops,read=own_status):
        os.mkdir(ops)
        self.fd=os.open(ops+'/CONTROLLER-STARTUP.jsonl',os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        self.failure=FAILED;self.over=OVER
        try:
            self.before=read();self.before['prior_RLIMIT_AS']=list(resource.getrlimit(resource.RLIMIT_AS))
            self.before.update(limit_bytes=CAP,stdlib_no_site_controller=True,not_a_physical_RAM_certificate=True)
            self.encoded=(json.dumps(self.before,sort_keys=True)+'\n').encode()
            os.write(self.fd,self.encoded);os.fsync(self.fd)
            os.write(2,b'CONTROLLER_STARTUP '+self.encoded)
            if self.before['VmSize_bytes']>=CAP:
                os.write(self.fd,self.over);os.fsync(self.fd);os.write(2,self.over)
                raise ValueError('controller already at/over fixed512MiB AS; ZERO children launched')
            # No arbitrary headroom attestation: the complete frozen artificial
            # bootstrap/child path is tested separately; actual client fit is
            # a feasibility condition inside the one operation.
            resource.setrlimit(resource.RLIMIT_AS,(CAP,CAP))
        except BaseException:
            self.close();raise
    def allocation_failure(self):
        # Bytes and descriptor were prepared before lowering the hard limit.
        try:os.write(self.fd,self.failure);os.fsync(self.fd)
        finally:os.write(2,self.failure)
    def close(self):
        if self.fd is not None:os.close(self.fd);self.fd=None
