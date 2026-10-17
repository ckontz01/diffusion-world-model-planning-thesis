"""Only predicted features/goal enter fixed temporal selection; no future labels."""
from types import SimpleNamespace
import numpy as np
from wm_diag0.core import native_terminal_score,array_id

TIMES=(5,10,15,20,25)
RULES=('F5','F10','F15','F20','F25','MIN')

def select(predicted,goal,score_id):
    p=np.asarray(predicted);g=np.asarray(goal)
    if p.ndim<3 or p.shape[1]!=5 or p.shape[2:]!=g.shape or not 1<=len(p)<=16 or p.dtype!=g.dtype or p.dtype.str!='<f4' or not np.isfinite(p).all() or not np.isfinite(g).all():raise ValueError('accepted finite native five-position F32 trajectories only')
    if score_id not in ('terminal_sum','terminal_mse'):raise ValueError('unchanged native S0 reduction')
    contract=SimpleNamespace(feature_shape=tuple(g.shape),native_score_id=score_id)
    columns=[]
    for k in range(5):
        # Same expression, dtype and coordinate reduction at every time.
        features=SimpleNamespace(values=p[:,k:k+1,...],contract=contract)
        columns.append(native_terminal_score(features,g))
    costs=np.stack(columns,axis=1)
    if costs.dtype!=p.dtype or not np.isfinite(costs).all():raise ValueError('finite native scoring path')
    earliest=np.argmin(costs,axis=1);minimum=np.min(costs,axis=1)
    scores={name:costs[:,k] for k,name in enumerate(RULES[:5])};scores['MIN']=minimum
    indices={name:int(np.argmin(value)) for name,value in scores.items()}
    return {'times':list(TIMES),'native_dtype':p.dtype.str,'native_score_id':score_id,'costs_by_candidate_time':costs.astype(np.float64).tolist(),
        'scores':{k:v.astype(np.float64).tolist() for k,v in scores.items()},'indices':indices,'tied_min_candidate_indices':{k:np.flatnonzero(v==v.min()).tolist() for k,v in scores.items()},
        'candidate_earliest_MIN_time':[TIMES[int(k)] for k in earliest],'candidate_MIN_time_ties':[[TIMES[k] for k in range(5) if costs[i,k]==minimum[i]] for i in range(len(p))],
        'MIN_attaining_time':TIMES[int(earliest[indices['MIN']])],'candidate_action_chunk_length_unchanged':25,'recorded_outcome_budget_unchanged':50,
        'realized_features_success_clocks_tail_outcomes_used_for_selection':False,'scores_array_id':array_id(costs)}

def bridge(selection,saved_costs,choices):
    saved=np.asarray(saved_costs)
    if saved.shape!=(4,len(selection['costs_by_candidate_time'])) or not np.isfinite(saved).all() or len(choices)!=4 or np.argmin(saved,axis=1).tolist()!=list(choices):raise ValueError('historical saved costs and choices authoritative')
    endpoint=np.asarray(selection['scores']['F25'],dtype=np.float64);old=saved[0]
    def ties(v):
        return [np.flatnonzero(v==x).tolist() for x in np.unique(v) if np.sum(v==x)>1]
    return {'historical_P0_index':int(choices[0]),'same_arithmetic_F25_index':selection['indices']['F25'],'choice_changed':int(choices[0])!=selection['indices']['F25'],
        'saved_P0_costs':old.tolist(),'F25_minus_saved_P0_costs':(endpoint-old).tolist(),'max_absolute_cost_difference':float(np.max(np.abs(endpoint-old))),
        'exactly_equal_candidate_costs':int(np.sum(endpoint==old)),'historical_exact_cost_tie_groups':ties(old),'F25_exact_cost_tie_groups':ties(endpoint),
        'historical_tied_min_candidate_indices':np.flatnonzero(old==old.min()).tolist(),'F25_tied_min_candidate_indices':selection['tied_min_candidate_indices']['F25'],
        'historical_P0_unchanged':True,'precision_or_tie_tolerance_changed':False}

def paired(rows):
    rng=np.random.default_rng(2026101702);matrices={task:rng.integers(0,32,size=(10000,32)) for task in ('pusht','reacher')};result={}
    for task in matrices:
        sources=None
        for backbone in ('lewm','dinowm_noprop'):
            group=sorted([r for r in rows if r['task']==task and r['backbone']==backbone],key=lambda r:r['root_index'])
            if [r['root_index'] for r in group]!=list(range(32)):raise ValueError('all32 source parents required')
            ids=[r['root_id'] for r in group]
            if sources is not None and ids!=sources:raise ValueError('physical source pairing across backbones')
            sources=ids;comparisons={}
            for control in RULES[:5]+('P0',):
                delta=np.array([r['outcomes']['MIN']['mean']-r['outcomes'][control]['mean'] for r in group])
                boot=delta[matrices[task]].mean(axis=1)
                comparisons['MIN-'+control]={'difference':float(delta.mean()),'ci95_percentile':np.quantile(boot,[.025,.975],method='linear').tolist(),
                    'gains':int(np.sum(delta>0)),'losses':int(np.sum(delta<0)),'ties':int(np.sum(delta==0)),'parent_effects':delta.tolist(),'primary':control=='F25'}
            result[task+'|'+backbone]=comparisons
    return result,{task:array_id(matrix) for task,matrix in matrices.items()}
