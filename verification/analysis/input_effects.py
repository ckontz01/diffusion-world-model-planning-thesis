"""Generate tables and the paired gain display from the verified estimates."""
from pathlib import Path
from types import SimpleNamespace
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import pandas as pd

base=Path(__file__).resolve().parent
study=base/'data/inputs26'
folder,=study.glob('i7results-*')
dest=base.parent/'generated'
dest.mkdir(exist_ok=True,parents=True)
estimates=pd.read_csv(folder/'estimates.csv',dtype={'seed':str})
assert len(estimates)==816 and estimates.leading.sum()==3
v=pd.read_csv(folder/'validation.csv')
assert len(v)==72
def find(task,key,goal=None,seed='all',h=50):
    if goal is None:goal='all' if task=='pusht' else 'F'
    t=estimates
    sel=t[(t.seed==str(seed))&(t.task==task)&(t.horizon==h)&(t.contrast==key)&(t.goal==goal)]
    assert len(sel)==1,(task,key,goal,seed,h)
    return sel.iloc[0]
def output(name,rows):
    with (dest/(name+'.tex')).open('w',encoding='utf-8') as fp:
        for record in rows:fp.write(' & '.join(str(x) for x in record)+r' \\'+'\n')
def effect(r,adj=False):
    a,b=(r.low_adj,r.high_adj) if adj else (r.low95,r.high95)
    return ['$%+.2f$'%r.estimate,f'$[{a:.2f},{b:.2f}]$']
def count(task,key,goal=None,**kw):return int(find(task,key,goal,**kw).successes)
groups=[('cube','F','Cube'),('pusht','all','PushT'),('pusht','F','Demonstration'),('pusht','M16','Controller')]
arms=['p_free','p_act','d_free','d_act']
labels=['Neither','Commands only','Copy only','Both']
output('factorboth',[[label,*[count(t,a,g) for a in ['plain',*arms]],*effect(find(t,'command_by_copy',g))] for t,g,label in groups])
output('commandgains',[[label,*effect(find(t,'p_act - p_free',g)),*effect(find(t,'d_act - d_free',g))] for t,g,label in groups])
output('noiselevels',[[name,count('cube','d_free_s'+sig),count('cube','d_act_s'+sig),*effect(find('cube','d_act_s'+sig+' - d_free_s'+sig))] for sig,name in [('025','0.25'),('1','1'),('4','4')]])
tests=[('pusht','command_by_copy','PushT, difference in command gains'),
       ('cube','randomized - permuted','Cube, reassignment minus permutation'),
       ('cube','noise_high_minus_low','Cube, command gain at 4 minus 0.25')]
output('newtests',[[label,*effect(find(t,key)),effect(find(t,key),True)[1]] for t,key,label in tests])
output('newval',[[label,desc,*[f'{s:.5f}' for s in v[(v.task==task)&(v.arm==arm)].groupby('sigma').mse.mean().values]]
                 for task,label in [('cube','Cube'),('pusht','PushT')] for arm,desc in zip(arms,labels)])
output('cubecorrupt',[[name,*[count('cube',a) for a in keys],*effect(find('cube',keys[-1]+' - '+keys[2]))] for name,keys in [
    ('Original',['rdx','masked','permuted','randomized']),('Both inputs',['d_act','d_act_zero','d_act_perm','d_act_randomized'])]])
for task,label,keys in [
    ('pusht','pushfollow',[('plain','Plain CEM'),*zip(arms,labels)]),
    ('cube','cubefollow',[('randomized','Original, randomized'),('d_act_zero','Both, zero commands'),('d_act_perm','Both, permuted'),('d_act_randomized','Both, randomized'),*[(a+'_s'+s,n+', $'+x+'$') for a,n in [('d_free','Copy only'),('d_act','Both')] for s,x in [('025','0.25'),('1','1'),('4','4')]]])]:
    output(label,[[title,count(task,a,h=25),count(task,a),*[count(task,a,seed=k) for k in (6101,6102,6103)]] for a,title in keys])
output('followseeds',[[label,*[effect(find(task,key,seed=seed))[0] for seed in range(6101,6104)],*effect(find(task,key,h=25))] for task,key,label in tests])
diagonal=json.loads((base/'data/follow27/cd27-results-9001648/analysis.json').read_bytes())['all']['command50']['contrasts']
display=[groups[0],('diagonal',None,'Cube-Diagonal'),*groups[1:]]
def figure_effect(task,key,g):
    if task!='diagonal':return find(task,key,g)
    gain=diagonal[{'p_act - p_free':'commands_without_copy','d_act - d_free':'commands_with_copy'}[key]]
    lo,hi=gain['95pct']
    return SimpleNamespace(estimate=gain['points'],low95=lo,high95=hi)
ink='#172d40'
series=[('p_act - p_free','Without a noisy copy','#984623','s'),('d_act - d_free','With a noisy copy','#006c72','o')]
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8.9,'text.color':ink,'axes.labelcolor':ink,
                     'xtick.color':ink,'ytick.color':ink,'pdf.fonttype':42,'axes.linewidth':.6})
fig,ax=plt.subplots(figsize=(5.65,2.2))
fig.subplots_adjust(left=.245,right=.979,top=.835,bottom=.212)
ax.set_ylim(-.5,4.55)
ax.set_yticks([4,3,2,1,0],['Cube','Cube-Diagonal','PushT, both goals','Demonstration','Controller'])
ax.tick_params(length=0,pad=4,labelsize=8.5)
for tick in ax.get_yticklabels()[:3]:tick.set_weight('bold')
ax.set_axisbelow(True)
ax.grid(axis='x',color='#e4e9ec',lw=.55)
ax.axvline(0,color='#687685',lw=.85)
ax.axhline(1.5,color='#dee3e8',lw=.65,zorder=0)
ax.spines[['left','right','top']].set_visible(False)
ax.spines['bottom'].set_color('#aab7bf')
ax.set_xlabel('Gain from supplying commands (percentage points)',labelpad=3)
handles=[]
for j,(key,label,color,marker) in enumerate(series):
    for i,(task,g,name) in enumerate(display):
        q=figure_effect(task,key,g)
        y=4-i+(.142 if j==0 else -.142)
        ax.plot([q.low95,q.high95],[y,y],color=color,lw=1.45,solid_capstyle='round')
        ax.plot(q.estimate,y,marker=marker,ms=5.8,color=color,mec='white',mew=.55)
    handles.append(Line2D([],[],label=label,marker=marker,ms=5.8,color=color,lw=1.45))
ax.margins(x=.065)
fig.legend(handles=handles,ncol=2,loc='upper center',frameon=False,bbox_to_anchor=(.56,1.02),fontsize=8.9,columnspacing=2.3)
fig.savefig(dest/'commandgains.pdf',metadata={'CreationDate':None,'ModDate':None})
plt.close(fig)
