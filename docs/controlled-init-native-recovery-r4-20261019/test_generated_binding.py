import ast,hashlib,importlib.util,json,os,stat,sys,tempfile,types,unittest
from pathlib import Path
from unittest.mock import patch
HERE=Path(__file__).resolve().parent;OLD=HERE.parent/'native-execution'
def need(value,text):
 if not value:raise ValueError(text)
with patch.dict(sys.modules,{'sealed_records':types.SimpleNamespace(need=need),'runtime_bind':types.SimpleNamespace(inventory=lambda value:{},verify_file=lambda *args:None)}):
 spec=importlib.util.spec_from_file_location('_generated_binding',HERE/'runtime_gate.py');gate=importlib.util.module_from_spec(spec);spec.loader.exec_module(gate)
class Generated(unittest.TestCase):
 def test_independent_AST_literal_derivation_and_exact_byte_mutation_refusal(self):
  reference=json.loads((HERE/'GENERATED-REFERENCE-001.json').read_text());records=reference['producer_sources']
  for row in records:self.assertEqual(hashlib.sha256(row['text'].encode()).hexdigest(),row['sha256'])
  producer=ast.parse(records[0]['text']);template=ast.parse(records[1]['text'])
  method=next(node for node in producer.body if isinstance(node,ast.FunctionDef) and node.name=='instantiate_non_scriptable_remote_module_template')
  expr=next(node.value for node in method.body if isinstance(node,ast.Assign) and any(isinstance(target,ast.Name) and target.id=='str_dict' for target in node.targets))
  values={item.arg:ast.literal_eval(item.value) for item in expr.keywords}
  constants={node.targets[0].id:ast.literal_eval(node.value) for node in template.body if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name)}
  raw=(constants['_TEMPLATE_PREFIX']+constants['_REMOTE_FORWARD_TEMPLATE_ENABLE_MOVING_CPU_TENSORS_TO_CUDA']).format(**values).encode()
  self.assertEqual(raw,reference['expected_text'].encode());gate.validate_generated(raw)
  for bad in (raw+b'\n',raw[:-1],bytes([raw[0]^1])+raw[1:]):
   with self.assertRaises(ValueError):gate.validate_generated(bad)
 def test_only_exact_source_basename_inside_dispatcher_owned_tmp(self):
  root='/lustreFS/data/superworld/ckontzias/thesis/results/controlled-init-native-r4-test/tmp/technical-00';path=root+'/tmp-owned/'+gate.GENERATED_NAME
  with patch.dict(os.environ,{'TMPDIR':root}),patch.object(gate.os.path,'realpath',side_effect=lambda value:value),patch.object(gate.os,'lstat',return_value=types.SimpleNamespace(st_mode=stat.S_IFDIR)):
   self.assertTrue(gate.generated_scope(path,None))
   for candidate,mapped in ((path,(1,2)),(path+'.evil',None),('/tmp/'+gate.GENERATED_NAME,None),(root+'/../'+gate.GENERATED_NAME,None)):
    self.assertFalse(gate.generated_scope(candidate,mapped))
 def test_accepted_producer_identity_required_and_owned_copy_never_executed(self):
  expected={path:dict(sha256=digest,bytes=1) for path,digest in gate.PRODUCERS};calls=[]
  with patch.object(gate,'verify_file',side_effect=lambda path,*args:calls.append(path) or {'path':path}):
   self.assertEqual(len(gate.producer_proofs(expected,100)),2)
   expected[gate.PRODUCERS[0][0]]['sha256']='not accepted'
   with self.assertRaises(ValueError):gate.producer_proofs(expected,100)
  raw=json.loads((HERE/'GENERATED-REFERENCE-001.json').read_text())['expected_text'].encode()
  # Ordinary Windows source-copy fixture ONLY. Native no-follow is not weakened.
  with tempfile.TemporaryDirectory() as folder,patch.dict(os.environ,{'TMPDIR':folder}),patch.object(gate.os,'O_NOFOLLOW',0,create=True):
   first=gate.retain_generated(raw);second=gate.retain_generated(raw)
   self.assertEqual(first,second);self.assertEqual(Path(first['path']).read_bytes(),raw)
   Path(first['path']).write_bytes(raw+b'changed')
   with self.assertRaises(ValueError):gate.retain_generated(raw)
 def test_current_source_scope_and_no_other_science_change(self):
  frozen=json.loads((OLD/'FREEZE-NATIVE.json').read_text());rows={row['path']:row for row in frozen['members']}
  for name in ('native_worker.py','native_models.py','native_initialization.py','native_validator.py','evidence_checks.py'):
   self.assertFalse((HERE/name).exists());self.assertEqual(hashlib.sha256((OLD/name).read_bytes()).hexdigest(),rows[name]['sha256'])
  ast.parse((HERE/'dispatch_r4.py').read_bytes(),feature_version=(3,6))
  text=(HERE/'dispatch_r4.py').read_text();self.assertIn("'318508','318510'",text);self.assertNotIn("range(318505",text)
  self.assertIn("os.environ.get('TMPDIR')!=request['temporary_root']",(HERE/'role_boot.py').read_text())
  for path in HERE.glob('*.py'):ast.parse(path.read_bytes(),filename=str(path))
if __name__=='__main__':
 result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Generated))
 value=dict(tests=result.testsRun,passed=result.wasSuccessful(),actual_Torch_model_native_dataset_scheduler_calls=0,Windows_copy_fixture_not_native_no_follow_proof=True,
  sources={path.name:hashlib.sha256(path.read_bytes()).hexdigest() for path in HERE.glob('*.py')})
 with (HERE/'ARTIFICIAL-GENERATED-BINDING-001.json').open('x') as file:json.dump(value,file,sort_keys=True)
 raise SystemExit(0 if result.wasSuccessful() and result.testsRun==4 else 1)
