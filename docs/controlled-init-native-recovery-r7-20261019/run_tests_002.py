"""Correct only the synthetic Windows canonical-path fixture; retain test001."""
import copy,hashlib,json,os,sys,time,types,unittest
from pathlib import Path
from unittest.mock import patch
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'native-recovery-r6'),str(HERE.parent/'native-execution')]
import test_metadata_resume as original
import runtime_evidence as evidence
import runtime_gate
class CorrectedFixture(original.Metadata):
 def test_complete_runtime_membership_still_required(self):
  value=original.proof();request=dict(runtime_binding=dict(manifest_sha256='a'*64));key=os.path.realpath(value['actual_bound_members'][0]['path']);expected={key:dict(bytes=1,sha256='b'*64)}
  with patch.object(runtime_gate,'_original',types.SimpleNamespace(supplement_allowed=lambda *args:False)):
   evidence.authenticate(value,request,expected,'/fixed',time.monotonic()+5)
   bad=copy.deepcopy(value);bad['actual_bound_members'][0]['sha256']='c'*64
   with self.assertRaises(ValueError):evidence.authenticate(bad,request,expected,'/fixed',time.monotonic()+5)
   with self.assertRaises(ValueError):evidence.authenticate(value,request,{},'/fixed',time.monotonic()+5)
result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(CorrectedFixture))
value=dict(tests=result.testsRun,passed=result.wasSuccessful(),actual_neural_simulation_dataset_scheduler_calls=0,fixture_correction='Synthetic expected path canonicalized on Windows; production authentication unchanged',Windows_no_follow_fixture_not_native_syscall_proof=True,sources={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in HERE.glob('*.py')})
with (HERE/'ARTIFICIAL-METADATA-RESUMPTION-002.json').open('x') as file:json.dump(value,file,sort_keys=True)
raise SystemExit(0 if result.wasSuccessful() and result.testsRun==7 else 1)
