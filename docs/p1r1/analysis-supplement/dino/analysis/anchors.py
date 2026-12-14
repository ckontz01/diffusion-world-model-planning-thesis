"""Verify the frozen historical records, cohort pairing and the reference arrays.

Run from any directory. Requires a sibling meta directory containing the private,
unaggregated reference records. The returned arrays carry no source identifiers.
"""
from pathlib import Path
import csv, hashlib, json
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
META = ROOT/'meta'
GOALS = ('F', 'M16')
BLOCKS = (6101, 6102, 6103)
HISTORY = ('vp_k300', 'plain_cem')
LEWM = ('vp_k300', 'diff9000', 'vp_refine', 'plain_cem')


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
        tag = f'p1r1|{kind}|p4|pusht|{seed}|{index}'
        return int.from_bytes(hashlib.sha256(tag.encode()).digest()[:8], 'little') % (2**31 - 1)
    return {k: make(k) for k in ('environment', 'planner', 'velocity', 'gaussian', 'gmm')}


def start_rows():
    f, m = read_tsv('p4-fresh.tsv'), read_tsv('gpk.tsv')
    for u, v in zip(f, m):
        for k in ['episode_id', 'start_step', 'source_global_row', 'goal_global_row', 'eval_index']:
            assert u[k] == v[k]
        assert int(u['goal_global_row']) - int(u['source_global_row']) == 24
        assert int(v['goal_step']) == 16
    return (f, m)


def identity(x, g, starts):
    i = x['eval_index']
    j = x['seed']
    assert 0 <= i < 400 and j in BLOCKS
    ref = starts[g][i]
    assert x['episode_id'] == int(ref['episode_id']) and x['start_step'] == int(ref['start_step'])
    assert x['task'] == 'pusht' and x['outline'] == 'dataset' and x['seeds'] == streams(j, i)
    assert x['cohort'] == ('p4', 'gpk')[g]
    if g == 0:
        assert x['goal_source'] == 'render' and 'goal_step' not in x
    else:
        assert x['reference_file'] == ref['file'] and x['goal_step'] == 16
    assert 1 <= x['actions'] <= 50 and x['decisions'] == (1 if x['actions'] <= 25 else 2)
    assert x['success'] in [True, False]
    assert (x['success'] and x['reason'] == 'success') or (
        not x['success'] and x['reason'] == 'budget' and x['actions'] == 50)
    return i, g, j - 6101


def load():
    starts = start_rows()
    history = np.full((400, 2, 3, 2, 2), -1, np.int16)
    lewm = np.full((400, 2, 3, 4, 2), -1, np.int16)
    initial = np.full((400, 2, 3), -1, np.int16)
    for name, expected, target, arms in [
        ('historical.jsonl', '9a745d685e3e34e849ac28bb10ceaea44cdc6c653e587a85ae103480b1325d48', history, HISTORY),
        ('lewm-pairs.jsonl', 'a8f18bb496b06394b0d2268a70622716692d2b8cc20e727bd114fdb14c0a629b', lewm, LEWM)
    ]:
        assert sha(META/name) == expected
        with (META/name).open(encoding='utf-8') as file:
            for x in map(json.loads, file):
                g = ('p4', 'gpk').index(x['cohort'])
                idx = identity(x, g, starts)
                a = arms.index(x['arm'])
                if target is history:
                    assert x['world_model'] == 'dino' and x['gpu'] == 'NVIDIA RTX 6000 Ada Generation'
                else:
                    assert x['cell'] == GOALS[g] and x['gpu'] == 'NVIDIA RTX A5000'
                    assert x['script'] == '1de1e1c67d108e82d31c6e27b3478a9cbaaf86838b3e06f0d76d12424aa7329e'
                assert initial[idx] in (-1, int(x['initial_predicate']))
                initial[idx] = int(x['initial_predicate'])
                assert target[idx+(a,0)] == -1
                target[idx+(a,)] = [int(x['success']), x['actions']]
        assert target.min() >= 0
    assert initial.min() >= 0 and not np.ptp(initial, axis=2).any()
    return dict(historical=history, lewm=lewm, initial=initial)


def check_tag(arrays, supplement):
    released = [supplement/'budget'/'budget.npz', supplement/'outcomes.npz']
    assert [sha(p) for p in released] == [
        '74b20d280f5add6fbf203d5af863706a7b0e7cd0bf07bfa3e76333470ea653ed',
        'a3aa2c5707f7721fe5093cc4969f622aabacc3f953c34f2802d05beac41b3935']
    with np.load(released[0], allow_pickle=False) as d:
        assert list(d['goals'])[:2] == list(GOALS)
        np.testing.assert_array_equal(d['init'][:, :2], arrays['initial'])
        for a, arm in enumerate(LEWM):
            for m, k in enumerate(['success', 'steps']):
                np.testing.assert_array_equal(d[k][:, :2, :, d['arms'].tolist().index(arm)],
                                              arrays['lewm'][..., a, m])
    with np.load(released[1], allow_pickle=False) as d:
        for g, goal in enumerate(GOALS):
            for a, arm in enumerate(HISTORY):
                np.testing.assert_array_equal(d['dino_pusht_'+goal+'__'+arm], arrays['historical'][:,g,:,a,0])


if __name__ == '__main__':
    import sys
    data = load()
    check_tag(data, Path(sys.argv[1]))
    print('400 distinct matched P4 episodes. Physical starts and references verified across the two goals.')
    print('4,800 original DINO-WM outcomes and 9,600 Le-WM runs aligned to tag v1.4-p1r1-20261213.')
    print('Initial predicates per goal', data['initial'][:,:,0].sum(0))
    print('DINO-WM historical successes by goal and arm', data['historical'][...,0].sum((0,2)))
    print('Le-WM equal-budget successes by goal and arm', data['lewm'][...,0].sum((0,2)))
