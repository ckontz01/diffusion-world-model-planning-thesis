"""Versioned original runtime authentication plus exact diagnosed EGL code pin."""
import hashlib,importlib.util,sys
from pathlib import Path
from runtime_evidence import save
SOURCE=str(Path(__file__).resolve().parent/'runtime_policy_r8.py')
SOURCE_SHA='06e48ab20ed2105019889228dab23a4597c1054a09b367f1418d474dc171eff0'
_original=None
def original():
 global _original
 if _original is None:
  raw=Path(SOURCE).read_bytes()
  if hashlib.sha256(raw).hexdigest()!=SOURCE_SHA:raise ValueError('unchanged original frozen runtime authentication')
  spec=importlib.util.spec_from_loader('_fixed_runtime_policy_r8',loader=None);module=importlib.util.module_from_spec(spec);module.__file__=SOURCE;sys.modules[spec.name]=module;exec(compile(raw,SOURCE,'exec'),module.__dict__);_original=module
 return _original
def verify(binding,own_sources,deadline,store,ordinal,phase):
 complete=original().verify(binding,own_sources,deadline)
 return save(complete,store,ordinal,phase)
