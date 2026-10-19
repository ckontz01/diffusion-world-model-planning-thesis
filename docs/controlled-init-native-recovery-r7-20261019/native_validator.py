"""Fresh model-free validator after every writer group/log is independently closed."""
import json,os,sys,time
from pathlib import Path
from sealed_records import need,read,sha
from native_models import source_module
from selected_inputs import load
import evidence_checks as checks
from resumption import group_binding
from runtime_evidence import read as read_runtime,authenticate
from runtime_bind import inventory

def main(request,closed):
 need(closed['all_owned_writer_groups_and_logs_closed'] is True,'trusted parent-owned process/log closure required')
 need(closed['source_bundle_sha256']==request['source_bundle_sha256'],'external frozen execution source')
 checker=source_module('corrected_acceptance',request['checker']['path'],request['checker']['sha256'])
 technical=request['kind']=='technical';groups=len(request['arm_order']);all_records={};categories={};calls=0;commands=0;resets=0;renderers=0
 expected_runtime=inventory(request['runtime_binding'])
 for row in request['own_sources']:expected_runtime[os.path.realpath(row['path'])]=dict(bytes=row['bytes'],sha256=row['sha256'])
 memberships={}
 for ordinal,arm in enumerate(request['arm_order']):
  group=closed['blocks'][ordinal];block,record_root,execution_source=group_binding(request,group,ordinal)
  for field,phase in [('runtime_before_decode','before_decode'),('runtime_before_first_forward','before_first_forward'),('runtime_at_closure','at_closure')]:
   if request.get('resume_block') is not None and ordinal==0:proof=block[field];owner_tmp=request['resume_block']['owner_tmp']
   else:proof=read_runtime(block[field],request['runtime_evidence_root'],ordinal,phase);owner_tmp=request['temporary_root']
   authenticate(proof,request,expected_runtime,owner_tmp,request['validation_deadline'])
  memberships.setdefault(record_root,set()).update(row['path'] for row in block['records']);memberships[record_root].add(f'block-{ordinal}.json')
  episodes=[row for row in request['episodes'] if row['arm']==arm]
  ref=request['inputs']['tasks'][request['task']]['dataset'];ref=dict(ref,bytes=ref['historical_bytes'])
  selected,_=load(request['task'],request['sources'],episodes,ref,request['content_proof']['verified'][request['task']])
  manifests=closed['blocks'][ordinal]['records'];need(len(manifests)==50,'all original slots independently closed')
  for lane,(selected_record,manifest) in enumerate(zip(selected,manifests)):
   need(time.monotonic()<request['validation_deadline'],'finite independent validation deadline')
   expected_name=f'block-{ordinal}-lane-{lane:02}.zip';need(manifest['path']==expected_name,'fixed exact output namespace')
   value=read(Path(record_root)/expected_name,manifest)
   model=next(row for row in request['inputs']['models'] if row['task']==request['task'] and row['block']==request['block'] and row['arm']==arm)
   expected=dict(task=request['task'],block=request['block'],arm=arm,lane=lane,source_key=selected_record['source']['source_key'],
    environment_seed=selected_record['environment_seed'],model_sha256=model['checkpoint_sha256'],runtime_binding_sha256=request['runtime_binding_sha256'],
    source_bundle_sha256=execution_source,start=selected_record['start'],goal=selected_record['goal'])
   category=checks.record(value,expected,checker,technical)
   categories[(ordinal,lane)]=category;all_records[(ordinal,lane)]=value
   calls+=len(value['calls']);commands+=len(value['trace']);resets+=1;renderers+=value['render_calls']
   need(value['preparation_integrations']==(50 if request['task']=='cube' else 0),'retained Cube preparation counted separately from canonical clock')
   need(value['canonical_controller_refreshes']==(1 if request['task']=='cube' else 0),'one additional nonintegrating Cube hold-target refresh')
 if technical:
  need(groups==4 and calls==200 and resets==200 and commands<=1000,'exact prespecified technical tranche')
  for lane in range(50):
   need(len({categories[(ordinal,lane)] for ordinal in range(4)})==1,'paired/repeated initial lifecycle mismatch')
   checks.paired_repeat(all_records[(0,lane)],all_records[(3,lane)],True)
   checks.paired_repeat(all_records[(1,lane)],all_records[(2,lane)],True)
   checks.paired_repeat(all_records[(0,lane)],all_records[(1,lane)],False)
 else:
  need(groups==2 and calls==200 and resets==100 and commands<=5000,'full original paired main shard')
  for lane in range(50):
   need(categories[(0,lane)]==categories[(1,lane)],'paired main initial lifecycle categories')
   for key in ('actual_numeric','raw_current','raw_goal','processed_images','default_integration','assigned_integration','initial','environment_rng'):
    checks.same(all_records[(0,lane)][key],all_records[(1,lane)][key])
 for record_root,allowed in memberships.items():need({path.name for path in Path(record_root).iterdir()}==allowed,'no omitted/extra current or exact saved-root record')
 result=dict(status='TECHNICAL_INDEPENDENTLY_ACCEPTED' if technical else 'MAIN_SHARD_INDEPENDENTLY_ACCEPTED',
  job_id=request['job_id'],task=request['task'],block=request['block'],kind=request['kind'],source_bundle_sha256=request['source_bundle_sha256'],
  all_original_slots=resets,proposal_and_cost_calls=calls,native_commands=commands,renderer_calls=renderers,
  parent_closed_identity=closed['closed_identity'],no_efficacy_summary=True,finite_adverse_diagnostics_retained=True)
 raw=(json.dumps(result,sort_keys=True)+'\n').encode();need(len(raw)<=65536,'small independent acceptance control')
 with open(Path(request['controls'])/'INDEPENDENT-ACCEPTANCE.json','xb') as file:file.write(raw);file.flush();os.fsync(file.fileno())

if __name__=='__main__':raise PermissionError('frozen parent-owned validator role only')
