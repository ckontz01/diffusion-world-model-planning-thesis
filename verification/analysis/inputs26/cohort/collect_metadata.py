"""Read the project-root assignment manifests and episode metadata. Outputs JSON to stdout."""
from pathlib import Path
import hashlib, json, csv, io, h5py
def sha(x):return hashlib.sha256(x).hexdigest()
M='manifests/partitions/pusht-v1/episodes-seed-20260728.tsv'
def rows(p):
    return list(csv.DictReader(io.StringIO(p.read_text()),delimiter='\t'))
master=rows(Path(M))
assert sha(Path(M).read_bytes())=='35cd851464f4d7243c3c07b794f65db0f32caa16bbc787a83dda68388c4898f0'
all3={int(r['episode_id']) for r in master if r['partition']=='P3'}
assert len(all3)==1810
out={'inputs':{},'prior':{},'lengths':[],'p0':[]}
def add(p,x):
    name=str(p)
    out['prior'][name]=sorted(set(map(int,x)))
    if isinstance(p,Path):out['inputs'][name]=sha(p.read_bytes())
with h5py.File('data/stablewm/pusht_expert_train.h5','r') as f:
    ll=f['ep_len'][:].reshape(-1).tolist()
    oo=f['ep_offset'][:].reshape(-1).tolist()
offset=0
for i,r in enumerate(master):
    assert i==int(r['episode_id']) and ll[i]==int(r['episode_length']) and oo[i]==offset
    assert (ll[i]>25)
    offset+=ll[i]
    if r['partition']=='P0':out['p0'].append(i)
out['lengths']=ll
out['inputs'][M]=sha(Path(M).read_bytes())
files=[f for f in Path('manifests').rglob('*.tsv') if 'pusht' in str(f) and 'partitions' not in str(f)]
files+=list(Path('experiments').glob('gdp-cem-*/*/p2-manifests/**/pusht/queries.tsv'))
files+=[Path('verifier-20261224/out/axdata-9000032')/f'pusht-{label}.tsv' for label in ('confirm','dev')]
for f in sorted(files):
    data=rows(f)
    if data and 'episode_id' in data[0]:
        add(f,[r['episode_id'] for r in data])
p4=set(out['prior']['manifests/p1r1-p4/pusht/p4-fresh.tsv'])
assert len(p4)==400
add('controller_calibration',[e for e,n in enumerate(ll) if n>25 and e not in p4][:200])
sage=sorted(Path('snapshots/gdp-cem-e19-9f5499887c0d2e1f/official-sage/data/manifests/pusht').glob('seed*/h*.json'))
assert len(sage)==18
for f in sage:
    ids=[int(r['episode_id']) for r in json.loads(f.read_bytes())['records']]
    assert len(ids)==50
    add(f,ids)
derived=Path('data/stablewm/derived')
pools=derived/'candidate-pools/pusht-v1'
for f in sorted(pools.glob('*/manifest.json')):
    j=json.loads(f.read_bytes())
    if 'query_selection' in j:add(f,[r['episode_id'] for r in j['query_selection']['queries']])
with h5py.File(derived/'closed-loop-confirmation/pusht-v1/p4-query-artifact-job-9000009/queries.h5','r') as h:
    add('hierarchical_p4_queries',h['episode_id'][:])
pool=pools/'p3-real-frame-job-9000007'
pooldata=json.loads((pool/'manifest.json').read_bytes())
out['inputs']['p3_pool_manifest']=sha((pool/'manifest.json').read_bytes())
with h5py.File(pool/'candidate-pools.h5','r') as h:
    for label in ('source','target'):
        a=h[label+'_episode_id'][:]
        assert a.shape==(2,24,64)
        assert [sha(x.astype('<i8').tobytes()) for x in a]==pooldata['sampling'][label+'_episode_ids_sha256']
        assert set(a.ravel())==all3
        out[label+'_ids']=list(map(int,a.ravel()))
f=derived/'candidate-executions/pusht-v1/p3-real-frame-aggregate-job-9000008/manifest.json'
meta=json.loads(f.read_bytes())
out['inputs']['p3_replay_manifest']=sha(f.read_bytes())
out['replay']={'tasks':len(meta['tasks']),'status':meta['status'],'coverage':meta['coverage']}
out['replay_coords']=tuple(sorted(meta['tasks'][0]))
with h5py.File(f.parent/'aggregate.h5','r') as h:
    for label in ('source','target'):
        assert list(map(int,h[label+'_episode_id'][:].ravel()))==out[label+'_ids']
        out['replay_'+label+'_global_row']=list(map(int,h[label+'_global_row'][:].ravel()))
        out['replay_'+label+'_verified']=True
out['sage_example']=json.loads(sage[0].read_bytes())['records'][0]
print(json.dumps(out,separators=(',',':'),sort_keys=True))

