import ast,copy,hashlib,importlib.util,json,os,sys,tempfile,time,types,unittest
from pathlib import Path
from unittest.mock import patch
HERE=Path(__file__).resolve().parent;R6=HERE.parent/'native-recovery-r6';OLD=HERE.parent/'native-execution'
sys.path[:0]=[str(HERE),str(R6),str(OLD)]
import runtime_evidence as evidence
import runtime_gate
import resumption
def proof(size=0):
 return dict(accepted_inventory_sha256='a'*64,actual_bound_members=[dict(path='/synthetic/'+('x'*size),bytes=1,sha256='b'*64)],current_GPU_renderer_supplement=[],pinned_generated_source_supplement=[],historical_runtime_equivalence=False,whole_runtime_rescan=False)
class Metadata(unittest.TestCase):
 def test_lossless_pages_reproduce_large_complete_metadata_under_individual_cap(self):
  with tempfile.TemporaryDirectory() as folder,patch.object(os,'O_NOFOLLOW',getattr(os,'O_NOFOLLOW',0),create=True):
   original=proof(3000000);summary=evidence.save(original,folder,1,'before_first_forward')
   self.assertEqual(len(summary['pages']),4);self.assertTrue(all(row['bytes']<=1000000 for row in summary['pages']))
   self.assertEqual(evidence.read(summary,folder,1,'before_first_forward'),original)
   joined=b''.join((Path(folder)/row['path']).read_bytes() for row in summary['pages'])
   self.assertEqual(json.loads(joined),original)
 def test_oversize_refused_before_any_file_write(self):
  with tempfile.TemporaryDirectory() as folder,patch.object(os,'O_NOFOLLOW',getattr(os,'O_NOFOLLOW',0),create=True):
   with self.assertRaises(ValueError):evidence.save(proof(3300000),folder,0,'before_first_forward')
   self.assertEqual(list(Path(folder).iterdir()),[])
   with self.assertRaises(ValueError):evidence.save(proof(600000),folder,0,'before_decode')
   self.assertEqual(list(Path(folder).iterdir()),[])
 def test_corrupt_missing_wrong_phase_and_traversal_refs_refused(self):
  with tempfile.TemporaryDirectory() as folder,patch.object(os,'O_NOFOLLOW',getattr(os,'O_NOFOLLOW',0),create=True):
   summary=evidence.save(proof(),folder,2,'at_closure')
   bad=copy.deepcopy(summary);bad['pages'][0]['path']='../other'
   with self.assertRaises(ValueError):evidence.read(bad,folder,2,'at_closure')
   with self.assertRaises(ValueError):evidence.read(summary,folder,1,'at_closure')
   with self.assertRaises(ValueError):evidence.read(summary,folder,2,'before_decode')
   path=Path(folder)/summary['pages'][0]['path'];raw=path.read_bytes();path.write_bytes(raw[:-1]+b'!')
   with self.assertRaises(ValueError):evidence.read(summary,folder,2,'at_closure')
 def test_complete_runtime_membership_still_required(self):
  value=proof();request=dict(runtime_binding=dict(manifest_sha256='a'*64));expected={value['actual_bound_members'][0]['path']:dict(bytes=1,sha256='b'*64)}
  fake=types.SimpleNamespace(supplement_allowed=lambda *args:False)
  with patch.object(runtime_gate,'_original',fake):
   evidence.authenticate(value,request,expected,'/fixed',time.monotonic()+5)
   bad=copy.deepcopy(value);bad['actual_bound_members'][0]['sha256']='c'*64
   with self.assertRaises(ValueError):evidence.authenticate(bad,request,expected,'/fixed',time.monotonic()+5)
   with self.assertRaises(ValueError):evidence.authenticate(value,request,{},'/fixed',time.monotonic()+5)
 def test_exact_saved_scope_and_actual_record_root_cannot_be_broadened(self):
  request=dict(kind='technical',task='pusht',block=6101,resume_block=dict(record_root='/unapproved',old_source_bundle_sha256=resumption.BUNDLE,old_job_id='318544'))
  with self.assertRaises(ValueError):resumption.legacy(request)
  request['task']='cube'
  with self.assertRaises(ValueError):resumption.legacy(request)
  self.assertEqual(resumption.MANIFEST_BYTES,6602494);self.assertEqual(resumption.MANIFEST_SHA,'9ccbac024a96535393fb6c443606a8bdbb1811fdf87bee94c16c11a2bb47cf1d')
 def test_writer_neural_physical_layout_unchanged_and_manifest_JSON_valid(self):
  old=ast.parse((R6/'native_worker.py').read_bytes());new=ast.parse((HERE/'native_worker.py').read_bytes());main=next(node for node in new.body if isinstance(node,ast.FunctionDef) and node.name=='main')
  assignment=next(node for node in ast.walk(main) if isinstance(node,ast.Assign) and any(isinstance(v,ast.Name) and v.id=='raw' for v in node.targets))
  control=dict(ordinal=1,records=[]);value=eval(compile(ast.Expression(assignment.value),'<inert JSON expression>','eval'),dict(json=json,control=control))
  self.assertTrue(value.endswith(b'\n'));self.assertEqual(json.loads(value),control)
  for tree in (old,new):
   f=next(node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name=='main')
   # Compare all execution/planning loops, stripping only bounded block/control
   # production after those loops and the storage keywords on runtime checks.
   for node in ast.walk(f):
    if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id=='runtime_verify':node.keywords=[]
  old_main=next(n for n in old.body if isinstance(n,ast.FunctionDef) and n.name=='main');old_loop=next(n for n in ast.walk(old_main) if isinstance(n,ast.For) and isinstance(n.target,ast.Tuple) and any(isinstance(v,ast.Name) and v.id=='lane' for v in n.target.elts))
  new_loop=next(n for n in ast.walk(main) if isinstance(n,ast.For) and isinstance(n.target,ast.Tuple) and any(isinstance(v,ast.Name) and v.id=='lane' for v in n.target.elts))
  self.assertEqual(ast.dump(old_loop,include_attributes=False),ast.dump(new_loop,include_attributes=False))
 def test_parent_skips_old_block_and_controls_remain_restricted(self):
  text=(HERE/'native_entry.py').read_text();ast.parse(text,feature_version=(3,6))
  self.assertIn("if ordinal==0 and request.get('resume_block') is not None:continue",text)
  self.assertIn("request['runtime_evidence_root']] if name=='writer'",text)
  self.assertIn("prior_initial_rng",text);self.assertIn("measure_all_controls(request)",text)
  self.assertLessEqual(180*sum(evidence.CAPS.values())+180*350000+100000000,1500000000)
  validator=(HERE/'native_validator.py').read_text()
  self.assertIn('group_binding(request,group,ordinal)',validator);self.assertIn("'environment_rng'",validator);self.assertIn("'processed_images'",validator)
if __name__=='__main__':
 result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Metadata))
 value=dict(tests=result.testsRun,passed=result.wasSuccessful(),actual_neural_simulation_dataset_scheduler_calls=0,Windows_no_follow_fixture_not_native_syscall_proof=True,sources={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in HERE.glob('*.py')})
 with (HERE/'ARTIFICIAL-METADATA-RESUMPTION-001.json').open('x') as file:json.dump(value,file,sort_keys=True)
 raise SystemExit(0 if result.wasSuccessful() and result.testsRun==7 else 1)
