"""Generate the transfer tables and result companion from the paired estimates."""
from pathlib import Path
import pandas as pd
import numpy as np
A=Path(__file__).resolve().parent
D=A/'data/transfer27'
T=A.parent/'generated'
goals=[('replay','F','Replay, demonstration'),('replay','M16','Replay, controller'),('anygoal','Antigoal','Antigoal'),('anygoal','StackT','StackT')]
a=['plain','p_free','p_act','d_free','d_act']
def tables():
    estimates=pd.read_csv(D/'analysis/estimates.csv')
    q=estimates[estimates.horizon==50].set_index(['study','goal','contrast'])
    def fmt(r,adj=False,latex=True):
        p=r.estimate
        lo,hi=(r.low_adj,r.high_adj) if adj else (r.low95,r.high95)
        assert np.isfinite([p,lo,hi]).all()
        v=f'{p:+.2f} [{lo:.2f}, {hi:.2f}]'
        return ('$'+v.replace(' [',r'\,[').replace(', ',',')+'$') if latex else v
    def write(n,rows):
        (T/(n+'.tex')).write_bytes(''.join(' & '.join(x)+r' \\'+'\n' for x in rows).encode())
    counts=[]; effects=[]; pri=[]; md=[]
    for s,g,name in goals:
        def r(x):return q.loc[s,g,x]
        nums=[str(int(r(k).successes)) for k in a]
        brief=[fmt(r(k)) for k in ('p_act - p_free','d_act - d_free')]
        counts.append([name,*nums,*brief])
        effects.append([name.replace('Replay, demonstration','Demonstration').replace('Replay, controller','Controller')]+[fmt(r(k+' - plain')) for k in a[1:]])
        md.append('| '+' | '.join([name,*nums,*(fmt(r(k),False,False) for k in ('p_act - p_free','d_act - d_free','command_by_copy'))])+' |')
    for s,g,label in [('replay','M16','Replay controller'),('anygoal','mean','Equal mean across the two AnyGoal sets')]:
        v=q.loc[s,g,'d_act - d_free']
        assert v.leading==1
        pri.append(label+' | '+fmt(v,True,False))
    write('transfercounts',counts)
    write('transfereffects',effects)
    j=pd.read_csv(D/'slurm.psv',sep='|')
    h=j[j.AllocTRES.str.contains('gres/gpu=1',na=False)].ElapsedRaw.sum()/3600
    return """
## Tests of the frozen verifier fits on 27 December

We evaluated the same 12 PushT fits, three for each input condition. The first experiment replayed the 300 paired starts of the original action intervention. The second used 300 windows each from two external PushT datasets previously evaluated in the companion study. The studies add 18,000 executions and 40 pilot trials. The repeat of a previously run control does not increase the number of independent starts.

The two command effects below were fixed in a private plan. Both compare the two networks that see the noisy change at weight 0.25, with the command-free success rate subtracted from the command-conditioned rate at 50 commands, in percentage points. Intervals use a Bonferroni correction across the two comparisons.

| Comparison | Effect [97.5% interval] |
| --- | ---: |
""" + ''.join('| '+r+' |\n' for r in pri) + """
Each success count is out of 900. All three fits remain together within a sampled start. The last three columns use descriptive 95% intervals. The interaction subtracts the command gain with a copy from the gain without it.

| Sample | Plain | State | State and command | State and copy | All | Gain without copy | Gain with copy | Interaction |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
""" + '\n'.join(md) + """

| Success relative to plain CEM, points | State | State and command | State and copy | All |
| --- | ---: | ---: | ---: | ---: |
""" + '\n'.join('| '+' | '.join(row)+' |' for row in effects).replace('$','').replace(r'\,',' ') + f"""

The allocation for these two studies and their pilots was {h:.2f} GPU-hours. The earlier matched denoiser used additional masking, a missing-command flag and a comparison loss. Plain CEM and the command-free denoiser reproduced all 1,800 archived plan hashes each. The command benefit on the replayed controller starts differed by +1.67 points [−0.44, 3.89] between the two training procedures. With the same four networks, the replayed controller effect was 4.78 points smaller than on the separate factorial sample (difference −4.78 [−9.11, −0.33]). These secondary intervals are descriptive. Across the external tasks the command-conditioned denoiser averaged −1.00 points [−3.56, 1.56] relative to plain search. Omitting three flagged StackT windows gave a mean command benefit of +5.06 [2.72, 7.40] points with equal weight on the two datasets. No new weights were fitted in these checks. See analysis/transfer27/PLAN.md and analysis/data/transfer27 for the private plan, recorded outcomes and start-level estimates.
"""
if __name__=="__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    print(tables())
