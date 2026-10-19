"""Authenticate actual completed native checks, without an efficacy readout."""
import hashlib,json,os,stat,time
from pathlib import Path
from main_contract import need,sha,gpu_bound
TECH_BUNDLE='771424d03aa0f64845d98b63bbee8f8f33ebbea58f460dcef733a7d668207cab'
IDS=[str(i) for i in range(318553,318562)]

def raw_file(path,cap,expected=None):
 fd=os.open(str(path),os.O_RDONLY|os.O_NOFOLLOW)
 with os.fdopen(fd,'rb') as file:
  before=os.fstat(file.fileno());need(stat.S_ISREG(before.st_mode) and 0<=before.st_size<=cap,'ordinary bounded control/opaque record')
  raw=file.read(cap+1);after=os.fstat(file.fileno())
 def pin(value):return(value.st_dev,value.st_ino,value.st_size,value.st_mtime_ns,value.st_ctime_ns)
 need(len(raw)<=cap and pin(before)==pin(after)==pin(os.lstat(path)),'stable opened evidence and path')
 if expected is not None:need(len(raw)==expected['bytes'] and sha(raw)==expected['sha256'],'whole exact independently closed evidence')
 return raw

def terminal_rows(text,ids,names=None,limit=840):
 rows={}
 for line in text.splitlines():
  fields=line.split('|')
  if fields[0] not in ids:continue
  need(fields[0] not in rows and len(fields)>=8,'unique exact terminal logical row')
  job,name,state,exitcode,elapsed,cpus,tres,node=fields[:8]
  need(state=='COMPLETED' and exitcode=='0:0' and elapsed.isdigit() and 0<int(elapsed)<=limit,'actual terminal success; never pending/live/stale readiness')
  need(cpus=='8' and node=='gpu09','exact allocated CPU/node')
  values=dict(part.split('=',1) for part in tres.split(',') if '=' in part)
  need(values.get('cpu')=='8' and values.get('mem') in ('64G','65536M') and values.get('node')=='1','complete actual allocation TRES')
  gpu=[value for key,value in values.items() if key.startswith('gres/gpu')]
  need(gpu and all(value=='1' for value in gpu),'one GPU, no resource expansion')
  if names is not None:need(name==names[job],'exact owned job name')
  rows[job]=dict(job_id=job,elapsed=int(elapsed),fields=fields)
 need(set(rows)==set(ids),'every exact technical job independently terminal')
 return rows

def authenticate(plan,accounting,deadline):
 need(plan['source_bundle_sha256']==TECH_BUNDLE and [row['job_id'] for row in plan['jobs']]==IDS,'literal current nine-job native controller')
 actual=json.loads(raw_file(Path(plan['study_root'])/'dispatch/DISPATCH.json',1048576))
 for field in ('source_bundle_sha256','code_root','study_root','cluster','jobs'):need(actual[field]==plan[field],'actual original dispatch, not caller self-description')
 names={row['job_id']:row['job_name'] for row in plan['jobs']};rows=terminal_rows(accounting,IDS,names)
 import sys
 templates=[];proofs=[];records=0;record_bytes=0
 # Resolve ONLY already frozen tested implementations after byte-authentication.
 first=json.loads(raw_file(plan['jobs'][0]['request_path'],1048576,dict(bytes=os.lstat(plan['jobs'][0]['request_path']).st_size,sha256=plan['jobs'][0]['request_sha256'])))
 for source in first['own_sources']:raw_file(source['path'],10000000,source)
 sys.path[:0]=first['overlay_roots']+[first['code_root']]
 from resumption import group_binding
 from runtime_evidence import read as runtime_read
 for index,job in enumerate(plan['jobs']):
  need(time.monotonic()<deadline,'finite actual nine-check authentication')
  request_raw=raw_file(job['request_path'],1048576);need(sha(request_raw)==job['request_sha256'],'exact original request bytes')
  request=json.loads(request_raw);templates.append(request);controls=Path(job['controls'])
  need(request['source_bundle_sha256']==TECH_BUNDLE and request['kind']=='technical' and request['wall_seconds']==840,'tested exact source and technical scope')
  need(not (controls/'NATIVE-FAILURE.json').exists(),'no failure artifact silently omitted')
  accepted_raw=raw_file(controls/'INDEPENDENT-ACCEPTANCE.json',65536);accepted=json.loads(accepted_raw)
  closed=json.loads(raw_file(controls/'CLOSED.json',65536));writers=json.loads(raw_file(controls/'WRITERS-CLOSED.json',2000000))
  need(closed['status']=='NATIVE_JOB_CLOSED_TERMINAL_ACCOUNTING_STILL_REQUIRED' and closed['job_id']==job['job_id'] and closed['source_bundle_sha256']==TECH_BUNDLE and closed['independent_acceptance_sha256']==sha(accepted_raw),'parent-owned closed acceptance identity')
  need(accepted['status']=='TECHNICAL_INDEPENDENTLY_ACCEPTED' and accepted['kind']=='technical' and accepted['job_id']==job['job_id'] and accepted['source_bundle_sha256']==TECH_BUNDLE and accepted['task']==request['task'] and accepted['block']==request['block'] and accepted['all_original_slots']==200 and accepted['proposal_and_cost_calls']==200 and accepted['no_efficacy_summary'] is True,'all fixed original technical slots independently accepted')
  identity=writers.pop('closed_identity');need(sha(json.dumps(writers,sort_keys=True).encode())==identity==accepted['parent_closed_identity'],'independent parent/validator complete-writer closure binding');writers['closed_identity']=identity
  need(writers['all_owned_writer_groups_and_logs_closed'] is True and writers['source_bundle_sha256']==TECH_BUNDLE and len(writers['blocks'])==len(writers['owned_groups'])==4,'complete four-group closure')
  seen_pages=set();root_members={}
  for ordinal,group in enumerate(writers['blocks']):
   owned=writers['owned_groups'][ordinal]
   if index==0 and ordinal==0:
    need(owned.get('kind')=='SAVED_WRITER_POST_RETURN_FAILURE_CLOSURE_AUTHENTICATED' and owned['old_job_id']=='318544' and owned['original_missing_receipt_not_invented'] is True,'only exact diagnosed saved block reuse')
   else:need(owned.get('owned_group_closed') is True,'real owned writer group cleanup returned')
   block,root,source=group_binding(request,group,ordinal)
   root_members.setdefault(root,set()).add('block-'+str(ordinal)+'.json')
   for row in block['records']:
    need(time.monotonic()<deadline,'bounded opaque whole-record authentication')
    need(0<row['bytes']<=2500000 and row['path'] not in root_members[root],'bounded unique preserved record')
    raw_file(Path(root)/row['path'],2500000,row);records+=1;record_bytes+=row['bytes'];root_members[root].add(row['path'])
   if not(index==0 and ordinal==0):
    for field,phase in [('runtime_before_decode','before_decode'),('runtime_before_first_forward','before_first_forward'),('runtime_at_closure','at_closure')]:
     summary=block[field];runtime_read(summary,request['runtime_evidence_root'],ordinal,phase)
     seen_pages.update(row['path'] for row in summary['pages'])
   raw_file(controls/('writer-'+str(ordinal)+'.log'),65536) if not(index==0 and ordinal==0) else None
  for root,members in root_members.items():need({path.name for path in Path(root).iterdir()}==members,'no omitted/extra successful or saved record')
  need({path.name for path in Path(request['runtime_evidence_root']).iterdir()}==seen_pages,'full lossless runtime page membership')
  raw_file(controls/'validator.log',65536)
  proofs.append(dict(index=index,job_id=job['job_id'],task=request['task'],block=request['block'],terminal_GPU_seconds=rows[job['job_id']]['elapsed'],accepted_sha256=sha(accepted_raw),closed_identity=identity,complete_opaque_records=200))
 need(records==1800,'all original native test instances including reused fifty exactly once')
 total=gpu_bound(390,[rows[job]['elapsed'] for job in IDS])
 return dict(status='ALL_NINE_NATIVE_CHECKS_TERMINAL_AND_INDEPENDENTLY_ACCEPTED',source_bundle_sha256=TECH_BUNDLE,jobs=proofs,records=records,opaque_record_bytes_authenticated=record_bytes,efficacy_payloads_decoded=False,prior_failed_GPU_seconds=390,technical_GPU_seconds=sum(rows[job]['elapsed'] for job in IDS),full_future_GPU_seconds=total,total_GPU_limit=72900),templates
