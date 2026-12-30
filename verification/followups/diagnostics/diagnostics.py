"""Reconstruct exploratory distance, pooled and timing checks from released trial records.

Usage: python diagnostics.py PATH_TO_EXTRACTED_ARCHIVE [--output DIRECTORY]
Only pandas and numpy from the archive requirements are needed.
"""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd

ARMS = ['plain', 'p_free', 'p_act', 'd_free', 'd_act']
COLUMNS = ['copy_minus_plain', 'both_minus_copy', 'commands_minus_copy', 'both_minus_commands']
MATRIX = np.array([[-1, 0, 0, 1, 0], [0, 0, 0, -1, 1],
                   [0, 0, 1, -1, 0], [0, 0, -1, 0, 1]], dtype=np.int64).T
N = 50000


def load(root, pattern):
    paths = list(root.glob(pattern))
    if len(paths) != 1:
        raise ValueError(f'Expected a single {pattern} under {root}')
    return pd.read_csv(paths[0])


def panel(x):
    x = x[x.arm.isin(ARMS)].copy()
    if 'goal' not in x:
        x['goal'] = 'recorded'
    assert (x.weight == np.where(x.arm == 'plain', 0., 0.25)).all()
    assert x.success50.isin([0, 1]).all()
    assert x.groupby('index').episode.nunique().eq(1).all()
    assert x.episode.nunique() == x['index'].nunique()
    wide = x.pivot(index=['index', 'seed', 'goal'], columns='arm', values='success50')[ARMS]
    assert not wide.isna().any().any()
    assert set(x.seed) == {6101, 6102, 6103}
    assert (wide.groupby(level='index').size() == 3 * x.goal.nunique()).all()
    return wide.astype('int64')


def resample(sums, rng):
    n = len(sums)
    out = []
    for _ in range(N // 1000):
        ids = rng.integers(0, n, size=(1000, n), dtype=np.int64)
        w = np.bincount((ids + n * np.arange(1000)[:, None]).ravel(), minlength=n * 1000)
        out.append(w.reshape(1000, n) @ sums)
    return np.concatenate(out)


def interval(delta, total, rng):
    stats = delta.sum(axis=0) * 100 / total
    samples = resample(delta, rng) * 100 / total
    return np.stack((stats, *np.percentile(samples, [2.5, 97.5], axis=0)))


def thirds(name, wide, distances):
    assert distances.index.is_unique and distances.is_unique
    assert (distances > 0.04).all() and len(distances) % 3 == 0
    assert set(wide.index.get_level_values(0)) == set(distances.index)
    rows = []
    for i, ids in enumerate(np.split(distances.sort_values().index.to_numpy(), 3)):
        block = wide[wide.index.get_level_values(0).isin(ids)]
        c = dict(task=name, third=i+1, starts=len(ids), trials=len(block),
                 minimum_cm=distances.loc[ids].min()*100, maximum_cm=distances.loc[ids].max()*100,
                 **block.sum().to_dict())
        delta = block.groupby(level='index', sort=True).sum().to_numpy() @ MATRIX
        data = interval(delta, len(block), np.random.default_rng(20261226 + i))
        for j, field in enumerate(COLUMNS):
            for lab, value in zip(['', '_lo', '_hi'], data[:, j]):
                c[field + lab] = value
        rows.append(c)
    return rows


def main(root, output):
    if not __debug__:
        raise RuntimeError('Assertions must be enabled.')
    records = root / 'analysis' / 'data'
    primary = load(records, 'factor26/trials.csv')
    cube = panel(primary)
    diagdata = load(records, 'follow27/cd27-results-*/trials.csv')
    diagonal = panel(diagdata)
    assert diagdata.groupby('index').initial_distance_m.nunique().eq(1).all()
    manifest = primary[['index', 'episode', 'start']].drop_duplicates()
    prior = pd.read_csv(root / 'audit/cube_distances.csv').rename(columns={'step': 'start'})
    merged = manifest.merge(prior, on=['index', 'episode', 'start'], validate='one_to_one')
    assert len(merged) == 300 and len(cube) == 900 and len(diagonal) == 693
    cuts = thirds('Cube', cube, merged.set_index('index').distance_m)
    cuts += thirds('Cube-Diagonal', diagonal, diagdata.groupby('index').initial_distance_m.first())

    main_push = panel(load(records, 'inputs26/ivresults-*/trials.csv'))
    replay = panel(load(records, 'transfer27/rp27-results-*/trials.csv'))
    ext = load(records, 'transfer27/ag27-results-*/trials.csv')
    groups = {'Cube': cube, 'Cube-Diagonal': diagonal, 'PushT': main_push, 'PushT replay': replay,
              'Antigoal': panel(ext[ext.goal == 'Antigoal']), 'StackT': panel(ext[ext.goal == 'StackT'])}
    rng = np.random.default_rng(20261230)
    total = pd.Series(0, index=ARMS)
    draws = np.zeros(N)
    rows = []
    for name, wide in groups.items():
        total += wide.sum()
        gain = wide.d_act - wide.p_act
        draws += resample(gain.groupby(level='index', sort=True).sum().to_numpy(), rng)
        for goal, paired in wide.groupby(level='goal'):
            rows.append(dict(group=name, goal=goal, trials=len(paired), **paired.sum().to_dict()))
    n = sum(row['trials'] for row in rows)
    assert (n, total.d_act, total.p_act) == (6993, 5191, 5187)
    lower, upper = np.percentile(draws * 100 / n, [2.5, 97.5])
    pooled = pd.DataFrame([dict(trials=n, **total.to_dict(), both_minus_commands=(total.d_act - total.p_act)*100/n,
                                low95=lower, high95=upper)])
    dev = pd.read_csv(records / 'factor26/dev.csv')
    plain = dev.query("arm == 'plain'")
    assert len(plain) == 50 and plain.t0.sum() == 19 and plain.success50.sum() == 34
    assert dev.groupby('index').t0.nunique().eq(1).all()
    selected = dev.loc[dev.arm.eq('d_act') & ~dev.t0.astype(bool)]
    counts = selected.groupby('lambda').success50.sum()
    assert counts.max() == 27 and list(counts[counts.eq(27)].index) == [.10, .25, .50]
    times = primary[primary.arm.isin(ARMS)].groupby('arm').first_seconds.median()
    output.mkdir(exist_ok=True, parents=True)
    for filename, frame in [('distance',pd.DataFrame(cuts)), ('by_goal',pd.DataFrame(rows)),
                            ('pooled',pooled), ('first_decision',times.reset_index())]:
        frame.to_csv(output / (filename + '.csv'), index=False, lineterminator='\n')
        print(frame.round(3).to_string(index=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parent / 'results')
    args = parser.parse_args()
    main(args.archive, args.output)
