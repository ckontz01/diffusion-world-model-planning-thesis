"""Read-only, hash-pinned v1 model-free estimator and native predicates."""
import hashlib,importlib.util
from pathlib import Path
EXPECTED='5c9f21995776e3d411f36d02caf0aae4c23077595cd936f862c96c99154a0404'
def load():
    root=Path(__file__).resolve().parent
    candidates=[root.parent/'contracts.py',root.parent/'controlled-init-preparation-20261019/contracts.py']
    paths=[p for p in candidates if p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==EXPECTED]
    if len(paths)!=1:raise ValueError('exact reviewed v1 contracts.py required; do not substitute')
    spec=importlib.util.spec_from_file_location('controlled_init_reviewed_contracts',paths[0])
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
original=load()
require=original.require
finite=original.finite
native_success=original.native_success
