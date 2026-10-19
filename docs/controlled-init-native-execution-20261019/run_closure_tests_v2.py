"""Windows-only import fixture for a mocked POSIX selected-row guard."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'cpu-stage'))
from stage_ops import run,PYTHON
from wm_diag0.windows_limits import limits
limits()
boot='import sys,runpy,types;sys.modules["fcntl"]=types.ModuleType("fcntl");sys.path.insert(0,'+repr(str(HERE))+');runpy.run_module("test_closure_and_dispatch",run_name="__main__")'
out,rc=run('CINATIVECLOSURETEST002',[PYTHON,'-I','-B','-c',boot],30)
sys.stdout.buffer.write(out)
raise SystemExit(rc)
