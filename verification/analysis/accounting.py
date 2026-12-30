"""Read the final Slurm export, count each GPU allocation once, and check study coverage."""
import collections,csv,re,sys
from pathlib import Path
def ledger(path):
    with path.open(newline='') as fp:
        jobs=list(csv.DictReader(fp,delimiter='|'))
    assert len({j['JobID'] for j in jobs})==len(jobs)
    seconds=collections.Counter()
    counts=collections.Counter()
    for rec in jobs:
        assert rec['State'] in ['COMPLETED','FAILED','TIMEOUT','NODE_FAIL','OUT_OF_MEMORY','PREEMPTED'] or rec['State'].startswith('CANCELLED'),rec
        if rec['State']!='COMPLETED':print('Record requiring audit',rec)
        name=rec['JobName']
        allocated=dict(x.split('=',1) for x in rec['AllocTRES'].split(',') if '=' in x)
        n=int(allocated.get('gres/gpu','0'))
        assert n in (0,1)
        if not n:continue
        seconds[name]+=int(rec['ElapsedRaw'])*n
        counts[name]+=1
    print('GPU accounting by Slurm job name')
    for name in sorted(seconds):
        print(f'{name:17s} {counts[name]:4d} allocations   {seconds[name]:7d} seconds   {seconds[name]/3600:.3f} hours')
    print(f'Total {sum(seconds.values())} GPU seconds, {sum(seconds.values())/3600:.4f} GPU hours.')
    for job,n in [(9000892,4),(9000894,12),(9000896,2),(9000897,4),(9000899,180),(9000903,180)]:
        slots={int(row['JobID'].split('_')[1]) for row in jobs if row['JobID'].startswith(str(job)+'_') and row['State']=='COMPLETED' and row['ExitCode']=='0:0'}
        if slots!=set(range(n)):raise ValueError(('check repairs',job,set(range(n))-slots))
    for job in [9000893,9000895,9000898,9000900,9000901,9000902,9000904,9000917]:
        assert any(row['JobID']==str(job) and row['State']=='COMPLETED' and row['ExitCode']=='0:0' for row in jobs),job
    for sub in ('iv','ic'):
        loc=next(path.parent.glob(sub+'results-*/jobs.csv'))
        with loc.open(newline='') as fp:records=list(csv.DictReader(fp))
        assert len(records)==180 and sum(int(row['trials']) for row in records)==9000
        print(sub,'evaluation devices',dict(collections.Counter(row['device'] for row in records)),'maximum allocated GiB',round(max(int(row['peak']) for row in records)/2**30,3))
    return seconds
if __name__=='__main__':ledger(Path(sys.argv[1]))
