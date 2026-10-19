"""Fixed producer and independent role. No policy/model/simulator code.

Only a trusted frozen controller supplies the exact approved five-column spec
and already-verified inherited descriptors. No pathname reopen for HDF5 values.
"""
import hashlib,json,math,os,resource,signal,socket,sys,time

def send(s,value):
    raw=(json.dumps(value,sort_keys=True,allow_nan=False)+'\n').encode()
    if len(raw)>1024**2:raise ValueError('one MiB coefficient/control record')
    s.sendall(raw)

def receive(s):
    out=bytearray()
    while not out.endswith(b'\n'):
        b=s.recv(4096)
        if not b:raise EOFError('fixed role phase controller closed')
        out.extend(b)
        if len(out)>1024**2:raise ValueError('one MiB role permission')
    return json.loads(out)

def producer_fit(raw):
    import numpy as np
    from sklearn.preprocessing import StandardScaler
    from fit_protocol import input_state,identity
    valid,state=input_state(raw);scaler=StandardScaler().fit(valid,sample_weight=None)
    dim=raw.shape[1]
    probe=np.array([[-2.+i/8 for i in range(dim)],[0.]*dim,[2.-i/8 for i in range(dim)]],dtype=raw.dtype)
    transformed=scaler.transform(probe.copy());inverse=scaler.inverse_transform(transformed.copy())
    return dict(state,mean_=identity(scaler.mean_),var_=identity(scaler.var_),scale_=identity(scaler.scale_),
        n_samples_seen_=identity(scaler.n_samples_seen_),n_features_in_=int(scaler.n_features_in_),
        probes=dict(input=identity(probe),transform=identity(transformed),inverse=identity(inverse)))

def precheck(spec):
    # The exact pinned runtime/algorithm representation must work BEFORE data.
    import sys,hashlib
    prefix=spec['runtime_prefix']+'/lib/python3.11/site-packages/'
    for relative,key in (('sklearn/preprocessing/_data.py','StandardScaler_source_sha256'),('sklearn/utils/extmath.py','incremental_mean_var_source_sha256')):
        with open(prefix+relative,'rb') as file:digest=hashlib.sha256(file.read()).hexdigest()
        if digest!=spec['implementation'][key]:raise ValueError('pinned source BEFORE numerical import')
    import numpy as np,sklearn,sys
    from fit_protocol import compare
    from independent_math import fit
    if not(np.__version__==spec['implementation']['current_retained_freeze_numpy']
        and sklearn.__version__==spec['implementation']['current_retained_freeze_sklearn']
        and sys.version_info[:3]==(3,11,10) and sys.byteorder=='little'):
        raise ValueError('actual pinned numerical runtime/version/endianness')
    for dtype in ('<f4','<f8'):
        raw=np.array([[1.,2.,3.],[2.,2.,4.],[float('nan'),8.,0.],[4.,2.,9.]],dtype=dtype)
        compare(producer_fit(raw),fit(raw)) # Never repair a count/dtype mismatch.
    import sklearn.preprocessing._data as data,sklearn.utils.extmath as extmath
    for module,key in ((data,'StandardScaler_source_sha256'),(extmath,'incremental_mean_var_source_sha256')):
        with open(module.__file__,'rb') as f:digest=hashlib.sha256(f.read()).hexdigest()
        if digest!=spec['implementation'][key]:raise ValueError('actual pinned scaler source changed')
    return dict(Python=sys.version,numpy=np.__version__,sklearn=sklearn.__version__,
        artificial_dtype_NaN_constant_count_coefficient_probe_parity=True)

def main(role,control_fd,CPUs,memory,FDs):
    from finite_process import configure
    configure(memory,CPUs) # Before numpy/sklearn/h5py imports and any values.
    resource.setrlimit(resource.RLIMIT_FSIZE,(65536,65536))
    if any(k in sys.modules for k in ('numpy','sklearn','h5py','torch')):raise ValueError('fresh role imported numerical/model code before resource gate')
    s=socket.socket(fileno=control_fd);start=time.monotonic()
    send(s,dict(ready=role,pid=os.getpid(),AS_limit=resource.getrlimit(resource.RLIMIT_AS)[1],
        CPU_affinity=sorted(os.sched_getaffinity(0)),numerical_modules_loaded=False))
    request=receive(s)
    if request.get('phase')!='PRECHECK' or request.get('role')!=role:raise PermissionError('fixed numerical-only precheck permission')
    content_deadline=request['content_deadline'];spec=request['spec'];binding=request['runtime_binding']
    deadline=min(content_deadline,time.monotonic()+120)
    signal.alarm(max(1,math.ceil(deadline-time.monotonic())))
    prefix=request['spec']['runtime_prefix']
    if prefix!='/lustreFS/data/superworld/ckontzias/thesis/envs/hi-lewm-artifact-py311-cu121-swm006':raise ValueError('fixed reviewed numerical runtime')
    sys.path.insert(0,prefix+'/lib/python3.11/site-packages')
    # The authenticated original isolated runtime records this second existing
    # site directory after the venv directory. No .pth code or installation.
    sys.path.append('/opt/conda/lib/python3.11/site-packages')
    from content_bridge import Guard
    from fit_protocol import compare
    numerical=precheck(request['spec']) if role=='producer' else {'sklearn_imported':False}
    if role=='independent':
        if 'sklearn' in sys.modules:raise ValueError('fresh independent process must not import producer/sklearn')
        import numpy as np
        if np.__version__!=request['spec']['implementation']['current_retained_freeze_numpy'] or sys.version_info[:3]!=(3,11,10):raise ValueError('independent exact pinned Python/numpy')
        from independent_math import fit as fit
    else:fit=producer_fit
    import h5py
    from runtime_bind import verify as bind_runtime
    initial_binding=bind_runtime(binding,deadline)
    send(s,dict(event='RUNTIME_PRECHECK_COMPLETE',role=role,binding_commitment=initial_binding['bound_members_commitment']))
    # No dataset read occurs during this wait. Both fresh roles remain alive.
    s.settimeout(max(.01,content_deadline+30-time.monotonic()))
    signal.alarm(max(1,math.ceil(content_deadline+30-time.monotonic())))
    request=receive(s)
    if request.get('phase')!='SCALER002' or request.get('role')!=role or request['spec']!=spec or request['runtime_binding']!=binding:
        raise PermissionError('one exact actual scaler phase permission after content verification')
    deadline=request['deadline'];s.settimeout(max(.01,deadline-time.monotonic()))
    if time.monotonic()>=deadline:raise TimeoutError('role permission expired before columns')
    signal.alarm(max(1,math.ceil(deadline-time.monotonic())))
    numerical['actual_runtime_binding']=bind_runtime(binding,deadline)
    numerical['pre_hash_runtime_binding_commitment']=initial_binding['bound_members_commitment']
    guards={}
    for task,reference in request['datasets'].items():
        guards[task]=Guard(task,reference,fd=FDs[task],verified=request['verified'][task])
    results={};exposure=[]
    for column in request['spec']['exact_columns']:
        if time.monotonic()>=deadline:raise TimeoutError('scaler fixed role deadline')
        task=column['task'];name=column['column'];key=task+'/'+name
        # A failed/started read counts; guards never reread a started column.
        exposure.append(dict(task=task,column=name,logical_bytes_upper_bound=column['logical_bytes'],read_started=True,read_completed=False))
        send(s,dict(event='COLUMN_READ_START',role=role,column=key,logical_bytes=column['logical_bytes']))
        raw=guards[task].read_column(name,column)
        exposure[-1]['read_completed']=True;exposure[-1]['materialized_logical_bytes']=int(raw.nbytes)
        send(s,dict(event='COLUMN_READ_COMPLETE',role=role,column=key,materialized_logical_bytes=int(raw.nbytes)))
        result=fit(raw);del raw
        results[key]=result
    for guard in guards.values():guard.check()
    if role=='independent' and 'sklearn' in sys.modules:raise ValueError('independent implementation contaminated')
    send(s,dict(status='PROVISIONAL_COEFFICIENTS_NOT_ACCEPTED',role=role,coefficients=results,
        exact_exposure=exposure,raw_column_disk_copies=0,protected_nonselected_partition_rows_exposed=True,
        implementation='pinned native StandardScaler full-batch' if role=='producer' else 'independent source-order NumPy full-batch, fresh exec, no sklearn',
        runtime=numerical,CPU_seconds=time.process_time(),peak_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        measurement_scope='this role process only',elapsed_seconds=time.monotonic()-start,
        continuity_checks={k:g.checks for k,g in guards.items()}))
    s.close()
    signal.alarm(0)
