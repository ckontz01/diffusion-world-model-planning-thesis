"""Gate a run on identical first banks, full traces and the reference implementation.
Runs with the controller's standard library. No pilot enters the estimates.
"""
import json
import hashlib
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
META = ROOT/'meta'
ARMS = ['vp_k300','diff9000','vp_refine']


def load(f):
    return json.loads(f.read_text())


def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def validate(include_ref=True):
    script = sha(ROOT/'code'/'evaluate.py')
    plan = sha(ROOT/'code'/'PROTOCOL.md')
    archive = [x for x in map(json.loads,(META/'historical.jsonl').read_text().splitlines())
               if x['arm'] == 'vp_k300' and x['seed'] == 6101 and x['eval_index'] == 0]
    assert len(archive)==2
    checks = []
    total = 0
    device = None
    for s, (cell, coh) in enumerate([('F','p4'),('M16','gpk')]):
        dest = ROOT/'pilot'/str(s)
        job = load(dest/'complete.json')
        unit = load(dest/'unit-000.json')
        assert unit['job'] == job['job'] and job['executed']==3 and job['mode']=='pilot'
        assert unit['script']==job['script']==script and unit['plan']==job['plan']==plan
        assert unit['seed']==6101 and unit['slot']==s
        ref = ROOT/'parity'/str(s)
        other = load(ref/'complete.json') if include_ref else {}
        native = next(x for x in archive if x['cohort']==coh)
        assert [x['arm'] for x in unit['episodes']] == ARMS
        first = unit['episodes'][0]['audit'][0]['rounds'][0]
        if device is None:
            device = unit['gpu']
            initial = first['pixels']
        assert unit['gpu']==device and first['pixels']==initial
        scored = 0
        for e in unit['episodes']:
            assert e['audit'][0]['rounds'][0]==first
            assert e['cell']==cell and e['world_model']=='dino' and e['seed']==6101
            for key in ['episode_id','start_step','eval_index','seeds','initial_predicate','outline',
                        'goal_step','reference_file','goal_source']:
                assert native.get(key)==e.get(key),key
            if e['arm']=='vp_k300':
                assert all(native[k]==e[k] for k in ['success','actions','decisions'])
            num = 1 if e['arm']=='vp_k300' else 30
            assert e['candidates_per_decision']==300*num
            assert e['wm_cost_calls']==num*e['decisions']
            assert e['proposal_calls']==e['decisions']*(30 if e['arm']=='diff9000' else 1)
            assert all(math.isfinite(x) and x>0 for x in e['decision_seconds'])
            scored += 300*e['wm_cost_calls']
            if include_ref:
                alt = load(ref/(e['arm']+'.json'))
                assert alt['job']==other['job'] and alt['gpu']==device
                for key in ['success','actions','reason','decisions','episode_id','start_step','eval_index',
                            'seeds','cell','arm','seed','initial_predicate','candidates_per_decision','wm_cost_calls',
                            'proposal_calls','outline','goal_step','reference_file','goal_source']:
                    assert alt.get(key)==e.get(key),key
                assert len(alt['banks'])==len(e['audit'])==e['decisions']
                for a,b,c in zip(e['audit'],alt['banks'],alt['decision_costs']):
                    assert len(a['rounds'])==len(b)==num
                    assert [[z['candidates'],z['scores']] for z in a['rounds']]==b
                    assert c['lowest']==a['best']==min(z['minimum'] for z in a['rounds'])
                    assert c['first']==a['rounds'][0]['minimum'] and c['last']==a['rounds'][-1]['minimum']
        if include_ref:
            assert other['checked']==scored
        checks.append(dict(goal=cell, episodes=3, primary_job=job['job'], reference_job=other.get('job'),
                           sequences=scored, peak_bytes=job['peak_allocated'],
                           first_decision_seconds={x['arm']:x['decision_seconds'][0] for x in unit['episodes']}))
        total += scored
    return dict(sha256=script, plan=plan, results=checks, gpu=device, sequences=total, compared_to_reference=include_ref)


if __name__=='__main__':
    import sys
    result = validate('--pilot-only' not in sys.argv)
    print(json.dumps(result, indent=2,sort_keys=True))
