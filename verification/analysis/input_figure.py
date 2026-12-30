"""Reproduce the two matched comparisons at the common weight in Figure 1."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

base = Path(__file__).resolve().parent
raw = pd.read_csv(base / 'data/factor26/trials.csv')
wide = raw.pivot(index=['index','seed'],columns='arm',values='success50')
assert wide.shape==(900,13) and not wide.isna().any().any()
pct = wide.mean()*100
assert raw[raw.arm.isin(['p_free','p_act','d_free','d_act'])].weight.eq(.25).all()
ink = '#172d40'
line = '#748492'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8.9,'text.color':ink,
                     'axes.labelcolor':ink,'xtick.color':ink,'ytick.color':ink,
                     'pdf.fonttype':42,'axes.linewidth':.6,'pdf.compression':9})
fig, axes = plt.subplots(1,2,figsize=(5.65,1.94),sharey=True)
fig.subplots_adjust(left=.105,right=.992,bottom=.18,top=.81,wspace=.13)
for i, (kind, title, hue, marker) in enumerate([
    ('p','Noisy change withheld','#974426','s'),
    ('d','Noisy change supplied','#006c72','o')]):
    ax=axes[i]
    ax.set_xlim(-.36,1.36)
    ax.set_ylim(44,88)
    ax.set_yticks([50,60,70,80])
    ax.set_xticks([0,1],['No commands','Commands'])
    ax.tick_params(length=0,pad=3,labelsize=8.5)
    ax.grid(axis='y',color='#e4e9ec',lw=.55)
    ax.spines[['left','right','top']].set_visible(False)
    ax.spines['bottom'].set_color('#aab7bf')
    ax.set_title(title,fontsize=9.4,color=ink,weight='bold',pad=6)
    if i==0:ax.set_ylabel('Success (%)',labelpad=4)
    ax.axhline(pct.plain,color=line,linewidth=.9,ls=(0,(3,2)))
    ax.text(1.34,pct.plain-1.6,f'Plain CEM {pct.plain:.1f}%',ha='right',va='top',color='#46576a',fontsize=8)
    y = [pct[kind+'_free'],pct[kind+'_act']]
    ax.plot([0,1],y,marker=marker,ms=6.6,color=hue,lw=1.7,mec='white',mew=.7,zorder=3)
    for x,val in enumerate(y):
        ax.text(x-(.11 if i==0 and x==0 else 0),val+2.2,f'{val:.1f}%',ha='center',va='bottom',color=hue,fontsize=9.2,weight='bold')
dest=base.parent/'generated'
dest.mkdir(exist_ok=True,parents=True)
fig.savefig(dest/'inputs.pdf',metadata={'CreationDate':None,'ModDate':None})
plt.close(fig)

# Tabulate the complete development grid, cumulative outcomes and paired checks.
import json
folder=base / 'data/factor26'
choice=json.loads((folder/'choice.json').read_text())
arms=['p_free','p_act','d_free','d_act']
def rows(name,data):
    with (dest/(name+'.tex')).open('w',encoding='utf-8') as fp:
        for record in data:
            fp.write(' & '.join(str(v) for v in record)+r' \\'+'\n')
def chosen(arm, w, n):
    return r'\textbf{'+str(n)+'}' if float(w)==choice['weights'][arm] else n
assert all(list(map(float,choice['counts'][a]))==[0,.005,.04,.07,.1,.25,.5,1,2] for a in arms)
rows('cubegrid',[[('Supplied' if a[0]=='d' else 'Withheld'),('Yes' if a.endswith('act') else 'No'),
                  *[chosen(a,w,num) for w,num in choice['counts'][a].items()]] for a in arms])
def counts(arm,label):
    subset=raw[raw.arm==arm]
    assert len(subset)==900 and subset.weight.nunique()==1
    return [label,str(float(subset.weight.iloc[0])).lstrip('0') if arm!='plain' else 0,
            subset.success25.sum(),subset.success50.sum(),*subset.groupby('seed').success50.sum().tolist()]
labels=['Neither additional input','Commands only','Copy only','Both inputs']
rows('cubetrials',[counts('plain','Plain CEM')]+[counts(a,l) for a,l in zip(arms,labels)])
rows('cubeextra',[counts('p_free_opt',labels[0]),counts('d_act_opt',labels[-1])])
rows('cubeold',[counts(a,l) for a,l in zip(['rdx','masked','permuted'],
                   ['Matched','Masked','Permuted'])])
data=pd.read_csv(folder/'analysis/contrasts.csv',dtype={'seed':str})
def effect(s,te,sd,h):
    r=data[(data.setting==s)&(data.tier==te)&(data.seed==sd)&(data.horizon==h)]
    assert len(r)==1
    row=r.iloc[0]
    return [f'{row.difference_pp:.2f}',f'$[{row.lower95_pp:.2f},{row.upper95_pp:.2f}]$']
groups=[('All, command 50','all','all',50),('All, command 25','all','all',25),
        ('P2 (250 starts)','P2','all',50),('P3 (50 starts)','P3','all',50)]
groups += [('Seed '+str(seed),'all',str(seed),50) for seed in [6101,6102,6103]]
rows('cubechecks',[[l,*effect('fixed',te,sd,h),*effect('development',te,sd,h)] for l,te,sd,h in groups])

# Main text tables at the primary horizon.
paired=pd.read_csv(folder/'analysis/paired.csv',dtype={'seed':str})
sel=paired[(paired.tier=='all')&(paired.seed=='all')&(paired.horizon==50)]
def comparison(prefix,suffix):
    a=prefix+'_act'+suffix
    b=prefix+'_free'+suffix
    record=sel[(sel.lhs==a)&(sel.rhs==b)]
    assert len(record)==1
    r=record.iloc[0]
    return ['' if prefix=='d' else ('Common' if suffix=='' else 'Separate'),
            'Supplied' if prefix=='d' else 'Withheld',
            wide[b].sum(),wide[a].sum(), f'${r.difference_pp:+.2f}$',
            f'$[{r.lower95_pp:.2f},{r.upper95_pp:.2f}]$']
for suffix,stem in [('', 'common'),('_opt','separate')]:
    rows(stem+'inputs',[comparison(p,suffix) for p in ['p','d']])
old=pd.read_csv(folder.parent/'pooled.csv')
def older(label,records):
    arms=['plain','rdx','masked','permuted','free']
    counts=records.groupby('arm').success50.agg(['size','sum']).loc[arms]
    assert counts['size'].nunique()==1
    return [label, f"{counts['size'].iloc[0]:,}",*[f"{v:,}" for v in counts['sum']]]
rows('oldcubecontrols',[
    older('Cube, original',old[old.group=='cube_old']),
    older('Cube, 31 further starts',old[old.group=='cube_new']),
    older('Cube, 300 unmet starts',raw)])
push=old[old.group=='push_new']
rows('pushtcontrols',[older('PushT, demonstrations',push[push.goal=='F']),
                      older('PushT, controller',push[push.goal=='M16']),
                      older('PushT, both',push)])
