"""Exclusive finite focused native-record artificial test caller."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'cpu-stage'))
from stage_ops import run,PYTHON,ledger
from wm_diag0.windows_limits import limits
limits()
print(ledger())
boot='import sys,runpy;sys.path.insert(0,'+repr(str(HERE))+');runpy.run_module("test_native_records",run_name="__main__")'
out,rc=run('CINATIVERECORDTEST001',[PYTHON,'-I','-B','-c',boot],30)
sys.stdout.buffer.write(out)
raise SystemExit(rc)
