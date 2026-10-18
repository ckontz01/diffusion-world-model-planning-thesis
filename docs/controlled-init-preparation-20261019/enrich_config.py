"""Bind only newly read named evaluator YAML metadata, retaining prior input version."""
import hashlib,json
from prepare_ops import ROOT,save
if __name__=='__main__':
    old=(ROOT/'INPUTS.json').read_bytes();save('evidence/INPUTS-BIND-002.json',old);inp=json.loads(old)
    cfg=json.loads((ROOT/'CURRENT-EVAL-CONFIG.json').read_text());assert not cfg['errors'] and len(cfg['reads'])==3
    keys={'pusht':['action','proprio','state'],'reacher':['action'],'cube':['action']}
    for task,v in inp['tasks'].items():
        r=next(r for r in cfg['reads'] if r['path'].endswith('/'+task+'.yaml'));text=(ROOT/r['saved']).read_text();assert 'img_size: 224' in text and 'history_size' not in text
        v['current_eval_config']=r;v['native_scaler_columns']=keys[task]
    inp['normalizers']['native']['deterministic_recovery_plan']={'columns_by_task':keys,'current_yaml_binding':cfg,'not_proved_historical_columns':True,'datasets':'exact three full dataset identities in tasks; never another cohort or data version','algorithm':'get_col_data for each listed column in YAML order; preserve returned row order and dtype; values[~np.isnan(values).any(axis=1)]; StandardScaler(copy=True,with_mean=True,with_std=True).fit(values); bind numeric mean_,var_,scale_,n_samples_seen_ plus dtype/order/NaN-mask commitment; goal aliases share non-action processor','versions_from_retained_environment_freeze':{'numpy':'2.2.6','scikit-learn':'1.9.0'},'historical_version_equivalence_proved':False,'exposure':'full action columns for all three datasets plus full PushT proprio/state; includes non-selected and potentially protected-partition records; no image arrays needed for this recovery','approval_now':False,'constraint':'prefer authenticated retained coefficients; a recovery using current source/version without historical equality is a separately reviewed preprocessing change, not an initialization-only repair'}
    (ROOT/'INPUTS.json').write_text(json.dumps(inp,sort_keys=True,ensure_ascii=False)+'\n',encoding='utf8')
    print(json.dumps({'named_eval_configs':3,'columns':keys,'execution_enabled':False}))
