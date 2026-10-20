"""DISABLED source-only wiring correction, NOT a complete production binding.
Counts/metadata are compared through the frozen helper and child code is fixed.
Real same-object input bridge, complete owned-child/resource accounting, current
runtime/content authentication and replacement disposition are STILL MISSING.
Do not remove the initial unconditional refusal and call this executable ready.
"""
raise PermissionError('DISABLED: no trusted current-content/FD-to-reader validator or replacement scaler operation; flags cannot enable this source')
import base64, hashlib, json, os, resource, signal, stat, subprocess, sys, time
START = time.monotonic()
signal.alarm(3000)
os.sched_setaffinity(0, sorted(os.sched_getaffinity(0))[:4])
resource.setrlimit(resource.RLIMIT_AS, (8 * 1024 ** 3, 8 * 1024 ** 3))
os.environ['CUDA_VISIBLE_DEVICES'] = ''

def main():
    req = json.load(sys.stdin)
    spec = req['spec']
    chain = req['identity_chain']
    metadata = []
    failures = []
    for r in chain['records']:
        expected = r['accepted_dataset_identity']
        path = expected['dataset']
        s = os.lstat(path)
        if not stat.S_ISREG(s.st_mode):
            raise ValueError('ordinary exact file required')
        observed = {'path': path, 'bytes': s.st_size, 'device': s.st_dev, 'inode': s.st_ino, 'mtime_ns': s.st_mtime_ns, 'ctime_ns': s.st_ctime_ns, 'mode': s.st_mode, 'uid': s.st_uid, 'gid': s.st_gid}
        metadata.append({'task': r['task'], 'historical_sha256': expected['dataset_sha256'], 'historical_file_identity': expected['dataset_file_identity'], 'current_metadata': observed, 'current_content_hash_measured': False})
        if not r['current_immutable_content_binding_authenticated']:
            failures.append({'task': r['task'], 'missing': 'accepted current immutable/content identity receipt tied to the historical digest; stat/mtime are insufficient'})
    base = {'CPU_affinity': sorted(os.sched_getaffinity(0)), 'RAM_limit': resource.getrlimit(resource.RLIMIT_AS)[0], 'GPU': 0, 'dataset_metadata': metadata, 'elapsed_seconds': time.monotonic() - START, 'producer_process_CPU_seconds': time.process_time(), 'producer_process_peak_RSS_KiB': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    if failures:
        out = dict(base, status='STOPPED_BEFORE_COLUMN_ACCESS_IDENTITY_BLOCKED', failures=failures, column_read_passes=0, column_payload_bytes_read=0, nonselected_protected_column_rows_read=0, coefficients=None, repeat_check='NOT_RUN_IDENTITY_GATE', interpretation='No coefficients computed; neither historical recovery nor RECONSTRUCTED_PREPROCESSING is claimed', no_unapproved_whole_dataset_scan=True, no_retry=True)
        out.update(_terminal_metrics())
        print(json.dumps(out, sort_keys=True))
        return
    if not (chain['accepted_current_identity_bindings'] and len(chain['accepted_current_identity_bindings']) == 3):
        raise ValueError('source-bound identity/boundary rejected')
    if not req['runtime_static_binding_passed']:
        raise ValueError('exact runtime source/binary inventory gate')
    import numpy as np, h5py, sklearn
    from sklearn.preprocessing import StandardScaler
    from pathlib import Path
    if not (np.__version__ == '2.2.6' and sklearn.__version__ == '1.9.0'):
        raise ValueError('source-bound identity/boundary rejected')
    if not hashlib.sha256(Path(sklearn.__file__).parent.joinpath('preprocessing/_data.py').read_bytes()).hexdigest() == spec['implementation']['StandardScaler_source_sha256']:
        raise ValueError('source-bound identity/boundary rejected')
    if not hashlib.sha256(Path(sklearn.__file__).parent.joinpath('utils/extmath.py').read_bytes()).hexdigest() == spec['implementation']['incremental_mean_var_source_sha256']:
        raise ValueError('source-bound identity/boundary rejected')
    records = []

    def identity(a):
        a = np.asarray(a)
        return {'dtype': a.dtype.str, 'shape': list(a.shape), 'values': a.tolist(), 'raw_sha256': hashlib.sha256(a.tobytes(order='C')).hexdigest()}
    for r in spec['exact_columns']:
        with h5py.File(r['path'], 'r', rdcc_nbytes=0) as h:
            d = h[r['column']]
            if not (list(d.shape) == r['shape'] and d.dtype.str == r['dtype']):
                raise ValueError('source-bound identity/boundary rejected')
            raw = d[:]
        raw_hash = hashlib.sha256(raw.tobytes(order='C')).hexdigest()
        mask = ~np.isnan(raw).any(axis=1)
        x = raw[mask]
        if not (x.dtype == raw.dtype and np.isfinite(x).all() and (len(x) > 0)):
            raise ValueError('source-bound identity/boundary rejected')
        scaler = StandardScaler().fit(x)
        probes = np.array([[-2.0 + i / 8 for i in range(x.shape[1])], [0.0] * x.shape[1], [2.0 - i / 8 for i in range(x.shape[1])]], dtype=raw.dtype)
        transformed = scaler.transform(probes.copy())
        inverse = scaler.inverse_transform(transformed.copy())
        out = dict(task=r['task'], path=r['path'], column=r['column'], input_dtype=raw.dtype.str, input_shape=list(raw.shape), feature_order=list(range(raw.shape[1])), mean_=identity(scaler.mean_), var_=identity(scaler.var_), scale_=identity(scaler.scale_), n_samples_seen_=identity(scaler.n_samples_seen_), n_features_in_=int(scaler.n_features_in_), valid_rows=int(mask.sum()), dropped_nan_rows=int((~mask).sum()), raw_selected_column_sha256=raw_hash, valid_mask_sha256=hashlib.sha256(mask.tobytes()).hexdigest(), valid_order_sha256=hashlib.sha256(np.flatnonzero(mask).astype('<u8').tobytes()).hexdigest(), probes={'input': identity(probes), 'transform': identity(transformed), 'inverse': identity(inverse)}, with_mean=True, with_std=True, copy=True)
        child_path = Path(__file__).resolve().parent / 'independent_scaler_v2.py'
        if hashlib.sha256(child_path.read_bytes()).hexdigest() != 'f9dfc9503ba6481a87f91d3efa97557facb849d35d14fd738f1df934d715f819':
            raise ValueError('fixed independent child source identity; no request-supplied code')
        child = subprocess.run([sys.executable, '-B', str(child_path)], input=json.dumps(r).encode(), stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=max(1, int(2950 - (time.monotonic() - START))))
        if not child.returncode == 0:
            raise ValueError(child.stderr[-2000:])
        other = json.loads(child.stdout)
        _accept_full_column(out, other)
        out['independent_fresh_process_repeat'] = 'BITWISE_IDENTICAL'
        records.append(out)
        del raw, x, mask
    result = dict(base, status='NORMALIZATION_COMPLETE', classification='RECONSTRUCTED_PREPROCESSING', coefficients=records, read_passes_per_column=2, logical_column_payload_bytes_read_max=387740544, raw_column_disk_copies=0, protected_exposure='all rows of ONLY the five authorized columns, including nonselected/protected partition membership; no images/rewards/outcomes/other columns', historical_coefficient_identity_authenticated=False, no_neural_fit_or_policy_or_simulation=True, elapsed_seconds=time.monotonic() - START)
    result.update(_terminal_metrics())
    b = (json.dumps(result, sort_keys=True, allow_nan=False) + '\n').encode()
    if not len(b) <= 1048576:
        raise ValueError('source-bound identity/boundary rejected')
    sys.stdout.buffer.write(b)

def _accept_full_column(producer, independent):
    import importlib.util
    from pathlib import Path
    path = Path(__file__).resolve().parent / 'scaler_pipeline_v2.py'
    if hashlib.sha256(path.read_bytes()).hexdigest() != '1f67cf6c793b07ce933cd55ab72e863c1c4043fb36c9dba649cdfc52f80ab1ed':
        raise ValueError('fixed full-state acceptance source identity')
    spec = importlib.util.spec_from_file_location('_fixed_pipeline_compare', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.accept_column(producer, independent)

def _terminal_metrics():
    return {'elapsed_seconds': time.monotonic() - START, 'producer_process_CPU_seconds': time.process_time(), 'producer_process_peak_RSS_KiB': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, 'sampled_at_terminal_boundary': True, 'measurement_scope': 'producer_process_only_not_whole_operation', 'independent_child_measurements': 'UNAVAILABLE_IN_SELF_FIELDS'}

def _guarded_main():
    try:
        main()
    except BaseException as e:
        print(json.dumps(dict(status='SCALER_FAILURE', error=repr(e), **_terminal_metrics()), sort_keys=True))
        raise
if __name__ == '__main__':
    _guarded_main()
