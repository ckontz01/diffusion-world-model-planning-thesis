"""Reconstruct the three 25 December follow-ups from individual trial outcomes.

Python 3.10, NumPy and pandas only. Run via verify.py for the full input inventory.
Pair by start, retaining all seeds, both horizons and (where relevant) both goals.
The campaign's paired tables provide comparison names and independent check values.
All exported rates and differences are calculated from the trial records.
"""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE / 'data'
EXT = DATA / 'extensions26'
OUT = HERE.parent / 'generated'
DEV = EXT / 'dglock-9000058'
DIRECT = EXT / 'dgreport-9000105'
NOISE = EXT / 'ns-report-9000080'
DINO = EXT / 'v26-final-report-9000078'
GRID = [0., .005, .04, .07, .10, .25, .50, 1., 2.]
SEEDS = [6101, 6102, 6103]
KEY = ['index', 'episode', 'start', 'goal', 'seed']
ARMS = {'plain', 'rdx', 'masked', 'permuted', 'free'}
TRIALS = {'cube_old': 900, 'cube_new': 93, 'push_new': 1800, 'dino_new': 516}


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def read(file):
    return json.loads(file.read_bytes())


def check_files(folder, hashes):
    for name, value in hashes.items():
        assert digest(folder / name) == value, folder / name


def same(left, right):
    pd.testing.assert_frame_equal(left[right.columns].reset_index(drop=True),
                                  right.reset_index(drop=True), check_dtype=False, check_exact=True)


def check_provenance():
    plan_hash = '5ff659a5b646d3270b6f62351d1be85dc63bd1f43b55b5d6c0b219f3827d7cec'
    assert digest(HERE / 'extensions26.md') == plan_hash
    lock = read(DEV / 'lock.json')
    assert lock['state'] == 'locked' and lock['seed'] == 6101 and lock['grid'] == GRID
    assert lock['runner']['PLAN.md'] == digest(EXT / 'direct-plan.md')
    check_files(DEV, lock['files'])
    codes = {p: read(p / 'verification.json') for p in (DEV, DIRECT, NOISE, DINO)}
    assert all(c['status'] == 'ok' for c in codes.values())
    assert codes[DIRECT]['lock_sha256'] == digest(DEV / 'lock.json') == (DEV / 'lock.sha256').read_text().strip()
    assert codes[DIRECT]['trial_sha256'] == digest(DIRECT / 'trials.csv')
    assert codes[DIRECT]['tuning_sha256'] == digest(DIRECT / 'tuning.csv') == digest(DEV / 'tuning.csv')
    summary = read(DIRECT / 'results' / 'summary.json')
    assert summary['verification_sha256'] == digest(DIRECT / 'verification.json')
    check_files(DIRECT / 'results', summary['outputs'])
    assert codes[DINO]['manifest_sha256'] == digest(EXT / 'goals.json')
    for folder in (NOISE, DINO):
        check_files(folder, codes[folder]['files'])
    assert codes[DIRECT]['weight'] == lock['weight'] == summary['weight']
    return lock['weight']


def grid():
    x = pd.read_csv(DEV / 'trials.csv')
    old = pd.read_csv(DATA / 'dev.csv').query("task == 'cube' and arm == 'plain'")
    same(x[x.arm == 'plain'], old)
    assert len(x) == 450 and set(x.seed) == {6101} and x.episode.nunique() == 50
    assert x['index'].nunique() == 50 and set(x.weight) == set(GRID)
    assert ((x.arm == 'plain') == (x.weight == 0)).all()
    for _, t in x.groupby('weight'):
        same(t, old[KEY + ['task', 't0']])
    curve = x.groupby('weight', as_index=False).agg(
        successes=('success50', 'sum'), trials=('seed', 'size'),
        successes25=('success25', 'sum'), source=('arm', 'first'))
    same(curve, pd.read_csv(DEV / 'tuning.csv'))
    chosen = curve.loc[curve.successes.idxmax(), 'weight']  # sorted ascending
    assert chosen == check_provenance()
    curve['selected'] = (curve.weight == chosen).astype(int)
    return curve, chosen, set(x.episode)


def check_panel(x, arms, groups, weights):
    assert set(x.group) == set(groups) and set(x.seed) == set(SEEDS)
    assert set(x.arm) == arms and (x.weight == x.arm.map(weights)).all()
    assert set(x.success25) == set(x.success50) == {0, 1}
    assert (x.success25 == ((x.success50 == 1) & (x.actions <= 25))).all()
    assert (x.actions.between(1, 50) & ((x.actions == 50) | (x.success50 == 1))).all()
    assert x.groupby(['group', 'index', 'goal']).t0.nunique().max() == 1
    assert not x.duplicated(['group', *KEY, 'arm']).any()
    for group, t in x.groupby('group'):
        cube = group.startswith('cube')
        assert set(t.task) == ({'cube'} if cube else {'pusht'})
        goals = ['F'] if cube else ['F', 'M16']
        starts = t[['index', 'episode', 'start']].drop_duplicates()
        assert len(starts) == starts.episode.nunique() == starts['index'].nunique()
        assert len(starts) * 3 * len(goals) == TRIALS[group]
        assert len(t) == TRIALS[group] * len(arms)
        assert set(t.goal) == set(goals)


def panels(chosen, dev_episodes):
    # These are complete paired views. The two LeWorldModel views share controls.
    # Do not pool them or append the original intervention records again.
    direct, noise, dino = [pd.read_csv(p / 'trials.csv') for p in (DIRECT, NOISE, DINO)]
    pooled = pd.read_csv(DATA / 'pooled.csv')
    previous = pd.read_csv(DATA / 'intervene.csv')
    same(direct[direct.arm != 'tuned'], pooled[pooled.task == 'cube'])
    same(noise[noise.arm != 'randomized'], previous)
    assert not dev_episodes.intersection(direct.episode)
    assert not set(direct.loc[direct.group == 'cube_old', 'episode']).intersection(
        direct.loc[direct.group == 'cube_new', 'episode'])
    weights = {a: .25 for a in ARMS | {'direct', 'randomized'}}
    weights.update(plain=0., tuned=chosen)
    check_panel(direct, ARMS | {'direct', 'tuned'}, ['cube_old', 'cube_new'], weights)
    check_panel(noise, ARMS | {'randomized'}, ['push_new', 'cube_old', 'cube_new'], weights)
    check_panel(dino, ARMS, ['dino_new'], {a: 0. if a == 'plain' else .07 for a in ARMS})
    manifest = read(EXT / 'goals.json')
    assert len(manifest) == 86 and set(dino['index']) == set(range(20600, 20686))
    assert set(zip(dino['index'], dino.episode, dino.start)) == {
        (m['eval_index'], m['episode_id'], m['start_step']) for m in manifest}
    for name in ['dev', 'screen', 'pooled', 'dino']:
        prior = pd.read_csv(DATA / (name + '.csv'))
        if 'task' in prior:
            prior = prior[prior.task == 'pusht']
        assert set(dino.episode).isdisjoint(prior.episode)
    assert (dino.parity_exact == dino.decisions).all() and (dino.max_abs_error == 0).all()
    totals = read(DINO / 'verification.json')['totals']
    for k in ('decisions', 'planning_candidates', 'audit_candidates', 'parity_exact',
              'goal_degenerate', 'verifier_degenerate'):
        assert dino[k].sum() == totals[k]
    assert (dino.planning_candidates == dino.decisions * 9000).all()
    assert (dino.audit_candidates == dino.decisions * 300).all()
    return [('direct', direct, DIRECT / 'results'), ('randomized', noise, NOISE), ('dino', dino, DINO)]


def resample(sums):
    """Resample starts using one shared set of draws for all contrasts in a panel."""
    n = len(sums)
    rng = np.random.Generator(np.random.PCG64(20261226))
    out = np.empty((50000, sums.shape[1]), dtype=np.int32)
    for begin in range(0, 50000, 500):
        draws = rng.integers(0, n, size=(500, n))
        out[begin:begin + 500] = sums[draws].sum(axis=1)
    return out


def estimates(study, x, folder):
    refs = pd.read_csv(folder / 'paired.csv')
    rates = pd.read_csv(folder / 'rates.csv')
    if study == 'direct':
        refs['goal'] = rates['goal'] = 'F'
    primary = pd.read_csv(DINO / 'primary.csv').set_index('rhs')
    results, hits = [], []
    for (group, goal, subset, h), pairs in refs.groupby(['group', 'goal', 'subset', 'horizon']):
        t = x.loc[x.group == group]
        r = rates.loc[(rates.group == group) & (rates.goal == goal) & (rates.subset == subset)]
        if goal != 'paired_goals':
            t = t.loc[t.goal == goal]
        if subset != 'all':
            assert subset in ('initially_met', 'initially_unmet')
            v = int(subset == 'initially_met')
            by = t.groupby('index').t0
            t = t.loc[(by.transform('min') == v) & (by.transform('max') == v)]
        n = t['index'].nunique()
        assert (pairs.parents == n).all()
        if n == 0:
            assert subset == 'initially_met' and pairs.difference_pp.isna().all()
            continue
        a = t.pivot(index=KEY, columns='arm', values=f'success{h}').sort_index()
        assert a.notna().all().all() and len(a) == n * (6 if goal == 'paired_goals' else 3)
        if study != 'dino':
            r = r[r.horizon == h]
        counts = r.set_index('arm')[f'hit_count{h}' if study == 'dino' else 'hits']
        assert a.sum().to_dict() == counts.to_dict()
        meta = dict(study=study, group=group, goal=goal, subset=subset, horizon=h,
                    starts=n, trials_per_arm=len(a))
        for arm in a:
            hits.append(dict(**meta, arm=arm, hits=int(a[arm].sum()), success_pct=100*a[arm].mean()))
        diffs = np.column_stack([(a[q.lhs] - a[q.rhs]).to_numpy() for q in pairs.itertuples()])
        seed_effects = 100 * diffs.reshape(n, -1, 3, diffs.shape[1]).mean(axis=(0, 1))
        totals = diffs.reshape(n, -1, diffs.shape[1]).sum(axis=1, dtype=np.int16)
        draws = resample(totals)
        for j, q in enumerate(pairs.itertuples()):
            d = diffs[:, j]
            point = 100*d.mean()
            wins, losses, ties = int(sum(d > 0)), int(sum(d < 0)), int(sum(d == 0))
            assert (wins, losses, ties) == (q.lhs_only, q.rhs_only, q.ties)
            lo, hi = np.quantile(draws[:, j], [.025, .975])*100/len(a)
            ci = ([q.descriptive_lower95_pp, q.descriptive_upper95_pp]
                  if study == 'dino' else [q.lower95_pp, q.upper95_pp])
            np.testing.assert_allclose([point, lo, hi], [q.difference_pp, *ci], rtol=0, atol=1e-8)
            row = dict(**meta, lhs=q.lhs, rhs=q.rhs, lhs_hits=int(a[q.lhs].sum()),
                       rhs_hits=int(a[q.rhs].sum()), lhs_only=wins, rhs_only=losses,
                       ties=ties, difference_pp=point, lower95_pp=lo, upper95_pp=hi)
            for i, seed in enumerate(SEEDS):
                name = f'seed_{seed}_pp'
                row[name] = seed_effects[i, j]
                if study != 'randomized':
                    np.testing.assert_allclose(row[name], getattr(q, name), rtol=0, atol=1e-8)
            if (study == 'dino' and goal == 'paired_goals' and subset == 'all' and
                    h == 50 and q.lhs == 'rdx' and q.rhs in {'masked', 'permuted', 'free'}):
                z = primary.loc[q.rhs]
                assert q.primary and z.lhs == 'rdx' and z.goal == goal and z.horizon == h and z.subset == subset
                l, u = np.quantile(draws[:, j], [.025/3, 1-.025/3])*100/len(a)
                np.testing.assert_allclose([point, l, u], [z.difference_pp, z.lower_pp, z.upper_pp],
                                           rtol=0, atol=1e-8)
                row.update(lower_bonferroni_pp=l, upper_bonferroni_pp=u)
            results.append(row)
    assert len(results) == {'direct': 56, 'randomized': 70, 'dino': 120}[study]
    print(study, len(results), 'nonempty paired estimates and 95% intervals reproduced')
    return pd.DataFrame(results), pd.DataFrame(hits)


def main():
    if not __debug__:
        raise RuntimeError('Run without -O')
    curve, chosen, episodes = grid()
    tables = [estimates(*item) for item in panels(chosen, episodes)]
    pairs, rates = [pd.concat(t, ignore_index=True) for t in zip(*tables)]
    assert pairs.lower_bonferroni_pp.notna().sum() == 3
    assert not pairs.duplicated(['study', 'group', 'goal', 'subset', 'horizon', 'lhs', 'rhs']).any()
    OUT.mkdir(exist_ok=True, parents=True)
    for name, df in [('grid', curve), ('pairs', pairs), ('rates', rates)]:
        df.to_csv(OUT / ('ext_' + name + '.csv'), index=False, lineterminator='\n', float_format='%.12g')
    print('Checked weight selection, matched historical rows, fresh starts and all three adjusted intervals.')


if __name__ == '__main__':
    main()
