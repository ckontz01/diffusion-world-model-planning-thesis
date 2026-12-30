"""Cross-check the exported matched DINO-WM diagnostics with the intervention trials."""
from pathlib import Path
import json
import pandas as pd

base = Path(__file__).resolve().parent
src = base / 'data'
report = src / 'extensions26' / 'v26-final-report-9000078'
model = json.loads((report/'verification.json').read_text())['model_inputs']
summary = json.loads((src/'dino_diagnostics.json').read_text())
trials = pd.read_csv(report/'trials.csv')
matched = trials.loc[trials.arm == 'rdx']
assert len(matched) == 516 and matched.decisions.sum() == 654
assert [v['seed'] for v in summary['checks']] == [6101, 6102, 6103]
fractions = []
for m in summary['checks']:
    seed = m['seed']
    assert m['summary_sha256'] == model[f'rdx/{seed}']['summary_sha256']
    assert m['n'] == 100000 and len(m['wins']) == 3
    assert min(m['wins']) >= 0 and max(m['wins']) <= m['n']
    fraction = sum(m['wins'])/(m['n']*3)
    assert abs(fraction-m['fraction']) < 1e-10
    fractions.append(round(100*fraction, 2))
assert fractions == [97.12,97.03,97.03]
details = pd.DataFrame(summary['rounds'])
assert details.shape == (8,5) and not details.duplicated(['step','decision']).any()
assert set(details.step) == {1,10,20,30} and set(details.decision) == {1,2}
for row in details.itertuples():
    assert row.n == (matched.decisions >= row.decision).sum()
    assert 0 <= row.changed <= row.n and row.changed <= row.displaced <= 30*row.changed
totals = details.groupby('step',sort=True)[['n','changed','displaced']].sum()
assert totals.n.sum() == 2616 and totals.changed.sum() == matched.changed_elite_sets_sampled.sum() == 2411
means = (totals.displaced/totals.n).round(2).tolist()
assert means == [1.69,2.26,2.89,3.58]
wide = trials.pivot(index=['index','goal','seed'],columns='arm',values='success50')
assert not wide.isna().any().any()
counts = [(wide.rdx != wide[a]).sum() for a in ['masked','permuted','free','plain']]
assert counts == [19,17,20,21] and (wide.rdx>wide.plain).sum()==8 and (wide.rdx<wide.plain).sum()==13
print('Validation identification (%)',fractions,'Mean displacements',means,'Different outcomes',counts)
