"""Model-free specification checks. No simulator, torch, checkpoint or scheduler imports."""
import hashlib,json,math
from pathlib import Path
import numpy as np

TASKS=('pusht','reacher','cube');BLOCKS=(6101,6102,6103);ARMS=('velocity','gaussian')
def require(test,message):
    if not test:raise ValueError(message)
def integer(x):return type(x) is int
def finite(x):
    a=np.asarray(x,dtype=np.float64);require(bool(np.isfinite(a).all()),'non-finite numeric evidence');return a
def native_success(task,state,goal):
    s,g=finite(state),finite(goal)
    if task=='pusht':
        require(s.shape==(7,) and g.shape==(7,),'PushT shape')
        require(0<=s[4]<2*math.pi and 0<=g[4]<2*math.pi,'native PushT angle domain')
        d=abs(g[4]-s[4]);return bool(np.linalg.norm(g[:4]-s[:4])<20 and min(d,2*math.pi-d)<math.pi/9)
    if task=='reacher':
        require(s.shape==g.shape==(2,),'raw two-joint qpos shape')
        return bool(np.all(np.abs(s-g)<0.05))
    require(task=='cube' and s.shape==g.shape==(3,),'single Cube position shape')
    return bool(np.linalg.norm(s-g)<=0.04)

def decode_groups(bank):
    a=np.asarray(bank);require(a.ndim==4 and a.shape[1:3]==(300,25) and a.shape[0] in (1,50),'candidate layout')
    require(bool(np.isfinite(a).all()),'candidate NaN')
    return a.reshape(a.shape[0],300,5,5*a.shape[-1])
def decode_selected(plan):
    a=np.asarray(plan);require(a.ndim==3 and a.shape[1]==5 and a.shape[2]%5==0,'five groups of five distinct actions')
    return a.reshape(a.shape[0],25,a.shape[-1]//5)
def selected_minimum(costs,index):
    a=finite(costs);require(a.shape==(300,),'one lane 300 costs');require(integer(index) and 0<=index<300,'sampled-candidate index')
    require(a[index]==a.min(),'must return actual minimum candidate')
    # This does NOT invent a lowest-index tie rule. Production retains torch.topk(k=30,largest=False)[:,0].
    return {'tied_indices':np.flatnonzero(a==a.min()).tolist(),'selected_index':index,'production_tie_binding_required':True}

def validate_grid(g):
    require(g['execution_enabled'] is False,'preparation must stay disabled')
    src=g['ordered_sources'];ep=g['ordered_episodes'];jobs=g['ordered_jobs']
    require(len(src)==1200 and len(ep)==7200 and len(jobs)==72,'complete grid only')
    keys={(r['task'],r['eval_index']) for r in src};require(keys=={(t,i) for t in TASKS for i in range(400)},'source coverage')
    for r in src:
        require(r['dataset_goal_step']==r['start_step']+24 and r['goal_global_row']==r['source_global_row']+24,'goal must be start+24')
    actual={(r['task'],r['eval_index'],r['block'],r['arm']) for r in ep}
    require(len(actual)==7200 and actual=={(t,i,b,a) for t in TASKS for i in range(400) for b in BLOCKS for a in ARMS},'no missing or duplicate episodes')
    for j in jobs:
        require(j['arm_order'] in ([*ARMS],[*reversed(ARMS)]),'arm order')
        subset=[r for r in ep if r['job_index']==j['job_index']]
        require(len(subset)==100 and {r['lane'] for r in subset}==set(range(50)),'original 50-lane layout')
        for ix in j['source_indices']:
            pair=[r for r in subset if r['eval_index']==ix]
            require(len(pair)==2 and pair[0]['environment_seed']==pair[1]['environment_seed'],'paired isolated environment stream')
    return {'sources':1200,'episodes':7200,'jobs':72}

def validate_models(inputs):
    models=inputs['models'];require(len(models)==18,'all 18 original proposers')
    require({(m['task'],m['block'],m['arm']) for m in models}=={(t,b,a) for t in TASKS for b in BLOCKS for a in ARMS},'model coverage')
    for m in models:
        require(len(m['checkpoint_sha256'])==64 and len(m['summary']['sha256'])==64,'checkpoint identities')
        require(m['normalizer_fields']==['latent_mean','latent_std','action_mean','action_std','robust_low','robust_high'],'no new preprocessing')
    require(inputs['normalizers']['native']['execution_blocker'] is True,'missing coefficients cannot be promoted')

def validate_initial(record,expected):
    """Expected values must later come from an independently authenticated selected input.
    This checker cannot establish that a logger actually observed a simulator or recompute a rendered image.
    """
    for key in ('task','source_key','block','arm','environment_seed','model_sha256','runtime_sha256'):
        require(record[key]==expected[key],'initial association mismatch: '+key)
    require(integer(record['physics_steps_since_assignment']) and record['physics_steps_since_assignment']==0,'hidden advancement')
    require(record['simulation_time_at_assignment']==record['simulation_time_pre_action'],'hidden simulation time advance')
    for field,value in expected['assigned_numeric'].items():
        a,b=finite(record['actual_numeric'][field]),finite(value)
        require(a.shape==b.shape and np.array_equal(a,b),'requested/actual mismatch: '+field)
    require(record['history_length']==expected['history_length'],'history length')
    require(record['history_raw_image_sha256']==[record['raw_image_sha256']]*expected['history_length'],'fresh history only')
    require(record['action_buffer_length']==0 and record['policy_call_count']==0,'fresh first policy call')
    require(record['environment_rng_namespace']!=record['proposal_rng_namespace'],'isolated RNG domains')
    require(record['native_state_schema_bound'] is True,'native integration schema required')
    for key in ('raw_image_sha256','transformed_image_sha256','goal_raw_sha256','goal_transformed_sha256'):
        require(type(record[key]) is str and len(record[key])==64,'image/goal identities')
    return True

def validate_trace(task,goal,initial,rows,reported_success):
    """Recompute endpoint and clock from saved numeric state, actions and native flags.
    Per-repeat Reacher states must be supplied by production where termination occurs internally.
    """
    require(type(reported_success) is bool,'binary success typing')
    require(len(rows)<=50,'50 delivered commands')
    t0=native_success(task,initial,goal);hit=False;done=False;prior_time=None;physics=0
    for i,r in enumerate(rows,1):
        require(not done,'never step a terminal/truncated lane')
        require(r['command']==i and r['planning_cycle']==(i-1)//25,'command/group clock')
        require(type(r['terminated']) is bool and type(r['truncated']) is bool,'flag typing')
        finite(r['action']);s=native_success(task,r['endpoint_state'],goal)
        require(type(r['native_success']) is bool and r['native_success']==s,'native predicate mismatch')
        require(integer(r['internal_steps']) and r['internal_steps']>0,'record actual internal steps')
        require(math.isfinite(r['simulation_time']) and (prior_time is None or r['simulation_time']>prior_time),'monotonic native clock')
        prior_time=r['simulation_time'];physics+=r['internal_steps'];hit=hit or s
        require(not r['terminated'] or s,'unexpected termination semantics requires review')
        done=r['terminated'] or r['truncated']
    require(hit==reported_success,'t0 is not post-action credit')
    require(done or len(rows)==50,'incomplete lane is not a scientific failure')
    return {'initial_success':t0,'post_action_success':hit,'delivered_commands':len(rows),'internal_steps':physics}

def aggregate(episodes,grid):
    expected={(r['task'],r['eval_index'],r['block'],r['arm']) for r in grid['ordered_episodes']};seen={}
    for r in episodes:
        k=(r['task'],r['eval_index'],r['block'],r['arm']);require(k in expected and k not in seen,'unexpected/duplicate outcome')
        require(type(r['success']) is bool,'complete binary outcomes only');seen[k]=r['success']
    require(set(seen)==expected,'no partial analysis')
    arr=np.array([[[[seen[t,i,b,a] for a in ARMS] for b in BLOCKS] for i in range(400)] for t in TASKS],dtype=np.float64)
    diff=(arr[:,:,:,0]-arr[:,:,:,1]).mean(axis=2)
    return {'absolute_rates_by_task_arm':arr.mean(axis=(1,2)).tolist(),'fixed_block_rates_by_task_block_arm':arr.mean(axis=1).tolist(),'source_differences':diff.tolist(),'task_effects':diff.mean(axis=1).tolist(),'equal_task_effect':float(diff.mean()),'_differences':diff}
def bootstrap(diff):
    a=finite(diff);require(a.shape==(3,400),'paired three-block source differences')
    rng=np.random.default_rng(2026101901);draws=np.empty(100000);taskdraws=np.empty((100000,3))
    for first in range(0,100000,128):
        n=min(128,100000-first)
        for t in range(3):taskdraws[first:first+n,t]=a[t,rng.integers(0,400,size=(n,400))].mean(axis=1)
        draws[first:first+n]=taskdraws[first:first+n].mean(axis=1)
    return {'draws':100000,'seed':2026101901,'quantile_method':'numpy linear percentile','aggregate_95ci':np.quantile(draws,[.025,.975],method='linear').tolist(),'descriptive_task_95ci':np.quantile(taskdraws,[.025,.975],axis=0,method='linear').T.tolist(),'interpretation':'fixed tasks/models, exposed-source paired stratified percentile bootstrap; approximate coverage'}

def reserve_next(charged,remaining,cap):
    require(all(integer(v) and v>=0 for v in (charged,remaining,cap)),'finite integer ceilings')
    require(charged+remaining<=cap,'all-attempt full remaining maxima do not fit');return charged+remaining
def submission_allowed(status):
    require(status=='NEVER_SUBMITTED','ambiguous, running, failed or accepted allocation cannot be blindly retried')
def exclusive_write(path,payload,max_bytes):
    require(isinstance(payload,bytes) and len(payload)<=max_bytes,'pre-write output bound')
    with Path(path).open('xb') as f:f.write(payload)
def execute(*args,**kwargs):
    raise PermissionError('PREPARATION ONLY: production bindings, authenticated freeze and separate execution approval do not exist. No model, physics or allocation may run.')

if __name__=='__main__':
    import sys
    if sys.argv[1:] == ['check-grid']:
        root=Path(__file__).resolve().parent;validate_models(json.loads((root/'INPUTS.json').read_text()));print(json.dumps(validate_grid(json.loads((root/'GRID.json').read_text()))))
    else:execute()
