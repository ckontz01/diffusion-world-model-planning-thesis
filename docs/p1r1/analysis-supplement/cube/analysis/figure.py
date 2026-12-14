"""Plot the main and supporting conditional intervals. Requires matplotlib and NumPy."""
from pathlib import Path
import math, json, argparse
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

ROOT=Path(__file__).resolve().parents[1]
ink='#182635'
muted='#465b6a'
colors={'Cube':'#005F87','Cube25':'#A0491B'}
names={'Cube':'50 actions','Cube25':'25 actions'}
positions=[(0.858,0.758),(0.588,0.488),(0.318,0.218)]


def signed(v):
    return f'{v:+.2f}'.replace('-','−') if abs(v)>0.00001 else '0.00'


def plot(source, dest):
    d=json.loads(source.read_text(encoding='utf-8'))
    stats=d['contrasts']
    content=[]
    for group,goal in enumerate(['Fr','P','shift']):
        for a,label in enumerate(['Cube','Cube25']):
            m=stats[label+'_'+goal]
            content.append((positions[group][a],label,m['pp'],*m['ci95']))
    data_min=min([row[-2] for row in content]+[0])
    data_max=max([row[-1] for row in content]+[0])
    pad=max(1., (data_max-data_min)*.09)
    xmin,xmax=data_min-pad,data_max+pad
    plt.rcParams.update({'font.family':'DejaVu Sans','axes.unicode_minus':True,
                         'svg.fonttype':'none','font.size':10,'text.color':ink})
    fig=plt.figure(figsize=(11.4,6.08),facecolor='white')
    ax=fig.add_axes((.323,.192,.375,.595))
    ax.set_xlim(xmin,xmax)
    ax.set_ylim(.105,.962)
    ax.set_facecolor('none')
    ax.spines[:].set_visible(False)
    ax.set_yticks([])
    ax.xaxis.set_major_locator(MaxNLocator(nbins=6,steps=[1,2,2.5,5,10]))
    ax.tick_params(axis='x',length=0,labelsize=9.6,colors=muted,pad=6)
    ax.set_axisbelow(True)
    ax.grid(axis='x',color='#dfe6e9',linewidth=.75)
    ax.axvline(0,color='#536877',linewidth=1.15,zorder=1)
    def yfig(y):
        return .192+.595*((y-.105)/(.962-.105))
    fig.add_artist(Rectangle((.027,yfig(.128)),.946,yfig(.395)-yfig(.128),
                             transform=fig.transFigure,facecolor='#f1f5f7',edgecolor='none',zorder=-1))
    fig.text(.037,.922,'Le-WM on Cube after 300 diffusion proposals',fontsize=18,weight='bold',ha='left')
    fig.text(.037,.862,'Both policies score 9,000 candidates per decision. Positive within-goal values favor switching to CEM.',
             fontsize=10.6,color=muted)
    for x,label in [(.038,'Goal set'),(.205,'Through'),(.325,'Switch to CEM minus more diffusion'),(.726,'Difference [95% CI], pp')]:
        fig.text(x,.793,label,fontsize=9.6,weight='bold',color=muted)
    for yy in [.77,yfig(.673),yfig(.403),yfig(.13)]:
        fig.add_artist(Line2D([.033,.965],[yy,yy],color='#c7d2d9',linewidth=.85,transform=fig.transFigure))
    texts=[('Fr','Demonstration'),('P','Scripted push'),('P minus Fr','Change in difference')]
    for group,(label,sub) in enumerate(texts):
        y=yfig(np.mean(positions[group]))
        fig.text(.038,y+.018,label,fontsize=11.6,weight='bold',va='center')
        fig.text(.038,y-.021,sub,fontsize=9.4,color=muted,va='center')
    for y,model,point,low,high in content:
        col=colors[model]
        tag='o' if model=='Cube' else 's'
        ax.plot([low,high],[y,y],color=col,linewidth=2,solid_capstyle='round',zorder=3)
        ax.plot([low,high],[y,y],linestyle='none',marker='|',markersize=7,markeredgewidth=1.25,color=col,zorder=3)
        ax.plot([point],[y],marker=tag,linestyle='none',color=col,markersize=7,markeredgewidth=.9,
                markeredgecolor='white',zorder=4)
        fig.text(.205,yfig(y),names[model],fontsize=10.5,weight='bold',color=col,va='center')
        fig.text(.787,yfig(y),signed(point),fontsize=10.8,ha='right',weight='bold',va='center',
                 color=ink,family='DejaVu Sans Mono')
        fig.text(.794,yfig(y),f'[{signed(low)}, {signed(high)}]',fontsize=9.8,va='center',
                 color=muted,family='DejaVu Sans Mono')
    fig.text(.038,.085,'All 400 starts and three training blocks. Intervals resample starts jointly and condition on the fitted blocks.',
             fontsize=9.2,color=muted)
    fig.text(.038,.043,'Success through action 25 reflects the first decision. A narrow interval at the ceiling cannot establish equivalence.',
             fontsize=9.2,color=muted)
    fig.savefig(dest,dpi=190,facecolor='white')
    fig.savefig(dest.with_suffix('.svg'),facecolor='white',metadata={'Date':None})
    plt.close(fig)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results',type=Path,default=ROOT/'data'/'results.json')
    parser.add_argument('--out',type=Path,default=ROOT/'continuation.png')
    args=parser.parse_args()
    plot(args.results,args.out)
