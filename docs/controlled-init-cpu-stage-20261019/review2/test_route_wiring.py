"""Fresh tiny artificial integration of the revised actual two-file route."""
import io,json,os,sys,types,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from journal_v3 import CAP,receive_direct
from producer_route_v3 import records,produce,transfer_from_existing_pipe
from reader_v4 import inspect
sys.path.insert(0,str(HERE.parent))
from stage_ops import put,sha
FIX=HERE/'route-v3-artificial'

class Route(unittest.TestCase):
    def test_actual_new_route_uses_bounded_reader_and_reduced_target(self):
        self.assertEqual(CAP,26*1024**2)
        root=FIX/'fake-root';root.mkdir();(root/'fake.txt').write_bytes(b'ONLY ARTIFICIAL')
        def fake_hash(path):return os.lstat(path),sha(Path(path).read_bytes())
        api=types.SimpleNamespace(ARTIFICIAL_ONLY=True,hfile=fake_hash,elf=lambda path:None)
        remote=FIX/'remote.jsonl';ssd=FIX/'SSD.jsonl'
        roots=['fake','external','named']
        produce(records({'fake':str(root)},[],[],artificial_helpers=api),remote,roots)
        with remote.open('rb') as stream:
            result=transfer_from_existing_pipe(stream,ssd,remote.stat().st_size,sha(remote.read_bytes()),roots)
        self.assertTrue(result['complete_structure'])
        self.assertEqual(result['maximum_record_allocation_bytes'],65537)
        self.assertFalse(result['root_traversal_or_native_compatibility_attested'])
        self.assertEqual(remote.read_bytes(),ssd.read_bytes())
        self.assertEqual(len(list(FIX.glob('*.jsonl'))),2)

    def test_receiver_refuses_over_reduced_cap_before_target_creation(self):
        path=FIX/'must-not-exist.jsonl'
        with self.assertRaises(ValueError):receive_direct([],path,CAP+1,'0'*64,['fake'])
        self.assertFalse(path.exists())

if __name__=='__main__':
    FIX.mkdir(exist_ok=False)
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Route))
    put('review2/ARTIFICIAL-ROUTE-WIRING-001.json',dict(
        passed=result.wasSuccessful(),tests=result.testsRun,errors=len(result.errors),failures=len(result.failures),
        source_sha256={p.name:sha(p.read_bytes()) for p in HERE.glob('*.py')},
        actual_new_receiver_calls_bounded_reader=True,prospective_full_manifest_cap_bytes=CAP,
        retained_small_evidence_cap_bytes=12*1024**2,
        real_runtime_or_scaler_attempts=0,research_column_values_read=0,
        real_dispatch_volume_or_native_acceptance=False))
    raise SystemExit(0 if result.wasSuccessful() else 1)
