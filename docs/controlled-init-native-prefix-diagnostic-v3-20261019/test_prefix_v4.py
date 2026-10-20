import ast,hashlib,importlib.util,json,sys,tempfile,types,unittest
from pathlib import Path
from unittest.mock import patch
HERE=Path(__file__).resolve().parent
with patch.dict(sys.modules,{'resource':types.SimpleNamespace()}):
 spec=importlib.util.spec_from_file_location('synthetic_prefix',HERE/'probe_role.py');probe=importlib.util.module_from_spec(spec);spec.loader.exec_module(probe)
class Prefix(unittest.TestCase):
 def row(self,start,size,path,inode,permissions='r-xs'):return dict(start=start,end=start+size,permissions=permissions,offset=0,device='00:01',inode=inode,path=path)
 def test_multiple_distinct_executable_names_captured_without_authorizing_them(self):
  rows=[self.row(4096,8192,'/memfd:/.glXXXXXX (deleted)',1),self.row(16384,4096,'/memfd:other-runtime-test (deleted)',2),self.row(24576,4096,'/memfd:writable-only (deleted)',3,'rw-s')];reads=[]
  def pread(fd,size,offset):reads.append((size,offset));return bytes([offset//4096])*size
  with tempfile.TemporaryDirectory() as folder:
   with patch.object(probe,'maps',return_value=(b'synthetic own maps only',rows)),patch.object(probe.os,'open',return_value=999),patch.object(probe.os,'close',return_value=None),patch.object(probe.os,'pread',side_effect=pread,create=True):
    value=probe.capture(Path(folder),10**9)
   self.assertEqual(len(value['mappings']),2);self.assertEqual(value['raw_executable_bytes'],12288);self.assertEqual(reads,[(8192,4096)]*2+[(4096,16384)]*2)
   self.assertTrue((Path(folder)/'DELETED-EXECUTABLE-METADATA.json').is_file());self.assertEqual(len(list(Path(folder).glob('*.bin.evidence'))),2)
 def test_oversize_stops_before_own_memory_read_but_keeps_complete_metadata(self):
  row=self.row(4096,16000001,'/memfd:synthetic (deleted)',4)
  with tempfile.TemporaryDirectory() as folder,patch.object(probe,'maps',return_value=(b'synthetic',[row])),patch.object(probe.os,'open',return_value=999),patch.object(probe.os,'close',return_value=None),patch.object(probe.os,'pread',create=True) as read:
   with self.assertRaises(ValueError):probe.capture(Path(folder),10**9)
   read.assert_not_called();self.assertTrue((Path(folder)/'DELETED-EXECUTABLE-METADATA.json').is_file())
 def test_before_plan_abort_and_global_forward_physical_command_tripwires(self):
  text=(HERE/'probe_role.py').read_text();self.assertIn('register_module_forward_pre_hook(deny_forward)',text);self.assertIn("raise PrefixClosed()",text);self.assertIn('value.step=no_command',text)
  self.assertLess(text.index('worker.runtime_verify=verify'),text.index('worker.main(request,0)'));self.assertIn("phase=='before_first_forward'",text);self.assertIn('len(loaded)==2',text)
  self.assertNotIn('owner.plan(',text);self.assertNotIn('torch.load(',text);self.assertIn('original_template_load(path,digest,torch_module,cap)',text)
 def test_single_prefix_parent_and_finite_exact_owned_resources(self):
  text=(HERE/'probe_entry.py').read_text();ast.parse(text,feature_version=(3,6));self.assertIn('for ordinal in range(1)',text);self.assertNotIn('values[1]',text);self.assertIn('ONE_EXACT_REACHER_PREFIX_DIAGNOSTIC_CLOSED',text)
  text=(HERE/'stage_probe.py').read_text();ast.parse(text,feature_version=(3,6));self.assertIn('==80',text);self.assertIn("'318563':54",text);self.assertIn('full_future_GPU_upper_bound=71504',text);self.assertIn('range(318564,318569)',text);self.assertNotIn('scancel',text)

 def test_retained_and_new_aggregate_roots_guarded_inside_owned_child(self):
  spec=importlib.util.spec_from_file_location('prefix_parent_guard',HERE/'probe_entry.py');parent=importlib.util.module_from_spec(spec);spec.loader.exec_module(parent)
  request=dict(technical_request=dict(all_tmp_roots=['/old/tmp'],all_control_roots=['/old/controls']),temporary_root='/new/tmp',controls='/new/controls')
  value=parent.guard_request(request);self.assertEqual(value['all_tmp_roots'],['/old/tmp','/new/tmp']);self.assertEqual(value['all_control_roots'],['/old/controls','/new/controls'])
  self.assertEqual(request['technical_request']['all_tmp_roots'],['/old/tmp'])
  request['temporary_root']='/old/tmp'
  with self.assertRaises(ValueError):parent.guard_request(request)
  text=(HERE/'probe_entry.py').read_text();self.assertIn('abort=guard',text);self.assertIn('measure_all_tmp(aggregate);measure_all_controls(aggregate)',text);self.assertIn('cgroup_gate64.inspect(job)==binding',text)

 def test_scope_binds_actual_gaussian_first_frozen_grid_not_a_hardcoded_assumption(self):
  grid=json.loads((HERE.parent/'native-execution/inputs/GRID.json').read_text());technical=grid['ordered_technical_jobs'][3]
  request=dict(kind='technical',task=technical['task'],block=technical['block'],job=technical['original_seed_record'],arm_order=technical['arm_order'])
  self.assertEqual(request['arm_order'][0],'gaussian');probe.prefix_scope(request,technical)
  changed=dict(request,arm_order=['velocity','gaussian','gaussian','velocity'])
  with self.assertRaises(ValueError):probe.prefix_scope(changed,technical)
  changed=dict(request,job=dict(request['job'],planner_seed=request['job']['planner_seed']+1))
  with self.assertRaises(ValueError):probe.prefix_scope(changed,technical)
if __name__=='__main__':
 result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Prefix))
 value=dict(tests=result.testsRun,passed=result.wasSuccessful(),test_script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),scope='synthetic own mapping tables/bytes and ordinary fixture files; no actual process memory/native/model/GPU/dataset/scheduler operation',actual_native_model_GPU_memory_dataset_calls=0,sources={name:hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in ('probe_role.py','probe_entry.py','stage_probe.py','test_prefix.py')})
 with (HERE/'ARTIFICIAL-PREFIX-004.json').open('x') as file:json.dump(value,file,sort_keys=True)
 raise SystemExit(0 if result.wasSuccessful() and result.testsRun==6 else 1)
