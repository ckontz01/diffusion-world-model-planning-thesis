"""Rebuild the paired studies, diagnostics, additional experiments and GPU ledger offline."""
import sys
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import pandas as pd
import numpy as np
root=Path(__file__).resolve().parent
data=root/'data'
def run(program,*args):
    print('  '+program, flush=True)
    subprocess.run([sys.executable,'-B','-X','utf8',str(root/program),*map(str,args)],cwd=root,stdout=subprocess.DEVNULL,check=True)
def compare(a,b):
    lhs=pd.read_csv(a)
    rhs=pd.read_csv(b)
    pd.testing.assert_frame_equal(lhs,rhs,check_dtype=False,rtol=0.0,atol=1e-8)
    print(f'{Path(b).name}: {len(lhs)} rows reproduced')
if __name__=='__main__':
    if not __debug__: raise RuntimeError('Run without -O')
    for f in (root/'data.sha256').read_text(encoding="utf-8").splitlines():
        h,filename=f.split('  ',1)
        if hashlib.sha256((data/filename).read_bytes()).hexdigest()!=h:raise RuntimeError('Input changed: '+filename)
    print('Input checksums match.')
    with TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        for tag,source in (('screen','screen'),('intervene','intervene'),('direct','pooled')):
            run(tag+'.py',data/(source+'.csv'),tmp/tag)
        compare(tmp/'screen/primary.csv',data/'screenCI.csv')
        compare(tmp/'intervene/primary.csv',data/'axCI.csv')
        compare(tmp/'intervene/paired.csv',data/'axpairs.csv')
        compare(tmp/'direct/paired.csv',data/'dfpairs.csv')
    run('extra.py')
    compare(root/'exploratory_paired.csv',data/'explore.csv')
    # One row per DINO-WM episode, goal, and method. Reuse 50 starts across the two goals.
    q=pd.read_csv(data/'dino.csv')
    assert len(q)==600 and not q.duplicated(['index','goal','arm']).any()
    assert (q.parity_exact==q.decisions).all() and (q.max_abs_error==0).all()
    boot=np.random.default_rng(20261224).integers(50,size=(50000,50))
    tests=pd.read_csv(data/'dinopairs.csv')
    for row in tests.itertuples():
        t=q if row.goal=='paired_goals' else q[q.goal==row.goal]
        y=t.pivot(index=['manifest_offset','goal'],columns='arm',values='success'+str(row.horizon))
        delta=y[row.arm]-y.plain
        assert (len(delta),sum(delta>0),sum(delta<0),sum(delta==0))==(row.trials,row.gained,row.lost,row.tied)
        d=delta.groupby(level=0).sum().to_numpy()
        point=d.sum()*100/len(delta)
        lo,hi=np.percentile(d[boot].sum(axis=1),[2.5,97.5])*100/len(delta)
        np.testing.assert_allclose([point,lo,hi],[row.difference_pp,row.lower_pp,row.upper_pp],atol=1e-8)
    print('DINO-WM: all 30 paired contrasts reproduced.')
    q=pd.read_csv(data/'offline.csv')
    for task,arm,scope,metric,target in [('all','RDX','pool','rollout_rmse',.198),('all','ACID','pool','rollout_rmse',.067),('all','RDX','plain_top30','rollout_rmse',.106),('all','ACID','plain_top30','rollout_rmse',.073),('reacher','ACID','pool','raw_action_rms',.893)]:
        row=q.query('task==@task & method==@arm & metric==@metric & scope==@scope')
        assert round(row.mean_rho.item(),3)==target
    with np.load(data/'fixedpools.npz',allow_pickle=False) as pools, np.load(data/'ranks.npz',allow_pickle=False) as vec:
        for i,task in enumerate(('cube','pusht','reacher')):
            np.testing.assert_array_equal(pools['cost'][i],vec[task+'_goal'])
            np.testing.assert_array_equal(pools['matched'][i],vec[task+'_rdx_true'])
    run('ranks.py')
    print('Recomputed 80 Spearman means and their intervals from the archived candidate arrays.')
    run('build.py')
    run('sensitivity.py')
    run('timing.py')
    run('noise.py')
    print('Seed and tuning checks, first-solve timings and randomized score comparisons reproduced.')
    run('extensions26.py')
    run('dino_diagnostics.py')
    print('DINO-WM validation and elite-set checks passed.')
    for line in (root/'ledger'/'inputs.sha256').read_text(encoding="utf-8").splitlines():
        h, filename=line.split('  ',1)
        if hashlib.sha256((root/'ledger'/filename).read_bytes()).hexdigest()!=h:raise RuntimeError('Ledger changed: '+filename)
    run('ledger/ledger.py')
    print('GPU accounting verified, including 6,366 new evaluation trials.')
    print('Follow-ups reproduced. Direct sweep and 56 paired estimates, randomized scores and 70, DINO-WM and 120, plus three adjusted intervals.')
    run('verify_factor26.py')
    print('Cube factorial: 9,900 executed trials and 1,800 references verified. Regenerated the paired estimates, equivalence, weight checks and intervals.')
    run('verify_inputs26.py')
    run('accounting.py',data/'inputs26/slurm-9000917.psv')
    run('inputs26/cohort/select_push.py')
    print('Verified the 18,000 follow-up trials, paired effects, cohort and allocation ledger.')
    run('goal_differences.py')
    run('input_effects.py')
    run('input_figure.py')
    print('Regenerated the figures and table rows in the output directory.')
    run('verify_transfer27.py')
    run('transfer_tables.py')
    print('Verified the 27 December comparisons and regenerated both table bodies.')
    run('verify_follow27.py')
    run('follow_tables.py')
    print('Reconstructed the 231-window Cube-Diagonal comparison, PushT weight selection, estimates, ledger and table rows.')
    run('verify_anygoal28.py')
    print('Reproduced both Antigoal and StackT weight comparisons and checked 3,600 new trials.')
    run('anygoal_tables.py')
