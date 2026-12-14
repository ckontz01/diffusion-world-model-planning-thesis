"""Verify the Cube pilot and estimate runtime using paired timings."""
from pathlib import Path
import collections, json, statistics, hashlib, math

ROOT=Path(__file__).resolve().parents[1]
META=ROOT/'meta'
BASE=ROOT/'pilot'/'0'


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check():
    done=read(BASE/'complete.json')
    assert done['executed']==32 and done['mode']=='pilot' and done['seed']==6101
    assert done['indices']==[0,1,2,327] and done['slot']==0
    assert done['plan']==sha(ROOT/'code'/'PROTOCOL.md') and done['script']==sha(ROOT/'code'/'evaluate.py')
    assert done['max_error']<=1e-4
    old={(x['eval_index'],x['cohort']):x for x in map(json.loads,(META/'historical.jsonl').read_text().splitlines())
         if x['arm']=='vp_k300' and x['seed']==6101}
    timings=[]
    solver=collections.defaultdict(list)
    full_checks=0
    resets=0
    d300_steps=0
    d300_mismatch=0
    diffs=[]
    for i in done['indices']:
        unit=read(BASE/('unit-%03d.json'%i))
        assert unit['job']==done['job'] and unit['script']==done['script'] and unit['plan']==done['plan']
        rows=unit['episodes']
        assert len(rows)==8 and len(set((x['arm'],x['cell']) for x in rows))==8
        if i!=0:timings.append(sum(x['episode_seconds'] for x in rows))
        for g in ['Fr','P']:
            current=[x for x in rows if x['cell']==g]
            assert len(current)==4
            fst={x['arm']:x['audit'][0]['rounds'][0] for x in current}
            assert fst['vp_k300']==fst['diff9000']==fst['vp_refine']
            assert len({r['pixels'] for r in fst.values()})==1 and len({r['goal'] for r in fst.values()})==1
            for x in current:
                arm=x['arm']
                ref=old[(i,x['cohort'])]
                for k in ['episode_id','start_step','eval_index','seeds','initial_predicate','cube_reset',
                          'goal_source','goal_step','controller','reference_file']:
                    assert x.get(k)==ref.get(k),k
                assert x['initialization_max_abs_error']<=1e-12
                assert x['start_render_max_abs']<=2 and x['start_render_pixels_differing']<=50
                assert x['within_cell_render']['levels']<=2 and x['within_cell_render']['pixels']<=50
                if x['within_cell_render']['pixels']>0:diffs.append([i,g,arm,x['within_cell_render']])
                if arm=='vp_k300':
                    d300_steps+=int(x['actions']!=ref['actions'])
                    d300_mismatch+=int(x['success']!=ref['success'])
                resets+=1
                n=x['decisions']
                k=1 if arm=='vp_k300' else 30
                assert x['candidates_per_decision']==300*k and x['wm_cost_calls']==n*k
                assert x['scores_checked']==(n*k*300 if i==0 else 0)
                full_checks+=x['scores_checked']
                assert len(x['audit'])==n
                if i!=0:solver[arm].extend(x['decision_seconds'])
                for trace in x['audit']:
                    rounds=trace['rounds']
                    assert len(rounds)==k
                    j=min(range(k),key=lambda j:rounds[j]['minimum'])
                    assert j==trace['winner'] and trace['best']==rounds[j]['minimum']
                    assert trace['executed']==rounds[j]['choice']
    assert done['scores_checked']==full_checks
    cost=(1200*statistics.mean(timings)+48*(done['setup_seconds']+12))/3600
    return dict(job=done['job'],device=done['gpu'],script=done['script'],plan=done['plan'],
                episodes=resets,direct_checks=full_checks,worst_absolute_error=done['max_error'],
                historical_baseline_mismatches=d300_mismatch,historical_first_hit_mismatches=d300_steps,
                shared_frame_corrections=diffs,paired_seconds=timings,
                median_solver_seconds={k:statistics.median(v) for k,v in solver.items()},
                projected_gpu_hours=cost,peak_allocated=done['peak_allocated'],peak_reserved=done['peak_reserved'])


if __name__=='__main__':
    print(json.dumps(check(),sort_keys=True,indent=2))
