"""Write the two PushT sensitivity tables from the verified paired analyses."""
import json
from pathlib import Path

here = Path(__file__).resolve().parent
output = here.parent / 'generated'
current = json.loads((here / 'data/anygoal28/statistics.json').read_text(encoding='utf-8'))
previous = json.loads((here / 'data/follow27/pt27-stats-9001809/analysis.json').read_text(encoding='utf-8'))
def save(filename, rows):
    with (output / (filename + '.tex')).open('w', encoding='utf-8', newline='\n') as f:
        for row in rows:
            print(' & '.join(map(str, row)) + r' \\', file=f)
def effect(x):
    lo, hi = x.get('ci95_pp', x.get('ci95'))
    return f"${x['pp']:+.2f}\\ [{lo:.2f},{hi:.2f}]$"
def paired(task, counts, x):
    assert counts[2] - counts[1] == x['wins'] - x['losses']
    return [task, *counts, x['wins'], x['losses'], effect(x)]
general = []
for task, name in [('Demonstration', 'F50'), ('Controller', 'M1650')]:
    p = previous['endpoints'][name]
    general.append(paired(task, [p['successes'][k] for k in ('plain','d_free','d_act')],
                          p['contrasts']['commands_with_copy']))
sensitivity = []
for task in ('Antigoal','StackT'):
    p = current['all_starts'][task]
    count = {k:v['count50'] for k,v in p['rates'].items()}
    assert p['trials_per_condition'] == 900
    c = p['contrasts50']
    for w in ('0.25','0.10'):
        left, right = 'd_free_' + w, 'd_act_' + w
        sensitivity.append([task, w, count[left], count[right], effect(c[left+' - plain']),
                            effect(c[right+' - plain']), effect(c[right+' - '+left])])
    general.append(paired(task, [count[k] for k in ('plain','d_free_0.10','d_act_0.25')],
                          c['d_act_0.25 - d_free_0.10']))
save('sensitivity11', sensitivity)
save('selected11', general)
