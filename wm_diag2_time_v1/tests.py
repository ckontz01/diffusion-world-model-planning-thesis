"""Ten new tiny temporal tests; no actual accepted numeric input reads."""
import ast,inspect,json,os,time,unittest
from unittest.mock import patch
import numpy as np
from .common import ROOT,DOC,PKG,identity,write_new,read_bound
from .numerics import select,bridge,paired,RULES
from .reused import clock_summary
from .worker import process_parent
from . import driver,stage,collect
from wm_diag0.core import array_id,native_terminal_score
from types import SimpleNamespace

FIXTURE=DOC/'artificial-001'
def event(k,success=False):return {'clock':k,'success':success,'terminated':success,'truncated':False}
def prefix(n=25,success=False):
    events=[event(k) for k in range(n+1)];events[-1]=event(n,success)
    return {'actions':n,'events':events,'sampling':[5,10,15,20,25],'absorbed_after_stop':success}
def branch(n=50,success=False):
    events=[event(k) for k in range(n+1)];events[-1]=event(n,success)
    return {'elapsed':n,'events':events,'tail_replans':int(n>25),'replay_steps':20,'reason':'success' if success else 'budget_failure','draw_seed':77}

class TemporalTests(unittest.TestCase):
    def test_native_positions_and_full_coordinate_reductions(self):
        p=np.arange(60,dtype=np.float32).reshape(2,5,2,3)/10;g=np.ones((2,3),np.float32)
        for score in ('terminal_sum','terminal_mse'):
            s=select(p,g,score);cost=np.array(s['costs_by_candidate_time'])
            for k in range(5):
                x=p[:,k]-g;expected=np.sum(x*x,axis=(1,2)) if score=='terminal_sum' else np.mean(x*x,axis=(1,2))
                np.testing.assert_array_equal(cost[:,k],expected)
            self.assertEqual(s['times'],[5,10,15,20,25]);self.assertEqual(s['native_dtype'],'<f4')
    def test_endpoint_bridge_preserves_changed_native_choice(self):
        p=np.ones((2,5,1),np.float32);g=np.zeros(1,np.float32);s=select(p,g,'terminal_sum')
        costs=np.array([[1.0000001192092896,1.]]*4,np.float64);b=bridge(s,costs,[1]*4)
        self.assertEqual(s['indices']['F25'],0);self.assertTrue(b['choice_changed']);self.assertEqual(b['historical_P0_index'],1)
        self.assertEqual(b['F25_tied_min_candidate_indices'],[0,1]);self.assertEqual(b['historical_tied_min_candidate_indices'],[1]);self.assertFalse(b['precision_or_tie_tolerance_changed'])
    def test_early_approach_then_departure(self):
        p=np.array([[[0.],[9.],[9.],[9.],[9.]],[[2.],[2.],[2.],[2.],[1.]]],np.float32)
        s=select(p,np.zeros(1,np.float32),'terminal_sum');self.assertEqual((s['indices']['MIN'],s['indices']['F25']),(0,1));self.assertEqual(s['MIN_attaining_time'],5)
        self.assertEqual(s['candidate_action_chunk_length_unchanged'],25);self.assertEqual(s['recorded_outcome_budget_unchanged'],50)
    def test_exact_candidate_and_earliest_time_ties(self):
        p=np.ones((3,5,1),np.float32);s=select(p,np.zeros(1,np.float32),'terminal_sum')
        self.assertEqual(set(s['indices'].values()),{0});self.assertEqual(s['MIN_attaining_time'],5);self.assertEqual(s['candidate_MIN_time_ties'][0],[5,10,15,20,25])
        self.assertEqual(s['tied_min_candidate_indices']['MIN'],[0,1,2])
    def test_single_and_smaller_native_banks(self):
        for n in (1,3,16):
            s=select(np.zeros((n,5,2),np.float32),np.zeros(2,np.float32),'terminal_sum');self.assertEqual(len(s['costs_by_candidate_time']),n);self.assertEqual(s['indices']['MIN'],0)
        with self.assertRaises(ValueError):select(np.zeros((2,6,2),np.float32),np.zeros(2,np.float32),'terminal_sum')
        with self.assertRaises(ValueError):select(np.zeros((2,5,2),np.float64),np.zeros(2,np.float64),'terminal_sum')
    def test_no_real_future_input_in_selection_signature(self):
        self.assertEqual(tuple(inspect.signature(select).parameters),('predicted','goal','score_id'))
        with self.assertRaises(TypeError):select(np.zeros((1,5,1),np.float32),np.zeros(1,np.float32),'terminal_sum',success_clocks=[1])
        with self.assertRaises(TypeError):select(np.zeros((1,5,1),np.float32),np.zeros(1,np.float32),'terminal_sum',realized=np.zeros(1))
    def test_prefix_tail_absorption_and_no_poststop_invention(self):
        self.assertEqual(clock_summary(branch(24,True))['phase'],'prefix_success');self.assertEqual(clock_summary(branch(25,True))['phase'],'prefix_success');self.assertEqual(clock_summary(branch(26,True))['phase'],'tail_success')
        p=clock_summary(prefix(3,True),True);self.assertEqual(p['absorbed_sampling_positions'],[5,10,15,20,25]);self.assertTrue(p['terminal_feature_post_stop_absorbed'])
        bad=branch(26,True);bad['events'][25]['success']=True
        with self.assertRaises(ValueError):clock_summary(bad)
    def test_source_paired_zero_and_adverse_aggregation(self):
        rows=[]
        for task in ('pusht','reacher'):
            for backbone in ('lewm','dinowm_noprop'):
                for i in range(32):
                    outcomes={role:{'mean':1.} for role in RULES+('P0',)};outcomes['MIN']['mean']=float(i%2);outcomes['F25']['mean']=float(i%2);outcomes['P0']['mean']=float(i%2)
                    rows.append({'task':task,'backbone':backbone,'root_index':i,'root_id':task+str(i),'outcomes':outcomes})
        r,ids=paired(rows);self.assertEqual(len(ids),2);self.assertEqual(r['pusht|lewm'],r['pusht|dinowm_noprop']);self.assertEqual(r['reacher|lewm']['MIN-F25']['ci95_percentile'],[0.,0.]);self.assertLess(r['reacher|lewm']['MIN-F5']['difference'],0)
        rows[-1]['root_id']='BAD'
        with self.assertRaises(ValueError):paired(rows)
    def test_real_tiny_file_join_keeps_complete_candidate_adverse_outcome(self):
        parent=FIXTURE/'parent';out=parent/'output';out.mkdir(parents=True);(parent/'controls').mkdir()
        p=np.zeros((3,5,192),np.float32);p[:,:,0]=[[3,3,3,3,2],[4,4,4,4,1],[0,5,5,5,5]];g=np.zeros(192,np.float32)
        s=select(p,g,'terminal_sum');cost=np.array([s['scores']['F25']]*2+[[0,1,2]]*2,np.float64);choices=np.argmin(cost,axis=1).tolist();values={'predicted.npy':p,'goal.npy':g,'costs.npy':cost}
        for name,value in values.items():
            with (out/name).open('xb') as f:np.save(f,value,allow_pickle=False)
        route={'positions':[5,10,15,20,25],'native_score_id':'terminal_sum','feature_shape':[192]};ids=[array_id(np.full((25,2),i,np.float32)) for i in range(3)]
        selected={'candidate_ids':ids,'route':route,'source_id':'ARTIFICIAL','readout_id':'ARTIFICIAL','selection':{'choices':choices,'goal_id':array_id(g)},'evaluation_draws':[77,77]};write_new(out/'SELECTION.json',selected)
        for i in range(3):
            write_new(out/('oracle/'+str(i)+'/PREFIX.json'),prefix(3,True) if i==0 else prefix())
            for draw in (0,1):write_new(out/('evaluation/'+str(i)+'-'+str(draw)+'/BRANCH.json'),branch(3,True) if i==0 else branch(26,True) if i==1 else branch())
        members={q.relative_to(out).as_posix():identity(q) for q in out.rglob('*') if q.is_file()};write_new(out/'MEMBERS.json',members);seal=identity(out/'MEMBERS.json')
        write_new(parent/'controls/ACCEPTED.json',{'accepted':True,'output_seal':seal});write_new(parent/'controls/RESULT.json',{'status':'ACCEPTED'});write_new(parent/'controls/SELECTION-EXTERNAL.json',{'seal':members['SELECTION.json']})
        meta={'setting':0,'task':'pusht','backbone':'lewm','root_index':0,'root_id':'ARTIFICIAL','candidate_count':3,'candidate_ids':ids,'native_index':0,'source_id':'ARTIFICIAL','source_seal':{},'route':route,'readout_id':'ARTIFICIAL','active_head':{},'parent_path':str(parent),'output':str(out),'output_seal':seal,'required_members':members,
            'accepted_control':identity(parent/'controls/ACCEPTED.json'),'accepted_result':identity(parent/'controls/RESULT.json'),'external_selection':identity(parent/'controls/SELECTION-EXTERNAL.json'),'array_headers':{n:{'dtype':v.dtype.str,'shape':list(v.shape)} for n,v in values.items()}}
        baseline={'settings':{'pusht|lewm':{'parent_ids':['ARTIFICIAL'],'candidate_counts':[3],'selected_indices':[choices],'source_cells':[[1.,1.,1.,1.]],'native_parent':[1.]}}};target=FIXTURE/'joined';target.mkdir();(target/'controls').mkdir()
        row=process_parent(meta,baseline,target,time.monotonic()+20);self.assertEqual(row['parent_MIN_minus_F25'],-1);self.assertEqual(row['outcomes']['MIN']['index'],2);self.assertEqual(row['candidates'][2]['full_outcome_budget'],50);self.assertFalse(row['candidates'][2]['chunk_truncated_or_early_replan_by_new_selector'])
        self.assertEqual(row['outcomes']['F25']['draw_phases'],['tail_success']*2);self.assertTrue(row['outcomes']['O0']['oracle_terminal_post_stop_absorbed'])
        with self.assertRaises(FileExistsError):write_new(target/'controls/SELECTORS-0-00.json',{})
        with self.assertRaises(ValueError):read_bound(out/'goal.npy',dict(members['goal.npy'],sha256='0'*64))
    def test_reused_controller_refuses_GPU_and_all_new_source_parses(self):
        env={'SLURM_JOB_ID':'123','SLURM_CPUS_PER_TASK':'4','SLURM_MEM_PER_NODE':'8192','SLURM_JOB_GPUS':'0'}
        with patch.dict(os.environ,env,clear=True),patch.object(driver.subprocess,'check_output') as command:
            with self.assertRaises(PermissionError):driver.allocation({'job_id':'123'})
            command.assert_not_called()
        ast.parse(stage.CODE,feature_version=(3,6));ast.parse(collect.STATUS,feature_version=(3,6));self.assertNotIn('--array',collect.STATUS);self.assertIn("'--time=20'",stage.CODE);self.assertLess(stage.CODE.index("write('DISPATCH.json'"),stage.CODE.index("['scontrol','release',job]"))
        for q in PKG.glob('*.py'):ast.parse(q.read_text(encoding='utf8'),feature_version=(3,11))

def main():
    FIXTURE.mkdir(exist_ok=False);result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(TemporalTests));files={q.relative_to(FIXTURE).as_posix():identity(q) for q in FIXTURE.rglob('*') if q.is_file()}
    write_new(DOC/'ARTIFICIAL-001.json',{'status':'PASSED' if result.wasSuccessful() else 'FAILED','tests':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),
        'sources':{q.relative_to(ROOT).as_posix():identity(q) for q in PKG.glob('*.py')},'fixture_members':files,'fixture_bytes':sum(v['bytes'] for v in files.values()),'actual_saved_numeric_inputs_read':0,'Slurm_SSH_model_physics_calls':0})
    if not result.wasSuccessful():raise SystemExit(1)

if __name__=='__main__':main()
