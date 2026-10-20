"""One exact-path, read-only availability/source/identifier query. No imports of research code."""
import base64,hashlib,json,shlex
from pathlib import Path
from prepare_ops import ROOT,run,save
P='/lustreFS/data/superworld/ckontzias/thesis'
SITE=P+'/envs/hi-lewm-artifact-py311-cu121-swm006/lib/python3.11/site-packages'
PROGRAM=r'''
import base64,hashlib,json,os,stat,sys,time
d=json.load(sys.stdin);out={'as_of_unix':time.time(),'reads':[],'stats':[],'errors':[]};total=0
for p in d['read']:
 try:
  s=os.lstat(p)
  if not stat.S_ISREG(s.st_mode) or s.st_size>500000:raise ValueError('ordinary bounded text only')
  if not p.endswith(('.py','.txt','.tsv','/METADATA')):raise ValueError('no research payload')
  if total+s.st_size>4000000:raise ValueError('aggregate source/identifier bound')
  with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),'rb') as f:b=f.read(500001)
  if len(b)!=s.st_size:raise ValueError('source changed')
  b.decode('utf8');total+=len(b)
  out['reads'].append({'path':p,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'base64':base64.b64encode(b).decode()})
 except Exception as e:out['errors'].append({'path':p,'error':repr(e)})
for p in d['stat']:
 try:
  s=os.lstat(p);out['stats'].append({'path':p,'bytes':s.st_size,'mtime_ns':s.st_mtime_ns,'mode':s.st_mode,'regular':stat.S_ISREG(s.st_mode)})
 except Exception as e:out['errors'].append({'path':p,'error':repr(e)})
try:
 s=os.statvfs(d['volume']);out['filesystem_available_bytes']=s.f_bavail*s.f_frsize;out['quota_proof']=False
except Exception as e:out['errors'].append({'path':d['volume'],'error':repr(e)})
print(json.dumps(out,sort_keys=True))
'''
def main():
    if not Path('D:/WSL/Thesis-Ubuntu/ext4.vhdx').is_file():
        save('CURRENT-BINDING.json',{'status':'configured existing WSL disk unavailable','research_execution':False});return
    inp=json.loads((ROOT/'INPUTS.json').read_text());read=[];stats=[]
    for v in inp['tasks'].values():read.append(v['role']['partition_manifest']['path']);stats += [v['dataset']['path'],v['world_model']['path']]
    stats += [m['checkpoint_path'] for m in inp['models']]+[inp['runtime']['sif']]
    read += [SITE+'/ogbench/manipspace/envs/manipspace_env.py',SITE+'/ogbench/manipspace/envs/env.py',SITE+'/dm_control/rl/control.py',SITE+'/dm_control/mujoco/engine.py',SITE+'/stable_pretraining/data/dataset_stats.py',SITE+'/gymnasium/vector/sync_vector_env.py',P+'/manifests/requirements-hi-lewm-artifact-py311-cu121-freeze.txt']
    # Revalidate the already recovered installed files, not the backup installation.
    read += [r['path'] for r in inp['source_evidence'] if '/site-packages/stable_worldmodel/' in r['path']]
    code=base64.b64encode(PROGRAM.encode()).decode();bootstrap='import base64;exec(compile(base64.b64decode('+repr(code)+'),"<controlled-prep-readonly>","exec"))'
    args=['wsl.exe','-d','Thesis-Ubuntu','-u','chris','--','timeout','55s','ssh','-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ConnectionAttempts=1','prometheus','timeout 45s python3 -B -c '+shlex.quote(bootstrap)]
    b,rc=run('CURRENTNAMED001',args,60,input=json.dumps({'read':read,'stat':stats,'volume':P}).encode())
    if rc:
        save('CURRENT-BINDING.json',{'status':'access unavailable, no retry','returncode':rc});return
    d=json.loads(b)
    for r in d['reads']:
        raw=base64.b64decode(r.pop('base64'));dest='named-evidence/'+r['sha256']+'.txt'
        if not (ROOT/dest).exists():save(dest,raw)
        r['saved']=dest
    d['research_payloads_read']=False;d['source_program_sha256']=hashlib.sha256(PROGRAM.encode()).hexdigest()
    save('CURRENT-BINDING.json',d)
    print(json.dumps({'read':len(d['reads']),'stat':len(d['stats']),'errors':d['errors'],'available_bytes':d.get('filesystem_available_bytes')}))
if __name__=='__main__':main()
