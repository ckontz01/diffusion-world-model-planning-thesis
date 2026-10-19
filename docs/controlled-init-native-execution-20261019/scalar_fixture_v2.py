"""Interface fixture only; actual pinned sklearn probes run inside native job."""
import hashlib,json,sys,types,unittest
from pathlib import Path
import check_latest_bindings as tests
ROOT=Path(__file__).resolve().parent
class ArtificialScaler:
 def transform(self,value):return (value-self.mean_)/self.scale_
 def inverse_transform(self,value):return value*self.scale_+self.mean_
 # Intentionally NO fit/partial_fit method or experimental data.
sys.modules['sklearn']=types.ModuleType('sklearn')
sys.modules['sklearn.preprocessing']=types.SimpleNamespace(StandardScaler=ArtificialScaler)
result=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite([tests.Focused('test_native_scaler_restores_scalar_dtype_without_fit')]))
value=dict(status='ARTIFICIAL_INTERFACE_TEST_PASSED_NATIVE_SKLEARN_PROBES_STILL_REQUIRED' if result.wasSuccessful() else 'FAILED',
 prior_3_passes='CINATIVELATESTTEST001',corrected_fixture_tests=result.testsRun,
 fixture='Windows has no sklearn; fixed tiny scaler interface substitutes only in this test process',
 native_GPU_dataset_fit_calls=0,native_models_sha256=hashlib.sha256((ROOT/'native_models.py').read_bytes()).hexdigest())
with (ROOT/'ARTIFICIAL-LATEST-BINDINGS-002.json').open('x') as file:json.dump(value,file,sort_keys=True)
raise SystemExit(0 if result.wasSuccessful() else 1)
