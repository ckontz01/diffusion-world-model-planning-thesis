"""Assemble the additional Cube planning cohort from identifier metadata only.

On Prometheus: python -B select_cube.py NEW_DIRECTORY
For a local reconstruction: python -B select_cube.py NEW_DIRECTORY --archive DTV_PREPARATION_PACKAGE_TAR
No observation, physical state, action, solver trace or success field is read.
"""
from pathlib import Path
import argparse, csv, io, json, hashlib, tarfile

ROOT = Path('research_assets')
DOC = 'docs/dtv-success-cost-20261001/'
ARCHIVE = 'snapshots/dtv-success-cost-20261001-3826f23ccf5ad334/'
MASTER = 'manifests/partitions/cube-v1/episodes-seed-20260728.tsv'
SAGE = 'snapshots/gdp-cem-e19-9f5499887c0d2e1f/official-sage/data/manifests/cube'
LEGACY = 'data/stablewm/derived/environment-selection/cube-v1/p2-d75-query-job-9000010/manifest.json'
FIELDS = 'eval_index shard_index episode_id start_step dataset_goal_step declared_goal_offset source_global_row goal_global_row selection_hash'.split()
def sha(b):
    return hashlib.sha256(b).hexdigest()
def digest(*p):
    return sha(('\0'.join(map(str,p))).encode())
def tsv(b):
    return list(csv.DictReader(io.StringIO(b.decode()), delimiter='\t'))
def encode(rows, header=FIELDS):
    f = io.StringIO(newline='')
    w = csv.writer(f, delimiter='\t')
    w.writerow(header)
    w.writerows(rows)
    return f.getvalue().encode()
def ids(b):
    return {int(row['episode_id']) for row in tsv(b)}
def row(index, shard, e, s, h):
    # All Cube episodes have exactly 201 consecutive rows. Verify on cluster.
    x = 201*e+s
    return (index,shard,e,s,s+24,25,x,x+24,h)
def p1r1_manifest(eligible,salt,n):
    candidates = []
    for e in eligible:
        h,s=min((digest(salt,'cube',2026102001,e,s),s) for s in range(201-25))
        candidates.append((h,e,s))
    return encode(row(i,i//50,e,s,h) for i,(h,e,s) in enumerate(sorted(candidates)[:n]))
def check(b,d):
    if sha(b) != d:
        raise ValueError(f'Input checksum mismatch, expected {d}, saw {sha(b)}')
    return b

def select(dest, archive=None):
    if not __debug__:
        raise RuntimeError('Assertions required')
    hashes = {}
    local = archive is not None
    if local:
        fp = tarfile.open(archive)
    def get(f, d=None):
        b = fp.extractfile(DOC+f).read() if local else (ROOT/ARCHIVE/DOC/f).read_bytes()
        hashes[f] = sha(b)
        return b if d is None else check(b,d)
    rec = json.loads(get('ROLE-RECONCILIATION.json','62b06d8c3c5850904c49f3c774d462220ae5f06601b5d58f384636951523f578'))['cube']
    eff = json.loads(get('COHORT.json','27bf5ff45108242dfffb90c35ea083bb3bfe2f7a55542303c517dffbf96380b1'))['cube']
    master = get('metadata/'+MASTER,rec['master_sha256'])
    rows = tsv(master)
    assert len(rows)==10000
    parts = {k:set() for k in ('P1','P2','P3','P4')}
    for e,r in enumerate(rows):
        assert int(r['episode_id']) == e and int(r['episode_length']) == 201
        key = digest('ogbench/cube_single_expert',20260728,e)
        u = int(key[:16],16)/2**64
        tier = 'P1' if u<.7 else 'P2' if u<.8 else 'P3' if u<.9 else 'P4'
        assert key == r['sha256'] and r['partition']==tier
        parts[tier].add(e)
    assert [len(v) for v in parts.values()]==[7053,1004,950,993]
    if not local:
        check((ROOT/MASTER).read_bytes(),sha(master))
        import h5py
        with h5py.File(ROOT/'data/stablewm/cube_single_expert.h5','r') as h:
            assert h['ep_len'][:].reshape(-1).tolist()==[201]*10000
            assert h['ep_offset'][:].reshape(-1).tolist()==list(range(0,2010000,201))
    excluded={}
    historical=set()
    for entry in rec['evidence']:
        f=entry['path']
        b=get(f,entry['sha256'])
        if not local:
            check((ROOT/f.split('metadata/')[1]).read_bytes(),entry['sha256'])
        assignments=ids(b)
        assert assignments==set(entry['parent_ids'])
        excluded[f]=assignments
        if not f.startswith('additional/'):
            historical.update(assignments)
    assert parts['P2']-set.union(*excluded.values())==set(rec['eligible_parents'])
    assert len(rec['eligible_parents'])==947
    excluded['dtv_eff1']={int(r['parent_id']) for r in eff}
    assert len(excluded['dtv_eff1'])==320 and excluded['dtv_eff1']<=set(rec['eligible_parents'])
    # Verify both development and confirmation allocation against published P1R1 files.
    for key,part,salt,n,f,d in [
        ('dev','P2','p1r1-p2dev',100,'manifests/p1r1-dev/cube/p2-dev.tsv','53d66bcce518a02cca2805d298691141e478e8089bd959c9e79588341b37c5b2'),
        ('p4','P4','p1r1-p4',400,'manifests/p1r1-p4/cube/p4-fresh.tsv','26a7576a8394463d91a7613a4aae3544e1dcdfdb0101b1a6a48d0e8b784b217f')]:
        manifest=check(p1r1_manifest(parts[part]-historical,salt,n),d)
        if not local:
            check((ROOT/f).read_bytes(),d)
        hashes[f]=d
        excluded[key]=ids(manifest)
    if not local:
        for f in ('manifests/p1r1-e3a/cube/gpc.tsv','manifests/p1r1-cubearm/cube/gca.tsv'):
            assert ids((ROOT/f).read_bytes())==excluded['p4']
    excluded['cube_controller_calibration']=set([e for e in range(10000) if e not in excluded['p4']][:200])
    prior = sorted(parts['P4']-historical-excluded['p4']-excluded['cube_controller_calibration'],
                   key=lambda e:digest('vt-confirm-v1',20261224,'cube',e))
    assert len(prior)==331
    prev = 'verifier-20261224/out/inputs-9000024/cube-confirm.tsv'
    hashes[prev]='6f027a639df17e626c324019d3bf20950dad428594848fc68baf45b757dc2648'
    if not local:
        p4=tsv(check((ROOT/prev).read_bytes(),hashes[prev]))
        assert [int(r['episode_id']) for r in p4]==prior
    excluded['verifier_p4']=set(prior)
    # A legacy hierarchical gate uses the same episode namespace with a different dataset key.
    old={e for e in range(10000) if .7<=int(digest('cube_single_expert',20260728,e)[:16],16)/2**64<.8}
    assert len(old)==957
    excluded['hierarchical_d75']=set(sorted(old,key=lambda e:digest('cube_single_expert',20260728,'cube_p2_d75_environment_gate_episode',e)[:16])[:12])
    if not local:
        data=json.loads((ROOT/LEGACY).read_bytes())
        assert {int(v['episode_id']) for v in data['queries']}==excluded['hierarchical_d75']
    # 18 official SAGE evaluation assignment files, across all seeds and horizons.
    sage = set()
    hashes['sage_combined']='f389290b2bff93a216f61cd163c8c8a7b727c9fd0db8a2fac648c117c35b861c'
    if local:
        sage=set(json.loads(Path(__file__).with_name('sage_episode_ids.json').read_text()))
    else:
        h=hashlib.sha256()
        for seed in (32,42,52):
            for t in (25,50,75,100,125,150):
                b=(ROOT/SAGE/f'seed{seed}/h{t}.json').read_bytes()
                h.update(b)
                a=json.loads(b)['episodes_idx']
                assert len(a)==50
                sage.update(map(int,a))
        assert h.hexdigest()==hashes['sage_combined']
    assert len(sage)==162
    excluded['sage_e19']=sage
    assert sage.intersection(prior)=={814,9716,9750}
    left = {k:parts[k].copy() for k in ('P2','P3')}
    audit = []
    for name, assigned in excluded.items():
        note={'role':name,'assigned':len(assigned)}
        for part,pool in left.items():
            note[part+'_removed']=len(assigned&pool)
            pool.difference_update(assigned)
            note[part+'_left']=len(pool)
        audit.append(note)
    eligible=left['P2']|left['P3']
    assert not eligible&set.union(*excluded.values())
    assert len(left['P2'])==551 and len(left['P3'])==89
    ordered=sorted(eligible,key=lambda e:digest('vt-factor-order-v1',20261226,'cube',e))
    output=[]
    tiers=[]
    for i,e in enumerate(ordered):
        s=int(digest('vt-factor-step-v1',20261226,'cube',e),16)%(201-25)
        output.append(row(30000+i,i//50,e,s,digest('vt-row','factor','cube',e,s)))
        tiers.append((30000+i,e,'P2' if e in parts['P2'] else 'P3'))
    a=encode(output)
    b=encode(tiers,['eval_index','episode_id','tier'])
    summary=dict(input_sha256=hashes,exclusions=audit,capacity={k:len(v) for k,v in left.items()},
                 n=len(output),cube_confirm_sha256=sha(a),tiers_sha256=sha(b),
                 run_mode='archived ID metadata and SAGE ID list' if local else 'Prometheus with HDF5 length and offset checks',
                 read_outcomes=False,read_state=False,filter_at_reset=False)
    if local:
        fp.close()
    dest.mkdir(exist_ok=False,parents=True)
    (dest/'cube-confirm.tsv').write_bytes(a)
    (dest/'tiers.tsv').write_bytes(b)
    (dest/'audit.json').write_bytes((json.dumps(summary,indent=2)+'\n').encode())
    print(summary['capacity'],sha(a),flush=True)

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('out',type=Path)
    args.add_argument('--archive',type=Path)
    a=args.parse_args()
    select(a.out,a.archive)
