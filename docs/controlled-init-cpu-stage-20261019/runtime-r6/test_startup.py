"""Complete synthetic controller path; NO Slurm executable or site query."""
import ast,contextlib,io,json,os,resource,subprocess,sys,tempfile,time,unittest
from pathlib import Path
from unittest.mock import patch
import controller_startup as startup
import dispatch_control as dispatch

class Startup(unittest.TestCase):
    def test_over_limit_zero_children(self):
        with tempfile.TemporaryDirectory() as tmp:
            ops=tmp+'/ops'
            read=lambda:dict(VmSize_bytes=startup.CAP+4096,VmPeak_bytes=startup.CAP+4096,VmRSS_bytes=4096)
            with patch('subprocess.Popen',side_effect=AssertionError('NO CHILD')) as popen:
                with self.assertRaisesRegex(ValueError,'ZERO children'):startup.Prepared(ops,read)
                self.assertEqual(popen.call_count,0)
            self.assertIn(startup.OVER,Path(ops+'/CONTROLLER-STARTUP.jsonl').read_bytes())
    def held(self):
        r=dict(JobId='41',JobName=dispatch.NAME,Partition=dispatch.PARTITION,QOS=dispatch.QOS,NumCPUs='4',NumNodes='1-1',
            Requeue='0',UserId='fixture('+str(os.getuid())+')',MinMemoryNode='6144M',ReqNodeList=dispatch.NODE,
            TimeLimit='00:18:00',ReqTRES='cpu=4,mem=6G,node=1,billing=4',Gres='(null)',
            JobState='PENDING',Reason='JobHeldUser',NodeList='(null)')
        return ' '.join(k+'='+v for k,v in r.items())
    def test_exact_pending_one_node_range_only(self):
        value=self.held()
        self.assertEqual(dispatch.validate(value,'41')['NumNodes'],'1-1')
        self.assertEqual(dispatch.validate(value.replace('NumNodes=1-1','NumNodes=1'),'41')['NumNodes'],'1')
        for bad in ('1-2','2','0-1','1-01','1-1x'):
            with self.assertRaises(ValueError):dispatch.validate(value.replace('NumNodes=1-1','NumNodes='+bad),'41')
    def test_complete_source_loaded_log_pipe_thread_parse_cleanup(self):
        real=subprocess.Popen;calls=[];limits=[]
        with tempfile.TemporaryDirectory() as tmp:
            ops=tmp+'/ops'
            def route(argv,*a,**kw):
                if argv[0]=='sbatch':
                    self.assertIn('--hint=multithread',argv);self.assertNotIn('--hint=nomultithread',argv);self.assertIn('--propagate=NONE',argv);self.assertIn('--clusters=fixture',argv)
                    code="import sys,json,time,resource;from pathlib import Path;sys.stdin.buffer.read();p=Path("+repr(ops)+");(p/'ALLOCATED.json').write_text('{}');(p/'RESULT.json').write_text('{}');print('41;fixture',flush=True);time.sleep(.1)"
                    calls.append('synthetic-submit')
                    return real([sys.executable,'-I','-S','-B','-c',code],*a,**kw)
                if argv[0] in ('scontrol','sacct','scancel'):
                    self.assertIn('--clusters=fixture',argv)
                    if argv[0]=='scancel':raise AssertionError('normal complete fixture must not cancel')
                    text=self.held() if 'show' in argv else ('41|COMPLETED|0:0|1|00:00:00|0|cpu=4,mem=6G,node=1\n' if argv[0]=='sacct' else '')
                    code='import resource;assert resource.getrlimit(resource.RLIMIT_AS)==('+str(startup.CAP)+','+str(startup.CAP)+');print('+repr(text)+')'
                    calls.append('synthetic-'+argv[0])
                    return real([sys.executable,'-I','-S','-B','-c',code],*a,**kw)
                return real(argv,*a,**kw)
            def local(command,ops):
                out=command('synthetic-local',[sys.executable,'-I','-S','-B','-c','import resource,json;print(json.dumps(list(resource.getrlimit(resource.RLIMIT_AS))))'])
                limits.extend(json.loads(out));return 'fixture'
            capture=io.StringIO()
            with patch.object(dispatch,'OPS',ops),patch.object(dispatch,'local_context',local),patch.object(subprocess,'Popen',route),contextlib.redirect_stdout(capture):
                dispatch.main(dict(execution=dict(modules={},request={},source_bundle_sha256='artificial')))
            result=json.loads(capture.getvalue())
            self.assertTrue(result['CPU_allocation_terminal_independently_authenticated'])
            self.assertEqual(result['controller_startup']['limit_bytes'],startup.CAP)
            self.assertEqual(limits,[startup.CAP,startup.CAP])
            self.assertEqual(calls,['synthetic-submit','synthetic-scontrol','synthetic-scontrol','synthetic-sacct'])
            self.assertEqual(resource.getrlimit(resource.RLIMIT_AS),(startup.CAP,startup.CAP))
            self.assertLessEqual(startup.own_status()['VmSize_bytes'],startup.CAP)
            self.assertEqual(sorted(x.name for x in Path(ops).glob('*.log')),['held.log','release.log','synthetic-local.log','terminal.log'])
    def test_injected_allocation_failure_prepared_channel(self):
        import bounded_child
        with tempfile.TemporaryDirectory() as tmp:
            ops=tmp+'/ops';created=[]
            def fail(*args,**kwargs):created.append('log-setup');raise MemoryError('synthetic setup allocation failure')
            with patch.object(dispatch,'OPS',ops),patch.object(bounded_child,'open',fail,create=True),patch.object(subprocess,'Popen') as popen:
                with self.assertRaises(MemoryError):dispatch.main(dict(execution={}))
                self.assertEqual(popen.call_count,0)
            self.assertEqual(created,['log-setup']);self.assertIn(startup.FAILED,Path(ops+'/CONTROLLER-STARTUP.jsonl').read_bytes())
            self.assertEqual(resource.getrlimit(resource.RLIMIT_AS),(startup.CAP,startup.CAP))
    def test_dependency_closure_no_site_and_no_numerical_imports(self):
        self.assertTrue(sys.flags.isolated and sys.flags.no_site)
        for name in ('numpy','torch','sklearn','h5py','mujoco','dm_control','stable_worldmodel'):
            self.assertNotIn(name,sys.modules)

if __name__=='__main__':unittest.main(verbosity=2)
