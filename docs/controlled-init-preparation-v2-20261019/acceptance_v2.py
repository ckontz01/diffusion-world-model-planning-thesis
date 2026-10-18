"""Model-free acceptance of externally authenticated initial lifecycle and trace.
The expected digest must come from an independently closed, authenticated input /
runtime / logger record. A matching artifact or boolean alone does NOT prove that
a native reset occurred. No production observer/closure authenticator is supplied.
"""
import hashlib,json,math
from baseline import require,finite,native_success
def digest(record):return hashlib.sha256(json.dumps(record,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def initial_category(record,expected_digest):
    require(type(expected_digest) is str and len(expected_digest)==64 and digest(record)==expected_digest,'missing/changed external initial-evidence binding')
    for field in ('initialization_complete','crashed','terminated','truncated','initial_success','native_success_terminal'):
        require(type(record[field]) is bool,'strict initial lifecycle boolean: '+field)
    require(record['initialization_complete'] and not record['crashed'] and not record['truncated'],'crashed/missing/truncated initialization is invalid')
    require(type(record['native_reset_source_sha256']) is str and len(record['native_reset_source_sha256'])==64,'reset source identity missing')
    require(type(record['reset_evidence_sha256']) is str and len(record['reset_evidence_sha256'])==64,'actual reset lifecycle evidence missing')
    if record['terminated']:
        require(record['initial_success'] and record['native_success_terminal'],'unreviewed failure terminal is not valid empty success')
        return 'SUCCESS_TERMINAL_RESET'
    require(not record['native_success_terminal'],'cannot manufacture a reset terminal from predicate')
    return 'NONTERMINAL_INITIAL_SUCCESS' if record['initial_success'] else 'NONTERMINAL_INITIAL_NONSUCCESS'
def validate_episode(task,goal,initial_state,initial,expected_digest,rows,reported_success):
    require(type(reported_success) is bool,'post-action success is strictly boolean')
    category=initial_category(initial,expected_digest)
    require(native_success(task,initial_state,goal)==initial['initial_success'],'initial native predicate disagreement')
    require(type(rows) is list and len(rows)<=50,'bounded trace required')
    if category=='SUCCESS_TERMINAL_RESET':
        require(not rows and reported_success is False,'no forced command or post-action credit for terminal reset')
        return {'initial_category':category,'initial_success':True,'post_action_success':False,'delivered_commands':0,'internal_steps':0,'classification':'valid initial success-terminal reset; no post-action event; NOT failure to reach goal'}
    require(rows,'nonterminal reset must execute even when initial predicate is true')
    prior=initial['simulation_time'];require(type(prior) in (int,float) and math.isfinite(prior) and prior==0,'canonical clock zero')
    hit=False;done=False;physics=0
    for i,r in enumerate(rows,1):
        require(not done,'no steps after termination')
        require(type(r['command']) is int and r['command']==i and type(r['planning_cycle']) is int and r['planning_cycle']==(i-1)//25,'command/cycle clock')
        require(type(r['terminated']) is bool and type(r['truncated']) is bool and not r['truncated'],'unexpected truncation cannot be accepted as negative')
        finite(r['action']);s=native_success(task,r['endpoint_state'],goal)
        require(type(r['native_success']) is bool and r['native_success']==s,'native predicate disagreement')
        n=r['internal_steps'];require(type(n) is int and n in ({'pusht':(10,),'cube':(25,),'reacher':(1,2)}[task]),'source-bound native repeat count')
        now=r['simulation_time'];require(type(now) in (int,float) and math.isfinite(now) and now>prior,'native clock must advance')
        dt={'pusht':.01,'cube':.002,'reacher':.02}[task]
        require(math.isclose(now-prior,n*dt,rel_tol=0,abs_tol=1e-10),'source-bound native time delta')
        if task=='reacher':
            repeats=r['repeat_evidence'];require(len(repeats)==n,'each actual dm_control repeat must be retained')
            for j,rep in enumerate(repeats):
                ss=native_success(task,rep['state'],goal)
                require(type(rep['success']) is bool and rep['success']==ss,'repeat predicate')
                require(not ss or j==n-1,'repeat must stop immediately on native success')
            require(repeats[-1]['state']==r['endpoint_state'],'repeat endpoint mismatch')
            require(n==2 or s,'one repeat only when native success terminates')
        require(not r['terminated'] or s,'unreviewed failure terminal')
        hit=hit or s;physics+=n;done=r['terminated'];prior=now
    require(done or len(rows)==50,'missing/crashed/incomplete trace is not a scientific failure')
    require(hit==reported_success,'t0 does not grant post-action credit')
    return {'initial_category':category,'initial_success':initial['initial_success'],'post_action_success':hit,'delivered_commands':len(rows),'internal_steps':physics,'classification':'complete post-action event record'}
def validate_pairs(records,grid):
    expected={(r['task'],r['eval_index'],r['block'],r['arm']) for r in grid['ordered_episodes']};seen={};cats={}
    for r in records:
        key=(r['task'],r['eval_index'],r['block'],r['arm']);require(key in expected and key not in seen,'initial pair coverage')
        c=initial_category(r['initial'],r['externally_authenticated_initial_sha256']);seen[key]=c
        pair=key[:3];cats.setdefault(pair,[]).append(c)
    require(set(seen)==expected,'all original paired initial lifecycle records required')
    require(all(len(c)==2 and c[0]==c[1] for c in cats.values()),'paired arms have different initial lifecycle categories: technical stop, do not drop cases')
    return {'complete':True,'matching_pair_categories':True,'pairs':len(cats)}
