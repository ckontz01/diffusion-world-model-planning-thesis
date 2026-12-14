"""Reduce complete raw start/block records after checking the experimental design.

Input files are the original private scheduler records and simulator outputs.
The file data/paired.npz is sufficient for the separate CPU analysis.
"""
from pathlib import Path
import collections, json, math, sys, re, hashlib, csv
import numpy as np
from anchors import ROOT, META, GOALS, BLOCKS, LEWM, HISTORY, load, start_rows, identity, sha

PLAN = '61281e89e5ff07b9cca2d9f9fc299bea55e103f289b0404d3514d6183e694dc7'
SCRIPT = 'f6efc07908d08a582b978b45e850c3dae902fc6384e2efdec1b46cd2e854444d'
RAW = ROOT/'raw'
ARMS = ['vp_k300','diff9000','vp_refine']
N = 400
BASE = (N, len(GOALS), len(BLOCKS))
SHAPE = BASE + (3,)
DEVICE = 'NVIDIA RTX A5000'
HEX = re.compile('^[0-9a-f]{64}$')
WEIGHTS = ['db9dac924d5015a0123fe75be9f529f2072a17213ba19f24819a6e3a583327ff',
           'c74c5d107e7582e5dbe39f587ee579b09a3a13a44ba386840b8993576cce4f1f',
           'e26f28824f8cd2ba16efc68a3537b7f729c59d495b8db63aeab647b6eb8c9b3c']


def get(f):
    return json.loads(f.read_text(encoding='utf-8'))


def metadata(z, slot):
    assert z['plan'] == PLAN and z['script'] == SCRIPT and z['seed'] == BLOCKS[slot%3]
    assert z['gpu'] == DEVICE and z['mode'] == 'main' and z['slot'] == slot
    assert z['indices'] == list(range(slot//3*5, slot//3*5 + 5))
    assert z['python'] == '3.11.10' and z['torch'] == '2.5.1+cu121'
    cfg = z['config']
    assert cfg['world_model'] == 'dino' and cfg['task'] == 'pusht' and cfg['seed'] == z['seed']
    assert cfg['velocity_checkpoint_sha256'] == WEIGHTS[slot%3]
    din = cfg['dino']
    assert din['grid'] == 7 and din['causal_masks'] == 6
    assert din['dino_bundle_sha256'] == '14489cfdf4132a126fd1cb3cac39370a1fb2141503cd3e41aeb3c2dead271dd0'
    assert din['dino_encoder_sha256'] == 'b938bf1bc15cd2ec0feacfe3a1bb553fe8ea9ca46a7e1d8d00217f29aef60cd9'
    assert din['latent_cache_sha256'] == '0dc905e0226b7b647e6539d1010a367b49832735adbea3c0e423eea0e39767f9'
    np.testing.assert_array_equal(din['planner_action_mean'], din['release_action_mean'])
    np.testing.assert_array_equal(din['planner_action_scale'], din['release_action_std'])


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
    for slot in range(240):
        folder = RAW/'main'/str(slot)
        if not (folder/'complete.json').exists():
            if partial: continue
            raise FileNotFoundError(folder/'complete.json')
        done = get(folder/'complete.json')
        metadata(done, slot)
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
            assert len(rows)==6 and len({(e['arm'],e['cell']) for e in rows})==6
            assert len({repr(sorted(e['seeds'].items())) for e in rows})==1
            assert len({e['audit'][0]['rounds'][0]['pixels'] for e in rows})==1
            shared = {}
            identical_actions = {}
            for e in rows:
                assert e['world_model']=='dino' and e['study']=='pusht-dino-budget'
                g = GOALS.index(e['cell'])
                a = ARMS.index(e['arm'])
                i, _, b = identity(e, g, starts)
                assert i == idx and b == slot % 3 and e['seed'] == done['seed']
                point = (i,g,b,a)
                assert hits[point]==-1
                assert arr['initial'][i,g,b]==e['initial_predicate']
                assert e['initialization_max_abs_error'] >= 0 and math.isfinite(e['initialization_max_abs_error'])
                n = e['decisions']
                k = 1 if a==0 else 30
                assert n == len(e['audit']) == len(e['decision_seconds'])
                assert e['wm_cost_calls']==n*k and e['candidates_per_decision']==300*k
                assert e['proposal_calls']==n*(30 if a==1 else 1)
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
                    assert len(trace)==k and HEX.fullmatch(audit['executed'])
                    for rec in trace:
                        assert HEX.fullmatch(rec['candidates']) and HEX.fullmatch(rec['scores'])
                        assert 0<=rec['index']<300 and 0<=rec['minimum'] and math.isfinite(rec['minimum'])
                    if a==1:
                        assert len({rec['candidates'] for rec in trace})==30
                    w = min(range(k),key=lambda j:trace[j]['minimum'])
                    assert audit['winner']==w and audit['best']==trace[w]['minimum']
                    assert audit['best']<=trace[0]['minimum'] and audit['best']<=trace[-1]['minimum']
                    if a==2:
                        native = e['decision_costs'][t]
                        assert native['rule']=='best_any' and native['executed_cost']==audit['best']
                        assert native['first_round_min']==trace[0]['minimum']
                        assert native['final_round_min']==trace[-1]['minimum']
                    wins[point+(t,)] = w
                    first[point+(t,)] = trace[0]['minimum']
                    best[point+(t,)] = audit['best']
                    last[point+(t,)] = trace[-1]['minimum']
                    if t==0:
                        assert HEX.fullmatch(trace[0]['goal']) and HEX.fullmatch(trace[0]['pixels'])
                        assert trace[0]==shared.setdefault(g,trace[0])
                        assert trace[0]['pixels']==seen_first.setdefault(i,trace[0]['pixels'])
                        assert trace[0]['goal']==goal_frames.setdefault((i,g),trace[0]['goal'])
                        first_candidate[point] = trace[0]['candidates']
                        first_score[point] = trace[0]['scores']
                        first_choice[point] = audit['executed']
                        if w==0:
                            assert audit['executed']==next(x for x in rows if x['cell']==e['cell'] and
                                                             x['arm']=='vp_k300')['audit'][0]['executed']
                        action_key = (g, audit['executed'])
                        outcome = (n, e['actions'] if n == 1 else None)
                        if action_key in identical_actions: counts['repeated_first_actions']+=1
                        assert outcome==identical_actions.setdefault(action_key,outcome)
            assert len(shared)==2
            counts['verified_first_banks']+=2
            counts['paired_units']+=1
        counts['completed_slots']+=1
    print('Checks',dict(counts))
    if partial:
        return
    assert (hits>=0).all() and (steps>=1).all()
    assert counts['episodes']==7200 and counts['paired_units']==1200 and counts['verified_first_banks']==2400
    assert len(goal_frames)==800 and len(seen_first)==400
    assert all(len(set(first_candidate[idx].tolist()))==1 for idx in np.ndindex(BASE))
    assert all(len(set(first_score[idx].tolist()))==1 for idx in np.ndindex(BASE))
    arr.update(success=hits,steps=steps,timing=times,warmup=warm,episode_seconds=duration,winner=wins,
               first_min=first,best_min=best,last_min=last,bank_hash=first_candidate,score_hash=first_score,
               chosen_hash=first_choice,goals=np.array(GOALS),blocks=np.array(BLOCKS),arms=np.array(ARMS),
               lewm_arms=np.array(LEWM),historical_arms=np.array(HISTORY),plan=np.array(PLAN),script=np.array(SCRIPT))
    dest=ROOT/'data'
    dest.mkdir(exist_ok=True)
    metadata_result=dict(counts=dict(counts), jobs=len(jobs), device=DEVICE, plan=PLAN, script=SCRIPT,
                         setup_excluded=int(warm.sum()),matched_hardware=bool(len({v['gpu'] for v in jobs.values()})==1))
    np.savez_compressed(dest/'paired.npz',**arr)
    (dest/'validation.json').write_text(json.dumps(metadata_result,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print('Validated all observations. Reduced arrays SHA256',sha(dest/'paired.npz'))


if __name__ == '__main__':
    reduce('--partial' in sys.argv)
