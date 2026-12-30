"""Recreate figures and table rows from local trial-level records."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
root=Path(__file__).resolve().parent
src=root/'data'
out=root.parent/'generated'
out.mkdir(parents=True,exist_ok=True)
def load(k): return pd.read_csv(src/(k+'.csv'))
def put(name,rows):
    (out/(name+'.tex')).write_text('\n'.join(' & '.join(map(str,row))+r' \\' if isinstance(row,list) else row for row in rows)+'\n',encoding='utf-8')
def box(x):return f'{x:.2f}'
def sig(x):return '$'+(f'{x:+.2f}' if abs(x)>.0001 else '0.00')+'$'
def interval(l,h):return f'$[{l:.2f}, {h:.2f}]$'
def writefmt(w): return ('%g'%w).replace('0.','.')
s=load('screen')
u=load('pooled')
a=load('intervene')
dev=load('dev')
t=load('tuning')
assert (len(s),len(a),len(u),len(dev))==(28800,13965,16758,9800)
assert s.zero_alias.sum()==8100 and u.zero_alias.sum()==0
keys=['task','goal','seed','index','episode','start','arm']
def match(p,q):
    assert set(p.columns)==set(q.columns)
    pd.testing.assert_frame_equal(p.sort_values(keys).reset_index(drop=True),q[p.columns].sort_values(keys).reset_index(drop=True), check_dtype=False)
match(a,u.query("arm!='direct'"))
match(a.query("group=='cube_old' & arm in ['plain','rdx']").drop(columns='group'),s.query("task=='cube' & arm in ['plain','rdx']"))
for task in ('cube','pusht'):
    initial=set(s.query('task==@task').episode)
    later=set(a.query("task==@task & group!='cube_old'").episode)
    assert not initial & later
    assert not (initial|later)&set(dev.query("task==@task").episode)
assert not set(s.query("task=='reacher'").episode)&set(dev.query("task=='reacher'").episode)
for frame in (s,u):
    assert frame.groupby(['task','goal','episode','start','seed']).t0.nunique().max()==1
    assert (frame.success50>=frame.success25).all()
    assert not frame.duplicated(keys).any()
names={'plain':'Plain CEM','acid':'ACID','rtc':'Round trip','forward':'Forward','dtv':'Noise prediction','rdx':'Denoiser','shuffled':'Shuffled training','raw':'Action RMS'}
names2={'plain':'Plain CEM','rdx':'Matched','masked':'Masked','permuted':'Permuted','free':'Copy only','direct':'Direct prediction'}
sets=['pusht','reacher','cube']
pretty=['PushT','Reacher','Cube']
oldcells=[('pusht','F'),('pusht','M16'),('reacher','F'),('cube','F')]
groups=['push_new','cube_old','cube_new']
grid=sorted(t.weight.unique())
order=['acid','rtc','forward','dtv','rdx','raw']
rows=[]
for j,task in enumerate(sets):
    if j: rows.append(r'\midrule')
    for k,arm in enumerate(order):
        counts=t[(t.task==task)&(t.arm==arm)].sort_values('weight')
        w=counts.sort_values(['successes','weight'],ascending=[False,True]).iloc[0].weight
        assert set(s[(s.task==task)&(s.arm==arm)].weight)=={w}
        values=[]
        for r in counts.itertuples():
            subset=dev[(dev.task==task)&(dev.arm==(arm if r.weight else 'plain'))&(dev.weight==r.weight)]
            assert (len(subset),subset.success50.sum())==(r.trials,r.successes)
            values.append(r'\textbf{'+str(r.successes)+'}' if w==r.weight else str(r.successes))
        rows.append([pretty[j] if not k else '',names[arm]]+values)
put('grid',rows)
rows=[]; arm_means={}
for arm,label in names.items():
    line=[label];vals=[]
    for task,goal in oldcells:
        z=s[(s.task==task)&(s.arm==arm)&(s.goal==goal)]
        assert len(z)==900
        val=z.success50.mean()*100
        vals.append(val)
        line.append(box(val)+(r'$^\circ$' if z.zero_alias.all() else ''))
    arm_means[arm]=(np.mean(vals[:2])+sum(vals[2:]))/3
    rows.append(line+[box(arm_means[arm])])
put('screen',rows)
rows=[]
for arm,label in names.items():
    rows.append([label]+[str(s[(s.task==task)&(s.arm==arm)&(s.goal==goal)].success25.sum())+' / '+str(s[(s.task==task)&(s.arm==arm)&(s.goal==goal)].success50.sum()) for task,goal in oldcells])
put('screenraw',rows)
v=load('validation')
assert len(v)==18 and set(v.best_step)=={100000}
rows=[]
for task,prettyname in zip(sets,pretty):
    val=[box(v[(v.task==task)&(v.condition==condition)].valid_pair_accuracy.mean()*100) for condition in ['true','shuffled_action']]
    rates=[box(100*s[(s.task==task)&(s.arm==arm)].success50.mean()) for arm in ['rdx','shuffled','plain']]
    rows.append([prettyname]+val+rates)
put('validate',rows)
rows=[]
for r in load('screenCI').itertuples():
    assert abs(r.difference_pp-arm_means[r.lhs]+arm_means[r.rhs])<1e-6
    vals=[sig(100*(s[(s.task==task)&(s.arm==r.lhs)].success50.mean()-s[(s.task==task)&(s.arm==r.rhs)].success50.mean())) for task in sets]
    rows.append([names[r.lhs]+' $-$ '+names[r.rhs]]+vals+[sig(r.difference_pp),interval(r.lower_pp,r.upper_pp)])
put('screenCI',rows)
rows=[]
conds=[('push_new',None),('push_new','F'),('push_new','M16'),('cube_old',None),('cube_new',None)]
def panel(group,goal=None):
    return u[(u.group==group)&((u.goal==goal) if goal else True)]
for arm,label in names2.items():
    vec=[panel(g,k).query("arm==@arm").success50 for g,k in conds]
    rows.append([label]+[f'{z.sum()} ({z.mean()*100:.2f})' for z in vec])
put('main',rows)
rows=[]
for arm,label in names2.items():
    vec=[panel(g,k).query("arm==@arm") for g,k in conds]
    rows.append([label]+[str(z.success25.sum())+' / '+str(z.success50.sum()) for z in vec])
put('short',rows)
rows=[]
for arm,label in names2.items():
    vec=[panel(g).query("arm==@arm & t0==0").success50 for g in groups[1:]]
    rows.append([label]+[f'{z.sum()} / {len(z)} ({z.mean()*100:.2f})' for z in vec])
put('unmet',rows)
# The two new LeWorldModel runs share the earlier controls. Append new observations only.
ext=src/'extensions26'
noise_path=ext/'ns-report-9000080'
tune_path=ext/'dgreport-9000105'
transfer_path=ext/'v26-final-report-9000078'
rnd=pd.read_csv(noise_path/'trials.csv').query("arm=='randomized'")
tuned=pd.read_csv(tune_path/'trials.csv').query("arm=='tuned'")
assert (len(rnd),len(tuned))==(2793,993)
assert rnd.weight.eq(.25).all() and tuned.weight.eq(.07).all()
extra_rows=pd.concat([u,rnd,tuned],ignore_index=True)
assert not extra_rows.duplicated(keys).any()
def added_panel(group,goal=None):
    return extra_rows[(extra_rows.group==group)&((extra_rows.goal==goal) if goal else True)]
def add_result_rows(name,rows):
    with (out/(name+'.tex')).open('a',encoding='utf-8') as file:
        for row in rows:
            file.write(' & '.join(map(str,row))+r' \\'+'\n')
rndvec=[added_panel(g,k).query("arm=='randomized'") for g,k in conds]
add_result_rows('main',[['Randomized scores']+[f'{z.success50.sum()} ({z.success50.mean()*100:.2f})' for z in rndvec]])
for arm,label in [('randomized','Randomized scores'),('tuned',r'Direct ($0.07$)')]:
    vec=[added_panel(g,k).query("arm==@arm") for g,k in conds]
    add_result_rows('short',[[label]+[f'{z.success25.sum()} / {z.success50.sum()}' if len(z) else '---' for z in vec]])
    vec=[added_panel(g).query("arm==@arm & t0==0").success50 for g in groups[1:]]
    add_result_rows('unmet',[[label]+[f'{z.sum()} / {len(z)} ({z.mean()*100:.2f})' for z in vec]])
p=pd.read_csv(noise_path/'paired.csv')
rows=[]
for g,goal,label in [('push_new','paired_goals','PushT, both'),('push_new','F','PushT, demo'),('push_new','M16','PushT, controller'),('cube_old','F','Cube, original'),('cube_new','F','Cube (31)')]:
    z=p.query("group==@g & goal==@goal & subset=='all' & rhs=='permuted'")
    r=[label]
    for h in [25,50]:
        v=z[z.horizon==h].iloc[0]
        r.extend([sig(v.difference_pp),interval(v.lower95_pp,v.upper95_pp)])
    rows.append(r+[f'{int(v.lhs_only)} / {int(v.rhs_only)}'])
put('randomized',rows)
v=pd.read_csv(tune_path/'tuning.csv').sort_values('weight')
assert v.weight.tolist()==grid and v.loc[v.successes.idxmax(),'weight']==.07
add_result_rows('grid',[['',r'Direct$^\dagger$']+[r'\textbf{'+str(m.successes)+'}' if m.weight==.07 else str(m.successes) for m in v.itertuples()]])
v=pd.read_csv(tune_path/'results/focus.csv')
rows=[]
for z in v.query("lhs=='free' & rhs=='tuned' & horizon==50").itertuples():
    g=z.group
    y=added_panel(g)
    if z.subset=='initially_unmet': y=y[y.t0==0]
    hits=y.groupby('arm').success50.sum()
    assert (hits.tuned,hits.free)==(z.rhs_hits,z.lhs_hits)
    rows.append([('Original' if g=='cube_old' else 'Further')+(', unmet' if z.subset!='all' else ''),z.arm_trials,hits.direct,hits.tuned,hits.free,sig(z.difference_pp),interval(z.lower95_pp,z.upper95_pp)])
put('tuned',rows)
trans=pd.read_csv(transfer_path/'trials.csv')
adjusted=pd.read_csv(transfer_path/'primary.csv').set_index('rhs')
paired=pd.read_csv(transfer_path/'paired.csv').query("horizon==50 & subset=='all' & lhs=='rdx' & goal=='paired_goals'").set_index('rhs')
assert trans.parity_exact.sum()==trans.decisions.sum()==3283
rows=[];details=[]
for arm in ['rdx','masked','permuted','free','plain']:
    y=trans[trans.arm==arm]
    assert len(y)==516 and y['index'].nunique()==86
    hits=y.groupby('goal').success50.sum()
    if arm=='rdx': cmp=['---','---']
    elif arm=='plain':
        r=paired.loc[arm]
        cmp=[sig(r.difference_pp),interval(r.descriptive_lower95_pp,r.descriptive_upper95_pp)]
    else:
        r=adjusted.loc[arm]
        cmp=[sig(r.difference_pp),interval(r.lower_pp,r.upper_pp)]
    rows.append([names2[arm],hits.F,hits.M16,int(y.success50.sum())]+cmp)
    if arm!='rdx':
        r=paired.loc[arm]
        details.append([names2[arm]]+[sig(r[f'seed_{k}_pp']) for k in (6101,6102,6103)]+[int(r.lhs_only),int(r.rhs_only)])
put('transfer',rows)
put('transfer_seeds',details)
a2=load('factorial').query("checkpoint=='final' & sigma==0.25")
rows=[]
for schedule in ('low','high'):
    for aux in [0,1]:
        cells=[a2[(a2.schedule==schedule)&(a2.contrastive==aux)&(a2.task==task)&(a2.target==target)].iloc[0] for task in sets for target in ('eps','x0')]
        for i in [0,2,4]:
            for seed in range(6101,6104):
                assert cells[i]['action_id_pct_'+str(seed)]<cells[i+1]['action_id_pct_'+str(seed)]
        rows.append([schedule.capitalize(),'Yes' if aux else 'No']+[box(x.action_id_pct) for x in cells])
put('factorial',rows)
rows=[]
dino=load('dino')
for arm in ['plain','acid','rtc','forward','rdx','raw']:
    z=dino[dino.arm==arm]
    assert len(z)==100
    c=z.groupby('goal').success50.sum()
    P=load('dinopairs').query("arm==@arm & horizon==50 & goal=='paired_goals'")
    rows.append([names[arm],int(c.F),int(c.M16),int(z.success25.sum()),int(z.success50.sum())]+(['---','---'] if arm=='plain' else [sig(P.iloc[0].difference_pp),interval(P.iloc[0].lower_pp,P.iloc[0].upper_pp)]))
put('dino',rows)

# Matched comparisons of the two PushT goal sources, post hoc.
z=panel('push_new').pivot(index=['index','seed'],columns=['arm','goal'],values='success50')
assert z.shape==(900,12)
dif=[]
for left,right in [('rdx','permuted'),('rdx','plain'),('masked','permuted'),('free','direct')]:
    yy=z[left]-z[right]
    dif.append((yy.F-yy.M16).groupby('index').mean())
di=np.array(dif).T
rng=np.random.default_rng(20261225)
dr=np.vstack([di[rng.integers(0,300,size=(250,300))].mean(axis=1) for i in range(200)])
vals=100*np.vstack([di.mean(axis=0),np.quantile(dr,[.025,.975],axis=0)])
np.savetxt(out/'by_goal.csv',vals.T,delimiter=',',header='difference,lower95,upper95')
print('Descriptive paired differences, demonstration minus controller',vals.round(2))
# Results plot. The intervals for the PushT follow-up use the adjusted primary table.
axp=load('axpairs')
pri=load('axCI')
df=load('dfpairs')
palette=['#096c73','#ad4927','#3a4f89']
ink='#172c3b'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8.6,'text.color':ink,
                     'axes.labelcolor':ink,'xtick.color':ink,'ytick.color':ink,
                     'pdf.fonttype':42,'axes.linewidth':.6,'pdf.compression':9})
fig,ax=plt.subplots(figsize=(5.65,3.88))
fig.subplots_adjust(left=.302,bottom=.144,right=.681,top=.91)
ys=[9.4,8.4,7.4,5.8,4.8,3.8,2.2,1.2,.2]
ax.set(xlim=(-8.5,23),ylim=(-.53,10.05),xticks=[-5,0,5,10,15,20],yticks=[])
for spine in ax.spines.values():spine.set_visible(False)
ax.grid(axis='x',color='#d9e3e5',lw=.6)
ax.axvline(0,color=ink,lw=.95)
ax.plot([2,2],[6.71,9.42],color='#647689',linestyle=(0,(3,2)),lw=1,zorder=1)
ax.tick_params(length=0,pad=3,labelsize=8.2)
ax.set_xlabel('Matched minus alternative (percentage points)',labelpad=5)
for j,g in enumerate(groups):
    Y=ys[j*3]
    if j: ax.plot([-33,48],[Y+1.06,Y+1.06],color='#c4d2d7',lw=.65,clip_on=False)
    ax.text(-33,Y+.36,['PushT  ·  300 new starts','Cube  ·  300 original starts','Cube  ·  31 further starts'][j],
            weight='bold',size=8.6,clip_on=False,va='bottom')
    ax.text(48,Y+.36,['98.33% CI','95% CI','95% CI'][j],weight='bold',ha='right',size=8.2,clip_on=False,va='bottom')
    for k,target in enumerate(['masked','permuted','free']):
        y=ys[j*3+k]-.33
        if not j:
            r=pri[pri.rhs==target].iloc[0]
            m,l,h=r.difference_pp,r.lower_pp,r.upper_pp
        else:
            r=axp.query("group==@g & subset=='all' & horizon==50 & lhs=='rdx' & rhs==@target").iloc[0]
            m,l,h=r.difference_pp,r.descriptive_lower95_pp,r.descriptive_upper95_pp
        ax.text(-31.8,y,['Masked','Permuted','Copy only'][k],va='center',size=8.3)
        ax.plot([l,h],[y,y],color=palette[k],lw=1.6,solid_capstyle='round')
        ax.plot(m,y,['o','s','D'][k],ms=5.3,color=palette[k],markeredgewidth=.55,markeredgecolor='white')
        ax.text(31.3,y,f'{m:+.2f}'.replace('-','−'),ha='right',va='center',size=8.45,weight='bold')
        ax.text(48.5,y,f'[{l:.2f}, {h:.2f}]'.replace('-','−'),ha='right',va='center',size=8.55)
fig.savefig(out/'comparisons.pdf',bbox_inches='tight',pad_inches=.025)
plt.close(fig)
# Single intervention diagram.
fig,ax=plt.subplots(figsize=(5.65,2.04))
fig.subplots_adjust(left=0,bottom=0,right=1,top=1)
ax.set(xlim=(0,565),ylim=(0,204))
ax.axis('off')
def boxdraw(x,y,w,h,t,c,fc,weight='normal'):
    p=FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.5,rounding_size=4',
                     lw=.85,facecolor=fc,edgecolor=c)
    ax.add_patch(p)
    ax.text(x+w/2,y+h/2,t,va='center',ha='center',size=8.5,weight=weight,color=c,linespacing=1.28)
def arrow(x1,y1,x2,y2,c=ink):
    ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle='-|>',mutation_scale=9.4,lw=1,color=c,shrinkA=0,shrinkB=1))
teal=palette[0];rust=palette[1]
ax.text(2,189,'World model always receives the proposed commands',weight='bold',size=9.1,color=ink)
boxdraw(2,120,87,51,'Candidate\nplan  $a_i$',ink,'#f3f6f7')
boxdraw(122,120,116,51,'Frozen\nLeWorldModel',ink,'#f3f6f7')
boxdraw(270,120,136,51,'Predicted states\nfor plan  $i$',ink,'#f3f6f7')
boxdraw(441,120,121,51,'Distance\nto goal',ink,'#f3f6f7')
for x1,x2 in [(90,121),(239,269),(407,440)]:arrow(x1,145,x2,145)
ax.text(2,87,'Change only this input',weight='bold',size=9.1,color=rust)
boxdraw(2,5,236,64,'Matched $a_i$     /     Masked  $\\varnothing$\nPermuted $a_j$  from another plan',rust,'#fff6ee')
boxdraw(270,5,136,64,'Same trained\ndenoiser',teal,'#eef7f7')
boxdraw(441,5,121,64,'Transition\npenalty',teal,'#eef7f7')
arrow(239,37,269,37,rust)
arrow(407,37,440,37,teal)
arrow(338,119,338,70,teal)
ax.text(501,94,'+',weight='bold',size=14,va='center',ha='center')
fig.savefig(out/'scheme.pdf',bbox_inches='tight',pad_inches=.015)
plt.close(fig)
# Two different action-free predictions compared to a single baseline per condition.
fig,ax=plt.subplots(figsize=(5.65,1.99))
fig.subplots_adjust(left=.26,bottom=.25,top=.78,right=.975)
for side in ax.spines.values():side.set_visible(False)
ax.set(xlim=(66,94),ylim=(-.6,3.55),xticks=[70,75,80,85,90],yticks=[3,2,1,0],
       yticklabels=['PushT, demo','PushT, controller','Cube, original','Cube (31)'])
ax.tick_params(length=0,pad=4)
ax.grid(axis='x',lw=.6,color='#d1dce0')
for j,(g,k) in enumerate(conds[1:]):
    vec=added_panel(g,k).groupby('arm').success50.mean()*100
    xs=[vec[ar] for ar in ('plain','tuned' if g.startswith('cube') else 'direct','free')]
    y=3-j
    ax.plot([min(xs),max(xs)],[y,y],color='#adbfc7',lw=1.0,zorder=1)
    for i,(ma,col,lab) in enumerate(zip(['|','s','o'],[ink,palette[1],palette[0]],['Plain CEM','Direct prediction','Copy only'])):
        ax.plot(xs[i],y,marker=ma,markersize=(10 if i==0 else 6),color=col,markeredgecolor=col if i==0 else 'white',markeredgewidth=1.6 if i==0 else .7,lw=0,label=lab if not j else None,zorder=2+i)
ax.legend(frameon=False,loc='lower center',bbox_to_anchor=(.36,1.02),ncol=3,handlelength=1,handletextpad=.45,columnspacing=1.3,fontsize=8.4)
ax.set_xlabel('Success within 50 commands (%)',labelpad=3)
fig.savefig(out/'direct.pdf',bbox_inches='tight',pad_inches=.025)
plt.close(fig)
print('Verified linked trials and weights. Figures and table rows written.')

di=load('permutation')
key=['task','goal','index','seed']
assert not di.duplicated(key+['round']).any()
assert set(di['round'])=={1,10,20,30} and len(di)==2793*4 and not di.identical.any()
di=di.merge(u.query("arm=='permuted'"),on=key,validate='m:1')
assert len(di)==2793*4
di.groupby(['group','goal','round']).agg({'rms':'median','replacements':'mean','identical':'sum'}).to_csv(out/'rounds.csv')
rows=[]
for g,lab in zip(groups,['PushT','Cube, original','Cube (31)']):
    z=di.query('group==@g').groupby('round').agg({'rms':'median','replacements':'mean'})
    rows.append([lab]+[f'{x:.3f}' for x in z.rms]+[box(x) for x in z.replacements])
put('rounds',rows)
v=load('replay')
rows=[]
for arm in ['plain']+order:
    line=[names[arm]]
    for task,goal in oldcells:
        r=v.query('task==@task & arm==@arm & goal==@goal').iloc[0]
        line.append('Plain' if r.alias else f'{r.lost} / {r.ever}')
    rows.append(line)
put('replay',rows)
print('Diagnostics verified.')
