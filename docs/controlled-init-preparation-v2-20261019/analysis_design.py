"""Corrected distribution gate. No real-data analysis CLI or execution authority."""
import itertools,math
import numpy as np
from baseline import original,require
TASKS=('pusht','reacher','cube');BLOCKS=(6101,6102,6103);ARMS=('velocity','gaussian')
def summarize_calls(calls):
    """All 8 shards x 2 cycles x 50 lanes, including inactive padding, per arm.
    Boundary = mean(clipped == normalized lower OR upper bound), across ALL
    coordinates of that original sampler call. Diversity = original torch
    clipped.flatten(2).std(dim=1).mean(), including its original correction.
    No recomputation using a new NumPy std convention or endpoint tolerance.
    """
    expected=set(itertools.product(range(8),range(2),range(50)));seen=set()
    boundaries=[];diversities=[]
    for r in calls:
        key=(r['shard'],r['cycle'],r['lane'])
        require(all(type(v) is int for v in key) and key in expected and key not in seen,'missing/duplicate/foreign call layout')
        seen.add(key)
        b=r['boundary_fraction'];d=r['call_mean_coordinate_std']
        require(type(b) in (float,int) and type(d) in (float,int) and math.isfinite(b) and math.isfinite(d),'non-finite/type-invalid proposal diagnostics: technical fault')
        require(0<=b<=1 and d>=0,'impossible diagnostic')
        require(type(r['candidate_count']) is int and r['candidate_count']==300 and r['finite_proposals'] is True,'count/finiteness fault')
        boundaries.append(b);diversities.append(d)
    require(seen==expected,'complete main-study call evidence required, not only active calls')
    return {'maximum_call_boundary_fraction':max(boundaries),'mean_boundary_fraction':math.fsum(boundaries)/len(boundaries),'minimum_call_mean_coordinate_std':min(diversities),'call_count':len(boundaries),'finite_proposals':True}
def integrity_interpretation(diagnostics):
    expected=set(itertools.product(TASKS,BLOCKS,ARMS));seen=set();adverse=[];summaries=[]
    for r in diagnostics:
        key=(r['task'],r['block'],r['arm'])
        require(key in expected and key not in seen,'all 18 task/block/arm reports exactly once');seen.add(key)
        s=summarize_calls(r['calls']);s.update(task=key[0],block=key[1],arm=key[2]);summaries.append(s)
        if s['maximum_call_boundary_fraction']>=.25 or s['minimum_call_mean_coordinate_std']<=0:adverse.append(dict(zip(('task','block','arm'),key)))
    require(seen==expected,'all 18 distribution reports required')
    return {'distribution_qualified_both_arms':not adverse,'summaries':summaries,'adverse_task_block_arm':adverse,'boundary_criterion':'maximum call boundary across shards < 0.25, STRICT','mean_is_descriptive_only':True,'historical_scope':'original analyzer treatment arm only','both_arm_application_is_new':True,'exclude_or_retune':False,'interim_efficacy_decision':False}
def fixed_analysis(episodes,grid,diagnostics,paired_initials):
    from acceptance_v2 import validate_pairs
    validate_pairs(paired_initials,grid)
    result=original.aggregate(episodes,grid);difference=result.pop('_differences');interval=original.bootstrap(difference)
    result['absolute_equal_task_success_rates_by_arm']=np.asarray(result['absolute_rates_by_task_arm']).mean(axis=0).tolist()
    result['interval']=interval;result['integrity']=integrity_interpretation(diagnostics)
    lo,hi=interval['aggregate_95ci']
    result['interpretation']='negative fixed-interface contrast' if hi<0 else ('inconclusive for superiority, not equivalence' if lo<=0 else 'narrow fixed-interface support, conditional on all technical and proposal-integrity checks')
    if not result['integrity']['distribution_qualified_both_arms']:result['interpretation']+='; distribution criterion failed, limit claim and retain all cases'
    return result
def execute(*args,**kwargs):raise PermissionError('PREPARATION ONLY: no analysis of research outcomes or native execution authorized')
if __name__=='__main__':execute()
