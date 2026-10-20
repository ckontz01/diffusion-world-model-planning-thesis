"""Focused C-declaration fixtures only; no installed headers/filesystem probe."""
import unittest
from abi_inventory_v3 import valid_definition

class ABI(unittest.TestCase):
    def header(self,flag):
        return "struct ioc_data_version {__u64 idv_version;__u32 idv_layout_version;__u32 idv_flags;};\n#define LL_IOC_DATA_VERSION _IOR('f',218,struct ioc_data_version)\nenum flags {LL_DV_RD_FLUSH="+flag+",};"
    def test_supported_literal_and_documented_one_bit_spelling(self):
        for flag in ('1','0x1','(1 << 0)'):
            self.assertTrue(valid_definition(self.header(flag)))
    def test_wrong_bit_wrong_ioctl_and_missing_field(self):
        for flag in ('0','2','(1 << 1)','(1 + 0)','arbitrary_function()'):
            self.assertFalse(valid_definition(self.header(flag)))
        self.assertFalse(valid_definition(self.header('1').replace('218','219')))
        self.assertFalse(valid_definition(self.header('1').replace('__u32 idv_flags;','')))

if __name__=='__main__':unittest.main(verbosity=2)
