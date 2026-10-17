"""Complete fixed temporal tables and every-parent rows; compact results only."""
import json
from .common import DOC,identity,write_new
from .numerics import RULES

def pc(x):return '{:.3f}%'.format(100*x)
def pp(x):return '{:+.3f} pp'.format(100*x)
def glt(x):return '{}/{}/{}'.format(x['gains'],x['losses'],x['ties'])
def interval(x):return '{} [{}, {}]'.format(pp(x['difference']),pp(x['ci95_percentile'][0]),pp(x['ci95_percentile'][1]))

def main():
    path=DOC/'collected/output/DERIVED-RESULTS.json';r=json.loads(path.read_text());interpretation=(DOC/'INTERPRETATION.md').read_text(encoding='utf8')
    if r['status']!='ONE_COMPLETE_FIXED_TEMPORAL_SAVED_DATA_PASS' or len(r['parents'])!=128 or len(r['settings'])!=4:raise ValueError('complete fixed temporal result required')
    lines=['# WM-DIAG2-TIME — complete fixed saved-data discovery','',
        'All128 task/backbone evaluations,64 physical source parents shared across backbones (32/task), all four settings. Candidates and two draws are not independent parents. MIN is the sole proposed rule; all five fixed-time controls are retained without selecting a best horizon. All cohorts are exposed discovery; PushT is a contrast, not held-out transfer.','',
        'Primary: MIN minus same-arithmetic endpoint25 (F25). Historical P0 remains authoritative and separate. New descriptive paired intervals: seed2026101702,10000 shared task-source resamples; no confirmatory/multiplicity/architecture/independent-training-seed claim. Every selected identity keeps its complete25-action chunk and unchanged native stopping/tail to50 actions.','']
    for key,s in r['settings'].items():
        old=s['original_copied_not_reestimated'];bridge=s['numerical_bridge']
        lines+=['## '+key.replace('|',' / '),'',
            'Original P0 {} interval {}; O0 {} interval {}; original O0-P0 {}. Original estimates/intervals copied, not rerun.'.format(pc(old['P0']),old['P0_ci95'],pc(old['O0']),old['O0_ci95'],json.dumps(old['O0_minus_P0'],sort_keys=True)),
            'Endpoint bridge: {} changed choices; max absolute native cost difference {:.9g}; F25-P0 {}; historical/CPU endpoint minimum-tie parents {}/{}.'.format(bridge['changed_F25_vs_P0_choices'],bridge['max_absolute_candidate_cost_difference'],pp(bridge['F25_minus_P0']['difference']),bridge['parents_with_historical_min_ties'],bridge['parents_with_endpoint_min_ties']),'',
            '| Rule/reference | Success | vs F25; G/L/T | vs P0; G/L/T | Agree P0 / O0 / native | Prefix / tail / failed draws |','|---|---:|---|---|---|---|']
        for role in RULES+('P0','O0','native'):
            x=s['selectors'][role];a=x['choice_agreement'];p=x['recorded_draw_phase_counts_not_independent_n']
            lines.append('| {} | {} | {}; {} | {}; {} | {} / {} / {} | {} / {} / {} |'.format(role,pc(x['mean_success']),pp(x['vs_F25']['difference']),glt(x['vs_F25']),pp(x['vs_P0']['difference']),glt(x['vs_P0']),pc(a['P0']),pc(a['O0']),pc(a['native']),p['prefix_success'],p['tail_success'],p['failure']))
        lines+=['','| New comparison | Difference [descriptive95% paired interval] | Parent gains/losses/ties |','|---|---|---|']
        for name,x in s['MIN_comparisons'].items():lines.append('| {}{} | {} | {} |'.format(name,' (primary)' if x['primary'] else '',interval(x),glt(x)))
        lines+=['','Attaining-time distributions count earliest sampled trajectory minima for the selected complete candidate, not success/hit clocks. Actual success can fall between samples.','',
            '| Rule/reference | Earliest candidate-MIN time counts5/10/15/20/25 | Success strictly before25 draws | Oracle terminal absorbed parents | Oracle absorbed at candidate-MIN time parents |','|---|---|---:|---:|---:|']
        for role in RULES+('P0','O0','native'):
            x=s['selectors'][role];lines.append('| {} | {} | {} | {} | {} |'.format(role,' / '.join(str(x['selected_candidate_MIN_time_distribution'][str(t)]) for t in (5,10,15,20,25)),x['actual_success_strictly_before25_draws'],x['selected_oracle_terminal_post_stop_absorbed_parents'],x['selected_oracle_absorbed_at_candidate_MIN_time_parents']))
        lines+=['','Recorded MIN transitions from each baseline (draw descriptions, not independent sample size or causal effects):','']
        for base,x in s['selectors']['MIN']['transitions_from_baseline'].items():lines.append('- {} → MIN: `{}`.'.format(base,json.dumps(x,sort_keys=True)))
        lines.append('')
    lines+=['## Every parent — no exclusions','',
        'Each selected candidate retains its full accepted25-action chunk and original50-action outcome. All candidate/time costs, exact ties, source/representation identities, outcome clocks and bridge residuals are preserved in DERIVED-RESULTS.json. “MIN time” is the earliest minimum of the selected candidate’s predicted curve, not a physical stopping instruction.','']
    for row in r['parents']:
        b=row['numerical_bridge'];lines+=['### {} / {} / parent{} ({})'.format(row['task'],row['backbone'],row['root_index'],row['root_id']),'',
            'MIN-F25 {}; MIN-P0 {}; F25-P0 {}. Source `{}`; accepted seal `{}`. F25/P0 indices {}/{}; max cost bridge residual {:.9g}.'.format(pp(row['parent_MIN_minus_F25']),pp(row['parent_MIN_minus_P0']),pp(b['F25_minus_historical_P0_outcome']),row['source_id'],row['output_seal']['sha256'],b['same_arithmetic_F25_index'],b['historical_P0_index'],b['max_absolute_cost_difference']),
            '', '| Role | Candidate index / ID | Predicted costs5/10/15/20/25 | Candidate MIN time | Two outcomes; mean | Draw phase @success clock (elapsed) | Oracle terminal / MIN-time absorbed |','|---|---|---|---:|---|---|---|']
        for role in RULES+('P0','O0','native'):
            x=row['outcomes'][role];c=row['candidates'][x['index']];clocks='; '.join('{} @{} ({})'.format(d['phase'],d['success_clock'],d['actions']) for d in c['evaluation_draws'])
            lines.append('| {} | {} / `{}` | {} | {} | {}; {} | {} | {} / {} |'.format(role,x['index'],x['candidate_id'],' / '.join('{:.8g}'.format(z) for z in c['predicted_S0_at_five_times']),x['candidate_MIN_time'],x['two_outcomes'],x['mean'],clocks,x['oracle_terminal_post_stop_absorbed'],x['oracle_feature_absorbed_at_candidate_MIN_time']))
        lines+=['','Historical minimum ties {}; F25 minimum ties {}; MIN candidate ties {}; MIN selected candidate time ties {}.'.format(b['historical_tied_min_candidate_indices'],b['F25_tied_min_candidate_indices'],row['selection']['tied_min_candidate_indices']['MIN'],row['selection']['candidate_MIN_time_ties'][row['outcomes']['MIN']['index']]),'']
    lines+=['## One bounded interpretation and decision','',interpretation,'','## Provenance and limits','',
        '- Frozen source identity: `'+r['freeze']['sha256']+'`; original publication `'+r['original_publication']+'`; DIAG1 `'+r['previous_DIAG1_publication']+'`.',
        '- MIN is minimum predicted latent goal distance, not a calibrated success probability, literal first-hit detector or changed physical stopping rule.',
        '- Fixed-bank/single-decision evidence does not establish a repeatedly deployed or newly MIN-optimized CEM planner. No CEM populations, sources, predictions or outcomes were regenerated.',
        '- Success clocks/absorbed oracle records were joined only after immutable selection seals. Absorption/stopping mechanisms are not isolated by this comparison.',
        '- No best-horizon nomination, thresholds, learned correction, additional correction families or automatic prospective launch. No novelty, repaired-dynamics or state-of-the-art claim.',
        '- Existing model/representation, finite-bank, two-draw and all original study limitations remain; no old intervals replaced.','']
    write_new(DOC/'RESULTS.md','\n'.join(lines).encode(),limit=3000000)
    write_new(DOC/'REPORT-RECEIPT.json',{'status':'COMPLETE_FOUR_SETTING_ALL128_PARENT_TEMPORAL_REPORT','all_parent_rows':128,'derived_results':identity(path),'report':identity(DOC/'RESULTS.md'),'interpretation':identity(DOC/'INTERPRETATION.md')})
    print(json.dumps({'status':'COMPLETE_TEMPORAL_REPORT','report':identity(DOC/'RESULTS.md')}))

if __name__=='__main__':main()
