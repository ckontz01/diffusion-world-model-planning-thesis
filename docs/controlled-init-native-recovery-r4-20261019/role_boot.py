"""Stdlib-only role gate before native/numerical imports."""
import hashlib,importlib.abc,json,os,resource,sys,time
from pathlib import Path

def main():
 raw=sys.stdin.buffer.read(1048577)
 if len(raw)>1048576 or hashlib.sha256(raw).hexdigest()!=sys.argv[1]:raise ValueError('fixed parent role payload')
 data=json.loads(raw);request=data['request'];root=Path(request['code_root'])
 role=data['role']
 if os.environ.get('TMPDIR')!=request['temporary_root']:raise ValueError('dispatcher-bound owned temporary root, never a host-global override')
 if role not in ('writer','validator'):raise ValueError('fixed role only')
 cpus=request['CPUs'] if role=='writer' else request['CPUs'][:4]
 if not(len(request['CPUs'])==8 and len(set(request['CPUs']))==8):raise ValueError('exact common 8CPU job')
 os.sched_setaffinity(0,set(cpus));resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_FSIZE,(2500000,2500000))
 if role=='validator':resource.setrlimit(resource.RLIMIT_AS,(8*1024**3,8*1024**3))
 deadline=request['work_deadline'] if role=='writer' else request['validation_deadline']
 if time.monotonic()>=deadline:raise TimeoutError('owned role deadline')
 for row in request['own_sources']:
  path=Path(row['path']);raw=path.read_bytes()
  if len(raw)!=row['bytes'] or hashlib.sha256(raw).hexdigest()!=row['sha256']:raise ValueError('exact frozen role source before import')
 sys.path[:0]=request['overlay_roots']+[str(root),request['runtime_prefix']+'/lib/python3.11/site-packages']
 sys.path.extend(['/opt/conda/lib/python3.11/site-packages',request['BASE']+'/src/hi-lewm',request['BASE']+'/src/hi-lewm/third_party/lewm'])
 asset=request['renderer_asset'];raw=Path(asset['path']).read_bytes()
 if len(raw)!=asset['bytes'] or hashlib.sha256(raw).hexdigest()!=asset['sha256']:raise ValueError('actual original-route EGL vendor asset')
 def audit(event,args):
  if event in ('socket.connect','socket.getaddrinfo'):raise PermissionError('native role network access forbidden')
 sys.addaudithook(audit)
 if role=='validator':
  class DenyModels(importlib.abc.MetaPathFinder):
   def find_spec(self,name,path=None,target=None):
    if name.split('.')[0] in ('torch','mujoco','dm_control','stable_worldmodel','pygame'):raise ImportError('model-free independent validator')
  sys.meta_path.insert(0,DenyModels())
  from native_validator import main as validate
  validate(request,data['closed'])
 else:
  from native_worker import main as write
  write(request,data['ordinal'])

if __name__=='__main__':main()
