"""Only the three EXACT already-accepted source/goal provenance records.
No general records search and no dataset values. A metadata match is not an
immutable content binding. Absence of such proof stays an explicit STOP.
"""
import json,sys
from stage_ops import ROOT,V1,V2,put,sha
sys.path.insert(0,str(V2));from source_view import record
def main():
    inputs=json.loads((V1/'INPUTS.json').read_text());rows=[]
    for task in ('cube','pusht','reacher'):
        ref=inputs['tasks'][task]['role']['provenance'];r,b=record(ref['path']);assert sha(b)==ref['sha256'];d=json.loads(b)
        identity={k:v for k,v in d.items() if k in ('dataset','dataset_sha256','dataset_file_identity','created_at','created_utc','immutable_content_receipt','immutable_snapshot','content_seal')}
        assert d['dataset']==inputs['tasks'][task]['dataset']['path'] and d['dataset_sha256']==inputs['tasks'][task]['dataset']['sha256']
        rows.append({'task':task,'accepted_record':r['path'],'accepted_record_sha256':r['sha256'],'accepted_dataset_identity':identity,'current_immutable_content_binding_authenticated':False,'why':'historical content digest/file identity retained, but no accepted current immutable snapshot/content seal receipt is present in this named chain; matching metadata alone cannot close it'})
    put('DATASET-IDENTITY-CHAIN.json',{'records':rows,'named_records_only':True,'dataset_array_or_pixel_bytes_read':0,'accepted_current_identity_bindings':[],'required_action':'Before fitting, STOP if independently trusted current immutable/content identity cannot be supplied by this accepted chain. No whole-dataset hash fallback authorized.'})
    print(json.dumps(rows))
if __name__=='__main__':main()
