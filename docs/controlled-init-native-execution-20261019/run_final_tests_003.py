import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;CPU=HERE.parent/'cpu-stage'
sys.path.insert(0,str(CPU))
from stage_ops import run,PYTHON
code="import sys,runpy;sys.path.insert(0,"+repr(str(HERE))+");runpy.run_path("+repr(str(HERE/'test_final_composition_v2.py'))+",run_name='__main__')"
raw,result=run('CINATIVEFINALTEST003',[PYTHON,'-I','-S','-B','-c',code],20)
sys.stdout.buffer.write(raw);raise SystemExit(result)
