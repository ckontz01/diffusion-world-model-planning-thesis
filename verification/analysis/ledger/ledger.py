"""Summarize pseudonymous allocation records for the additional studies."""
from pathlib import Path
import collections,csv,re
from datetime import datetime
import json
sacct=Path(__file__).with_name('sacct.psv')
rows=list(csv.reader(sacct.read_text().splitlines(),delimiter='|'))
group={'Direct': [9000041,9000042,9000045,9000046,9000058,9000104,9000105],
       'Randomized': [9000047,9000048,9000080],
       'DINO-WM': [9000040,9000043,9000044,9000059,9000076,9000077,9000078]}
byid=collections.defaultdict(list)
for job,name,start,end,duration,state,alloc,exitcode in rows:
    batch=int(job.split('_')[0])
    assert state=='COMPLETED' or (batch in {9000041,9000042} and int(duration)==0)
    agpu=int(dict(x.split('=') for x in alloc.split(',') if x).get('gres/gpu',0))
    assert agpu in {0,1}
    byid[batch].append((agpu*int(duration),int(start),int(end),name))
assert set(byid)==set(sum(group.values(),[]))
assert len(rows)==len(set(row[0] for row in rows))
def summarize(tag,arr):
    gsec=sum(r[0] for r in arr)
    start=min(r[1] for r in arr)
    end=max(r[2] for r in arr)
    print(tag,len(arr),gsec,round(gsec/3600,5),end-start)
print('Batch, allocation records, GPU seconds, GPU hours, span in seconds')
for cat,ids in group.items():
    for jid in ids:
        summarize(str(jid)+' '+byid[jid][0][3],byid[jid])
    summarize(cat,sum((byid[j] for j in ids),[]))
summarize('All',sum(byid.values(),[]))

d=sacct.parent
devices=collections.defaultdict(list)
trials=collections.Counter()
for f in d.glob('hardware*.jsonl'):
    for row in map(json.loads,f.read_text().splitlines()):
        if '/rdx/6101/' in row['path']: continue # archived 6101 match appears twice
        batch=int(row['path'].split('/')[0].split('-')[-1])
        assert row['device']=='NVIDIA RTX A5000'
        devices[batch].append(row.get('peak_allocated_bytes',row.get('peak_bytes')))
        trials[batch]+=row.get('episodes',0)
for job in (9000059,9000077):
    with (d/f'jobs-{job}.csv').open() as fp:
        for row in csv.DictReader(fp):
            assert row['device']=='NVIDIA RTX A5000'
            trials[job]+=int(row['trials'])
            devices[job].append(int(row['peak_allocated_bytes']))
gpu_batch={k for k in byid if any(i[0] for i in byid[k])}
assert gpu_batch==set(devices)
print('GPU batch alias, number of shards, executions, maximum PyTorch allocated GiB')
for k in sorted(devices):
    assert len(devices[k])==len(byid[k])
    print(k,len(devices[k]),trials[k],round(max(devices[k])/2**30,4))
print('GPU jobs (one NVIDIA RTX A5000 per job)',sum(map(len,devices.values())))
print('Total new planner executions',sum(trials.values()))


assert sum(trials.values()) == 6785
assert [trials[k] for k in (9000046,9000104,9000048,9000077)] == [400,993,2793,2580]
assert [sum(q[0] for i in ids for q in byid[i]) for ids in group.values()] == [12032,27353,390882]
