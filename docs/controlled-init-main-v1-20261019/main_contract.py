"""Pure fixed-grid main-request binding. No allocator or data/model execution."""
import copy,hashlib,json
GRID_SHA='36a29dd80572f1e5ae1c96eb14a1a6e7891cab65531eb78949b59b79e5e05681'
GPU_LIMIT=72900

def need(value,text):
 if not value:raise ValueError(text)

def sha(raw):return hashlib.sha256(raw).hexdigest()

def grid_from_bytes(raw):
 need(sha(raw)==GRID_SHA,'exact unchanged reviewed GRID bytes')
 value=json.loads(raw)
 need(len(value['ordered_jobs'])==72 and len(value['ordered_episodes'])==7200 and len(value['ordered_sources'])==1200,'complete unchanged campaign')
 for index,job in enumerate(value['ordered_jobs']):
  need(type(job['job_index']) is int and job['job_index']==index and job['execution_enabled'] is False,'original disabled preparation provenance remains unchanged')
  need(job['task'] in ('pusht','cube','reacher') and job['block'] in (6101,6102,6103) and sorted(job['arm_order'])==['gaussian','velocity'],'fixed cells and arm order')
  need(len(job['source_indices'])==50 and all(type(i) is int for i in job['source_indices']) and len(set(job['source_indices']))==50,'fifty exact source indices')
  episodes=[row for row in value['ordered_episodes'] if row['job_index']==index]
  sources=[row for row in value['ordered_sources'] if row['task']==job['task'] and row['eval_index'] in job['source_indices']]
  need(len(episodes)==100 and len(sources)==50,'complete fixed paired shard')
  need([row['eval_index'] for row in sources]==job['source_indices'],'source order, not reordered selections')
  for lane,source in enumerate(sources):
   paired=[row for row in episodes if row['lane']==lane]
   need(len(paired)==2 and {row['arm'] for row in paired}=={'velocity','gaussian'},'two original arms per lane')
   need(all(row['source_key']==source['source_key'] and row['eval_index']==source['eval_index'] and row['task']==job['task'] and row['block']==job['block'] for row in paired),'exact source/episode/cell association')
   need(type(paired[0]['environment_seed']) is int and paired[0]['environment_seed']==paired[1]['environment_seed'],'unchanged exact integer paired seed')
  need(all(type(job['proposal_seeds'][arm]) is int and 0<=job['proposal_seeds'][arm]<2**63 for arm in job['arm_order']),'64-bit seed precision, no JS/float conversion')
 return value

def gpu_bound(prior_seconds,technical_rows):
 need(type(prior_seconds) is int and prior_seconds==390,'all seven failed allocation charges retained')
 need(len(technical_rows)==9 and all(type(row) is int and 0<row<=840 for row in technical_rows),'all nine actual terminal technical durations')
 total=prior_seconds+sum(technical_rows)+72*900
 need(total<=GPU_LIMIT,'actual failed plus technical plus full future main maxima')
 return total

def request_for(grid,template,index,paths,bundle,own_sources,all_tmp,all_controls,overlay_root):
 need(type(index) is int and 0<=index<72,'fixed job index')
 job=copy.deepcopy(grid['ordered_jobs'][index]);task=job['task']
 result=copy.deepcopy(template)
 result.update(kind='main',task=task,block=job['block'],job=job,arm_order=job['arm_order'],
  sources=[copy.deepcopy(row) for row in grid['ordered_sources'] if row['task']==task and row['eval_index'] in job['source_indices']],
  episodes=[copy.deepcopy(row) for row in grid['ordered_episodes'] if row['job_index']==index],
  run_root=paths['root'],output=paths['output'],controls=paths['controls'],temporary_root=paths['tmp'],all_tmp_root=paths['all_tmp'],
  permit=paths['permit'],job_name='controlled-init-main-'+str(index).zfill(2),source_bundle_sha256=bundle,own_sources=own_sources,
  overlay_root=overlay_root,overlay_roots=[overlay_root]+template['overlay_roots'],wall_seconds=900,
  all_tmp_roots=all_tmp,all_control_roots=all_controls,runtime_evidence_root=paths['controls']+'/runtime-evidence',
  resume_block=None,prior_terminal_accounting=None)
 for key in ('job_id','CPUs','work_deadline','validation_deadline','renderer_asset','prior_initial_rng'):result.pop(key,None)
 need(result['job']==grid['ordered_jobs'][index] and len(result['sources'])==50 and len(result['episodes'])==100,'exact unchanged main request')
 need(result['adapter_sha256']==template['adapter_sha256'] and result['coefficient_reference']==template['coefficient_reference'],'same tested initialization and preprocessing')
 need(result['runtime_binding_sha256']==template['runtime_binding_sha256'] and result['inputs']==template['inputs'],'same runtime and all fixed checkpoint/model bindings')
 need(len(all_tmp)==len(set(all_tmp)) and paths['all_tmp'] in all_tmp and len(all_controls)==len(set(all_controls)) and paths['controls'] in all_controls,'all retained storage roots, no omitted copies')
 return result
