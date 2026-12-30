"""Typeset the two planned checks, using archived estimates verified from the trials."""
from pathlib import Path
import json
import sys
A=Path(__file__).resolve().parent
DATA=A/'data/follow27'
def load(path):return json.loads((DATA/path).read_bytes())
def interval(v):return f'[{v[0]:.2f},{v[1]:.2f}]'
def effect(row,k,joined=False):
    c=row['contrasts'][k]
    est=c['points'] if 'points' in c else c['pp']
    ci=interval(c.get('95pct',c.get('ci95')))
    return [f'$' + f'{est:+.2f}' + r'\,'+ci+'$'] if joined else [f'$' + f'{est:+.2f}$',f'$' + ci+'$']
def write(dest):
    dest.mkdir(exist_ok=True,parents=True)
    cube=load('cd27-results-9001648/analysis.json')
    push=load('pt27-stats-9001809/analysis.json')['endpoints']
    selected=load('pt27-results-9001635/choice.json')
    rows=[('Cube-Diagonal',cube['all']['command50']),('PushT, tuned',push['pooled50']),
          ('Demonstration',push['F50']),('Controller',push['M1650'])]
    arms=['plain','p_free','p_act','d_free','d_act']
    def out(file,values):
        dest.joinpath(file+'.tex').write_bytes(''.join(' & '.join(map(str,row))+r' \\'+'\n' for row in values).encode())
    def counts(row):
        return [row['successes'][a] for a in arms]
    def gains(row,joined=False):
        return [*effect(row,'commands_without_copy',joined),*effect(row,'commands_with_copy',joined)]
    def both(ix):
        return [[rows[i][0], *counts(rows[i][1]), *effect(rows[i][1],'interaction')] for i in ix]
    out('diagonal10',both([0]))
    out('tuned10',both([1]))
    out('tunedgoals10',both([2,3]))
    out('diagonalgains10',[[rows[0][0],*gains(rows[0][1])]])
    out('tunedgains10',[[rows[1][0],*gains(rows[1][1])]])
    out('checks10',[[name,*counts(row),*gains(row,True)] for name,row in rows if name!='PushT, tuned'])
    for old,new,filename in [('factorboth','diagonal10','factorplus10'),('commandgains','diagonalgains10','gainsplus10')]:
        lines=(dest/(old+'.tex')).read_text(encoding="utf-8").splitlines()
        assert len(lines)==4 and lines[0].startswith('Cube &')
        lines.insert(1,(dest/(new+'.tex')).read_text(encoding="utf-8").strip())
        dest.joinpath(filename+'.tex').write_bytes(('\n'.join(lines)+'\n').encode())
    ws=[0,.005,.04,.07,.10,.25,.5,1,2]
    grid=[]
    for arm,label in zip(arms[1:],['State only','Commands','Copy only','Both']):
        c={float(w):n for w,n in selected['counts'][arm].items()}
        w0=selected['weights'][arm]
        assert w0==min(ws,key=lambda w:(-c[w],w))
        grid.append([label,*[r'\textbf{'+str(c[w])+'}' if w==w0 else c[w] for w in ws],f'{w0:.2f}'])
    out('grid10',grid)
if __name__=='__main__':
    write(Path(sys.argv[1]) if len(sys.argv)>1 else A.parent/'generated')
