"""One named read-only installed-CLI compatibility check; no quota or jobs."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;CPU=HERE.parent/'cpu-stage'
sys.path[:0]=[str(CPU),str(CPU/'scaler-exec')]
from stage_ops import run
from phase_pipe import ssh
code="""import subprocess,json
p=subprocess.run(['sbatch','--help'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=8)
if p.returncode or len(p.stdout)>131072:raise ValueError('bounded existing sbatch help')
s=p.stdout.decode('utf8')
print(json.dumps(dict(kill_on_invalid_dependency='--kill-on-invalid-dep' in s,hold='--hold' in s,no_requeue='--no-requeue' in s,opaque_dataset_or_model_reads=0,administrative_query=False)))
"""
out,rc=run('CINATIVECLICHECK002',ssh(code,12),20)
if rc:raise RuntimeError('installed CLI read failed; preserve/no retry')
value=json.loads(out)
with (HERE/'SCHEDULER-CLI-002.json').open('x') as file:json.dump(value,file,sort_keys=True)
print(value)
