"""Resolve only the default-quota qualifier in the named successful response."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;CPU=HERE.parent/'cpu-stage'
sys.path[:0]=[str(CPU),str(CPU/'scaler-exec')]
from stage_ops import run
from phase_pipe import ssh
if __name__=='__main__':
 code="""import subprocess,json
p='/lustreFS/data/superworld/ckontzias/thesis'
r=subprocess.run(['lfs','quota','-U',p],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=12)
if len(r.stdout)+len(r.stderr)>16384:raise ValueError('bounded exact default quota')
print(json.dumps(dict(argv=['lfs','quota','-U',p],returncode=r.returncode,stdout=r.stdout.decode(),stderr=r.stderr.decode())))
"""
 raw,rc=run('CINATIVEDEFAULTQUOTA001',ssh(code,17),25)
 if rc:raise RuntimeError('exact default quota transport failure; no retry')
 with (HERE/'DEFAULT-QUOTA-001.json').open('xb') as f:f.write(raw)
 print(raw.decode())
