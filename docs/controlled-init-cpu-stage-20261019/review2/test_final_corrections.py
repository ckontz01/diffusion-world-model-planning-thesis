"""One focused suite against the exact FINAL new acceptance sources.

All files/streams/records are artificial. No actual scaler, runtime inventory,
native process, research data, or designated volume is used.
"""
import ast,hashlib,json,os,sys,types,unittest
from pathlib import Path
from unittest import mock
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import reader_v5 as reader
import journal_v4 as journal
import binding_validator_v2 as binding
import producer_route_v4 as route
sys.path.insert(0,str(HERE.parent))
from stage_ops import put,sha
FIX=HERE/'final-artificial'
ROOTS=['fake']

def save(name,data):
    path=FIX/name
    with path.open('xb') as stream:stream.write(data)
    return path

def member(path):
    return ('member','fake/'+path,dict(root='fake',path=path,bytes=4,mode=420,sha256='1'*64))

def directory(path):
    return ('summary','directory:fake/'+path,dict(root='fake',path=path,mode=493,directory=True))

def alias(path):
    return ('alias','fake/'+path,dict(root='fake',path=path,target='/INERT/NOT/FOLLOWED'))

def raw_journal(rows):
    header=dict(kind='header',seq=0,schema='runtime-journal-v2',expected_roots=ROOTS)
    lines=[(json.dumps(header,separators=(',',':'))+'\n').encode()]
    counts={kind:0 for kind in journal.KINDS}
    for kind,key,data in rows:
        counts[kind]+=1
        text=json.dumps(dict(kind=kind,seq=len(lines),id=key,data=data),separators=(',',':'))
        text=text.replace('"OVERFLOW_LITERAL"','1e999')
        lines.append((text+'\n').encode())
    end=dict(kind='end',seq=len(lines),counts=counts,prefix_sha256=sha(b''.join(lines)),
             status='complete',roots_completed=ROOTS,error=None)
    return b''.join(lines)+(json.dumps(end,separators=(',',':'))+'\n').encode()

def fake_binding():
    expected={task:dict(path='/ARTIFICIAL/'+task+'.h5',sha256=str(i)*64)
              for i,task in enumerate(('cube','pusht','reacher'),1)}
    pins={task:dict(device=1,inode=i,bytes=5,mtime_ns=1,ctime_ns=2,
                   open_mode='read-only',fd_binding_id='FAKE-'+task)
          for i,task in enumerate(expected,1)}
    receipt=dict(evidence_type='immutable_snapshot_content_binding_v1',issued_at=10,valid_until=20,
        datasets=[dict(task=task,**expected[task],immutable_snapshot_id='FAKE-NOT-A-REAL-SNAPSHOT',object_pin=pins[task])
                  for task in expected])
    return receipt,expected,pins

class StoredReadback(unittest.TestCase):
    def test_same_opened_destination_independent_whole_hash(self):
        raw=raw_journal([member('a')]);path=FIX/'normal-copy.jsonl'
        result=journal.receive_direct(iter([raw[:29],raw[29:]]),path,len(raw),sha(raw),ROOTS)
        self.assertEqual(result['stream_sha256'],sha(raw))
        self.assertEqual(result['stored_file_sha256'],sha(path.read_bytes()))
        self.assertEqual(result['stored_file_bytes'],len(raw))
        self.assertTrue(result['same_opened_destination_readback_verified'])
        self.assertTrue(result['stream_and_stored_agree'])

    def test_terminal_whitespace_corruption_reproduced_and_rejected(self):
        raw=raw_journal([member('a')]);path=FIX/'corrupted-copy.jsonl'
        original=reader.inspect_stream
        def injected(stream,roots):
            stream.seek(-1,os.SEEK_END);stream.write(b' \n');stream.flush();os.fsync(stream.fileno())
            return original(stream,roots)
        with mock.patch.object(reader,'inspect_stream',side_effect=injected):
            with self.assertRaisesRegex(ValueError,'stored COMPLETE file'):
                journal.receive_direct([raw],path,len(raw),sha(raw),ROOTS)
        self.assertEqual(path.stat().st_size,len(raw)+1)
        self.assertNotEqual(sha(path.read_bytes()),sha(raw))
        self.assertTrue(reader.inspect(path,ROOTS)['complete_structure'])

    def test_readback_does_not_reopen_unbound_destination(self):
        raw=raw_journal([member('a')]);path=FIX/'no-reopen.jsonl'
        with mock.patch.object(reader,'inspect',side_effect=AssertionError('pathname reopening forbidden')):
            result=journal.receive_direct([raw],path,len(raw),sha(raw),ROOTS)
        self.assertTrue(result['same_opened_destination_readback_verified'])

    def test_ordinary_transfer_exception_syncs_and_retains_prefix(self):
        path=FIX/'transport-partial.jsonl';sync=os.fsync;calls=[]
        def tracked(fd):calls.append(fd);return sync(fd)
        def broken():
            yield b'ARTIFICIAL-PREFIX'
            raise OSError('injected transfer error')
        with mock.patch.object(journal.os,'fsync',side_effect=tracked):
            with self.assertRaises(OSError):journal.receive_direct(broken(),path,99,'0'*64,ROOTS)
        self.assertEqual(path.read_bytes(),b'ARTIFICIAL-PREFIX');self.assertTrue(calls)

class StrictReader(unittest.TestCase):
    def test_bounded_read_before_allocation(self):
        path=HERE/'artificial-fixtures/long-line.jsonl'
        original=os.fdopen;sizes=[]
        class Spy:
            def __init__(self,stream):self.stream=stream
            def __enter__(self):self.stream.__enter__();return self
            def __exit__(self,*args):return self.stream.__exit__(*args)
            def fileno(self):return self.stream.fileno()
            def seek(self,*args):return self.stream.seek(*args)
            def readline(self,n):sizes.append(n);return self.stream.readline(n)
        with mock.patch.object(reader.os,'fdopen',side_effect=lambda *a,**k:Spy(original(*a,**k))):
            with self.assertRaises(ValueError):reader.inspect(path,ROOTS)
        self.assertEqual(sizes,[65537])

    def test_duplicate_json_member_key_rejected(self):
        raw=raw_journal([member('a')]).replace(b'"bytes":4',b'"bytes":999,"bytes":4')
        with self.assertRaises(ValueError):reader.inspect(save('duplicate-key.jsonl',raw),ROOTS)

    def test_nonfinite_exponent_overflow_rejected(self):
        raw=raw_journal([('summary','overflow',{'value':'OVERFLOW_LITERAL'})])
        with self.assertRaises(ValueError):reader.inspect(save('overflow.jsonl',raw),ROOTS)

    def test_impossible_file_ancestor_both_orders_rejected(self):
        for index,rows in enumerate(([member('a'),member('a/b')],[member('a/b'),member('a')])):
            with self.assertRaises(ValueError):reader.inspect(save('file-ancestor'+str(index)+'.jsonl',raw_journal(rows)),ROOTS)

    def test_nontraversed_alias_ancestor_both_orders_rejected(self):
        for index,rows in enumerate(([alias('a'),member('a/b')],[member('a/b'),alias('a')])):
            with self.assertRaises(ValueError):reader.inspect(save('alias-ancestor'+str(index)+'.jsonl',raw_journal(rows)),ROOTS)

    def test_valid_nested_directories_and_files_accepted(self):
        rows=[directory('a'),directory('a/b'),member('a/b/c')]
        self.assertTrue(reader.inspect(save('nested.jsonl',raw_journal(rows)),ROOTS)['complete_structure'])

    def test_missing_end_and_truncation_not_promoted(self):
        raw=raw_journal([member('a')]);lines=raw.splitlines(keepends=True)
        self.assertFalse(reader.inspect(save('missing-end.jsonl',b''.join(lines[:-1])),ROOTS)['complete_structure'])
        with self.assertRaises(ValueError):reader.inspect(save('cut-end.jsonl',raw[:-1]),ROOTS)

class Binding(unittest.TestCase):
    def test_finite_strict_json_synthetic_receipt_stays_synthetic(self):
        receipt,expected,pins=fake_binding();raw=json.dumps(receipt).encode()
        result=binding.validate(raw,sha(raw),expected,pins,15)
        self.assertFalse(result['actual_receipt_authenticated']);self.assertFalse(result['FD_to_reader_bridge_supplied'])
        with self.assertRaises(PermissionError):binding.execute({'all_true':True})

    def test_nonfinite_timestamps_and_duplicate_keys_rejected(self):
        receipt,expected,pins=fake_binding();raw=json.dumps(receipt,separators=(',',':')).encode()
        variants=[raw.replace(b'"valid_until":20',b'"valid_until":1e999'),
                  raw.replace(b'"issued_at":10',b'"issued_at":NaN'),
                  raw.replace(b'"valid_until":20',b'"valid_until":20,"valid_until":20')]
        for value in variants:
            with self.assertRaises(ValueError):binding.validate(value,sha(value),expected,pins,15)
        for now in (float('inf'),float('nan'),True):
            with self.assertRaises(ValueError):binding.validate(raw,sha(raw),expected,pins,now)

class ProducerComposition(unittest.TestCase):
    def actual_acceptor(self):
        path=HERE/'hardened-v5-scaler_stage.py';tree=ast.parse(path.read_text())
        main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
        self.assertEqual(len([n for n in ast.walk(main) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='_accept_full_column']),1)
        fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='_accept_full_column')
        env=dict(__file__=str(path),hashlib=hashlib)
        exec(compile(ast.Module(body=[fn],type_ignores=[]),'<exact-final-pure-acceptance-callsite>','exec'),env)
        return env['_accept_full_column']

    def producer(self):
        return dict(input_dtype='<f8',input_shape=[3,2],feature_order=[0,1],with_mean=True,with_std=True,copy=True,
            n_features_in_=2,valid_rows=2,dropped_nan_rows=1,n_samples_seen_={'ARTIFICIAL':2},
            mean_={'ARTIFICIAL':1},var_={'ARTIFICIAL':2},scale_={'ARTIFICIAL':3},
            raw_selected_column_sha256='a'*64,valid_mask_sha256='b'*64,valid_order_sha256='c'*64,probes={'ARTIFICIAL':4})

    def independent(self,count=2,features=2,dropped=1):
        # Separately constructed protocol record, not a deepcopy of producer.
        record={}
        record.update(n_samples_seen_={'ARTIFICIAL':count},n_features_in_=features,
                      valid_rows=2,dropped_nan_rows=dropped,input_dtype='<f8',
                      input_shape=[3,2],feature_order=[0,1],with_mean=True,with_std=True,copy=True)
        for key,value in [('mean_',1),('var_',2),('scale_',3)]:record[key]={'ARTIFICIAL':value}
        record.update(raw_selected_column_sha256='a'*64,valid_mask_sha256='b'*64,
                      valid_order_sha256='c'*64,probes={'ARTIFICIAL':4})
        return record

    def test_separate_records_pass_exact_actual_callsite(self):
        result=self.actual_acceptor()(self.producer(),self.independent())
        self.assertTrue(result['full_fit_state_comparison_called'])
        self.assertFalse(result['actual_fresh_process_execution_attested'])

    def test_sample_feature_drop_mismatches_fail_through_actual_callsite(self):
        for other in (self.independent(count=9),self.independent(features=3),self.independent(dropped=0)):
            with self.assertRaises(ValueError):self.actual_acceptor()(self.producer(),other)

    def test_measurement_names_are_parent_scoped_and_child_unavailable(self):
        tree=ast.parse((HERE/'hardened-v5-scaler_stage.py').read_text())
        fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='_terminal_metrics')
        env=dict(time=types.SimpleNamespace(monotonic=lambda:40.,process_time=lambda:9.),START=10.,
                 resource=types.SimpleNamespace(RUSAGE_SELF=0,getrusage=lambda _:types.SimpleNamespace(ru_maxrss=8765)))
        exec(compile(ast.Module(body=[fn],type_ignores=[]),'<pure-parent-measurement>','exec'),env)
        result=env['_terminal_metrics']()
        self.assertNotIn('CPU_seconds',result);self.assertNotIn('peak_RSS_KiB',result)
        self.assertEqual(result['measurement_scope'],'producer_process_only_not_whole_operation')
        self.assertIn('UNAVAILABLE',result['independent_child_measurements'])

    def test_production_entries_still_unconditionally_disabled(self):
        for name in ('hardened-v5-scaler_stage.py','independent_scaler_v2.py'):
            tree=ast.parse((HERE/name).read_text());self.assertIsInstance(tree.body[1],ast.Raise)
            with self.assertRaises(PermissionError):exec(compile(tree,name,'exec'),{'__name__':'__main__'})

class FinalRoute(unittest.TestCase):
    def test_final_producer_to_receiver_to_reader_two_file_integration(self):
        root=FIX/'tiny-root';root.mkdir();(root/'file').write_bytes(b'FAKE')
        api=types.SimpleNamespace(ARTIFICIAL_ONLY=True,hfile=lambda p:(os.lstat(p),sha(Path(p).read_bytes())),elf=lambda p:None)
        remote=FIX/'route-remote.jsonl';ssd=FIX/'route-SSD.jsonl';roots=['fake','external','named']
        route.produce(route.records({'fake':str(root)},[],[],artificial_helpers=api),remote,roots)
        with remote.open('rb') as stream:
            result=route.transfer_from_existing_pipe(stream,ssd,remote.stat().st_size,sha(remote.read_bytes()),roots)
        self.assertTrue(result['stream_and_stored_agree']);self.assertEqual(remote.read_bytes(),ssd.read_bytes())

if __name__=='__main__':
    FIX.mkdir(exist_ok=False)
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__]))
    names=['strict_json.py','reader_v5.py','journal_v4.py','producer_route_v4.py','binding_validator_v2.py',
           'hardened-v5-scaler_stage.py','scaler_pipeline_v2.py','independent_scaler_v2.py','test_final_corrections.py']
    put('review2/ARTIFICIAL-FINAL-ACCEPTANCE-001.json',dict(
        passed=result.wasSuccessful(),tests=result.testsRun,errors=len(result.errors),failures=len(result.failures),
        exact_final_source_hashes={name:sha((HERE/name).read_bytes()) for name in names},
        actual_runtime_or_scaler_retry=False,research_data_values_read=0,
        separately_constructed_protocol_records_not_numeric_fit=True,
        exact_native_sample_count_dtype_still_requires_pinned_runtime_test=True,
        external_Pro_probe_zip_not_locally_downloaded=True,
        real_runtime_content_FD_dispatch_or_volume_acceptance=False))
    raise SystemExit(0 if result.wasSuccessful() else 1)
