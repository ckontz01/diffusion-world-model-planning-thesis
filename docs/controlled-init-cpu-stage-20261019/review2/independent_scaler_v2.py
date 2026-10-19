"""Independent fresh-process reproduction, not importing the producer or sklearn.
Numerical order mirrors the SOURCE-BOUND unweighted full-batch corrected two-pass
algorithm. This is not a replacement production fit or neural training.
"""
raise PermissionError('DISABLED source-only independent child: real same-object reader bridge and replacement disposition absent')
import hashlib,json,sys
def moments(x):
    import numpy as np
    if not (x.dtype in (np.dtype('<f4'),np.dtype('<f8')) and x.ndim==2):raise ValueError('original dtype/shape')
    if not (np.isfinite(x).all() and len(x)>0):raise ValueError('finite nonempty rows')
    n=np.full(x.shape[1],len(x),dtype=np.float64)
    total=np.sum(x,axis=0,dtype=np.float64)
    mean=total/n
    temp=x-mean
    correction=np.sum(temp,axis=0,dtype=np.float64)
    temp**=2
    unnormalized=np.sum(temp,axis=0,dtype=np.float64)
    unnormalized-=correction**2/n
    var=unnormalized/n
    eps=np.finfo(np.float64).eps
    constant=var<=n*eps*var+(n*mean*eps)**2
    scale=np.sqrt(var);scale[constant]=1.
    return mean,var,scale
def identity(a):
    import numpy as np
    a=np.asarray(a);return {'dtype':a.dtype.str,'shape':list(a.shape),'values':a.tolist(),'raw_sha256':hashlib.sha256(a.tobytes(order='C')).hexdigest()}
def probes(mean,scale,dtype):
    import numpy as np
    dim=len(mean);x=np.array([[-2.+i/8 for i in range(dim)],[0.]*dim,[2.-i/8 for i in range(dim)]],dtype=dtype)
    # Separate explicit arithmetic implements dense transform/inverse order.
    transformed=x.copy();transformed-=mean.astype(x.dtype);transformed/=scale.astype(x.dtype)
    inverse=transformed.copy();inverse*=scale.astype(x.dtype);inverse+=mean.astype(x.dtype)
    return {'input':identity(x),'transform':identity(transformed),'inverse':identity(inverse)}
def main():
    import numpy as np,h5py
    r=json.load(sys.stdin)
    with h5py.File(r['path'],'r',rdcc_nbytes=0) as h:
        d=h[r['column']]
        if not (list(d.shape)==r['shape'] and d.dtype.str==r['dtype']):raise ValueError('pinned selected column header')
        x=d[:]
    raw=hashlib.sha256(x.tobytes(order='C')).hexdigest();mask=~np.isnan(x).any(axis=1);valid=x[mask]
    mean,var,scale=moments(valid)
    out={'mean_':identity(mean),'var_':identity(var),'scale_':identity(scale),'input_dtype':x.dtype.str,'input_shape':list(x.shape),'feature_order':list(range(x.shape[1])),'with_mean':True,'with_std':True,'copy':True,'n_samples_seen_':identity(np.asarray(float(mask.sum()),dtype='<f8')),'n_features_in_':int(x.shape[1]),'dropped_nan_rows':int((~mask).sum()),'valid_rows':int(mask.sum()),'raw_selected_column_sha256':raw,'valid_mask_sha256':hashlib.sha256(mask.tobytes()).hexdigest(),'valid_order_sha256':hashlib.sha256(np.flatnonzero(mask).astype('<u8').tobytes()).hexdigest(),'probes':probes(mean,scale,r['dtype']),'implementation':'independent source-order NumPy corrected-two-pass, fresh process; NO producer/sklearn import'}
    print(json.dumps(out,sort_keys=True,allow_nan=False))
if __name__=='__main__':main()
