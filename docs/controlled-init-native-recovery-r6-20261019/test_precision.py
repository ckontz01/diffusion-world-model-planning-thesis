import ast,copy,hashlib,json,math,sys,unittest
from fractions import Fraction
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;OLD=HERE.parent/'native-execution';R5=HERE.parent/'native-recovery-r5'
sys.path.append(str(OLD))
import precision_binding as binding
import evidence_checks as checks

def fixture(values=None):
 q=np.array(values if values is not None else [268.1086730957031,329.11846923828125,291.2564697265625,235.5050506591797,.5560539960861206,-36.714683532714844,-21.240726470947266],dtype=np.float32)
 a=q.astype(np.float64);r=np.array([math.cos(float(q[4])),math.sin(float(q[4]))],dtype=np.float64)
 snapshot=dict(engine='Pymunk fresh Space, no inherited arbiters',bodies=[dict(name='block',center_of_gravity=np.array([0.,45.]),rotation_vector=r,angle=float(q[4]),position=a[2:4].copy())])
 return q,a,snapshot
def position(snapshot,a):snapshot['bodies'][0]['position']=a[2:4].copy()
def function(path,name):return next(node for node in ast.parse(path.read_bytes()).body if isinstance(node,(ast.FunctionDef,ast.ClassDef)) and node.name==name)

class Precision(unittest.TestCase):
 def test_witness_passes_conjunction_without_modifying_requested_or_actual(self):
  q,a,s=fixture();a[3]=np.nextafter(a[3],np.inf);position(s,a);before=(q.tobytes(),a.tobytes())
  report=binding.validate_state(a,q,s)
  self.assertEqual(before,(q.tobytes(),a.tobytes()));self.assertEqual(report['eligible_state_indices'],[2,3]);self.assertEqual(report['native_sha256'],binding.NATIVE_SHA256)
  for row in report['coordinates']:
   limit=Fraction(int(row['bound_numerator']),int(row['bound_denominator']));error=Fraction(int(row['delta_numerator']),int(row['delta_denominator']))
   self.assertLessEqual(abs(error),limit);self.assertGreaterEqual(Fraction.from_float(float.fromhex(row['bound_upper_F64_hex'])),limit)
 def test_non_origin_fields_and_proprio_remain_bit_exact(self):
  for index in (0,1,4,5,6):
   q,a,s=fixture();a[index]=np.nextafter(a[index],np.inf)
   with self.assertRaises(ValueError):binding.validate_state(a,q,s)
  q,a,s=fixture();request=dict(state=q,proprio=q[[0,1,5,6]])
  actual=dict(state=a,proprio=request['proprio'].astype(np.float64));checks.assigned_numeric('pusht',actual,request,s)
  actual['proprio'][0]=np.nextafter(actual['proprio'][0],np.inf)
  with self.assertRaises(ValueError):checks.assigned_numeric('pusht',actual,request,s)
 def test_roundtrip_alone_does_not_pass_transform_bound(self):
  q,a,s=fixture();a[3]+=1e-9;position(s,a)
  self.assertEqual(np.float32(a[3]).tobytes(),q[3].tobytes())
  with self.assertRaises(ValueError):binding.validate_state(a,q,s)
 def test_bound_alone_does_not_pass_roundtrip_or_zero_sign(self):
  q,a,s=fixture([1,2,3,0,1.5,6,7]);a[3]=1e-16;position(s,a)
  self.assertLess(Fraction.from_float(abs(a[3])),binding.bound(0.,[0.,45.],s['bodies'][0]['rotation_vector'],1))
  with self.assertRaises(ValueError):binding.validate_state(a,q,s)
  q[3]=np.float32(-0.);a[3]=0.;position(s,a)
  with self.assertRaises(ValueError):binding.validate_state(a,q,s)
 def test_invalid_domain_and_F64_sources_do_not_get_exception(self):
  q,a,s=fixture()
  for bad in (q.astype(np.float64),q.astype(np.float16)):
   with self.assertRaises(ValueError):binding.validate_state(a,bad,s)
  for field,value in [('center_of_gravity',np.array([0.,44.])),('rotation_vector',np.array([1.1,0.]))]:
   bad=copy.deepcopy(s);bad['bodies'][0][field]=value
   with self.assertRaises(ValueError):binding.validate_state(a,q,bad)
  for v in (np.nan,np.inf,-np.inf):
   bad=a.copy();bad[2]=v;position(s,bad)
   with self.assertRaises(ValueError):binding.validate_state(bad,q,s)
  request={'qpos':np.array([1.,2.])};checks.assigned_numeric('reacher',request,request,{})
  with self.assertRaises(ValueError):checks.assigned_numeric('reacher',{'qpos':np.array([1.,2.],dtype=np.float32)},request,{})
 def test_independent_operation_tree_over_cancellation_and_extreme_synthetic_inputs(self):
  # No dataset/model/native execution. This emulates the authenticated separate
  # mul/add/sub graph, independently of production's bound computation.
  values=[np.float32(0.),np.float32(-0.),np.nextafter(np.float32(0),np.float32(1)),np.finfo(np.float32).max,np.float32(1),np.float32(-1),np.float32(45),np.float32(-45),np.float32(235.50505)]
  for theta in (0.,.125,1.,math.pi/2,math.pi,math.nextafter(2*math.pi,0.)):
   rx,ry=math.cos(theta),math.sin(theta)
   for source in values:
    q=float(source)
    for axis in (0,1):
     if axis==0:old=(0.*rx)+(45.*(-ry));new=(0.*rx)-(45.*ry)
     else:old=(0.*ry)+(45.*rx);new=(0.*ry)+(45.*rx)
     actual=(old+q)-new
     err=abs(Fraction.from_float(actual)-Fraction.from_float(q));lim=binding.bound(q,[0.,45.],[rx,ry],axis)
     self.assertLessEqual(err,lim)
 def test_cross_arm_equality_is_still_exact_even_if_both_states_pass(self):
  q,a,s=fixture();b=a.copy();b[3]=np.nextafter(b[3],np.inf);t=copy.deepcopy(s);position(t,b)
  binding.validate_state(a,q,s);binding.validate_state(b,q,t)
  with self.assertRaises(ValueError):checks.same(a,b)
  self.assertEqual(ast.dump(function(HERE/'evidence_checks.py','paired_repeat'),include_attributes=False),ast.dump(function(R5/'evidence_checks.py','paired_repeat'),include_attributes=False))
 def test_scientific_action_and_acceptance_code_unchanged(self):
  old=function(OLD/'native_worker.py','main');new=function(HERE/'native_worker.py','main')
  for node in ast.walk(new):
   if isinstance(node,ast.Call):node.keywords=[kw for kw in node.keywords if kw.arg!='initialization_precision']
  self.assertEqual(ast.dump(old,include_attributes=False),ast.dump(new,include_attributes=False))
  old=function(OLD/'native_initialization.py','Native');new=function(HERE/'native_initialization.py','Native')
  for node in old.body:
   if isinstance(node,ast.FunctionDef) and node.name!='__init__':
    other=next(v for v in new.body if isinstance(v,ast.FunctionDef) and v.name==node.name)
    self.assertEqual(ast.dump(node,include_attributes=False),ast.dump(other,include_attributes=False))
  for name in ('same','check_calls','technical_trace','paired_repeat'):
   self.assertEqual(ast.dump(function(HERE/'evidence_checks.py',name),include_attributes=False),ast.dump(function(R5/'evidence_checks.py',name),include_attributes=False))
  proof=json.loads((HERE/'NATIVE-TRANSFORM-EVIDENCE.json').read_text());self.assertEqual(proof['accepted_runtime_members'][0]['sha256'],binding.NATIVE_SHA256)
  for root,freeze in [(OLD,'FREEZE-NATIVE.json'),(R5,'FREEZE-R5.json')]:
   for row in json.loads((root/freeze).read_text())['members']:
    raw=(root/row['path']).read_bytes();self.assertEqual(len(raw),row['bytes']);self.assertEqual(hashlib.sha256(raw).hexdigest(),row['sha256'])

if __name__=='__main__':
 result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Precision))
 value=dict(tests=result.testsRun,passed=result.wasSuccessful(),real_native_model_dataset_scheduler_calls=0,sources={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in HERE.glob('*.py')})
 with (HERE/'ARTIFICIAL-PRECISION-001.json').open('x') as file:json.dump(value,file,sort_keys=True)
 raise SystemExit(0 if result.wasSuccessful() and result.testsRun==8 else 1)
