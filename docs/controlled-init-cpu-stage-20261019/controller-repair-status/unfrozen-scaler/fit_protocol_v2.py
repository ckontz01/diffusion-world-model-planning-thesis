"""Fixed output identities and independent exact comparison; no acquisition."""
import hashlib,json

FIELDS=('mean_','var_','scale_','n_samples_seen_','n_features_in_','valid_rows','dropped_nan_rows',
        'input_dtype','input_shape','feature_order','with_mean','with_std','copy',
        'raw_selected_column_sha256','valid_mask_sha256','valid_order_sha256','probes')

def identity(value):
    import numpy as np
    value=np.asarray(value)
    return dict(dtype=value.dtype.str,shape=list(value.shape),values=value.tolist(),raw_sha256=hashlib.sha256(value.tobytes(order='C')).hexdigest())

def input_state(raw):
    import numpy as np
    if raw.ndim!=2 or raw.dtype.str not in ('<f4','<f8'):raise ValueError('original two-dimensional column dtype')
    mask=~np.isnan(raw).any(axis=1);valid=raw[mask]
    if not len(valid) or not np.isfinite(valid).all():raise ValueError('empty valid rows or Inf; do not silently drop Inf')
    state=dict(input_dtype=raw.dtype.str,input_shape=list(raw.shape),feature_order=list(range(raw.shape[1])),
        valid_rows=int(len(valid)),dropped_nan_rows=int((~mask).sum()),n_features_in_=int(raw.shape[1]),
        with_mean=True,with_std=True,copy=True,raw_selected_column_sha256=hashlib.sha256(raw.tobytes(order='C')).hexdigest(),
        valid_mask_sha256=hashlib.sha256(mask.tobytes()).hexdigest(),
        valid_order_sha256=hashlib.sha256(np.flatnonzero(mask).astype('<u8').tobytes()).hexdigest())
    return valid,state

def compare(producer,independent):
    for value in (producer,independent):
        if type(value) is not dict or set(value)!=set(FIELDS):raise ValueError('exact complete fit-state schema')
        for key in ('valid_rows','dropped_nan_rows','n_features_in_'):
            if type(value[key]) is not int or value[key]<0:raise ValueError('nonboolean exact fit count')
        for key in ('with_mean','with_std','copy'):
            if type(value[key]) is not bool:raise ValueError('strict fit flag')
    for field in FIELDS:
        if json.dumps(producer[field],sort_keys=True,allow_nan=False,separators=(',',':'))!=json.dumps(independent[field],sort_keys=True,allow_nan=False,separators=(',',':')):
            raise ValueError('typed exact independent fit-state mismatch: '+field)
    return True

