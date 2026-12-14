"""Audit allocation times, immutable inputs and job coverage against the local archive.

Run --build only in the full private directory after accounting.py. Default mode
verifies the reduced audit trail and paired data without access to the cluster.
"""
from pathlib import Path
from datetime import datetime
import csv, json, statistics, hashlib, sys, re, collections
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
META = ROOT / 'meta'
DATA = ROOT / 'data'


def load(p):
    return json.loads(p.read_bytes())


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def write(p, value):
    p.write_bytes((json.dumps(value, indent=2, sort_keys=True, allow_nan=False)+'\n').encode())


def build():
    compute=load(DATA/'compute.json')
    cube=compute['main']['jobs']==48
    with (META/'final-allocations.psv').open(encoding='utf-8', newline='') as f:
        rows=[r for r in csv.DictReader(f, delimiter='|') if '.' not in r['JobIDRaw']]
    tasks=[]
    weights={}
    devices=set()
    timestamps=(META/'plan-time.txt').read_text(encoding='utf-8').splitlines()
    assert timestamps[1].split()[0]==sha(ROOT/'code'/'PROTOCOL.md')
    checks={}
    for file in ('code.sha256','ref.sha256'):
        if (META/file).exists():
            for line in (META/file).read_text(encoding='utf-8').splitlines():
                digest,name=line.split('  ',1)
                assert sha(ROOT/name)==digest
                checks[Path(name).name]=digest
    inputs={}
    for line in (META/'inputs.sha256').read_text(encoding='utf-8').splitlines():
        digest,name=line.split('  ',1)
        file=Path(name)
        key=file.name if file.name!='best.pt' else file.parent.name+'/'+file.name
        if key=='evaluate.py':key='original-Le-WM-search/evaluate.py'
        assert key not in inputs
        inputs[key]=digest
        if key.endswith('.tsv'):assert sha(META/'starts'/key)==digest
    manifests=0
    for line in (META/'final-files.sha256').read_text(encoding='utf-8').splitlines():
        digest,name=line.split('  ',1)
        loc=ROOT/'raw'/name if name.startswith(('main/','log/')) else ROOT/name
        assert sha(loc)==digest
        manifests+=1
    for r in rows:
        kind={'cube-pilot':'pilot','cube-pair':'main','dino-pilot':'pilot',
              'dino-ref':'parity','dino-pair':'main'}[r['JobName']]
        slot=int(r['JobID'].split('_')[1])
        task=dict(phase=kind if r['State']=='COMPLETED' else 'unsuccessful',slot=slot,
                  state=r['State'],elapsed_s=int(r['ElapsedRaw']),start_utc=r['Start'],
                  end_utc=r['End'],submit_utc=r['Submit'])
        if task['phase']!='unsuccessful':
            folder=ROOT/'raw'/'main'/str(slot) if kind=='main' else ROOT/kind/str(slot)
            m=load(folder/'complete.json')
            assert m['job']==r['JobIDRaw']
            task.update(loop_s=m['seconds'],peak_allocated_B=m.get('peak_allocated',m.get('max_allocated')),
                        peak_reserved_B=m.get('peak_reserved'),setup_s=m.get('setup_seconds'))
            if kind=='main':
                devices.add((m['gpu'],m['device_bytes'],m['python'],m['torch']))
                task['block']=m['seed']
                task['episodes']=m['executed']
                task['first_start']=m['indices'][0]
                task['last_start']=m['indices'][-1]
                weight=m['config']['velocity_checkpoint_sha256']
                assert weights.setdefault(str(m['seed']),weight)==weight
        tasks.append(task)
    tasks.sort(key=lambda t:(t['phase'],t['slot'],t['submit_utc']))
    assert len(devices)==1
    device,total,python,torch=devices.pop()
    pilot=load(META/'pilot-verified.json')
    if cube:
        pilot={k:v for k,v in pilot.items() if k not in ('job','projected_gpu_hours')}
    else:
        for record in pilot['results']:
            for key in ('primary_job','reference_job'):record.pop(key)
    proof=dict(experiment='cube' if cube else 'pusht',inputs_sha256=inputs,
               training_blocks_sha256=weights,run_files_sha256=checks,device=device,
               total_device_bytes=total,python=python,torch=torch,pilot=pilot,
               protocol_time_utc=timestamps[0],local_manifest_entries=manifests,
               source_manifest_sha256=sha(META/'final-files.sha256'),tasks=tasks)
    write(DATA/'audit.json',proof)


def verify():
    d=load(DATA/'audit.json')
    c=load(DATA/'compute.json')
    v=load(DATA/'validation.json')
    cube=d['experiment']=='cube'
    assert d['experiment'] in ('cube','pusht')
    assert set(d['training_blocks_sha256'])=={'6101','6102','6103'}
    for mapping in [d['inputs_sha256'],d['training_blocks_sha256'],d['run_files_sha256']]:
        assert all(re.fullmatch('[a-f0-9]{64}',val) for val in mapping.values())
    for name in ['PROTOCOL.md','evaluate.py','reference_loop.py']+([] if cube else ['parity.py']):
        assert sha(ROOT/'code'/name)==d['run_files_sha256'][name]
    assert d['device']==v['device']==c['main']['gpu']
    assert v['script']==d['run_files_sha256']['evaluate.py']
    assert v['plan']==d['pilot']['plan']==d['run_files_sha256']['PROTOCOL.md']
    assert d['total_device_bytes']>=c['main']['peak_pytorch_allocated_GiB']*2**30
    if cube:
        assert d['pilot']['direct_checks']==81900 and d['pilot']['worst_absolute_error']<=1e-4
        assert d['pilot']['episodes']==32 and d['pilot']['historical_baseline_mismatches']==0
    else:
        assert d['pilot']['sequences']==36600 and d['pilot']['compared_to_reference']
    main=[]
    elapsed=0
    phases=set(t['phase'] for t in d['tasks'])
    assert phases=={k for k in c if isinstance(c[k],dict)}
    for phase in sorted(phases):
        tasks=[t for t in d['tasks'] if t['phase']==phase]
        cp=c[phase]
        durations=[t['elapsed_s'] for t in tasks]
        assert len(tasks)==cp['jobs'] and cp['gpus_per_job']==1
        assert sum(durations)==cp['total_s'] and abs(sum(durations)/3600-cp['total_gpu_hours'])<1e-10
        assert [min(durations),statistics.median(durations),max(durations)]==[cp[k] for k in ('min_s','median_s','max_s')]
        assert min(t['start_utc'] for t in tasks)==cp['started_utc']
        assert min(t['submit_utc'] for t in tasks)==cp['submitted_utc']
        assert max(t['end_utc'] for t in tasks)==cp['ended_utc']
        if phase!='unsuccessful':
            assert all(t['state']=='COMPLETED' and 0<t['loop_s']<=t['elapsed_s']+2 for t in tasks)
            assert max(t['peak_allocated_B'] for t in tasks)/2**30==cp['peak_pytorch_allocated_GiB']
        elapsed+=sum(durations)
        if phase=='main':main=tasks
    assert abs(elapsed/3600-c['all_gpu_hours'])<1e-10
    assert len(main)==(48 if cube else 240)
    pairs=[]
    for slot,t in enumerate(main):
        assert t['slot']==slot and t['block']==6101+slot%3
        pairs.extend((i,t['block']) for i in range(t['first_start'],t['last_start']+1))
    assert len(pairs)==1200 and set(pairs)=={(i,s) for i in range(400) for s in (6101,6102,6103)}
    with np.load(DATA/'paired.npz',allow_pickle=False) as data:
        assert data['success'].size==(9600 if cube else 7200)
        assert np.all(data['steps'][data['success']==0]==50)
        assert int(data['warmup'].sum())==v['setup_excluded']
        assert data['episode_seconds'].sum()<=c['main']['total_s']+2*len(main)
        assert data['initial'][:,:,0].sum(0).tolist()==([151,11] if cube else [1,2])
        assert int((data['initial']==0).all(axis=(1,2)).sum())==(246 if cube else 397)
        assert data['historical'][...,0].sum(axis=(0,2)).tolist()==(
            [[1200,817],[544,630]] if cube else [[1148,956],[791,1039]])
        if not cube:
            assert data['lewm'][...,0].sum(axis=(0,2)).tolist()==[[1131,1137,1085,1035],[817,880,933,910]]
        early=data['steps']<=25
        assert np.all(data['success'][early])
        decisions=np.stack([np.ones_like(early),~early],axis=-1)
        for key in ['first_min','best_min','last_min']:
            assert np.array_equal(np.isfinite(data[key]),decisions)
        assert np.all(data['first_min'][decisions]>=data['best_min'][decisions])
        assert np.all(data['last_min'][decisions]>=data['best_min'][decisions])
        assert np.all(data['winner'][...,0,:][decisions[...,0,:]]==0)
    print('Independent job ledger, data and protocol checks passed for',len(d['tasks']),'allocations.')


if __name__=='__main__':
    if '--build' in sys.argv:build()
    verify()
