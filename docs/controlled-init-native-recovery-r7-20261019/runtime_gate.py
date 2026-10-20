"""Original frozen runtime authentication; change only lossless evidence storage."""
import hashlib,importlib.util,sys
from pathlib import Path
from runtime_evidence import save
SOURCE='/lustreFS/data/superworld/ckontzias/thesis/manifests/controlled-init-native-r4-source-490c53ab99d9020e/runtime_gate.py'
SOURCE_SHA='896ee510b16ba5971088beb4492caf1e561881beb3d508aa061ddd02e674d02a'
_original=None
def original():
 global _original
 if _original is None:
  raw=Path(SOURCE).read_bytes()
  if hashlib.sha256(raw).hexdigest()!=SOURCE_SHA:raise ValueError('unchanged original frozen runtime authentication')
  spec=importlib.util.spec_from_loader('_fixed_original_runtime_r4',loader=None);module=importlib.util.module_from_spec(spec);module.__file__=SOURCE;sys.modules[spec.name]=module;exec(compile(raw,SOURCE,'exec'),module.__dict__);_original=module
 return _original
def verify(binding,own_sources,deadline,store,ordinal,phase):
 complete=original().verify(binding,own_sources,deadline)
 return save(complete,store,ordinal,phase)
