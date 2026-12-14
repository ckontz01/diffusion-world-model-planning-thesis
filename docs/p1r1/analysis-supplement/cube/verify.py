"""Verify the analysis package using Python and NumPy, without GPU access."""
from pathlib import Path
import hashlib, json, os, sys, subprocess
import numpy as np

ROOT=Path(__file__).resolve().parent
if not __debug__:
    raise SystemExit('Please run Python without -O so validation checks remain active.')


def main():
    checks=(ROOT/'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines()
    checked=set()
    for line in checks:
        digest,name=line.split('  ',1)
        p=ROOT/name
        assert p.resolve().is_relative_to(ROOT.resolve()) and name not in checked
        assert hashlib.sha256(p.read_bytes()).hexdigest()==digest, name
        checked.add(name)
    assert {'data/paired.npz','data/results.json','data/validation.json','data/compute.json',
            'analysis/analyze.py','analysis/independent.py','code/PROTOCOL.md','code/evaluate.py'} <= checked
    print('Checksums verified for',len(checked),'files.',flush=True)
    validation=json.loads((ROOT/'data'/'validation.json').read_bytes())
    totals=validation['counts']
    assert totals['episodes']==9600 and totals['verified_first_banks']==2400 and totals['paired_units']==1200
    assert totals['completed_slots']==48 and validation['matched_hardware']
    with np.load(ROOT/'data'/'paired.npz',allow_pickle=False) as t:
        for key,file in [('plan','code/PROTOCOL.md'),('script','code/evaluate.py')]:
            assert t[key].item()==validation[key]==hashlib.sha256((ROOT/file).read_bytes()).hexdigest()
        assert np.isfinite(t['timing']).sum()==totals['decisions']
        n=np.isfinite(t['timing']).sum((0,1,2,4))
        assert int(n @ np.array([300,9000,9000,9000]))==totals['sequences']
    assert totals['direct_scores_checked']==48*300 and validation['max_absolute_score_error']<=1.e-4
    compute=json.loads((ROOT/'data'/'compute.json').read_bytes())
    assert compute['main']['jobs']==48 and compute['main']['gpus_per_job']==1
    assert compute['pilot']['jobs']==1
    assert abs(sum(v['total_s'] for v in compute.values() if isinstance(v,dict))/3600-compute['all_gpu_hours'])<1e-10
    print('Count, pairing, budget and compute checks passed.',flush=True)
    for script,opts in [('provenance.py',[]),('diagnostics.py',[]),('analyze.py',['--check',str(ROOT/'data'/'results.json')]),('independent.py',[]),('tables.py',[]),('render_check.py',[])]:
        subprocess.run([sys.executable,'-B',str(ROOT/'analysis'/script)]+opts,
                       check=True,cwd=ROOT,env={**dict(os.environ),'PYTHONOPTIMIZE':'0'})
    print('All checks passed.')


if __name__=='__main__':
    main()
