"""Fixed full-bootstrap artificial regression under unchanged control limit."""
import ast,base64,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT));from stage_ops import run,put,sha,ledger

def main():
    state=ledger();origin=json.loads((ROOT/'packing-repair/REVISION-START.json').read_text())['preparation_charged']
    if state['preparation_charged']-origin+30>600:raise ValueError('original source correction reservations')
    old=json.loads((ROOT/'control-v3/FREEZE-RUNTIME.json').read_text())
    mapping=dict(old['runtime_modules'])
    mapping.update(controller_startup='runtime-r4/controller_startup.py',dispatch_control='runtime-r4/dispatch_control_r4.py',
        dispatch_guards='runtime-r4/dispatch_guards_r4.py',test_startup='runtime-r4/test_startup.py')
    modules={name:base64.b64encode((ROOT/path).read_bytes()).decode() for name,path in mapping.items()}
    # Same duplicate source dictionaries retained by the real native bootstrap.
    payload=dict(host_modules=modules,control=dict(execution=dict(modules=modules)))
    data=(json.dumps(payload,sort_keys=True)+'\n').encode()
    from importlib.util import spec_from_file_location,module_from_spec
    spec=spec_from_file_location('unexecuted_native_worker',HERE/'runtime_worker_r4.py')
    # Import only its bootstrap builder through an AST-isolated exact function;
    # no native Windows IO/controller or real runtime entry is run by this test.
    tree=ast.parse((HERE/'runtime_worker_r4.py').read_bytes());fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='boot')
    isolated=ast.Module(body=[fn],type_ignores=[]);ns={};exec(compile(isolated,'<exact-bootstrap-builder>','exec'),ns)
    boot=ns['boot'](sha(data))
    boot=boot.replace("import dispatch_control;dispatch_control.main(d['control'])","import unittest;import dispatch_control;import test_startup;r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(test_startup));sys.exit(not r.wasSuccessful())")
    b,rc=run('R4STARTUPTEST001',['wsl.exe','-d','Thesis-Ubuntu','-u','chris','--','python3','-I','-S','-B','-c',boot],25,input=data)
    if rc:raise RuntimeError('focused startup regression failed; preserve')
    put('runtime-r4/ARTIFICIAL-STARTUP-001.json',dict(exact_bootstrap_builder_sha256=sha((HERE/'runtime_worker_r4.py').read_bytes()),
        source_bundle_bytes=len(data),original_large_source_layout_retained=True,controller_limit_bytes=512*1024**2,
        test_receipt='R4STARTUPTEST001',real_scheduler_invocations=0,real_dataset_or_runtime_inventory_access=0,
        sources=[dict(path=p.name,bytes=p.stat().st_size,sha256=sha(p.read_bytes())) for p in sorted(HERE.glob('*.py'))]))

if __name__=='__main__':main()
