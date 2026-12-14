from pathlib import Path
import numpy as np
import json

root=Path(__file__).resolve().parent


def readj(p):
    return json.loads(p.read_bytes())


def fmt(x,sign=False):
    return (f"{x:+.2f}" if abs(x)>.00001 and sign else f"{x:.2f}")


def rows():
    body=[]
    for group,label,prefix in [('original','Le-WM, PushT','Le'),('dino','DINO-WM, PushT','DINO'),('cube','Le-WM, Cube','Cube')]:
        path=root/group/('budget' if group=='original' else 'data')
        r=readj(path/'results.json')
        with np.load(path/('budget.npz' if group=='original' else 'paired.npz'),allow_pickle=False) as t:
            y=t['success'].astype(int)
            names=t['arms'].tolist()
            cells=t['goals'].tolist()
        assert y.shape[:3]==(400,len(cells),3)
        if body:body.append(r'\midrule')
        for g,goal in enumerate(cells):
            totals=y[:,g].sum(axis=(0,1))
            p,q,z=[totals[names.index(arm)] for arm in ['vp_k300','diff9000','vp_refine']]
            if group=='original':
                delta,lo,hi=r['followup']['contrasts']['vp_refine - diff9000'][g]
            else:
                x=r['contrasts'][prefix+'_'+goal]
                delta=x['pp']
                lo,hi=x['ci95']
            assert abs((z-q)/12-delta)<1.e-10
            body.append(' & '.join([label if g==0 else '',goal if goal!='Fr' else r'$\mathrm{F}_r$',
                                    fmt(p/12),fmt(q/12),fmt(z/12),'$'+fmt(delta,True)+'$',
                                    '$['+fmt(lo)+r',\,'+fmt(hi)+']$'])+r' \\')
    body.append(r'\bottomrule')
    return '\n'.join(body)+'\n'


if __name__=='__main__':print(rows(),end='')
