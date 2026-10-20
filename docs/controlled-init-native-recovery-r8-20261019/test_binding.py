"""Narrow EGL code-pin regressions; no actual native/model/data execution."""
import copy,hashlib,importlib.util,json,os,sys,tempfile,types,unittest
from pathlib import Path
from unittest.mock import patch
HERE=Path(__file__).resolve().parent;V1=HERE.parent
sys.path[:0]=[str(HERE),str(V1/'native-execution')]
import renderer_binding as binding
import runtime_evidence as evidence
class Focused(unittest.TestCase):
 def mapping(self):return dict(start=4096,end=12288,permissions='r-xs',offset=0,device='00:01',inode=17,path=binding.PATH)
 def aliases(self):return [self.mapping(),dict(self.mapping(),start=16384,end=24576,permissions='rw-s')]
 def proof(self):return dict(path=binding.PATH,bytes=8192,sha256=binding.SHA,mapping=self.mapping(),all_inode_aliases=self.aliases(),driver=binding.DRIVER,diagnostic_job_id='318562',same_bytes_reproduced_in_two_fresh_processes=True,no_historical_runtime_equivalence_claim=True)
 def members(self):return [dict(binding.DRIVER),dict(path=binding.PATH,bytes=8192,sha256=binding.SHA)]
 def test_exact_observed_two_alias_profile_and_producer_membership(self):
  binding.scope(self.mapping(),self.aliases());self.assertEqual(set(binding.validate_proofs([self.proof()],self.members())),{binding.PATH})
  self.assertEqual(binding.collect(b'',10**9),[])
 def test_other_deleted_code_permissions_inodes_ranges_aliases_refused(self):
  variants=[('path','/tmp/other (deleted)'),('permissions','rwxp'),('device','08:01'),('inode',0),('inode',True),('end',8192),('start',True),('offset',4096)]
  for key,value in variants:
   mapping=self.mapping();mapping[key]=value
   with self.assertRaises(ValueError):binding.scope(mapping,self.aliases())
  for aliases in ([],self.aliases()[:1],self.aliases()+[self.mapping()]):
   with self.assertRaises(ValueError):binding.scope(self.mapping(),aliases)
 def test_wider_self_declared_hash_driver_or_missing_member_never_authorizes(self):
  for field,value in (('sha256','0'*64),('bytes',16384),('path','/memfd:other (deleted)'),('diagnostic_job_id','other'),('same_bytes_reproduced_in_two_fresh_processes',False),('driver',dict(binding.DRIVER,sha256='0'*64))):
   proof=self.proof();proof[field]=value
   with self.assertRaises(ValueError):binding.validate_proofs([proof],self.members())
  for members in (self.members()[:1],self.members()[1:],self.members()+[self.members()[0]]):
   with self.assertRaises(ValueError):binding.validate_proofs([self.proof()],members)
 def test_arbitrary_same_length_code_refused_not_a_name_only_exception(self):
  for raw in (b'\0'*8192,b'\0'*8191,b'',bytearray(8192)):
   with self.assertRaises(ValueError):binding.validate_code(raw)
 def test_lossless_original_and_new_schema_pages_without_dropping_members(self):
  old=dict(accepted_inventory_sha256='synthetic',actual_bound_members=self.members(),current_GPU_renderer_supplement=[dict(binding.DRIVER)],pinned_generated_source_supplement=[],historical_runtime_equivalence=False,whole_runtime_rescan=False)
  new=dict(old,pinned_renderer_memfd_supplement=[self.proof()])
  with tempfile.TemporaryDirectory() as folder,patch.object(os,'O_NOFOLLOW',getattr(os,'O_NOFOLLOW',0),create=True):
   for ordinal,value in enumerate((old,new)):
    summary=evidence.save(value,folder,ordinal,'before_decode');self.assertEqual(evidence.read(summary,folder,ordinal,'before_decode'),value)
   path=Path(folder)/summary['pages'][0]['path']
   with path.open('ab') as file:file.write(b'x')
   with self.assertRaises(ValueError):evidence.read(summary,folder,1,'before_decode')
 def test_no_scientific_execution_sources_changed_and_original_deleted_refusal_retained(self):
  frozen=json.loads((V1/'native-recovery-r7/FREEZE-R7.json').read_text())
  for name in ('native_entry.py','native_worker.py','native_validator.py'):
   row=next(row for row in frozen['members'] if row['path']==name);self.assertEqual(hashlib.sha256((V1/'native-recovery-r7'/name).read_bytes()).hexdigest(),row['sha256'])
  text=(HERE/'runtime_policy_r8.py').read_text();self.assertIn('only exact authenticated renderer code; all other deleted mappings refused',text)
  self.assertIn('validate_renderer(renderer,rows)',text);self.assertIn('actual mapped code inode',text)
  self.assertEqual(hashlib.sha256((V1/'native-recovery-r4/runtime_gate.py').read_bytes()).hexdigest(),'896ee510b16ba5971088beb4492caf1e561881beb3d508aa061ddd02e674d02a')
if __name__=='__main__':
 result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Focused))
 value=dict(tests=result.testsRun,passed=result.wasSuccessful(),actual_native_model_GPU_dataset_calls=0,scope='ordinary synthetic metadata and page files; Windows O_NOFOLLOW=0 fixture is not native syscall proof; actual two-process code pin and separate Linux saved-byte check required',source_hashes={name:hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in ('renderer_binding.py','runtime_policy_r8.py','runtime_gate.py','runtime_evidence.py','test_binding.py')})
 with (HERE/'ARTIFICIAL-RENDERER-BINDING-001.json').open('x') as file:json.dump(value,file,sort_keys=True)
 raise SystemExit(0 if result.wasSuccessful() and result.testsRun==6 else 1)
