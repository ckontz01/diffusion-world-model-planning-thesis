"""Outcome-blind model-free analysis/interpretation design; library only, no real-data CLI."""
import math
import numpy as np
from contracts import aggregate,bootstrap,require,finite

def bind_selected_model(proposed,expected):
    for field in ('id','task','block','arm','checkpoint_sha256','normalizer_fields'):
        require(proposed[field]==expected[field],'wrong frozen model/normalizer binding: '+field)

def check_normalizer_values(values,latent_dim,action_dim):
    shapes={'latent_mean':latent_dim,'latent_std':latent_dim,'action_mean':action_dim,'action_std':action_dim,'robust_low':action_dim,'robust_high':action_dim}
    require(set(values)==set(shapes),'complete original normalizer fields only')
    for k,n in shapes.items():require(finite(values[k]).shape==(n,),'saved normalizer shape')
    for k in ('latent_std','action_std'):require(bool(np.all(finite(values[k])>1e-6)),'saved scale floor')
    require(bool(np.all(finite(values['robust_high'])>finite(values['robust_low']))),'robust bounds')

def integrity_interpretation(diagnostics):
    """All task/block/arm records required. Finite adverse distributions remain outcomes.
    These are the original boundary/diversity definitions, not ACID margins.
    """
    expected={(t,b,a) for t in ('pusht','reacher','cube') for b in (6101,6102,6103) for a in ('velocity','gaussian')}
    require({(r['task'],r['block'],r['arm']) for r in diagnostics}==expected and len(diagnostics)==18,'all 18 distribution reports')
    adverse=[]
    for r in diagnostics:
        boundary=r['mean_boundary_fraction'];diversity=r['minimum_call_mean_coordinate_std']
        require(math.isfinite(boundary) and math.isfinite(diversity),'non-finite proposal diagnostics: technical fault')
        require(0<=boundary<=1 and diversity>=0,'impossible diagnostic value')
        require(r['candidate_count']==300 and r['finite_proposals'] is True,'proposal count/finiteness fault')
        if boundary>=.25 or diversity<=0:adverse.append({k:r[k] for k in ('task','block','arm')})
    return {'original_positive_diversity_boundary_below_025_both_arms':not adverse,'adverse_task_block_arm':adverse,'exclude_or_retune':False,'interim_efficacy_decision':False}

def fixed_analysis(episodes,grid,diagnostics):
    result=aggregate(episodes,grid);difference=result.pop('_differences');interval=bootstrap(difference)
    result['absolute_equal_task_success_rates_by_arm']=np.asarray(result['absolute_rates_by_task_arm']).mean(axis=0).tolist()
    result['interval']=interval;result['integrity']=integrity_interpretation(diagnostics)
    lo,hi=interval['aggregate_95ci']
    result['interpretation']='negative fixed-interface contrast' if hi<0 else ('inconclusive for superiority, not equivalence' if lo<=0 else 'narrow fixed-interface support, conditional on all technical and proposal-integrity checks')
    if not result['integrity']['original_positive_diversity_boundary_below_025_both_arms']:result['interpretation']+='; distribution criterion failed, limit claim and retain all cases'
    return result

