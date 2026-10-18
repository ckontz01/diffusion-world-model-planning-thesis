"""Focused ordinary-native CPU tests on identifiers and synthetic arrays/objects only."""
import copy,hashlib,json,math,random,time,unittest
from pathlib import Path
import numpy as np
import contracts as c
from prepare_ops import ROOT,save

class SpecificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grid=json.loads((ROOT/'GRID.json').read_text());cls.inputs=json.loads((ROOT/'INPUTS.json').read_text())
    def test_complete_grid_and_models(self):
        c.validate_grid(self.grid);c.validate_models(self.inputs)
        for mutation in ('missing','duplicate','goal'):
            g=copy.deepcopy(self.grid)
            if mutation=='missing':g['ordered_episodes'].pop()
            elif mutation=='duplicate':g['ordered_episodes'][0]=g['ordered_episodes'][1]
            else:g['ordered_sources'][0]['dataset_goal_step']+=1
            with self.assertRaises(ValueError):c.validate_grid(g)
        x=copy.deepcopy(self.inputs);x['normalizers']['native']['execution_blocker']=False
        with self.assertRaises(ValueError):c.validate_models(x)
    def test_actual_layout_distinct_actions(self):
        for dim in (2,5):
            # Intended 50-start shard, 300 complete 25-command candidates. No model calls.
            b=np.arange(50*300*25*dim,dtype=np.float32).reshape(50,300,25,dim)
            grouped=c.decode_groups(b);self.assertEqual(grouped.shape,(50,300,5,5*dim))
            selected=grouped[:,17];np.testing.assert_array_equal(c.decode_selected(selected),b[:,17])
            for lane in (0,25,49):
                np.testing.assert_array_equal(c.decode_groups(b[lane:lane+1])[0],grouped[lane])
            # Arithmetic reshape equality is not a claim about cross-batch neural invariance.
        with self.assertRaises(ValueError):c.decode_groups(np.zeros((50,299,25,2)))
    def test_actual_minimum_and_tie_not_reinvented(self):
        costs=np.arange(300,dtype=float);costs[19]=costs[20]=-1
        self.assertEqual(c.selected_minimum(costs,20)['tied_indices'],[19,20])
        with self.assertRaises(ValueError):c.selected_minimum(costs,1)
        costs[0]=np.nan
        with self.assertRaises(ValueError):c.selected_minimum(costs,20)
    def test_native_predicate_boundaries(self):
        zero=np.zeros(7)
        self.assertTrue(c.native_success('pusht',zero,zero))
        x=zero.copy();x[0]=20;self.assertFalse(c.native_success('pusht',x,zero))
        x=zero.copy();x[4]=math.pi/9;self.assertFalse(c.native_success('pusht',x,zero))
        x[4]=2*math.pi-0.01;self.assertTrue(c.native_success('pusht',x,zero))
        x[4]=2*math.pi
        with self.assertRaises(ValueError):c.native_success('pusht',x,zero)
        self.assertFalse(c.native_success('reacher',[.05,0],[0,0]))
        self.assertTrue(c.native_success('reacher',[.049,0],[0,0]))
        self.assertFalse(c.native_success('reacher',[-math.pi+.01,0],[math.pi-.01,0]))
        self.assertTrue(c.native_success('cube',[.04,0,0],[0,0,0]))
        self.assertFalse(c.native_success('cube',[np.nextafter(.04,np.inf),0,0],[0,0,0]))
    def test_initial_numeric_evidence(self):
        expected=dict(task='reacher',source_key='reacher:000',block=6101,arm='velocity',environment_seed=8,model_sha256='a'*64,runtime_sha256='b'*64,assigned_numeric={'qpos':[0,0],'qvel':[1,2]},history_length=1)
        rec=dict(expected,actual_numeric=expected['assigned_numeric'],physics_steps_since_assignment=0,simulation_time_at_assignment=0,simulation_time_pre_action=0,history_raw_image_sha256=['c'*64],raw_image_sha256='c'*64,transformed_image_sha256='d'*64,goal_raw_sha256='e'*64,goal_transformed_sha256='f'*64,action_buffer_length=0,policy_call_count=0,environment_rng_namespace='environment',proposal_rng_namespace='velocity',native_state_schema_bound=True)
        c.validate_initial(rec,expected)
        for k,v in [('physics_steps_since_assignment',1),('simulation_time_pre_action',.001),('history_raw_image_sha256',['a'*64]),('action_buffer_length',1),('native_state_schema_bound',False),('actual_numeric',{'qpos':[0,0],'qvel':[1,3]})]:
            bad=dict(rec);bad[k]=v
            with self.assertRaises(ValueError):c.validate_initial(bad,expected)
    def test_clock_t0_and_terminal(self):
        def row(i,hit=False):return dict(command=i,planning_cycle=(i-1)//25,action=[0,0],endpoint_state=[0 if hit else .1,0],terminated=hit,truncated=False,native_success=hit,internal_steps=2,simulation_time=i*.04)
        rows=[row(i) for i in range(1,51)]
        r=c.validate_trace('reacher',[0,0],[0,0],rows,False);self.assertTrue(r['initial_success']);self.assertFalse(r['post_action_success'])
        with self.assertRaises(ValueError):c.validate_trace('reacher',[0,0],[0,0],rows,True)
        c.validate_trace('reacher',[0,0],[.1,0],[row(1,True)],True)
        with self.assertRaises(ValueError):c.validate_trace('reacher',[0,0],[.1,0],[row(1,True),row(2)],True)
        with self.assertRaises(ValueError):c.validate_trace('reacher',[0,0],[.1,0],rows[:10],False)
        with self.assertRaises(ValueError):c.validate_trace('reacher',[0,0],[.1,0],rows+[row(51)],False)
        trunc=[row(1)];trunc[0]['truncated']=True;c.validate_trace('reacher',[0,0],[.1,0],trunc,False)
    def test_fresh_fake_lifecycle_and_rng_order(self):
        # Fake objects only. No native constructor or renderer is invoked.
        def arm(name):
            env=random.Random(48);proposal=random.Random(91 if name=='velocity' else 92)
            state={'pose':[1.,2.],'time':0,'commands':0,'buffer':[]}
            return [env.random() for _ in range(4)],[proposal.random() for _ in range(300)],state
        ab={a:arm(a) for a in c.ARMS};ba={a:arm(a) for a in reversed(c.ARMS)}
        self.assertEqual(ab,ba);self.assertEqual(ab['velocity'][0],ab['gaussian'][0]);self.assertNotEqual(ab['velocity'][1],ab['gaussian'][1]);self.assertIsNot(ab['velocity'][2],ab['gaussian'][2])
        ab['velocity'][2]['pose'][0]=99;self.assertEqual(ab['gaussian'][2]['pose'][0],1)
    def test_pairing_negative_result_and_complete_analysis(self):
        episodes=[dict(r,success=r['arm']=='gaussian') for r in self.grid['ordered_episodes']]
        result=c.aggregate(episodes,self.grid);self.assertEqual(result['equal_task_effect'],-1)
        boot=c.bootstrap(result['_differences']);self.assertEqual(boot['aggregate_95ci'],[-1,-1]);self.assertEqual(boot['draws'],100000)
        for bad in (episodes[:-1],episodes+[episodes[0]]):
            with self.assertRaises(ValueError):c.aggregate(bad,self.grid)
        episodes=[dict(r,success=(r['task']=='pusht' and r['eval_index']==0 and r['block']==6101 and r['arm']=='velocity')) for r in self.grid['ordered_episodes']]
        out=c.aggregate(episodes,self.grid);self.assertAlmostEqual(out['source_differences'][0][0],1/3);self.assertAlmostEqual(out['equal_task_effect'],1/3600)
    def test_accounting_and_ambiguous_submission(self):
        self.assertEqual(c.reserve_next(900,80*900,81*900),81*900)
        with self.assertRaises(ValueError):c.reserve_next(901,80*900,81*900)
        with self.assertRaises(ValueError):c.reserve_next(True,1,100)
        c.submission_allowed('NEVER_SUBMITTED')
        for s in ('AMBIGUOUS','ACCEPTED','RUNNING','FAILED'):
            with self.assertRaises(ValueError):c.submission_allowed(s)
    def test_bounded_exclusive_preservation(self):
        folder=ROOT/'artificial-fixtures';folder.mkdir(exist_ok=True);p=folder/'owned-tiny-evidence.bin'
        c.exclusive_write(p,b'failed attempt retained\n',100)
        with self.assertRaises(FileExistsError):c.exclusive_write(p,b'retry',100)
        with self.assertRaises(ValueError):c.exclusive_write(folder/'oversized.bin',b'x'*101,100)
        self.assertEqual(p.read_bytes(),b'failed attempt retained\n')
    def test_disabled_execution(self):
        with self.assertRaises(PermissionError):c.execute()

if __name__=='__main__':
    started=time.monotonic();suite=unittest.defaultTestLoader.loadTestsFromTestCase(SpecificationTests);result=unittest.TextTestRunner(verbosity=2).run(suite)
    sources={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'contracts.py',ROOT/'test_artificial.py',ROOT/'INPUTS.json',ROOT/'GRID.json']}
    save('ARTIFICIAL-TEST-001.json',{'status':'PASS' if result.wasSuccessful() else 'FAIL','tests':result.testsRun,'errors':len(result.errors),'failures':len(result.failures),'elapsed_seconds':time.monotonic()-started,'source_sha256':sources,'actual_model_calls':0,'simulator_constructions':0,'render_calls':0,'research_checkpoint_deserializations':0,'research_payloads_read':0,'allocations':0,'scope':'synthetic ordinary-native CPU arithmetic/fixtures and identifier metadata only; not runtime integration acceptance'})
    raise SystemExit(0 if result.wasSuccessful() else 1)
