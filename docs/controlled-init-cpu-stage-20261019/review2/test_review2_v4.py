"""Same focused fixtures on the corrected new reader; old failure retained."""
import sys
import unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import reader_v4
import test_review2 as fixtures
sys.path.insert(0,str(HERE.parent))
from stage_ops import put,sha

if __name__=='__main__':
    fixtures.reader=reader_v4
    fixtures.FIX=HERE/'artificial-fixtures-v4'
    fixtures.FIX.mkdir(exist_ok=False)
    suite=unittest.defaultTestLoader.loadTestsFromModule(fixtures)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    put('review2/ARTIFICIAL-REVIEW2-002.json',dict(
        passed=result.wasSuccessful(),tests=result.testsRun,
        errors=len(result.errors),failures=len(result.failures),
        reader_source='reader_v4.py',
        source_sha256={p.name:sha(p.read_bytes()) for p in HERE.glob('*.py')},
        retained_prior_failure='ARTIFICIAL-REVIEW2-001.json',
        diagnosis='Windows path lstat ctime differs from CRT fstat ctime; all five fields retained/checked within each interface, shared dev/inode/size/mtime checked across them',
        real_runtime_or_scaler_attempts=0,research_column_values_read=0,
        actual_fresh_process_coefficient_reproduction=False,
        synthetic_state_not_numeric_fit=True))
    raise SystemExit(0 if result.wasSuccessful() else 1)
