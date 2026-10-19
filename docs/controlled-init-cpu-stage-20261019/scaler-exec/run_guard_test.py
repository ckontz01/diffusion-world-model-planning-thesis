"""Actual Linux FD/version guard regression on tiny artificial bytes only."""
import base64,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT));from stage_ops import run,put,sha
source=(HERE/'content_guard_v2.py').read_bytes()
code="""import sys,base64,types,hashlib,tempfile,json,time,os
m=types.ModuleType('guard');exec(compile(base64.b64decode(sys.stdin.buffer.read()),'<exact-guard>','exec'),m.__dict__)
with tempfile.TemporaryDirectory(prefix='cpu-scaler-artificial-') as folder:
 p=folder+'/fixture.bin';raw=b'artificial guard data not HDF5 or research'
 with open(p,'xb') as f:f.write(raw)
 ref=dict(path=p,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
 version=lambda fd:dict(data_version=1,layout_version=0,flush_flag=1)
 g=m.Guard('fixture',ref,version_reader=version)
 try:g.read_column('action',{});raise AssertionError('unverified read accepted')
 except ValueError:pass
 assert 'h5py' not in sys.modules
 proof=g.verify_once(time.monotonic()+2)
 assert proof['whole_file_read_passes']==1 and g.hash_bytes==len(raw)
 try:g.verify_once(time.monotonic()+2);raise AssertionError('second hash accepted')
 except ValueError:pass
 inherited=m.Guard('fixture',ref,fd=g.fd,verified=proof,version_reader=version)
 inherited.check()
 bad=dict(proof,whole_file_read_passes=True)
 try:m.Guard('fixture',ref,fd=g.fd,verified=bad,version_reader=version);raise AssertionError('boolean pass accepted')
 except ValueError:pass
 inherited.version_reader=lambda fd:dict(data_version=2,layout_version=0,flush_flag=1)
 try:inherited.check();raise AssertionError('changed version accepted')
 except ValueError:pass
 g.close()
 expired=m.Guard('fixture',ref,version_reader=version)
 try:expired.verify_once(time.monotonic()-1);raise AssertionError('expired pass accepted')
 except ValueError:pass
 assert expired.hash_started and not expired.hash_bytes
 try:expired.verify_once(time.monotonic()+2);raise AssertionError('failed-start retry accepted')
 except ValueError:pass
 expired.close()
 with open(p,'ab') as f:f.write(b'changed')
 try:m.Guard('fixture',ref,version_reader=version);raise AssertionError('wrong size accepted')
 except ValueError:pass
print(json.dumps(dict(tiny_Linux_FD_content_version_negative_cases=8,research_files_opened=0,HDF5_or_pixels_decoded=0)))
"""
if __name__=='__main__':
 b,rc=run('SCALEREXECGUARD001',['wsl.exe','-d','Thesis-Ubuntu','-u','chris','--','python3','-I','-S','-B','-c',code],20,input=base64.b64encode(source))
 if rc:raise RuntimeError('guard test failed, preserve')
 put('scaler-exec/ARTIFICIAL-GUARD.json',dict(result=json.loads(b),source_sha256=sha(source),actual_Lustre_ioctl_not_tested=True))
 print(b.decode())
