"""Verify the frozen historical records, cohort pairing and the reference arrays.

Run from any directory. Requires a sibling meta directory containing the private,
unaggregated reference records. The returned arrays carry no source identifiers.
"""
from pathlib import Path
import csv, hashlib, json
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
META = ROOT/'meta'
GOALS = ('Fr', 'P')
BLOCKS = (6101, 6102, 6103)
HISTORY = ('vp_k300', 'plain_cem')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_tsv(name):
    with (META/'starts'/name).open(encoding='utf-8', newline='') as f:
        rows = sorted(csv.DictReader(f, delimiter='\t'), key=lambda r: int(r['eval_index']))
    assert [int(x['eval_index']) for x in rows] == list(range(400))
    assert len({x['episode_id'] for x in rows}) == 400
    return rows


def streams(seed, index):
    def make(kind):
        tag = f'p1r1|{kind}|p4|cube|{seed}|{index}'
        return int.from_bytes(hashlib.sha256(tag.encode()).digest()[:8], 'little') % (2**31 - 1)
    return {k: make(k) for k in ('environment', 'planner', 'velocity', 'gaussian', 'gmm')}


def start_rows():
    f, m = read_tsv('p4-fresh.tsv'), read_tsv('gpc.tsv')
    for u, v in zip(f, m):
        for k in ['episode_id', 'start_step', 'source_global_row', 'goal_global_row', 'eval_index']:
            assert u[k] == v[k]
        assert int(u['goal_global_row']) - int(u['source_global_row']) == 24
        assert int(v['goal_step']) == 20
    return (f, m)


def identity(x, g, starts):
    i = x['eval_index']
    j = x['seed']
    assert 0 <= i < 400 and j in BLOCKS
    ref = starts[g][i]
    assert x['episode_id'] == int(ref['episode_id']) and x['start_step'] == int(ref['start_step'])
    assert x['task'] == 'cube' and x['cube_reset'] == 'cleared' and x['goal_source']=='render' and x['seeds'] == streams(j, i)
    assert x['cohort'] == ('p4', 'gpc')[g]
    if g == 0:
        assert x['goal_source'] == 'render' and 'goal_step' not in x
    else:
        assert x['reference_file'] == ref['file'] and x['goal_step'] == 20 and x['controller']=='cube_push'
    assert 1 <= x['actions'] <= 50 and x['decisions'] == (1 if x['actions'] <= 25 else 2)
    assert x['success'] in [True, False]
    assert (x['success'] and x['reason'] == 'success') or (
        not x['success'] and x['reason'] == 'budget' and x['actions'] == 50)
    return i, g, j - 6101


def load():
    starts = start_rows()
    history = np.full((400,2,3,2,2),-1,np.int16)
    initial = np.full((400,2,3),-1,np.int16)
    assert sha(META/'historical.jsonl') == 'e90a296eb5d53d9d3ee40c4faf1d5b9122703913c28df3da594e3d0d87b2bc32'
    assert sha(META/'starts'/'gpc.tsv') == '53e09cfb42f8746ca3bc63f02bac6922aba2caa449c7f8182516c9cf7cb20126'
    assert sha(META/'starts'/'p4-fresh.tsv') == '26a7576a8394463d91a7613a4aae3544e1dcdfdb0101b1a6a48d0e8b784b217f'
    with (META/'historical.jsonl').open(encoding='utf-8') as file:
        for x in map(json.loads,file):
            g = ('p4','gpc').index(x['cohort'])
            idx = identity(x,g,starts)
            a=HISTORY.index(x['arm'])
            assert x['gpu']=='NVIDIA RTX 6000 Ada Generation'
            assert initial[idx] in (-1,int(x['initial_predicate']))
            initial[idx] = int(x['initial_predicate'])
            assert history[idx+(a,0)] == -1
            history[idx+(a,)] = [int(x['success']),x['actions']]
    assert history.min()>=0 and initial.min()>=0 and not np.ptp(initial,axis=2).any()
    assert (initial==0).all(axis=(1,2)).sum()==246
    return dict(historical=history,initial=initial)


def check_tag(arrays, supplement):
    released = supplement/'outcomes.npz'
    assert sha(released)=='a3aa2c5707f7721fe5093cc4969f622aabacc3f953c34f2802d05beac41b3935'
    with np.load(released,allow_pickle=False) as d:
        for g,goal in enumerate(['F','P']):
            for a,arm in enumerate(HISTORY):
                np.testing.assert_array_equal(d['cube_'+goal+'__'+arm],arrays['historical'][:,g,:,a,0])
            np.testing.assert_array_equal(d['cube_'+goal+'__initial'],arrays['initial'][:,g])


if __name__ == '__main__':
    import sys
    data=load()
    check_tag(data,Path(sys.argv[1]))
    print('400 distinct matched P4 episodes. Start, controller and goal identities verified.')
    print('4,800 original E8 Cube outcomes and 2,400 initial predicates match v1.4-p1r1-20261213.')
    print('Initial predicates per goal',data['initial'][:,:,0].sum(0))
    print('Neither goal initially met',int((data['initial']==0).all(axis=(1,2)).sum()))
    print('Cube historical successes by goal and arm',data['historical'][...,0].sum((0,2)))
