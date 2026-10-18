"""Exact named source follow-up only. No simulator/package import or payload read."""
import base64,json,shlex
from pathlib import Path
from v2_ops import ROOT,put,run,sha
SITE='/lustreFS/data/superworld/ckontzias/thesis/envs/hi-lewm-artifact-py311-cu121-swm006/lib/python3.11/site-packages'
PROGRAM=r'''
import os,stat,json,sys,hashlib,base64
d=json.load(sys.stdin);out={'files':[],'errors':[]};total=0
for path in d['paths']:
 try:
  s=os.lstat(path)
  if not stat.S_ISREG(s.st_mode) or s.st_size>300000:raise ValueError('bounded ordinary source only')
  if not path.endswith(('.py','.xml')):raise ValueError('source extensions only')
  if total+s.st_size>1500000:raise ValueError('aggregate source bound')
  with os.fdopen(os.open(path,os.O_RDONLY|os.O_NOFOLLOW),'rb') as f:b=f.read(300001)
  if len(b)!=s.st_size:raise ValueError('changed source')
  b.decode('utf8');total+=len(b);out['files'].append({'path':path,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'base64':base64.b64encode(b).decode()})
 except Exception as e:out['errors'].append({'path':path,'error':repr(e)})
print(json.dumps(out,sort_keys=True))
'''
if __name__=='__main__':
    assert Path('D:/WSL/Thesis-Ubuntu/ext4.vhdx').is_file(),'existing configured disk unavailable; no retry or repair'
    paths=[SITE+s for s in ['/ogbench/manipspace/controllers/__init__.py','/ogbench/manipspace/controllers/diff_ik.py','/stable_worldmodel/spaces.py','/stable_worldmodel/spaces/__init__.py','/dm_control/suite/reacher.py','/dm_control/suite/reacher.xml']]
    code='import base64;exec(compile(base64.b64decode('+repr(base64.b64encode(PROGRAM.encode()).decode())+'),"<named-v2-sources>","exec"))'
    args=['wsl.exe','-d','Thesis-Ubuntu','-u','chris','--','timeout','55s','ssh','-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ConnectionAttempts=1','prometheus','timeout 45s python3 -B -c '+shlex.quote(code)]
    out,rc=run('V2CONTROLLERSOURCES001',args,60,input=json.dumps({'paths':paths}).encode());assert rc==0,'retained transport failure; no retry'
    d=json.loads(out)
    for r in d['files']:
        b=base64.b64decode(r.pop('base64'));name='source-evidence/'+r['sha256']+'.txt';put(name,b);r['saved']=name
    d['program_sha256']=sha(PROGRAM.encode());put('CONTROLLER-SOURCES.json',d);print(json.dumps(d))
