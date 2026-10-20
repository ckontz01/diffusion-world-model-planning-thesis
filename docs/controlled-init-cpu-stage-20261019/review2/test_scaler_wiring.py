"""New focused actual-callsite tests, not a real fit or fresh-process claim."""
import ast,copy,hashlib,json,sys,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from test_review2 import synthetic_state
sys.path.insert(0,str(HERE.parent))
from stage_ops import put,sha

class Wiring(unittest.TestCase):
    def test_actual_new_producer_callsite_uses_complete_comparison(self):
        path=HERE/'hardened-v4-scaler_stage.py'
        tree=ast.parse(path.read_text())
        main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
        calls=[n for n in ast.walk(main) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='_accept_full_column']
        self.assertEqual(len(calls),1)
        fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='_accept_full_column')
        ns={'__file__':str(path),'hashlib':hashlib}
        exec(compile(ast.Module(body=[fn],type_ignores=[]),'<pure-comparison-callsite-only>','exec'),ns)
        state=synthetic_state()
        self.assertTrue(ns['_accept_full_column'](state,copy.deepcopy(state))['full_fit_state_comparison_called'])
        for key,value in [('n_samples_seen_',{'FAKE':999}),('n_features_in_',9),('dropped_nan_rows',0)]:
            other=copy.deepcopy(state);other[key]=value
            with self.assertRaises(ValueError):ns['_accept_full_column'](state,other)

    def test_child_is_fixed_not_request_supplied_and_counts_in_child_output(self):
        tree=ast.parse((HERE/'hardened-v4-scaler_stage.py').read_text())
        self.assertNotIn('independent_source_b64',ast.unparse(tree))
        self.assertIn('f9dfc9503ba6481a87f91d3efa97557facb849d35d14fd738f1df934d715f819',ast.unparse(tree))
        child=ast.parse((HERE/'independent_scaler_v2.py').read_text())
        keys={k.value for n in ast.walk(child) if isinstance(n,ast.Dict) for k in n.keys if isinstance(k,ast.Constant) and isinstance(k.value,str)}
        self.assertTrue({'n_samples_seen_','n_features_in_','dropped_nan_rows','input_dtype','input_shape','feature_order','with_mean','with_std','copy'}<=keys)

    def test_both_new_modules_refuse_before_any_data_or_package_import(self):
        for name in ('hardened-v4-scaler_stage.py','independent_scaler_v2.py'):
            tree=ast.parse((HERE/name).read_text())
            self.assertIsInstance(tree.body[1],ast.Raise)
            with self.assertRaises(PermissionError):exec(compile(tree,name,'exec'),{'__name__':'__main__'})
            self.assertFalse(any(isinstance(n,ast.Assert) for n in ast.walk(tree)))

if __name__=='__main__':
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Wiring))
    put('review2/ARTIFICIAL-SCALER-WIRING-001.json',dict(
        passed=result.wasSuccessful(),tests=result.testsRun,errors=len(result.errors),failures=len(result.failures),
        source_sha256={p.name:sha(p.read_bytes()) for p in HERE.glob('*.py')},
        actual_main_or_child_executed=False,actual_fresh_process_coefficients=False,
        real_runtime_or_scaler_attempts=0,research_column_values_read=0,
        remaining_production_bindings='identity/FD bridge/runtime authentication/owned process-tree accounting/explicit replacement disposition'))
    raise SystemExit(0 if result.wasSuccessful() else 1)
