"""Two tiny actual fresh native instances, zero steps/policy/model/data calls."""
import base64,hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;FOLLOW=HERE.parent/'native-followthrough-20261019'
sys.path.insert(0,str(FOLLOW))
from ops import run
from transport import ssh
BASE='/lustreFS/data/superworld/ckontzias/thesis';RUNTIME=BASE+'/envs/hi-lewm-artifact-py311-cu121-swm006';SIF=BASE+'/containers/pytorch-2.5.1-cuda12.1-cudnn9-runtime.sif'
modules={}
for name in ('precision_binding','native_initialization'):
 raw=(HERE/(name+'.py')).read_bytes();modules[name]=dict(source=base64.b64encode(raw).decode(),sha256=hashlib.sha256(raw).hexdigest())
inner=r'''import sys,os,json,base64,hashlib,types,resource,time
from pathlib import Path
begin=time.monotonic();os.sched_setaffinity(0,set(sorted(os.sched_getaffinity(0))[:4]));resource.setrlimit(resource.RLIMIT_AS,(8*1024**3,8*1024**3));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
root=Path('/lustreFS/data/superworld/ckontzias/thesis/manifests/controlled-init-native-source-80576d5ad4cd3a1f');sys.path[:0]=[str(root),'/lustreFS/data/superworld/ckontzias/thesis/envs/hi-lewm-artifact-py311-cu121-swm006/lib/python3.11/site-packages','/opt/conda/lib/python3.11/site-packages']
payload=json.load(sys.stdin)
import numpy as np,pymunk
from runtime_bind import inventory,verify_file
expected=inventory(json.loads((root/'INPUT-EVIDENCE.json').read_text())['runtime_binding']);import pymunk._chipmunk
binary=verify_file(pymunk._chipmunk.__file__,expected,time.monotonic()+5)
if binary['sha256']!='8348f84f43350edbf35b0b92bb1d9240f7db1064b93f7cfa731af1c7369019fd':raise ValueError('exact native transform binary')
for name in ('precision_binding','native_initialization'):
 row=payload[name];raw=base64.b64decode(row['source'])
 if hashlib.sha256(raw).hexdigest()!=row['sha256']:raise ValueError('literal new fixture source')
 module=types.ModuleType(name);module.__file__='<fixed-new-'+name+'>';sys.modules[name]=module;exec(compile(raw,module.__file__,'exec'),module.__dict__)
from native_initialization import Native
raw=(root/'fresh_helper.py').read_bytes()
if hashlib.sha256(raw).hexdigest()!='798bb6749dd30b9c6a91ac7018422edbefd356f3bb6bc322bd8ca95987506a65':raise ValueError('unchanged fresh helper')
helper=types.ModuleType('fixed_original_helper');exec(compile(raw,str(root/'fresh_helper.py'),'exec'),helper.__dict__)
steps=[]
def no_step(*args,**kwargs):steps.append(True);raise AssertionError('synthetic assignment fixture must not integrate')
pymunk.Space.step=no_step
from stable_worldmodel.envs.pusht.env import PushT
actual_render=PushT.render;renders=[]
def render(self,*args,**kwargs):renders.append(True);return actual_render(self,*args,**kwargs)
PushT.render=render
q=np.array([268.1086730957031,329.11846923828125,291.2564697265625,235.5050506591797,.5560539960861206,-36.714683532714844,-21.240726470947266],dtype=np.float32)
record=dict(environment_seed=1575681114,variation_options=dict(variation_values={}),start=dict(state=q,proprio=q[[0,1,5,6]]),goal=dict(state=q.copy(),pixels=np.zeros((224,224,3),dtype=np.uint8)))
values=[]
for ordinal in range(2):
 native=Native('pusht',record,helper,'/tmp')
 try:
  values.append(dict(requested_F32=q.tolist(),actual_F64=native.raw_initial_obs['state'].tolist(),block=dict(cog=native.assigned['bodies'][1]['center_of_gravity'].tolist(),rotation=native.assigned['bodies'][1]['rotation_vector'].tolist()),report=native.precision_report,initial_physics_steps=native.initial_integrations,current_image_sha256=hashlib.sha256(native.initial_info['pixels'].tobytes()).hexdigest()))
 finally:native.close()
if values[0]!=values[1] or steps:raise ValueError('exact repeated actual initialized state/image/bound or zero-step rule failed')
print(json.dumps(dict(status='ARTIFICIAL_NATIVE_INITIALIZATION_PASSED_NOT_TECHNICAL_TRANCHE_ACCEPTANCE',instances=values,physical_steps=len(steps),actual_render_calls=len(renders),model_loads_policy_forwards=0,HDF5_dataset_pixel_reward_success_reads=0,synthetic_goal_equals_start_not_a_scientific_outcome=True,native_binary=binary,elapsed_seconds=time.monotonic()-begin,peak_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)))
'''
validator=r'''import json,sys,struct,math,resource
from fractions import Fraction as F
resource.setrlimit(resource.RLIMIT_AS,(8*1024**3,8*1024**3));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
value=json.load(sys.stdin);u=F(1,2**53);gamma=8*u/(1-8*u);eta=F(1,2**1074)
for row in value['instances']:
 q=row['requested_F32'];a=row['actual_F64'];c=row['block']['cog'];r=row['block']['rotation']
 if not all(math.isfinite(v) for v in q+a+c+r):raise ValueError('finite independent fixture')
 for index in (0,1,4,5,6):
  if struct.pack('<d',a[index])!=struct.pack('<d',q[index]):raise ValueError('unchanged exact field')
 for axis,index in enumerate((2,3)):
  if struct.pack('<f',a[index])!=struct.pack('<f',q[index]):raise ValueError('independent F32 roundtrip')
  pairs=((c[0],r[0]),(c[1],r[1])) if axis==0 else ((c[0],r[1]),(c[1],r[0]))
  scale=sum(abs(F.from_float(x)*F.from_float(y)) for x,y in pairs);bound=gamma*(abs(F.from_float(q[index]))+2*scale)+16*eta
  error=F.from_float(a[index])-F.from_float(q[index]);claimed=row['report']['coordinates'][axis]
  if abs(error)>bound or bound!=F(int(claimed['bound_numerator']),int(claimed['bound_denominator'])) or error!=F(int(claimed['delta_numerator']),int(claimed['delta_denominator'])):raise ValueError('independent exact rational fixture reproduction')
if value['instances'][0]!=value['instances'][1] or value['physical_steps']!=0:raise ValueError('exact actual pairing/zero steps')
print(json.dumps(dict(status='FRESH_PROCESS_INDEPENDENT_NATIVE_PRECISION_REPRODUCTION_PASSED',production_checker_imported=False,model_native_dataset_calls=0)))
'''
base=['apptainer','exec','--cleanenv','--bind',BASE+':'+BASE+':ro','--env','CUDA_VISIBLE_DEVICES=,SDL_VIDEODRIVER=dummy,PYTHONDONTWRITEBYTECODE=1,OMP_NUM_THREADS=4,OPENBLAS_NUM_THREADS=4,MKL_NUM_THREADS=4',SIF,RUNTIME+'/bin/python','-I','-S','-B','-c']
code="import subprocess,json,sys,resource,os\nos.sched_setaffinity(0,set(sorted(os.sched_getaffinity(0))[:4]));resource.setrlimit(resource.RLIMIT_CORE,(0,0))\npayload=json.load(sys.stdin)\nargs="+repr(base+[inner])+"\np=subprocess.run(args,input=json.dumps(payload).encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=26)\nif len(p.stdout)+len(p.stderr)>65536:raise ValueError('bounded synthetic native fixture')\nif p.returncode:sys.stderr.buffer.write(p.stderr);raise ValueError('synthetic native fixture failed')\nvalue=json.loads(p.stdout)\nargs="+repr(base+[validator])+"\nv=subprocess.run(args,input=p.stdout,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=14)\nif v.returncode:sys.stderr.buffer.write(v.stderr);raise ValueError('independent fresh-process fixture failed')\nvalue['independent_repeat']=json.loads(v.stdout)\nprint(json.dumps(value))\n"
out,rc=run('R6NATIVEFIXTURE001',ssh(code,45),58,input=(json.dumps(modules)+'\n').encode())
if rc:raise RuntimeError('native fixture failed; retain no retry')
value=json.loads(out)
with (HERE/'ARTIFICIAL-NATIVE-PRECISION-001.json').open('x') as file:json.dump(value,file,sort_keys=True)
print(json.dumps(value))
