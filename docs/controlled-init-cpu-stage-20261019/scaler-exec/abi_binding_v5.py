"""Exact installed-source ABI supplement; no kernel-build equivalence claim.

The unowned Lustre header is bound byte-for-byte to the official upstream
revision named by this running client. Encoding headers retain exact RPM
ownership AND observed bytes. A successful nonzero ioctl remains mandatory.
"""
import platform,re,sys
import abi_inventory_v2 as base

CLIENT='2.15.50_237_gaa90d9a'
KERNEL='4.18.0-372.19.1.el8_6.x86_64'
HEADER='/usr/include/linux/lustre/lustre_user.h'
HEADER_SHA='afc7cef2a4030dba2708a8e68ef757d77ef6d0393a27f3af227cf898f8e8ccdb'
UPSTREAM='aa90d9a8c96a9683d033456666e00f5065c0aaeb'
ENCODING={
 '/usr/include/asm-generic/ioctl.h':'76396e5537d75285c3ca20e3b6a79b101eebfdc14d39c104ff7eab778672160e',
 '/usr/include/asm/ioctl.h':'9c6ca9e365296a6b66747cbebdcf76972b8cce7aab91e55bf4ab1f3581df9c2a'}
OWNER='kernel-headers 4.18.0-372.16.1.el8_6.0.1 x86_64'
EXPECTED=dict(zip(('_IOC_NRBITS','_IOC_TYPEBITS','_IOC_SIZEBITS','_IOC_DIRBITS','_IOC_NONE','_IOC_WRITE','_IOC_READ'),(8,8,14,2,0,1,2)))

def flat(text):
 return re.sub(r'/\*.*?\*/', '', text, flags=re.S)

def macro(text,name):
 values=re.findall(r'^[ \t]*#[ \t]*define[ \t]+'+re.escape(name)+r'[ \t]+([^\r\n]+)',flat(text),re.M)
 if len(values)!=1:raise ValueError('one exact object macro '+name)
 return values[0].strip()

def constants(text):
 result={}
 for name in EXPECTED:
  value=macro(text,name)
  if not re.fullmatch(r'(?:[0-9]+|0[xX][0-9a-fA-F]+)[uUlL]*',value):raise ValueError('literal encoding only')
  literal=re.sub('[uUlL]+$','',value)
  result[name]=int(literal,16 if literal.lower().startswith('0x') else 10)
 return result

def valid_definition(text):
 text=flat(text)
 structures=re.findall(r'struct\s+ioc_data_version\s*\{([^}]+)\}',text)
 if len(structures)!=1:return False
 body=re.sub(r'\s+','',structures[0])
 flags=re.findall(r'\bLL_DV_RD_FLUSH\s*=\s*([^,}\n]+)',text)
 try:ioctl=macro(text,'LL_IOC_DATA_VERSION')
 except ValueError:return False
 return bool(body=='__u64idv_version;__u32idv_layout_version;__u32idv_flags;'
  and len(flags)==1 and re.sub(r'\s+','',flags[0]) in ('1','0x1','(1<<0)')
  and re.fullmatch(r"_IOR\s*\(\s*'f'\s*,\s*218\s*,\s*struct\s+ioc_data_version\s*\)",ioctl))

def inspect(ops):
 result=base.inspect(ops)
 headers={item['path']:item for item in result['installed_headers']}
 selected=headers.get(HEADER)
 if selected is None:raise ValueError('exact source-bound installed Lustre header absent')
 record,text=base.ordinary(HEADER)
 if record['sha256']!=HEADER_SHA or selected['sha256']!=HEADER_SHA or not valid_definition(text):
  raise ValueError('installed header differs from authenticated official client revision')
 enc={item['path']:item for item in result['encoding_headers']}
 if set(enc)!=set(ENCODING):raise ValueError('exact encoding-header membership')
 texts={}
 for path,digest in ENCODING.items():
  record,text=base.ordinary(path);texts[path]=text
  if record['sha256']!=digest or enc[path]['sha256']!=digest or enc[path]['installed_package_record']!=OWNER:
   raise ValueError('fresh exact installed encoding source/package')
 values=constants(texts['/usr/include/asm-generic/ioctl.h'])
 arch=flat(texts['/usr/include/asm/ioctl.h'])
 good=(values==EXPECTED and platform.machine()=='x86_64' and sys.byteorder=='little'
  and re.fullmatch(r'\s*#[ \t]*include\s*<asm-generic/ioctl.h>\s*',arch)
  and result['client_version']==CLIENT and result['kernel_release']==KERNEL)
 if not good:raise ValueError('exact x86_64/client/kernel/encoding ABI supplement')
 selected['definitions_match']=True
 result.update(definitions_authenticated=True,selected_installed_header=HEADER,
  encoding_constants=values,encoding_matches_x86_64=True,
  supplemental_source_binding=dict(official_repository='https://github.com/lustre/lustre-release',
   commit=UPSTREAM,path='lustre/include/uapi/linux/lustre/lustre_user.h',sha256=HEADER_SHA,
   installed_RPM_owner_absence_retained=True,source_package_to_running_kernel_equivalence_attested=False),
  actual_kernel_ioctl_still_requires_in_operation_success=True)
 return result
