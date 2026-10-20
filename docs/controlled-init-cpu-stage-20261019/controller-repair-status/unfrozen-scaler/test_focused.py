"""Artificial CPU composition tests. Never open any actual research input."""
import ast,copy,hashlib,importlib.util,json,os,sys,tempfile,time,unittest
from pathlib import Path
from unittest.mock import patch
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent

def module(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
 sys.modules[name]=m;spec.loader.exec_module(m);return m

protocol=module('fit_protocol',HERE/'fit_protocol_v2.py')
independent=module('independent_math',ROOT/'recovery/independent_math.py')

class Focused(unittest.TestCase):
 def test_original_dtype_rows_order_NaN_Inf_and_probes(self):
  import numpy as np
  for dtype in ('<f4','<f8'):
   raw=np.array([[1,2],[2,2],[np.nan,9],[4,2]],dtype=dtype)
   result=independent.fit(raw)
   self.assertEqual(result['input_dtype'],dtype);self.assertEqual(result['valid_rows'],3)
   self.assertEqual(result['dropped_nan_rows'],1);self.assertEqual(result['n_samples_seen_']['dtype'],'<f8')
   self.assertEqual(result['scale_']['values'][1],1)
   self.assertEqual(result['valid_order_sha256'],hashlib.sha256(np.array([0,1,3],dtype='<u8').tobytes()).hexdigest())
   self.assertTrue(protocol.compare(result,copy.deepcopy(result)))
   for key,value in [('valid_rows',True),('with_mean',1),('raw_selected_column_sha256','bad')]:
    bad=copy.deepcopy(result);bad[key]=value
    with self.assertRaises(ValueError):protocol.compare(result,bad)
   bad=raw.copy();bad[0,0]=np.inf
   with self.assertRaises(ValueError):independent.fit(bad)
 def test_fresh_process_repeat_independent_arithmetic(self):
  import subprocess,numpy as np
  raw=np.array([[1,2],[3,4],[5,6]],dtype='<f8')
  code='import sys,json,numpy as np;sys.path.insert(0,'+repr(str(HERE))+');'+\
       'import importlib.util;'+\
       "s=importlib.util.spec_from_file_location('fit_protocol',"+repr(str(HERE/'fit_protocol_v2.py'))+");m=importlib.util.module_from_spec(s);sys.modules['fit_protocol']=m;s.loader.exec_module(m);"+\
       "s=importlib.util.spec_from_file_location('independent_math',"+repr(str(ROOT/'recovery/independent_math.py'))+");m=importlib.util.module_from_spec(s);s.loader.exec_module(m);print(json.dumps(m.fit(np.array([[1,2],[3,4],[5,6]],dtype='<f8')),sort_keys=True))"
  p=subprocess.run([sys.executable,'-I','-B','-c',code],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=8)
  self.assertEqual(p.returncode,0,p.stderr);self.assertTrue(protocol.compare(independent.fit(raw),json.loads(p.stdout)))
 def test_fixed_ops_and_SMT_CPU_request(self):
  import re
  d=(HERE/'phase_dispatch.py').read_text();w=(HERE/'native_phase_worker.py').read_text()
  a=ast.parse(d);b=ast.parse(w)
  def assignment(tree,key):
   for node in tree.body:
    if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id==key for t in node.targets):return ast.literal_eval(node.value)
  self.assertEqual(assignment(a,'OPS'),assignment(b,'OPS'))
  self.assertIn('--hint=multithread',d);self.assertNotIn('--hint=nomultithread',d)
  self.assertIn('--cpus-per-task=4',d);self.assertIn('--mem=6144M',d)
  self.assertIn("(('1','1-1') if pending else ('1',))",d)
 def test_permission_independent_closure_and_no_retry_guards(self):
  node=(HERE/'phase_node.py').read_text();role=(HERE/'scaler_roles_v2.py').read_text()
  self.assertLess(node.index('guard.verify_once'),node.index("phase='SCALER002';scaler_begin"))
  self.assertLess(node.index("code=item['proc'].wait"),node.index("compare(results['producer']"))
  self.assertLess(node.index("proof=close_role"),node.index("compare(results['producer']"))
  self.assertIn('signal.alarm(max(1,math.ceil(deadline-time.monotonic())))',role)
  self.assertIn("if role=='independent' and 'sklearn' in sys.modules",role)
 def test_unfrozen_draft_remains_disabled(self):
  self.assertIn('UNFROZEN_UNTESTED_SCALER_COMPOSITION_DRAFT',(ROOT/'scaler-final/native_phase_supervisor.py').read_text())
 def test_output_copy_caps_before_publication(self):
  worker=(HERE/'native_phase_worker.py').read_text()
  self.assertIn('len(raw)<=262144',worker);self.assertIn('coefficient_full_logical_disk_copies=4',worker)
  self.assertNotIn('readback.git',worker)
  self.assertIn("sys.executable,'-I','-S','-B'",(HERE/'phase_node.py').read_text())
  for p in HERE.glob('*.py'):ast.parse(p.read_bytes())
 def test_phase_event_delivered_before_producer_exit(self):
  pipe_module=module('artificial_phase_pipe',HERE/'phase_pipe.py')
  command=[sys.executable,'-I','-S','-B','-c',"import time;print('EVENT_BEFORE_WAIT',flush=True);time.sleep(1.5);print('CLOSED',flush=True)"]
  start=time.monotonic();pipe=pipe_module.Pipe(command,b'',start+5)
  try:
   chunks=pipe.chunks();first=next(chunks)
   self.assertIn(b'EVENT_BEFORE_WAIT',first);self.assertNotIn(b'CLOSED',first)
   self.assertLess(time.monotonic()-start,1.4)
   self.assertIn(b'CLOSED',b''.join(chunks))
  finally:pipe.close()

if __name__=='__main__':unittest.main(verbosity=2)
