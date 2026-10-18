"""Inspect ONLY named retained JSON metadata for coefficient fields/pointers.
No metrics, tensors, dataset values, outcomes or general archival search.
"""
import json
from source_view import record
from v2_ops import V1,put
inputs=json.loads((V1/'INPUTS.json').read_text());out=[]
for m in inputs['models']:
    ref=m['summary'];r,b=record(ref['path']);assert r['sha256']==ref['sha256'];d=json.loads(b)
    interesting={}
    for k,v in d.items():
        if any(term in k.lower() for term in ('cache','manifest','normaliz','scaler','mean','std','robust')):
            # Numeric arrays, if unexpectedly present, are NOT decoded further
            # or used. Field presence is enough to revise the disabled access plan.
            interesting[k]={'type':type(v).__name__,'path':v if isinstance(v,str) and v.startswith('/') else None,'keys':list(v) if isinstance(v,dict) else None,'length':len(v) if isinstance(v,(list,str)) else None}
    out.append({'model_id':m['id'],'record':r['path'],'sha256':r['sha256'],'top_level_coefficient_related_fields':interesting})
put('RETAINED-SCALER-RECORDS.json',{'scope':'18 exact already recovered proposer summaries only; names/types/paths, no metric or tensor values','records':out,'historical_native_numeric_identity_authenticated':False})
print(json.dumps(out[:2]))
