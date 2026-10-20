import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;CPU=HERE.parent/'cpu-stage'
sys.path.insert(0,str(CPU))
from stage_ops import run,PYTHON
raw,code=run('CINATIVEFINALTEST001',[PYTHON,'-I','-S','-B','-c',"import sys,runpy;sys.path.insert(0,"+repr(str(HERE))+");runpy.run_path("+repr(str(HERE/'test_final_composition.py'))+",run_name='__main__')"],20)
sys.stdout.buffer.write(raw);raise SystemExit(code)
