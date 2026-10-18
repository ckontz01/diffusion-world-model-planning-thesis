"""One approved CPU operation. Identity gate precedes ANY HDF5/package import.
No scan of other columns/whole dataset, fallback, automatic retry or raw file copy.
"""
import base64,hashlib,json,os,resource,signal,stat,subprocess,sys,time
START=time.monotonic();signal.alarm(3000)
os.sched_setaffinity(0,sorted(os.sched_getaffinity(0))[:4]);resource.setrlimit(resource.RLIMIT_AS,(8*1024**3,8*1024**3));os.environ['CUDA_VISIBLE_DEVICES']=''
def main():
    req=json.load(sys.stdin);spec=req['spec'];chain=req['identity_chain'];metadata=[];failures=[]
    for r in chain['records']:
        expected=r['accepted_dataset_identity'];path=expected['dataset']
        s=os.lstat(path)
        assert stat.S_ISREG(s.st_mode),'ordinary exact file required'
        observed={'path':path,'bytes':s.st_size,'device':s.st_dev,'inode':s.st_ino,'mtime_ns':s.st_mtime_ns,'ctime_ns':s.st_ctime_ns,'mode':s.st_mode,'uid':s.st_uid,'gid':s.st_gid}
        # STAT ONLY. Do not open HDF5 or hash bytes to manufacture a binding.
        metadata.append({'task':r['task'],'historical_sha256':expected['dataset_sha256'],'historical_file_identity':expected['dataset_file_identity'],'current_metadata':observed,'current_content_hash_measured':False})
        if not r['current_immutable_content_binding_authenticated']:failures.append({'task':r['task'],'missing':'accepted current immutable/content identity receipt tied to the historical digest; stat/mtime are insufficient'})
    base={'CPU_affinity':sorted(os.sched_getaffinity(0)),'RAM_limit':resource.getrlimit(resource.RLIMIT_AS)[0],'GPU':0,'dataset_metadata':metadata,'elapsed_seconds':time.monotonic()-START,'CPU_seconds':time.process_time(),'peak_RSS_KiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    if failures:
        out=dict(base,status='STOPPED_BEFORE_COLUMN_ACCESS_IDENTITY_BLOCKED',failures=failures,column_read_passes=0,column_payload_bytes_read=0,nonselected_protected_column_rows_read=0,coefficients=None,repeat_check='NOT_RUN_IDENTITY_GATE',interpretation='No coefficients computed; neither historical recovery nor RECONSTRUCTED_PREPROCESSING is claimed',no_unapproved_whole_dataset_scan=True,no_retry=True)
        print(json.dumps(out,sort_keys=True));return
    # This path requires a reviewed accepted chain, not just self-declared flags.
    assert chain['accepted_current_identity_bindings'] and len(chain['accepted_current_identity_bindings'])==3
    assert req['runtime_static_binding_passed'],'exact runtime source/binary inventory gate'
    import numpy as np,h5py,sklearn
    from sklearn.preprocessing import StandardScaler
    from pathlib import Path
    assert np.__version__=='2.2.6' and sklearn.__version__=='1.9.0'
    assert hashlib.sha256(Path(sklearn.__file__).parent.joinpath('preprocessing/_data.py').read_bytes()).hexdigest()==spec['implementation']['StandardScaler_source_sha256']
    assert hashlib.sha256(Path(sklearn.__file__).parent.joinpath('utils/extmath.py').read_bytes()).hexdigest()==spec['implementation']['incremental_mean_var_source_sha256']
    records=[]
    def identity(a):
        a=np.asarray(a);return {'dtype':a.dtype.str,'shape':list(a.shape),'values':a.tolist(),'raw_sha256':hashlib.sha256(a.tobytes(order='C')).hexdigest()}
    for r in spec['exact_columns']:
        with h5py.File(r['path'],'r',rdcc_nbytes=0) as h:
            d=h[r['column']];assert list(d.shape)==r['shape'] and d.dtype.str==r['dtype'];raw=d[:]
        raw_hash=hashlib.sha256(raw.tobytes(order='C')).hexdigest();mask=~np.isnan(raw).any(axis=1);x=raw[mask]
        assert x.dtype==raw.dtype and np.isfinite(x).all() and len(x)>0
        scaler=StandardScaler().fit(x)
        probes=np.array([[-2.+i/8 for i in range(x.shape[1])],[0.]*x.shape[1],[2.-i/8 for i in range(x.shape[1])]],dtype=raw.dtype)
        transformed=scaler.transform(probes.copy());inverse=scaler.inverse_transform(transformed.copy())
        out=dict(task=r['task'],path=r['path'],column=r['column'],input_dtype=raw.dtype.str,input_shape=list(raw.shape),feature_order=list(range(raw.shape[1])),mean_=identity(scaler.mean_),var_=identity(scaler.var_),scale_=identity(scaler.scale_),n_samples_seen_=identity(scaler.n_samples_seen_),n_features_in_=int(scaler.n_features_in_),valid_rows=int(mask.sum()),dropped_nan_rows=int((~mask).sum()),raw_selected_column_sha256=raw_hash,valid_mask_sha256=hashlib.sha256(mask.tobytes()).hexdigest(),valid_order_sha256=hashlib.sha256(np.flatnonzero(mask).astype('<u8').tobytes()).hexdigest(),probes={'input':identity(probes),'transform':identity(transformed),'inverse':identity(inverse)},with_mean=True,with_std=True,copy=True)
        childcode=base64.b64decode(req['independent_source_b64']).decode()
        child=subprocess.run([sys.executable,'-B','-c',childcode],input=json.dumps(r).encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=max(1,int(2950-(time.monotonic()-START))))
        assert child.returncode==0,child.stderr[-2000:]
        other=json.loads(child.stdout)
        for field in ('mean_','var_','scale_','valid_rows','raw_selected_column_sha256','valid_mask_sha256','valid_order_sha256','probes'):assert other[field]==out[field],('independent exact reproduction mismatch',r['task'],r['column'],field)
        out['independent_fresh_process_repeat']='BITWISE_IDENTICAL';records.append(out)
        del raw,x,mask
    result=dict(base,status='NORMALIZATION_COMPLETE',classification='RECONSTRUCTED_PREPROCESSING',coefficients=records,read_passes_per_column=2,logical_column_payload_bytes_read_max=387740544,raw_column_disk_copies=0,protected_exposure='all rows of ONLY the five authorized columns, including nonselected/protected partition membership; no images/rewards/outcomes/other columns',historical_coefficient_identity_authenticated=False,no_neural_fit_or_policy_or_simulation=True,elapsed_seconds=time.monotonic()-START)
    b=(json.dumps(result,sort_keys=True,allow_nan=False)+'\n').encode();assert len(b)<=1048576;sys.stdout.buffer.write(b)
if __name__=='__main__':main()
