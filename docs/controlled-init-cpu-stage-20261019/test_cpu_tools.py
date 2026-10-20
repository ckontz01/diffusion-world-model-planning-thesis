"""Tiny source/fake normalization/ELF tests, no dataset/sklearn/native imports."""
import ast,hashlib,json,os,struct,unittest
from pathlib import Path
import numpy as np
from independent_scaler import moments,probes
from stage_ops import ROOT,put,sha
class NewTools(unittest.TestCase):
    def test_independent_moments_exact_and_constant(self):
        for dtype in ('<f4','<f8'):
            x=np.array([[1,7],[2,7]],dtype=dtype);m,v,s=moments(x)
            self.assertTrue(np.array_equal(m,[1.5,7.]));self.assertTrue(np.array_equal(v,[.25,0.]));self.assertTrue(np.array_equal(s,[.5,1.]))
            p=probes(m,s,dtype);self.assertEqual(p['input']['dtype'],dtype)
    def test_reacher_dtype_preserved(self):
        x=np.array([[1.+2**-30],[2.]],dtype='<f8');m,v,s=moments(x)
        self.assertNotEqual(m[0],moments(x.astype('<f4'))[0][0])
    def test_nonfinite_refuses(self):
        for bad in (float('nan'),float('inf')):
            with self.assertRaises(AssertionError):moments(np.array([[1.],[bad]],dtype='<f8'))
    def test_static_elf_no_execution(self):
        source=ast.parse((ROOT/'runtime_inventory.py').read_text());nodes=[n for n in source.body if isinstance(n,ast.FunctionDef) and n.name in ('elf_info','hfile')]
        ns=dict(os=os,stat=__import__('stat'),hashlib=hashlib,struct=struct);exec(compile(ast.Module(body=nodes,type_ignores=[]),'<static-functions>','exec'),ns)
        fixtures=ROOT/'artificial-fixtures';fixtures.mkdir(exist_ok=True);path=fixtures/'not-executable.bin'
        data=b'tiny artificial text, no native binary';path.write_bytes(data)
        self.assertIsNone(ns['elf_info'](str(path)));self.assertEqual(ns['hfile'](str(path))[1],sha(data))
    def test_source_gate_precedes_h5_import(self):
        t=(ROOT/'scaler_stage.py').read_text();self.assertLess(t.index('if failures:'),t.index('import numpy as np,h5py,sklearn'))
        for file in ('scaler_stage.py','runtime_inventory.py','independent_scaler.py'):ast.parse((ROOT/file).read_text())
if __name__=='__main__':
    r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(NewTools))
    put('ARTIFICIAL-CPU-TOOLS-001.json',{'tests':r.testsRun,'passed':r.wasSuccessful(),'failures':len(r.failures),'errors':len(r.errors),'scope':'new tiny artificial moments/source/opaque-file tests, no research/native data','sources':{n:sha((ROOT/n).read_bytes()) for n in ('scaler_stage.py','runtime_inventory.py','independent_scaler.py','test_cpu_tools.py')}})
    raise SystemExit(0 if r.wasSuccessful() else 1)
