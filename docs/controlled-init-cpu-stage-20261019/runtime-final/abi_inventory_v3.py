"""Accept the documented C one-bit spelling, not generic expression evaluation.
Old source and its frozen receipts remain unchanged. No scientific saved flags
or dataset bytes are modified; this parses ONLY installed C declarations.
"""
import re
import abi_inventory_v2 as base

def valid_definition(text):
    flat=re.sub(r'/\*.*?\*/','',text,flags=re.S)
    structure=re.search(r'struct\s+ioc_data_version\s*\{([^}]+)\}',flat)
    ioctl=re.search(r'#define\s+LL_IOC_DATA_VERSION\s+([^\n]+)',flat)
    flag=re.search(r'LL_DV_RD_FLUSH\s*=\s*([^,}\n]+)',flat)
    fields=re.findall(r'(__u64|__u32)\s+(idv_\w+)\s*;',structure.group(1)) if structure else []
    spelling=re.sub(r'\s+','',flag.group(1)) if flag else ''
    return bool(fields==[('__u64','idv_version'),('__u32','idv_layout_version'),('__u32','idv_flags')]
        and ioctl and re.fullmatch(r"_IOR\s*\(\s*'f'\s*,\s*218\s*,\s*struct\s+ioc_data_version\s*\)\s*",ioctl.group(1))
        and spelling in ('1','0x1','(1<<0)'))

def inspect(ops):
    result=base.inspect(ops)
    for item in result['installed_headers']:
        record,text=base.ordinary(item['path'])
        if record['sha256']!=item['sha256']:raise ValueError('installed header changed between authenticated parses')
        item['definitions_match']=valid_definition(text)
    accepted=[item for item in result['installed_headers'] if item['definitions_match'] and item['installed_package_record']]
    result['selected_installed_header']=accepted[0]['path'] if accepted else None
    result['definitions_authenticated']=bool(accepted and result['encoding_matches_x86_64'] and all(x['installed_package_record'] for x in result['encoding_headers']))
    result['literal_one_bit_expression_whitelist']=True
    return result
