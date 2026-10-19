"""Focused artificial declarations only; zero actual runtime/data reads."""
import importlib.util,sys,types,unittest
from pathlib import Path
sys.modules['abi_inventory_v2']=types.ModuleType('abi_inventory_v2')
spec=importlib.util.spec_from_file_location('binding',Path(__file__).with_name('abi_binding_v5.py'))
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
TEXT='''struct ioc_data_version { __u64 idv_version; __u32 idv_layout_version; __u32 idv_flags; };
enum flags { LL_DV_RD_FLUSH = (1 << 0), };
# define LL_IOC_DATA_VERSION _IOR('f', 218, struct ioc_data_version)
'''
class Focused(unittest.TestCase):
 def test_spacing_and_literal_constants(self):
  text='\n'.join('#\t define\t'+k+'\t'+str(v)+'U /* observed C syntax */' for k,v in b.EXPECTED.items())
  self.assertEqual(b.constants(text),b.EXPECTED)
 def test_ambiguous_or_expression_constants_refused(self):
  text='\n'.join('# define '+k+' '+str(v) for k,v in b.EXPECTED.items())
  for extra in ('\n#define _IOC_READ 2',):
   with self.assertRaises(ValueError):b.constants(text+extra)
  with self.assertRaises(ValueError):b.constants(text.replace('_IOC_READ 2','_IOC_READ (1<<1)'))
 def test_exact_structure_ioctl_and_flag(self):
  self.assertTrue(b.valid_definition(TEXT))
  for text in (TEXT.replace('218','219'),TEXT.replace('(1 << 0)','(1 << 1)'),
    TEXT.replace('__u32 idv_flags;','__u32 idv_flags; __u32 extra;'),TEXT+TEXT):
   self.assertFalse(b.valid_definition(text))
 def test_source_and_encoding_pins_are_separate(self):
  self.assertEqual(len(b.HEADER_SHA),64);self.assertEqual(len(b.ENCODING),2)
  self.assertEqual(b.UPSTREAM[:7],b.CLIENT.rsplit('g',1)[1])
if __name__=='__main__':unittest.main(verbosity=2)
