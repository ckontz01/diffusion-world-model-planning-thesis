"""New targeted synthetic tests for saved normalizer and adverse-result interpretation."""
import copy,hashlib,json,time,unittest
import numpy as np
from pathlib import Path
from analysis_design import bind_selected_model,check_normalizer_values,integrity_interpretation
from prepare_ops import ROOT,save
class TargetedTests(unittest.TestCase):
    def test_wrong_model_identity(self):
        m=json.loads((ROOT/'INPUTS.json').read_text())['models'][0];bind_selected_model(m,m)
        for k,v in [('block',6102),('checkpoint_sha256','0'*64),('arm','gaussian')]:
            changed=dict(m);changed[k]=v
            with self.assertRaises(ValueError):bind_selected_model(changed,m)
    def test_original_statistics_schema(self):
        s={'latent_mean':[0]*8,'latent_std':[1]*8,'action_mean':[0]*2,'action_std':[1]*2,'robust_low':[-1]*2,'robust_high':[1]*2};check_normalizer_values(s,8,2)
        for k,v in [('latent_std',[0]*8),('action_mean',[0]*3),('action_std',[np.nan]*2),('robust_high',[-2]*2)]:
            bad=dict(s);bad[k]=v
            with self.assertRaises(ValueError):check_normalizer_values(bad,8,2)
    def test_adverse_distribution_is_not_deleted_or_tuned(self):
        rows=[dict(task=t,block=b,arm=a,mean_boundary_fraction=.01,minimum_call_mean_coordinate_std=1.,candidate_count=300,finite_proposals=True) for t in ('pusht','reacher','cube') for b in (6101,6102,6103) for a in ('velocity','gaussian')]
        self.assertTrue(integrity_interpretation(rows)['original_positive_diversity_boundary_below_025_both_arms'])
        rows[1]['mean_boundary_fraction']=.25;out=integrity_interpretation(rows);self.assertFalse(out['original_positive_diversity_boundary_below_025_both_arms']);self.assertFalse(out['exclude_or_retune'])
        rows[1]['mean_boundary_fraction']=.01;rows[0]['minimum_call_mean_coordinate_std']=0;self.assertFalse(integrity_interpretation(rows)['original_positive_diversity_boundary_below_025_both_arms'])
        rows[0]['minimum_call_mean_coordinate_std']=float('nan')
        with self.assertRaises(ValueError):integrity_interpretation(rows)
        with self.assertRaises(ValueError):integrity_interpretation(rows[1:])
if __name__=='__main__':
    start=time.monotonic();r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(TargetedTests))
    save('ARTIFICIAL-INTERPRETATION-001.json',{'status':'PASS' if r.wasSuccessful() else 'FAIL','tests':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'elapsed_seconds':time.monotonic()-start,'source_sha256':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in ('analysis_design.py','test_interpretation.py','INPUTS.json')},'scientific_results_read':False,'models_or_simulators_called':False})
    raise SystemExit(0 if r.wasSuccessful() else 1)
