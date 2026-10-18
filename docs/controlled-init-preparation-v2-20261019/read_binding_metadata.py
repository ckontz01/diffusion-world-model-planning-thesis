"""Exact additional implementation source plus HDF5 HEADER metadata, never arrays/fit."""
import base64,json,shlex
from pathlib import Path
from v2_ops import ROOT,V1,put,run,sha
BASE='/lustreFS/data/superworld/ckontzias/thesis'
SITE=BASE+'/envs/hi-lewm-artifact-py311-cu121-swm006/lib/python3.11/site-packages'
SOURCE=r'''
import json,os,stat,sys,hashlib,base64
d=json.load(sys.stdin);out={'files':[],'errors':[]}
for p in d['paths']:
 try:
  s=os.lstat(p)
  if not stat.S_ISREG(s.st_mode) or s.st_size>500000 or not p.endswith(('.py','.h')):raise ValueError('bounded source only')
  with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),'rb') as f:b=f.read(500001)
  if len(b)!=s.st_size:raise ValueError('changed source')
  b.decode();out['files'].append({'path':p,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'base64':base64.b64encode(b).decode()})
 except Exception as e:out['errors'].append({'path':p,'error':repr(e)})
print(json.dumps(out))
'''
META=r'''
import os,resource,json,sys
os.environ['OMP_NUM_THREADS']='4';os.environ['OPENBLAS_NUM_THREADS']='4'
os.sched_setaffinity(0,sorted(os.sched_getaffinity(0))[:4]);resource.setrlimit(resource.RLIMIT_AS,(8*1024**3,8*1024**3))
import h5py
d=json.load(sys.stdin);out={'records':[],'errors':[],'array_values_read':False,'fitting':False}
for r in d['datasets']:
 try:
  # Only root dataset descriptors. No [:], np.asarray, attribute arrays, or value reads.
  with h5py.File(r['path'],'r',rdcc_nbytes=0) as h:
   for name in r['columns']:
    v=h[name];out['records'].append({'path':r['path'],'column':name,'shape':list(v.shape),'dtype':v.dtype.str,'itemsize':v.dtype.itemsize,'logical_bytes':v.size*v.dtype.itemsize,'chunks':v.chunks,'compression':v.compression})
 except Exception as e:out['errors'].append({'path':r['path'],'error':repr(e)})
print(json.dumps(out))
'''
def remote(label,program,data,container=False):
    code='import base64;exec(compile(base64.b64decode('+repr(base64.b64encode(program.encode()).decode())+'),"<v2-exact-binding>","exec"))'
    if container:
        cmd=['timeout','45s','apptainer','exec','--cleanenv','--bind',BASE+':'+BASE+':ro',BASE+'/containers/pytorch-2.5.1-cuda12.1-cudnn9-runtime.sif',BASE+'/envs/hi-lewm-artifact-py311-cu121-swm006/bin/python','-B','-c',code]
        tail=' '.join(shlex.quote(v) for v in cmd)
    else:tail='timeout 45s python3 -B -c '+shlex.quote(code)
    args=['wsl.exe','-d','Thesis-Ubuntu','-u','chris','--','timeout','55s','ssh','-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ConnectionAttempts=1','prometheus',tail]
    b,rc=run(label,args,60,input=json.dumps(data).encode())
    if rc:return {'status':'ACCESS_OR_EXISTING_RUNTIME_UNAVAILABLE','returncode':rc,'no_retry':True}
    return json.loads(b)
if __name__=='__main__':
    assert Path('D:/WSL/Thesis-Ubuntu/ext4.vhdx').is_file()
    paths=[SITE+s for s in ['/mujoco/include/mujoco/mjdata.h','/sklearn/preprocessing/_data.py','/sklearn/utils/extmath.py']]
    d=remote('V2IMPLSOURCE001',SOURCE,{'paths':paths})
    for r in d.get('files',[]):
        b=base64.b64decode(r.pop('base64'));name='source-evidence/'+r['sha256']+'.txt';put(name,b);r['saved']=name
    put('IMPLEMENTATION-SOURCES.json',d)
    inputs=json.loads((V1/'INPUTS.json').read_text());datasets=[{'path':v['dataset']['path'],'columns':v['native_scaler_columns']} for v in inputs['tasks'].values()]
    m=remote('V2H5HEADERS001',META,{'datasets':datasets},container=True);put('DATASET-HEADERS.json',m)
    print(json.dumps({'implementation_files':len(d.get('files',[])),'source_errors':d.get('errors',[]),'header_metadata':m}))
