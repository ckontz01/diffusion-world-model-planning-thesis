"""Reduce complete raw start/block records after checking the experimental design.

Input files are the original private scheduler records and simulator outputs.
The file data/paired.npz is sufficient for the separate CPU analysis.
"""
from pathlib import Path
import collections, json, math, sys, re, hashlib, csv
import numpy as np
from anchors import ROOT, META, GOALS, BLOCKS, HISTORY, load, start_rows, identity, sha

PLAN = '3cff74b8899ca52bca96a2b81283cea2005779e416ce7cec60bdb1bc1f7303ea'
SCRIPT = 'dde433488b62fbdf3616af536d4bc25492ccca1a8b4807dcaafcceda28700998'
RAW = ROOT/'raw'
ARMS = ['vp_k300','diff9000','vp_refine','cem_best']
N = 400
BASE = (N, len(GOALS), len(BLOCKS))
SHAPE = BASE + (4,)
DEVICE = 'NVIDIA RTX 6000 Ada Generation'
HEX = re.compile('^[0-9a-f]{64}$')
WEIGHTS = ['33cc2676640446d44b26946138b03724d2f2d24beb962c54e8dc3f4d0523dca2',
               '9f6fbf9a332707e47d94eb1c7d24ce7b720d6095248d55ce9fb5825da0a59d87',
               '786fb621ebbded5f78c4c5f6d7ac68d9f12768a6ed45ced26163ae8cbbd41fbe']


def get(f):
    return json.loads(f.read_text(encoding='utf-8'))


def metadata(z, slot):
    assert z['plan'] == PLAN and z['script'] == SCRIPT and z['seed'] == BLOCKS[slot%3]
    assert z['gpu'] == DEVICE and z['mode'] == 'main' and z['slot'] == slot
    assert z['indices'] == list(range(slot//3*25, slot//3*25 + 25))
    assert z['python'] == '3.11.10' and z['torch'] == '2.5.1+cu121'
    cfg = z['config']
    assert cfg.get('world_model','lewm') == 'lewm' and cfg['task'] == 'cube' and cfg['seed'] == z['seed']
    assert cfg['velocity_checkpoint_sha256'] == WEIGHTS[slot%3]
    assert cfg['world_model_sha256'] == '5175b8d7a99b3c19aeee08027c666fb0562e316f14c36e74ac3a52ecce531e07'


def reduce(partial=False):
    assert sha(ROOT/'code'/'PROTOCOL.md') == PLAN and sha(ROOT/'code'/'evaluate.py') == SCRIPT
    starts = start_rows()
    arr = load()
    hits = np.full(SHAPE, -1, np.int8)
    steps = np.full(SHAPE, -1, np.int8)
    times = np.full(SHAPE+(2,), np.nan)
    warm = np.zeros(SHAPE, bool)
    duration = np.full(SHAPE, np.nan)
    wins = np.full(SHAPE+(2,), -1, np.int8)
    first = np.full(SHAPE+(2,), np.nan)
    best = first.copy()
    last = first.copy()
    first_candidate = np.zeros(SHAPE, dtype='S64')
    first_score = np.zeros(SHAPE, dtype='S64')
    first_choice = np.zeros(SHAPE, dtype='S64')
    goal_frames = {}
    seen_first = {}
    counts = collections.Counter()
    jobs = {}
    gpu_usage = collections.Counter()
    errors = []
    level_max = 0
    pixel_max = 0
    init_max = 0
    render_details = []
    for slot in range(48):
        folder = RAW/'main'/str(slot)
        if not (folder/'complete.json').exists():
            if partial: continue
            raise FileNotFoundError(folder/'complete.json')
        done = get(folder/'complete.json')
        metadata(done, slot)
        assert done['scores_checked']==300 and 0<=done['max_error']<=1e-4
        errors.append(done['max_error'])
        checked = 0
        assert sorted(p.name for p in folder.glob('unit-*.json')) == [
            f'unit-{idx:03d}.json' for idx in done['indices']]
        for idx in done['indices']:
            unit = get(folder/f'unit-{idx:03d}.json')
            for key in ['script','plan','seed','mode','slot','gpu']:
                assert unit[key] == done[key]
            assert unit['index'] == idx and unit['mode'] == 'main'
            job = unit['job']
            if job not in jobs:
                jobs[job] = get(folder/f'job-{job}.json')
                metadata(jobs[job],slot)
            assert jobs[job]['slot'] == slot
            rows = unit['episodes']
            assert len(rows)==8 and len({(e['arm'],e['cell']) for e in rows})==8
            assert len({repr(sorted(e['seeds'].items())) for e in rows})==1
            for cell in GOALS:
                batch=[e['audit'][0]['rounds'][0] for e in rows if e['cell']==cell]
                assert len(batch)==4 and len({r['pixels'] for r in batch})==1 and len({r['goal'] for r in batch})==1
            expected_order=[]
            for g,cell in enumerate(GOALS if (idx+unit['seed'])%2 else GOALS[::-1]):
                shift=(idx+unit['seed']+g)%len(ARMS)
                expected_order.extend((cell,a) for a in ARMS[shift:]+ARMS[:shift])
            assert expected_order==[(e['cell'],e['arm']) for e in rows]
            shared = {}
            identical_actions = {}
            for e in rows:
                assert e.get('world_model','lewm')=='lewm' and e['study']=='cube-lewm-budget' and 'outline' not in e
                g = GOALS.index(e['cell'])
                a = ARMS.index(e['arm'])
                i, _, b = identity(e, g, starts)
                assert i == idx and b == slot % 3 and e['seed'] == done['seed']
                point = (i,g,b,a)
                assert hits[point]==-1
                assert arr['initial'][i,g,b]==e['initial_predicate']
                assert 0<=e['initialization_max_abs_error']<=1.e-12
                init_max=max(init_max,e['initialization_max_abs_error'])
                assert e['start_render_equal']==(e['start_render_max_abs']==0)
                assert 0<=e['start_render_max_abs']<=2 and 0<=e['start_render_pixels_differing']<=50
                diff=e['within_cell_render']
                assert 0<=diff['levels']<=2 and 0<=diff['pixels']<=50
                level_max=max(level_max,diff['levels'],e['start_render_max_abs'])
                pixel_max=max(pixel_max,diff['pixels'],e['start_render_pixels_differing'])
                if diff['pixels']>0 or not e['start_render_equal']:
                    render_details.append([i,g,b,a,e['start_render_max_abs'],e['start_render_pixels_differing'],
                                           diff['levels'],diff['pixels']])
                counts['shared_frame_corrections']+=int(diff['pixels']>0)
                counts['internal_render_differences']+=int(not e['start_render_equal'])
                assert e['scores_checked']==(300 if e['order']==0 else 0)
                checked+=e['scores_checked']
                counts['direct_scores_checked']+=e['scores_checked']
                n = e['decisions']
                k = 1 if a==0 else 30
                assert n == len(e['audit']) == len(e['decision_seconds'])
                assert e['wm_cost_calls']==n*k and e['candidates_per_decision']==300*k
                assert e['proposal_calls']==n*[1,30,1,0][a]
                assert e['episode_seconds'] > 0 and all(t>0 and math.isfinite(t) for t in e['decision_seconds'])
                counts['decisions'] += n
                counts['decisions_'+ARMS[a]] += n
                counts['sequences'] += 300*n*k
                counts['sequences_'+ARMS[a]] += 300*n*k
                counts['episodes'] += 1
                gpu_usage[job] += 1
                hits[point] = int(e['success'])
                steps[point] = e['actions']
                duration[point] = e['episode_seconds']
                times[point][:n] = e['decision_seconds']
                warm[point] = e['order']==0
                for t, audit in enumerate(e['audit']):
                    trace = audit['rounds']
                    assert len(trace)==k and HEX.fullmatch(audit['executed']) and k==e['refine_rounds']
                    for rec in trace:
                        assert HEX.fullmatch(rec['candidates']) and HEX.fullmatch(rec['scores']) and HEX.fullmatch(rec['choice'])
                        assert 0<=rec['index']<300 and 0<=rec['minimum'] and math.isfinite(rec['minimum'])
                    if a==1:
                        assert len({rec['candidates'] for rec in trace})==30
                    w = min(range(k),key=lambda j:trace[j]['minimum'])
                    assert audit['winner']==w and audit['best']==trace[w]['minimum']
                    assert audit['best']<=trace[0]['minimum'] and audit['best']<=trace[-1]['minimum']
                    assert audit['executed']==trace[w]['choice']
                    native=e['decision_costs'][t]
                    assert native['selected']=='best_any' and native['lowest']==audit['best']
                    assert native['first']==trace[0]['minimum'] and native['last']==trace[-1]['minimum']
                    wins[point+(t,)] = w
                    first[point+(t,)] = trace[0]['minimum']
                    best[point+(t,)] = audit['best']
                    last[point+(t,)] = trace[-1]['minimum']
                    if t==0:
                        assert HEX.fullmatch(trace[0]['goal']) and HEX.fullmatch(trace[0]['pixels'])
                        if a<3: assert trace[0]==shared.setdefault(g,trace[0])
                        seen_first.setdefault(i,set()).add(trace[0]['pixels'])
                        goal_frames.setdefault((i,g),set()).add(trace[0]['goal'])
                        first_candidate[point] = trace[0]['candidates']
                        first_score[point] = trace[0]['scores']
                        first_choice[point] = audit['executed']
                        if w==0 and a<3:
                            assert audit['executed']==next(x for x in rows if x['cell']==e['cell'] and
                                                             x['arm']=='vp_k300')['audit'][0]['executed']
                        action_key = (g, audit['executed'])
                        outcome = (n, e['actions'] if n == 1 else None)
                        if action_key in identical_actions: counts['repeated_first_actions']+=1
                        assert outcome==identical_actions.setdefault(action_key,outcome)
            assert len(shared)==2
            counts['verified_first_banks']+=2
            counts['paired_units']+=1
        assert checked==300
        counts['completed_slots']+=1
    print('Checks',dict(counts))
    if partial:
        return
    assert (hits>=0).all() and (steps>=1).all()
    assert counts['episodes']==9600 and counts['paired_units']==1200 and counts['verified_first_banks']==2400
    assert len(goal_frames)==800 and len(seen_first)==400
    assert all(len(set(first_candidate[idx][:3].tolist()))==1 for idx in np.ndindex(BASE))
    assert all(len(set(first_score[idx][:3].tolist()))==1 for idx in np.ndindex(BASE))
    assert np.all(first_candidate[...,3]!=first_candidate[...,0]) and len(errors)==48
    counts['varying_start_frames_across_cells']=sum(len(s)>1 for s in seen_first.values())
    counts['varying_goals_across_blocks']=sum(len(s)>1 for s in goal_frames.values())
    counts['checked_slot_scores']=sum(errors[i]<=1.e-4 for i in range(len(errors)))
    assert counts['direct_scores_checked']==48*300
    arr.update(success=hits,steps=steps,timing=times,warmup=warm,episode_seconds=duration,winner=wins,
               first_min=first,best_min=best,last_min=last,bank_hash=first_candidate,score_hash=first_score,
               chosen_hash=first_choice,goals=np.array(GOALS),blocks=np.array(BLOCKS),arms=np.array(ARMS),
               historical_arms=np.array(HISTORY),plan=np.array(PLAN),script=np.array(SCRIPT))
    dest=ROOT/'data'
    dest.mkdir(exist_ok=True)
    metadata_result=dict(counts=dict(counts), jobs=len(jobs), device=DEVICE, plan=PLAN, script=SCRIPT,
                         setup_excluded=int(warm.sum()),max_absolute_score_error=max(errors),
                         max_initialization_error=init_max,render_levels_max=level_max,render_pixels_max=pixel_max,
                         render_details=render_details,matched_hardware=bool(len({v['gpu'] for v in jobs.values()})==1))
    np.savez_compressed(dest/'paired.npz',**arr)
    (dest/'validation.json').write_text(json.dumps(metadata_result,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print('Validated all observations. Reduced arrays SHA256',sha(dest/'paired.npz'))


if __name__ == '__main__':
    reduce('--partial' in sys.argv)
