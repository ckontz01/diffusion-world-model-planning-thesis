"""Independent technical check using the exact previously executed Le-WM search loop.
The input to its cost interface is passed to the unmodified DINO-WM get_cost.
This separate run contributes no primary outcomes.
"""
import importlib.util
import platform
from evaluate import GOALS, ARMS, ROOT, PLAN, digest, save, now
from p1r1.runtime import Runner
from p1r1 import cohort, spec
import time, json, os, sys, hashlib
import torch

source = ROOT/'code'/'reference_loop.py'
assert hashlib.sha256(source.read_bytes()).hexdigest() == '639c07e7fcde24cc9b640ff79c1f1c5af34ae850d46055c4e2f5812e4de1eab5'
loader = importlib.util.spec_from_file_location('reference_loop', source)
budget = importlib.util.module_from_spec(loader)
loader.loader.exec_module(budget)


class Cost:
    def __init__(self, wm):
        self.wm = wm
        self.compared = 0
        self.detailed = False
        self.trace = []

    def inputs(self, info):
        self.trace.append([])

    def evaluate(self, info, a, audit):
        expanded = {k: v.unsqueeze(1).expand(1,300,*v.shape[1:]) for k,v in info.items() if torch.is_tensor(v)}
        values = self.wm.get_cost(expanded, a)
        assert torch.isfinite(values).all()
        self.trace[-1].append([digest(a), digest(values)])
        self.compared += 300
        return values


def run(slot):
    t0 = time.perf_counter()
    torch.set_num_threads(4)
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.use_deterministic_algorithms(True)
    cell, cohort_name, source = GOALS[slot]
    runner = budget.BudgetRunner('pusht',6101,['vp_k300'],world_model='dino')
    runner.arm_specs['vp_cem'] = spec.arm_spec('vp_cem')
    for arm in ARMS[1:]:
        runner.arm_specs[arm] = dict(family='velocity',K=300,refine_steps=30)
    runner.cache = Cost(runner.wm)
    row = sorted(cohort.read(cohort_name,'pusht'),key=lambda x:x['eval_index'])[0]
    out = ROOT/'parity'/str(slot)
    out.mkdir(exist_ok=True, parents=True)
    job = os.getenv('SLURM_JOB_ID')
    for arm in ARMS:
        runner.cache.trace.clear()
        with torch.inference_mode():
            result = runner.run(arm,row,cohort_name,goal_source=source,outline='dataset')
        assert result['eval_index'] == 0
        result.update(cell=cell,banks=runner.cache.trace,plan=PLAN,gpu=torch.cuda.get_device_name(0),
                      host=platform.node(),job=job)
        save(out/(arm+'.json'),result)
        print(now(),cell,arm,'evaluated',len(runner.cache.trace[0]),flush=True)
    runner.close()
    save(out/'complete.json',dict(job=job,seconds=time.perf_counter()-t0,checked=runner.cache.compared,
                                  max_allocated=torch.cuda.max_memory_allocated(),completed=now()))


if __name__ == '__main__':
    run(int(sys.argv[1]))
