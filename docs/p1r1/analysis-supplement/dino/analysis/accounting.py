"""Reconcile Slurm allocations against completed technical and experimental job IDs."""
from pathlib import Path
import collections, json, statistics, csv
from datetime import datetime

root=Path(__file__).resolve().parents[1]
ledger=root/'meta'/'final-allocations.psv'
dest=root/'data'


def get(path):
    return json.loads(path.read_bytes())


def seconds(iso):
    return datetime.fromisoformat(iso)


def main():
    jobmeta={}
    pilot_groups=[]
    for s in range(2):
        for kind in ['pilot','parity']:
            d=get(root/kind/str(s)/'complete.json')
            jobmeta[d['job']]=(kind,s,d)
    n=0
    units=collections.Counter()
    for s in range(240):
        folder=root/'raw'/'main'/str(s)
        d=get(folder/'complete.json')
        assert d['slot']==s
        jobmeta[d['job']]=('main',s,d)
        for f in folder.glob('unit-*.json'):
            u=get(f)
            units[u['job']]+=1
            n+=1
    assert n==1200
    with ledger.open(encoding='utf-8',newline='') as f:
        rows=list(csv.DictReader(f,delimiter='|'))
    allocations={row['JobIDRaw']:row for row in rows if '.' not in row['JobIDRaw']}
    batch={row['JobIDRaw'].split('.')[0]:row for row in rows if row['JobIDRaw'].endswith('.batch')}
    assert len(allocations)==sum('.' not in row['JobIDRaw'] for row in rows)
    assert set(jobmeta).issubset(allocations) and set(units).issubset(allocations)
    groups=collections.defaultdict(list)
    for jobid,row in allocations.items():
        assert 'gres/gpu=1,' in row['AllocTRES'] and row['AllocCPUS']=='4' and row['ReqMem']=='24Gn'
        if jobid in jobmeta:
            kind,slot,meta=jobmeta[jobid]
            assert row['State']=='COMPLETED' and row['ExitCode']=='0:0'
            assert int(row['JobID'].split('_')[1])==slot
            assert meta['seconds'] <= int(row['ElapsedRaw'])+2
            if kind=='main':
                assert row['NodeList']==meta['host'].split('.')[0]
                assert meta['gpu']=='NVIDIA RTX A5000'
                assert meta['executed']==6*units[jobid]
            assert row['JobName']=={'main':'dino-pair','pilot':'dino-pilot','parity':'dino-ref'}[kind]
        else:
            assert row['State']!='COMPLETED'
            kind='unsuccessful'
        groups[kind].append(row)
    result={}
    for kind,rr in groups.items():
        times=[int(r['ElapsedRaw']) for r in rr]
        elapsed=(max(seconds(r['End']) for r in rr)-min(seconds(r['Start']) for r in rr)).total_seconds()
        summary=dict(jobs=len(times),gpus_per_job=1,cpu_per_job=4,requested_host_GiB=24,gpu="NVIDIA RTX A5000",
                     total_s=sum(times),total_gpu_hours=sum(times)/3600,wall_hours=elapsed/3600,
                     min_s=min(times),median_s=statistics.median(times),max_s=max(times),
                     submitted_utc=min(r['Submit'] for r in rr),started_utc=min(r['Start'] for r in rr),
                     ended_utc=max(r['End'] for r in rr))
        counters=[jobmeta[r['JobIDRaw']][2] for r in rr if r['JobIDRaw'] in jobmeta]
        if counters:
            summary['peak_pytorch_allocated_GiB']=max(m['max_allocated'] if 'max_allocated' in m
                                                       else m['peak_allocated'] for m in counters)/2**30
            if 'peak_reserved' in counters[0]:
                summary['peak_pytorch_reserved_GiB']=max(m['peak_reserved'] for m in counters)/2**30
        rss=[batch[r['JobIDRaw']]['MaxRSS'] for r in rr if r['JobIDRaw'] in batch]
        to_KiB={'K':1,'M':1024,'G':1024**2,'T':1024**3}
        rss=[float(t[:-1])*to_KiB[t[-1]] for t in rss if t and t[-1] in to_KiB]
        if rss:
            summary['batch_reported_max_RSS_GiB']=max(rss)/2**20
            summary['jobs_with_batch_RSS']=len(rss)
        if kind=='main':
            endpoints=sorted([(r['Start'],1) for r in rr]+[(r['End'],-1) for r in rr])
            active=peak=0
            for stamp,amount in endpoints:
                active+=amount
                peak=max(active,peak)
            assert active==0 and peak<=24
            summary['peak_concurrent_jobs']=peak
        result[kind]=summary
    result['all_gpu_hours']=sum(int(row['ElapsedRaw']) for row in allocations.values())/3600
    assert len(groups['main'])==240 and len(groups['pilot'])==2 and len(groups['parity'])==2
    text=json.dumps(result,indent=2,sort_keys=True,allow_nan=False)
    (dest/'compute.json').write_text(text+'\n',encoding='utf-8')
    print(text)


if __name__=='__main__':
    main()
