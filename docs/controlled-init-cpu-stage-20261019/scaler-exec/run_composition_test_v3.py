"""Full parent orchestration with two real harmless roles and explicit fixtures."""
import base64,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT));from stage_ops import run,put,sha
fixture='''import json,os,resource,socket
def main(role,fd,CPUs,memory,FDs):
 from finite_process import configure
 configure(memory,CPUs)
 s=socket.socket(fileno=fd)
 s.sendall((json.dumps(dict(ready=role,AS_limit=memory,CPU_affinity=CPUs,numerical_modules_loaded=False))+'\\n').encode())
 b=bytearray()
 while not b.endswith(b'\\n'):
  c=s.recv(4096)
  if not c:raise EOFError('fixture no phase permission')
  b.extend(c)
 d=json.loads(b)
 assert d['phase']=='PRECHECK'
 s.sendall((json.dumps(dict(event='RUNTIME_PRECHECK_COMPLETE',role=role))+'\\n').encode())
 b=bytearray()
 while not b.endswith(b'\\n'):
  c=s.recv(4096)
  if not c:raise EOFError('fixture no actual phase')
  b.extend(c)
 d=json.loads(b)
 assert d['phase']=='SCALER002'
 value=dict(mean_={},var_={},scale_={},n_samples_seen_={},n_features_in_=1,valid_rows=1,dropped_nan_rows=0,input_dtype='<f8',input_shape=[1,1],feature_order=[0],with_mean=True,with_std=True,copy=True,raw_selected_column_sha256='artificial',valid_mask_sha256='artificial',valid_order_sha256='artificial',probes={})
 result=dict(status='PROVISIONAL_COEFFICIENTS_NOT_ACCEPTED',role=role,coefficients={'fixture/action':value})
 s.sendall((json.dumps(result)+'\\n').encode());s.close()
'''
modules={
 'phase_node':base64.b64encode((HERE/'phase_node.py').read_bytes()).decode(),
 'content_bridge':base64.b64encode((HERE/'content_guard_v2.py').read_bytes()).decode(),
 'fit_protocol':base64.b64encode((HERE/'fit_protocol_v2.py').read_bytes()).decode(),
 'bounded_child':base64.b64encode((ROOT/'control-v3/bounded_child_v2.py').read_bytes()).decode(),
 'finite_process':base64.b64encode((ROOT/'recovery/finite_process.py').read_bytes()).decode(),
 'independent_math':base64.b64encode(b'FIXTURE=True\n').decode(),
 'runtime_bind':base64.b64encode(b'FIXTURE=True\n').decode(),
 'scaler_roles':base64.b64encode(fixture.encode()).decode()}
code="""import sys,json,base64,importlib.abc,importlib.util,tempfile,os,threading,time
m=json.loads(sys.stdin.buffer.read(262145))
class L(importlib.abc.MetaPathFinder,importlib.abc.Loader):
 def find_spec(self,n,path=None,target=None):return importlib.util.spec_from_loader(n,self) if n in m else None
 def create_module(self,s):return None
 def exec_module(self,o):exec(compile(base64.b64decode(m[o.__name__]),'<tested:'+o.__name__+'>','exec'),o.__dict__)
sys.meta_path.insert(0,L());import phase_node
class G:
 def __init__(self,task,ref):self.fd=os.open('/dev/null',os.O_RDONLY);self.hash_started=False;self.hash_bytes=0;self.verified=None
 def check(self):pass
 def verify_once(self,deadline):self.hash_started=True;self.verified=dict(bytes=0,artificial=True);return self.verified
 def close(self):os.close(self.fd)
phase_node.Guard=G # Explicit synthetic identity producer; no actual input opened.
with tempfile.TemporaryDirectory(prefix='cpu-compose-artificial-') as ops:
 def permit():
  until=time.monotonic()+5
  while not os.path.exists(ops+'/CONTENT.ready'):
   if time.monotonic()>until:return
   time.sleep(.01)
  with open(ops+'/CONTENT-VERIFIED.json') as f:d=json.load(f)
  p=dict(nonce=d['nonce'],phase='SCALER002',job_id='artificial',source_bundle_sha256='artificial',runtime_receipt_sha256='artificial')
  with open(ops+'/SCALER.PERMIT.json','x') as f:json.dump(p,f)
 t=threading.Thread(target=permit);t.start()
 CPUs=sorted(os.sched_getaffinity(0))[:4]
 request=dict(ops=ops,CPUs=CPUs,ABI=dict(definitions_authenticated=True),datasets={'fixture':{}},source_bundle_sha256='artificial',runtime_receipt_sha256='artificial',job_id='artificial',runtime_binding={},spec=dict(exact_columns=[dict(task='fixture',column='action')],total_full_column_logical_bytes_once=0))
 phase_node.main(request,m);t.join()
 with open(ops+'/COEFFICIENT-EVIDENCE.json') as f:r=json.load(f)
 assert r['exact_typed_fit_state_and_artificial_probe_bits_agree'] and len(r['closed_role_groups'])==2
 assert all(x['proof']['owned_group_live_members_absent_at_readback'] for x in r['closed_role_groups'])
 assert not any(n in sys.modules for n in ('numpy','sklearn','h5py','torch'))
 print(json.dumps(dict(actual_harmless_role_processes=2,owned_groups_closed=True,full_parent_permission_closure=True,real_data_or_numerical_fit=False,fixture_identity_and_role_sources_substituted=True)))
"""
if __name__=='__main__':
 b,rc=run('SCALEREXECCOMPOSE003',['wsl.exe','-d','Thesis-Ubuntu','-u','chris','--','python3','-I','-S','-B','-c',code],25,input=json.dumps(modules).encode())
 if rc:raise RuntimeError('composition fixture failed, preserve')
 put('scaler-exec/ARTIFICIAL-COMPOSITION-003.json',dict(result=json.loads(b),parent_source_sha256=sha((HERE/'phase_node.py').read_bytes()),not_actual_production_runtime_or_fit=True))
 print(b.decode())
