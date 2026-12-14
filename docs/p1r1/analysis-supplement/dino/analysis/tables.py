"""Render the tables from the checked summaries. Use --build to save Tables.md."""
from pathlib import Path
import numpy as np
import json, sys

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'


def load(name):
    return json.loads((DATA/(name+'.json')).read_bytes())


def fmt(x):
    return f'{x:+.2f}'.replace('-','−') if abs(x)>=.005 else '0.00'


def interval(a):
    return '['+', '.join(map(fmt,a))+']'


def detail(a):
    return fmt(a['pp'])+' '+interval(a['ci95'])


def table(header, rows):
    def line(row):
        return '| '+' | '.join(str(q) for q in row)+' |'
    return '\n'.join([line(header),line([':---']+['---:']*(len(header)-1))]+[line(x) for x in rows])


def report():
    r=load('results')
    c=load('compute')
    audit=load('audit')
    raw=load('validation')
    diag=load('diagnostics')
    keys=r['contrasts']
    subset=r['neither_initially_met']
    cube='Cube_shift' in keys
    pref='Cube' if cube else 'DINO'
    goals=['Fr','P'] if cube else ['F','M16']
    cells=goals+['shift']
    methods=[('vp_k300','D300'),('diff9000','D9k'),('vp_refine','D+CEM')]
    if cube:methods.append(('cem_best','CEM best'))
    title='Le-WM on Cube' if cube else 'DINO-WM on PushT'
    cell_text=('Fr uses rendered demonstration targets and P uses scripted push targets.' if cube else
               'F uses rendered demonstration targets and M16 uses targets reached by a random controller after 16 actions.')
    change=goals[1]+' minus '+goals[0]
    sections=['# '+title+' | numerical results',
        'Each goal and policy has 1,200 episodes from 400 starts and three fixed blocks. '+cell_text+
        ' Success requires a hit after an action. The episode ends on the first hit or after action 50.',
        '## Success counts and percentages']
    rates=[]
    for g in goals:
        for a,label in methods:
            x=r['goals'][g][a]
            rates.append([g+' · '+label, f"{x['successes']:,} ({x['success_percent']:.2f}%)",
                      f"{x['hits25']:,} ({x['hits25_percent']:.2f}%)"]+[f"{y:.2f}%" for y in x['block_percent']])
    sections.append(table(['Goal and policy','Through 50','Through 25','6101 at 50','6102 at 50','6103 at 50'],rates))
    sections+=['## Paired continuation effects',
        'D+CEM minus D9k, in percentage points. The change is '+change+
        '. Positive within-goal estimates favor switching to CEM. The primary endpoint is the change through 50 actions. '+
        'The adjusted column uses 98.33% intervals for the three through-50 comparisons by Bonferroni correction.']
    rows=[]
    for suffix in ('','25'):
        for j,k in enumerate(cells):
            stat=keys[pref+suffix+'_'+k]
            rows.append([('25 · ' if suffix else '50 · ')+([*goals,change][j]),detail(stat),
                         interval(stat['ci_three_contrasts']) if not suffix else '—']+list(map(fmt,stat['block_pp'])))
    sections.append(table(['Horizon and goal','Difference [95% CI]','Adjusted CI','6101','6102','6103'],rows))
    sections+=['## Paired outcomes',
        'Each row counts paired episodes for a common start, goal and block. The two middle columns count discordant pairs.']
    rows=[]
    for horizon in ('50','25'):
        for g in goals:
            d=r['goals'][g]['paired_'+horizon]
            rows.append([horizon+' · '+g,d['both'],d['switch_only'],d['more_only'],d['neither']])
    sections.append(table(['Horizon and goal','Both hit','D+CEM only','D9k only','Neither hit'],rows))
    sections+=['## Sensitivity to initial matches',
        f"The initial predicate held at {r['initially_satisfied_by_goal'][0]} start{'s' if r['initially_satisfied_by_goal'][0]!=1 else ''} on {goals[0]} and "+
        f"{r['initially_satisfied_by_goal'][1]} on {goals[1]}. Removing the union leaves {400-r['distinct_excluded']} "+
        'starts that met neither target. The following contrasts use success through action 50.']
    sections.append(table(['Goal or change','Difference [95% CI]','6101','6102','6103'],
        [[[*goals,change][j],detail(subset[pref+'_'+k]),*map(fmt,subset[pref+'_'+k]['block_pp'])]
            for j,k in enumerate(cells)]))
    sections+=['## Additional comparisons',
        'Differences in success through action 50, in percentage points with unadjusted paired 95% intervals. '+
        'D300 has a smaller budget. Each other new policy scores 9,000 sequences per decision.']
    tags=[('D9k minus D300','_D9k_minus_D300'),('D+CEM minus D300','_hybrid_minus_D300')]
    if cube:
        tags.extend([('CEM best minus D300','_CEMbest_minus_D300'),('D9k minus CEM best','_D9k_minus_CEMbest'),
                     ('D+CEM minus CEM best','_hybrid_minus_CEMbest')])
    comparison_cells=cells if cube else goals
    sections.append(table(['Policy contrast']+goals+([change] if cube else []),
        [[label]+[detail(keys[pref+'_'+g+tag]) for g in comparison_cells] for label,tag in tags]))
    if not cube:
        sections+=['## Comparison with the archived Le-WM results',
           'Each model uses its own fitted diffusion proposers and cost. The comparison pairs both sets of results by the same starts. '+
           'The final row subtracts the Le-WM continuation effects from the DINO-WM effects.']
        sections.append(table(['Through 50']+goals+[change],[[label]+[detail(keys[tag+'_'+g]) for g in cells]
            for label,tag in [('DINO-WM','DINO'),('Le-WM','Le'),('DINO-WM minus Le-WM','DINO_minus_Le')]]))
    sections+=['## Historical controls',
       'Original D300 success is compared with the rerun by paired episode. The old standard CEM policy returned its final elite mean. '+
       'The last column is included for context only.']
    rows=[]
    for g in goals:
        stat=r['goals'][g]
        old=stat['historical_D300']
        replay=diag[g]['control_replay']
        assert old['changed_success']==replay['new_hits_only']+replay['archived_hits_only']
        assert old['changed_steps']==replay['different_action_count']
        rows.append([g,f"{(stat['vp_k300']['successes']-old['net_success'])/12:.2f}%",
                     f"{stat['vp_k300']['success_percent']:.2f}%",old['changed_success'],old['changed_steps'],
                     f"{stat['historical_standard_CEM_pct']:.2f}%"])
    sections.append(table(['Goal','Old D300','New D300','Changed outcome','Changed length','Old CEM'],rows))
    sections+=['## First-decision cost check',
        'Lower predicted cost counts on the initial observation. These descriptive counts compare the selected sequences before either policy has acted. '+
        'Predicted cost values from subsequent decisions are omitted because the observations can differ.']
    rows=[]
    for g in goals:
        a=diag[g]['first_decision']
        assert a['switch_lower']+a['more_lower']+a['same_cost']==1200
        rows.append([g,a['switch_lower'],a['more_lower'],a['same_cost'],a['same_sequence']])
    sections.append(table(['Goal','D+CEM lower','D9k lower','Cost tied','Same sequence'],rows))
    sections+=['## Timing and resource use',
        'The median and interquartile range exclude the first solver invocation of each job. Solver times include trace collection. '+
        'The decision and candidate counts include all main episodes. Early stopping can change total evaluations between policies.']
    rows=[]
    for a,label in methods:
        q=r['timing'][a]
        rows.append([label,f"{q['decisions']:,}",f"{q['evaluations']:,}",f"{q['median_seconds']:.3f}",
                     f"[{q['q25']:.3f}, {q['q75']:.3f}]"])
    sections.append(table(['Policy','Decisions','Scored sequences','Median seconds','Middle 50% in seconds'],rows))
    assert sum(x['evaluations'] for x in r['timing'].values())==raw['counts']['sequences']
    phases=[('main','Main experiment'),('pilot','Pilot'),('parity','Reference check'),('unsuccessful','Unsuccessful')]
    sections.append(table(['Phase','Jobs','GPU-hours','Wall hours','Median job seconds'],
        [[label,c[k]['jobs'],f"{c[k]['total_gpu_hours']:.3f}",f"{c[k]['wall_hours']:.3f}",f"{c[k]['median_s']:.1f}"]
          for k,label in phases if k in c]))
    m=c['main']
    sections.append(f"Total allocation before the separate D300 replay was {c['all_gpu_hours']:.3f} GPU-hours. Each main job used one "+
        f"{m['gpu']} ({audit['total_device_bytes']/2**30:.2f} GiB visible), "+
        f"{m['cpu_per_job']} CPUs and {m['requested_host_GiB']} GiB of requested host memory. "+
        f"Peak concurrent main jobs reached {m['peak_concurrent_jobs']}. The highest main PyTorch allocation was "+
        f"{m['peak_pytorch_allocated_GiB']:.3f} GiB. It excludes memory managed outside PyTorch.")
    sections+=['## Separate hardware replay of D300',
        'These control checks were added after seeing the outcome discrepancy. The matched estimates above use the original A5000 observations throughout.']
    extra=load('control_replay')
    checks=extra['comparisons']
    rows=[]
    for g in goals:
        a=checks[g]
        rows.append([g,a['ada_replay_hits'],a['historical_ada_hits'],a['main_hits'],
            a['flags_different_from_historical'],a['length_different_from_historical'],
            a['flags_different_from_main'],a['length_different_from_main']])
    sections.append(table(['Goal','Ada replay hits','Archived hits','A5000 hits','Outcome changes vs archive',
        'Length changes vs archive','Outcome changes vs A5000','Length changes vs A5000'],rows))
    rows=[]
    for g in goals:
        a=checks[g]
        rows.append([g]+[a[k] for k in ('different_start_frames','different_goals','different_first_banks',
                    'different_first_scores','different_first_indices','different_choices')])
    sections.append('Counts of first-decision differences between the Ada control replay and A5000 main run, out of 1,200 per goal. Equality here means exact digest or index equality.')
    sections.append(table(['Goal','Start image','Goal image','Candidate batch','Score vector','Winning index','Selected sequence'],rows))
    details=extra['changed_digests_by_stage']
    sections.append('On six fixed starts per block, the two GPU configurations were instrumented to compare 36 first decisions. The following counts are digest differences between devices.')
    sections.append(table(['Scope','Generator state','Recreated noise','Current encoding','Goal encoding','Candidate batch'],
        [['36 control episodes']+[details[k] for k in ('state','initial_noise','current','target','samples')]]))
    sections.append(table(['Replay hardware','Jobs','Episodes','GPU-hours','Peak PyTorch GiB'],
        [[v['device'],v['allocations'],v['episodes'],f"{v['gpu_hours']:.3f}",f"{v['peak_allocated_GiB']:.3f}"]
        for v in extra['diagnostic_allocations'].values()]))
    sections.append(f"Replays added {extra['extra_gpu_hours']:.3f} GPU-hours. Total DINO-WM allocation including checks was "+
        f"{extra['dino_total_including_replay_gpu_hours']:.3f} GPU-hours. See [replay details](data/control_replay.json).")
    sections+=['## Inference',
        f"Intervals resample physical starts jointly over goals, policies and the three blocks, using {r['draws']:,} draws and seed {r['seed']}. "+
        "They condition on the fitted blocks. The empirical bootstrap cannot infer unobserved variation at a ceiling. "+
        "Secondary intervals are unadjusted. See the [dated analysis plan](code/PROTOCOL.md), [definitions](README.md) and [full results](data/results.json)."]
    return '\n\n'.join(sections)+'\n'


if __name__=='__main__':
    text=report()
    p=ROOT/'Tables.md'
    if '--build' in sys.argv:p.write_bytes(text.encode('utf-8'))
    assert p.read_text(encoding='utf-8')==text
    print('All numerical tables verified.')
