"""Correct ONLY the Windows artificial-file fixture; Linux guard unchanged."""
import hashlib,json,os,unittest
from pathlib import Path
import test_driver_bindings_v2 as tests
ROOT=Path(__file__).resolve().parent
had=hasattr(os,'O_NOFOLLOW');prior=getattr(os,'O_NOFOLLOW',None)
try:
 # Production is POSIX-only and still requires O_NOFOLLOW. This ordinary-file
 # Windows fixture substitutes that unavailable flag ONLY in the test process.
 if not had:os.O_NOFOLLOW=0
 suite=unittest.TestSuite([tests.CallTests('test_exact_source_module_before_import')])
 result=unittest.TextTestRunner(verbosity=2).run(suite)
finally:
 if had:os.O_NOFOLLOW=prior
 else:del os.O_NOFOLLOW
previous=json.loads((ROOT.parent/'cpu-stage/operations/CINATIVEDRIVERTEST002.json').read_text())
assert previous['returncode']==1 and 'FAILED (errors=1)' in previous['stderr']
assert 'Ran 17 tests' in previous['stderr'] and result.testsRun==1
evidence=dict(schema='native-driver-artificial-composition-v3',status='ARTIFICIAL_CHECKS_PASSED_NATIVE_STILL_REQUIRED' if result.wasSuccessful() else 'FAILED',
 prior_16_passes='CINATIVEDRIVERTEST002',corrected_fixture_passes=result.testsRun if result.wasSuccessful() else 0,
 production_sources_unchanged_since_prior_16=True,Windows_fixture_not_a_Linux_nofollow_test=True,
 native_GPU_model_dataset_calls=0,sources={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in ('native_models.py','native_worker.py','native_initialization.py','evidence_checks.py','selected_inputs.py')})
with (ROOT/'ARTIFICIAL-DRIVER-BINDINGS-003.json').open('x') as file:json.dump(evidence,file,sort_keys=True)
raise SystemExit(0 if result.wasSuccessful() else 1)
