"""New exclusive focused fixture after diagnosed unlaunched path-composition fix."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;CPU=HERE.parent/'cpu-stage'
sys.path.insert(0,str(CPU))
from stage_ops import run,PYTHON
code="import sys,runpy;sys.path.insert(0,"+repr(str(HERE))+");p="+repr(str(HERE/'test_final_composition.py'))+";raw=open(p,encoding='utf8').read();raw=raw.replace('ARTIFICIAL-FINAL-COMPOSITION-001.json','ARTIFICIAL-FINAL-COMPOSITION-002.json');exec(compile(raw,p,'exec'),{'__name__':'__main__','__file__':p})"
raw,result=run('CINATIVEFINALTEST002',[PYTHON,'-I','-S','-B','-c',code],20)
sys.stdout.buffer.write(raw);raise SystemExit(result)
