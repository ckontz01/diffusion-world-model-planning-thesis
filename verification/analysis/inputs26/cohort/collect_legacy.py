"""Verify older pre-October roles and December P1R1 rollouts by ID only."""
import tarfile,json,hashlib,sys
from pathlib import Path
w=Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(x).hexdigest()
archive=Path(sys.argv[1])
with tarfile.open(archive) as f:
    def get(x): return f.extractfile('docs/dtv-success-cost-20261001/'+x).read()
    rec=get('ROLE-RECONCILIATION.json')
    r=json.loads(rec)['pusht']
    assert sha(get('metadata/manifests/partitions/pusht-v1/episodes-seed-20260728.tsv'))==r['master_sha256']
    hist={'master':r['master_sha256'],'prior':{},'inputs':{'ROLE-RECONCILIATION.json':sha(rec)}}
    for l in r['evidence']:
        assert sha(get(l['path']))==l['sha256']
        hist['inputs'][l['path']]=l['sha256']
        hist['prior'][l['path']]=list(map(int,l['parent_ids']))
    c=get('COHORT.json')
    hist['inputs']['COHORT.json']=sha(c)
    hist['prior']['dtveff1']=[int(i['parent_id']) for i in json.loads(c)['pusht']]
extra=Path(sys.argv[2]).read_bytes()
hist['inputs']['other_exclusions.json']=sha(extra)
hist['prior']['other_exclusions.json']=json.loads(extra)['pusht_extra']
print(json.dumps(hist,sort_keys=True,separators=(',',':')))

