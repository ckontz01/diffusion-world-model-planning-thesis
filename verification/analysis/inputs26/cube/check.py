"""Validate shards, planner seeds, initial conditions, native goal costs and fixed frames."""
from pathlib import Path
import csv, json, sys, hashlib, collections
O=Path('research_assets/verifier-20261224/out')
from planner.design import ARMS, PILOT, WRONG, RANDOM, LEVELS, SIGMAS, base_arm, layout
FINGER=('initial_sha256','target_sha256','planner_seed','environment_seed','opening_sha256','opening_cost_sha256','cube_bank_sha256','t0')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def get(p):return json.loads(Path(p).read_bytes())
def rows(p):
    with open(p,newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
def dump(p,items):
    with p.open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(items[0]));w.writeheader();w.writerows(items)
def getshard(loc,n):
    s=get(loc/'summary.json')
    assert s['trials_sha256']==sha(loc/'trials.jsonl') and s['status']=='ok'
    if 'models_sha256' in s: assert s['models_sha256']==sha(loc/'models.json')
    items=[json.loads(line) for line in (loc/'trials.jsonl').read_text().splitlines() if line.strip()]
    assert len(items)==n
    return s,items

FINGER+=('episode','index','start','cube_registry_sha256','target_step','block')
def modelcheck(loc,arms,seed):
    reports=get(O/'fcresults-9000694/verification.json')['models']
    rec=get(loc/'models.json')
    assert reports['world_model']==rec['world_model_sha256']
    assert set(rec['verifiers'])=={base_arm(n) for n in arms}
    for b,r in rec['verifiers'].items():
        name='rdx' if b=='permuted' else b
        if b!='permuted':assert r['step']==100000 and not r['smoke']
        assert (r.get('checksum') or r['checkpoint_sha256'])==reports[f'{name}_{seed}']

def validate(t,name,ref,pilot=False):
    assert t['arm']==name and t['lambda']==.25 and t['checkpoint_arm']==base_arm(name)
    for k in FINGER: assert t[k]==ref[k],(name,k,t['index'])
    assert t['native_opening_costs']==ref['native_opening_costs']
    n=t['actions']; d=t['decisions']
    assert d==1+int(n>25) and t['wm_cost_calls']==d*30 and t['candidates_per_decision']==9000
    assert len(t['rounds'])==4*d and t['success25']==(t['success50'] and n<=25)
    assert len(t['decision_seconds'])==d and (t['success50'] or n==50)
    if name in RANDOM:
        assert t['scores_randomized']==30*d
        assert len(t['score_fixed_points'])==30*d
    if name in LEVELS:
        assert t['level']==SIGMAS[LEVELS[name]] and t['level_draws']==8
        if pilot:assert t['level_verified']
    if name=='d_act_zero' and pilot:assert t['zero_verified']
    for r in t['rounds']:
        if name in WRONG:
            assert r['permutation_fixed_points']==0
        elif name=='d_act_zero' or base_arm(name)=='d_free':
            assert not r['condition_present'] and r['verifier_action_rms_standardized']==0
        else:assert r['condition_present'] and r['action_delta_rms_standardized']==0

def compare(m):
    # All comparisons below are on common opening candidates. Later searches diverge.
    s={a:t['rounds'][0] for a,t in m.items()}
    for a,b in (('randomized','permuted'),('d_act_randomized','d_act_perm')):
        for k in ('multiplier','permutation_sha256','verifier_action_sha256'):
            assert s[a][k]==s[b][k],(a,b,k)
        assert s[a]['mismatch_raw_sha256']==s[b]['raw_verifier_sha256']
    assert s['randomized']['score_assignment_sha256']==s['d_act_randomized']['score_assignment_sha256']
    assert s['permuted']['permutation_sha256']==s['d_act_perm']['permutation_sha256']
    assert len({m[a]['residual_noise_sha256'] for a in ARMS})==1
    assert len({m[a]['level_noise_sha256'] for a in LEVELS})==3
    for level in range(3):
        assert len({m[a]['level_noise_sha256'] for a,k in LEVELS.items() if k==level})==1

def pilot(job):
    prior={}
    for name,p,n in [('permuted','fcpilot-9000691/0',10),('d_act','fcgrid-9000692/16',50),('d_free','fcgrid-9000692/17',50)]:
        summary,ts=getshard(O/p,n)
        prior[name]={t['index']:t for t in ts if t['arm']==name and t['index'] in (10000,10001)}
        assert len(prior[name])==2
    both={10000:{},10001:{}}
    for i,arms in enumerate(PILOT):
        loc=O/f'icpilot-{job}'/str(i)
        s,ts=getshard(loc,len(arms)*2)
        assert s['group']=='pilot' and s['seed']==6101 and s['cohort']=='a3'
        assert s['arms']==[[a,.25] for a in arms]
        modelcheck(loc,arms,6101)
        for t in ts:
            name=t['arm']; idx=t['index']; old=prior['permuted'][idx]
            assert name in arms and name not in both[idx]
            both[idx][name]=t
            validate(t,name,old,pilot=True)
            if name in prior:
                ref=prior[name][idx]
                assert ref['lambda']==.25
                for k in ('plan_sha256','success50','actions','success25'):
                    assert t[k]==ref[k],(name,idx,k)
                assert [z['raw_verifier_sha256'] for z in t['rounds']]==[z['raw_verifier_sha256'] for z in ref['rounds']]
    for group in both.values():
        assert set(group)==set(ARMS)|set(prior)
        compare(group)
    print('Cube pilots verified on two original development starts, 26 trials. All-level parity, paired banks, calibration, original and factorial checkpoints, plans and wrong-action scores passed.')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    kind,arg=sys.argv[1:]
    if kind=='layout':print(*layout(int(arg)))
    elif kind=='pilotarms':print(','.join(a+':0.25' for a in PILOT[int(arg)]))
    elif kind=='pilot':pilot(arg)
    else:raise ValueError(kind)
