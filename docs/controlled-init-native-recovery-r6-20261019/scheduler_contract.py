"""Exact existing single-GPU dispatch authentication, never an allocator."""
import os,re
def need(value,message):
 if not value:raise ValueError(message)
def fields(text):return {part.split('=',1)[0]:part.split('=',1)[1] for part in text.split() if '=' in part}
def memory(text):
 match=re.fullmatch(r'(\d+)([KMGT]?)',text);need(match is not None,'scheduler memory unit')
 return int(match[1])*1024**('KMGT'.index(match[2])+1 if match[2] else 0)
def validate(text,job,name,pending=True,uid=None,wall_seconds=900):
 uid=os.getuid() if uid is None else uid;f=fields(text)
 need(not any(key.startswith(('Array','HetJob')) or key in ('PackJobId','PackJobOffset') for key in f),'no array/heterogeneous expansion')
 need(f.get('JobId')==job and f.get('JobName')==name and f.get('UserId','').endswith('('+str(uid)+')'),'exact independently submitted owned job')
 need(f.get('Partition')=='a6000' and f.get('QOS')=='normal-a6000','existing fixed route')
 need(f.get('NumCPUs')=='8' and f.get('NumNodes') in (('1','1-1') if pending else ('1',)),'exact 8CPU one-node request')
 need(memory(f.get('MinMemoryNode',''))==64*1024**3 and f.get('Requeue')=='0','64GiB, no retry/requeue')
 need(type(wall_seconds) is int and wall_seconds in (840,900),'fixed reviewed technical/main wall contract')
 need(f.get('TimeLimit')==('00:14:00' if wall_seconds==840 else '00:15:00') and f.get('ReqNodeList')=='gpu09','exact requested gpu09 allocation')
 tres=f.get('ReqTRES',f.get('TRES','')) if pending else f.get('AllocTRES',f.get('TRES',''))
 values=dict(item.split('=',1) for item in tres.split(',') if '=' in item)
 need(values.get('cpu')=='8' and memory(values.get('mem',''))==64*1024**3 and values.get('node')=='1','complete actual CPU/memory/node TRES')
 gpu=[(key,value) for key,value in values.items() if key.startswith('gres/gpu')]
 need(gpu and all(value=='1' for key,value in gpu) and not any(key.startswith(('gres/mps','gres/shard')) for key in values),'exact one GPU, not MPS/shard')
 if pending:
  need(f.get('JobState')=='PENDING' and f.get('Reason') in ('JobHeldUser','JobHeldAdmin') and f.get('NodeList') in ('(null)','None',''),'independent held/unallocated gate')
 else:need(f.get('JobState')=='RUNNING' and f.get('NodeList')=='gpu09','actual exact running compute node')
 return f
