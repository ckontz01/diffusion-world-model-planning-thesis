"""Separate focused continuation of Windows-only fixture failure.
Production POSIX O_NOFOLLOW is NOT weakened. No remote operation was attempted.
The artificial facade substitutes only that missing Windows constant for this
ordinary local fixture, and does NOT claim a native no-follow regression.
"""
import ast,hashlib,json,os,stat,struct,types,unittest
from stage_ops import ROOT,put,sha
class Portable(unittest.TestCase):
    def test_artificial_opaque_file_and_ELF_parser(self):
        tree=ast.parse((ROOT/'runtime_inventory.py').read_text());nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('elf_info','hfile')]
        facade=types.SimpleNamespace(**{k:getattr(os,k) for k in dir(os)});facade.O_NOFOLLOW=getattr(os,'O_NOFOLLOW',0)
        ns=dict(os=facade,stat=stat,hashlib=hashlib,struct=struct);exec(compile(ast.Module(body=nodes,type_ignores=[]),'<fake-local-file-functions>','exec'),ns)
        header=bytearray(64);header[:6]=b'\x7fELF\x02\x01';struct.pack_into('<Q',header,32,64);struct.pack_into('<HH',header,54,56,2)
        strings=b'\0lib-artificial.so\0$ORIGIN\0';str_offset=64+112+80
        ph=struct.pack('<IIQQQQQQ',1,0,0,0x1000,0,str_offset+len(strings),str_offset+len(strings),0)+struct.pack('<IIQQQQQQ',2,0,176,0x1000+176,0,80,80,0)
        dyn=b''.join(struct.pack('<qQ',t,v) for t,v in [(5,0x1000+str_offset),(10,len(strings)),(1,1),(29,19),(0,0)])
        raw=bytes(header)+ph+dyn+strings;path=ROOT/'artificial-fixtures/ELF-FAKE-NOT-EXECUTED.bin';path.write_bytes(raw)
        self.assertEqual(ns['elf_info'](str(path)),{'needed':['lib-artificial.so'],'paths':['$ORIGIN']})
        self.assertEqual(ns['hfile'](str(path))[1],sha(raw))
if __name__=='__main__':
    r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Portable))
    put('ARTIFICIAL-CPU-TOOLS-002.json',{'passed':r.wasSuccessful(),'tests':r.testsRun,'retained_prior':'ARTIFICIAL-CPU-TOOLS-001.json','prior_four_passing_tests_reused_not_rerun':True,'failure_disposition':'Windows fixture os.O_NOFOLLOW absent; production Linux source unchanged; separate fake facade only for artificial fixture','production_source_unchanged':sha((ROOT/'runtime_inventory.py').read_bytes()),'native_readiness':False})
    raise SystemExit(0 if r.wasSuccessful() else 1)
