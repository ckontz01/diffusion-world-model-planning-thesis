"""Focused NEW artificial regressions only; preserved v2 tests are not rerun."""
import copy,json,unittest
import acceptance_v2 as ac
from stage_ops import put,sha,ROOT
def initial(terminal=False):return dict(initialization_complete=True,crashed=False,terminated=terminal,truncated=False,initial_success=terminal,native_success_terminal=terminal,simulation_time=0.,native_reset_source_sha256='1'*64,reset_evidence_sha256='2'*64)
def states(task,success):
    dim={'pusht':7,'reacher':2,'cube':3}[task];goal=[0.]*dim
    state=[0.]*dim if success else ([100.]*4+[0.,0.,0.] if task=='pusht' else [1.]*dim)
    return goal,state
def row(task,success,i=1,terminal=None):
    goal,state=states(task,success);n={'pusht':10,'reacher':1 if success else 2,'cube':25}[task];dt={'pusht':.01,'reacher':.02,'cube':.002}[task]
    r=dict(command=i,planning_cycle=(i-1)//25,action=[0.]*({'pusht':2,'reacher':2,'cube':5}[task]),endpoint_state=state,native_success=success,terminated=success if terminal is None else terminal,truncated=False,internal_steps=n,simulation_time=i*n*dt)
    if task=='reacher':r['repeat_evidence']=[dict(state=state,success=success) for _ in range(n)]
    return r
class Focused(unittest.TestCase):
    def test_success_must_terminate_each_task_no_flag_repair(self):
        for task in ac.TERMINATE_ON_SUCCESS:
            goal,start=states(task,False);r=initial();rows=[row(task,True,terminal=False)];before=copy.deepcopy(rows)
            with self.assertRaises(ValueError):ac.validate_episode(task,goal,start,r,ac.digest(r),rows,True)
            self.assertEqual(rows,before)
    def test_success_with_later_commands_rejected(self):
        for task in ac.TERMINATE_ON_SUCCESS:
            goal,start=states(task,False);r=initial()
            with self.assertRaises(ValueError):ac.validate_episode(task,goal,start,r,ac.digest(r),[row(task,True,terminal=False),row(task,False,2)],True)
            with self.assertRaises(ValueError):ac.validate_episode(task,goal,start,r,ac.digest(r),[row(task,True),row(task,False,2)],True)
    def test_failure_cannot_terminate(self):
        for task in ac.TERMINATE_ON_SUCCESS:
            goal,start=states(task,False);r=initial()
            with self.assertRaises(ValueError):ac.validate_episode(task,goal,start,r,ac.digest(r),[row(task,False,terminal=True)],False)
    def test_correct_early_success_each_task(self):
        for task in ac.TERMINATE_ON_SUCCESS:
            goal,start=states(task,False);r=initial();out=ac.validate_episode(task,goal,start,r,ac.digest(r),[row(task,True)],True)
            self.assertTrue(out['post_action_success']);self.assertEqual(out['delivered_commands'],1)
    def test_terminal_initial_clock_every_bad_type(self):
        for bad in (True,False,'0',None,-.1,.1,float('nan'),float('inf')):
            r=initial(True);r['simulation_time']=bad
            with self.assertRaises((ValueError,TypeError)):ac.validate_episode('reacher',[0,0],[0,0],r,'1'*64,[],False)
    def test_nonterminal_initial_clock_every_bad_type(self):
        for bad in (True,'0',-.1,.1):
            r=initial();r['simulation_time']=bad
            with self.assertRaises(ValueError):ac.validate_episode('reacher',[0,0],[1,1],r,ac.digest(r),[row('reacher',True)],True)
    def test_zero_clock_terminal_empty_valid(self):
        r=initial(True);out=ac.validate_episode('reacher',[0,0],[0,0],r,ac.digest(r),[],False)
        self.assertFalse(out['post_action_success']);self.assertEqual(out['delivered_commands'],0)
    def test_initial_success_nonterminal_not_forced_terminal(self):
        r=initial();r['initial_success']=True
        out=ac.validate_episode('reacher',[0,0],[0,0],r,ac.digest(r),[row('reacher',True)],True)
        self.assertTrue(out['initial_success']);self.assertEqual(out['delivered_commands'],1)
if __name__=='__main__':
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Focused))
    put('ARTIFICIAL-ACCEPTANCE-001.json',{'tests':result.testsRun,'passed':result.wasSuccessful(),'failures':len(result.failures),'errors':len(result.errors),'checker_sha256':sha((ROOT/'acceptance_v2.py').read_bytes()),'test_sha256':sha((ROOT/'test_acceptance.py').read_bytes()),'native_or_data_reads':False,'v2_untouched':True})
    raise SystemExit(0 if result.wasSuccessful() else 1)
