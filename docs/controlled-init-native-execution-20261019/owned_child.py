"""Fixed-source owned child primitive, not an authorization or dispatcher.

Always closes the owned group, including descendants after leader exit. Uses
bounded queue/logs and no capture-unbounded subprocess convenience API.
"""
import os,queue,resource,signal,subprocess,threading,time

def configure(memory,cpus):
    if os.name!='posix' or type(memory) is not int or not 64*1024**2<=memory<=8*1024**3:
        raise ValueError('POSIX fixed process address-space suballocation')
    if len(cpus)!=4 or len(set(cpus))!=4 or not set(cpus)<=os.sched_getaffinity(0):
        raise ValueError('SAME four allowed CPU IDs')
    os.sched_setaffinity(0,set(cpus))
    resource.setrlimit(resource.RLIMIT_AS,(memory,memory))
    resource.setrlimit(resource.RLIMIT_FSIZE,(1024**2,1024**2))
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))

def stop_owned(proc):
    if proc is None:return None
    try:os.killpg(proc.pid,signal.SIGKILL)
    except ProcessLookupError:pass
    if proc.poll() is None:proc.wait(timeout=2)
    until=time.monotonic()+1
    while True:
        living=[]
        for name in os.listdir('/proc'):
            if not name.isdigit():continue
            try:
                with open('/proc/'+name+'/stat') as f:text=f.read().rsplit(') ',1)[1].split()
                if int(text[2])==proc.pid and text[0] not in ('Z','X'):living.append(int(name))
            except (OSError,ValueError,IndexError):continue
        if not living:return dict(kill_requested=True,leader_reaped=True,owned_group_live_members_absent_at_readback=True)
        if time.monotonic()>=until:raise RuntimeError('owned process group live-member cleanup unresolved')
        time.sleep(.02)

def child(argv,payload,deadline,cleanup_deadline,logpath,pass_fds=(),log_cap=4096,env=None,abort=None):
    if type(log_cap) is not int or not 0<log_cap<=65536:raise ValueError('native-stage metadata log subcap')
    if not deadline+2.2<=cleanup_deadline or time.monotonic()>=deadline:
        raise ValueError('child work and owned cleanup INSIDE phase')
    if not isinstance(argv,list) or not all(type(v) is str and '\0' not in v for v in argv):
        raise ValueError('fixed source argv')
    if type(payload) is not bytes or len(payload)>1024**2:raise ValueError('bounded control stdin')
    q=queue.Queue(2);stop=threading.Event();proc=None;thread=None;out=bytearray()
    def put(item):
        while not stop.is_set():
            try:q.put(item,timeout=.05);return
            except queue.Full:pass
    def pump():
        try:
            while not stop.is_set():
                b=proc.stdout.read(8192)
                if not b:put(None);return
                put(b)
        except BaseException as e:put(e)
    before=resource.getrusage(resource.RUSAGE_CHILDREN);start=time.monotonic()
    with open(logpath,'xb') as log:
        try:
            proc=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,start_new_session=True,pass_fds=pass_fds,env=env)
            thread=threading.Thread(target=pump,daemon=True);thread.start()
            # Control input is small and the fixed child reads it before work.
            proc.stdin.write(payload);proc.stdin.close()
            while True:
                if abort is not None:abort() # Raise through finally: owned group cleanup, never kill parent first.
                if time.monotonic()>=deadline:raise TimeoutError('owned child phase work deadline')
                try:b=q.get(timeout=.05)
                except queue.Empty:continue
                if b is None:break
                if not isinstance(b,bytes):raise OSError('owned pipe: '+repr(b))
                if len(out)+len(b)>log_cap:
                    prefix=b[:max(0,log_cap-len(out))];log.write(prefix);log.flush();os.fsync(log.fileno())
                    import hashlib
                    raise ValueError('metadata log capped; complete received chunk SHA256='+hashlib.sha256(b).hexdigest())
                log.write(b);log.flush();out.extend(b)
            code=proc.wait(timeout=max(.001,deadline-time.monotonic()))
            if code:raise RuntimeError('fixed child nonzero '+str(code)+'; no retry')
            log.flush();os.fsync(log.fileno())
        finally:
            stop.set()
            if proc is not None:
                stop_owned(proc)
                if proc.stdout:proc.stdout.close()
            if thread is not None:thread.join(.1)
            if time.monotonic()>=cleanup_deadline:raise TimeoutError('owned cleanup phase deadline')
    after=resource.getrusage(resource.RUSAGE_CHILDREN)
    return bytes(out),dict(elapsed_seconds=time.monotonic()-start,
        reaped_child_CPU_seconds=(after.ru_utime+after.ru_stime)-(before.ru_utime+before.ru_stime),
        child_peak_RSS_KiB=after.ru_maxrss,peak_scope='RUSAGE_CHILDREN maximum, not summed tree RSS',
        log_bytes=len(out),owned_group_closed=True)
