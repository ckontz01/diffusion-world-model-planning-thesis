"""Diagnostic only. Run the unmodified P1R1 solvers for every P20 binary disagreement on each GPU model."""
from pathlib import Path
import numpy as np
import sys, os, json,torch
from p1r1.runtime import Runner
from p1r1 import cohort
root=Path(__file__).resolve().parents[1]
slot=int(sys.argv[1])
seed=6101+slot
torch.set_num_threads(4)
torch.backends.cudnn.benchmark=False
torch.backends.cudnn.deterministic=True
torch.backends.cuda.matmul.allow_tf32=False
torch.use_deterministic_algorithms(True)
gpu=torch.cuda.get_device_name()
device='A5000' if 'A5000' in gpu else 'Ada'
assert device=='A5000' or '6000 Ada' in gpu
path=root/'diagnostic'/device
path.mkdir(parents=True,exist_ok=True)
arms=['vp_k300','plain_cem']
records=json.loads((Path(__file__).with_name('differences.json')).read_text())
runner=Runner('pusht',seed,arms)
rows={r['eval_index']:r for r in cohort.read('gpp','pusht')}
print('original solver',gpu,seed,flush=True)
with (path/f'{seed}.jsonl').open('x') as out:
    for s,i,name in records:
        if s!=seed:continue
        a=runner.run(name,rows[i],'gpp',goal_source='dataset',outline='dataset')
        a.update(gpu=gpu,job=os.getenv('SLURM_JOB_ID'))
        print(json.dumps(a),file=out,flush=True)
runner.close()
