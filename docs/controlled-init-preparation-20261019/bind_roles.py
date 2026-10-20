"""Complete only the three named identifier-manifest bindings refused by text size guard."""
import base64,hashlib,json,shlex
from pathlib import Path
from bind_current import PROGRAM,P
from prepare_ops import ROOT,run,save
if __name__=='__main__':
    assert Path('D:/WSL/Thesis-Ubuntu/ext4.vhdx').is_file()
    inp=json.loads((ROOT/'INPUTS.json').read_text());paths=[v['role']['partition_manifest']['path'] for v in inp['tasks'].values()]
    # Same explicit identifier-only files, no new directory traversal or research data access.
    code=PROGRAM.replace('s.st_size>500000','s.st_size>8000000').replace('4000000','24000000').replace('f.read(500001)','f.read(8000001)')
    boot='import base64;exec(compile(base64.b64decode('+repr(base64.b64encode(code.encode()).decode())+'),"<named-role-metadata>","exec"))'
    args=['wsl.exe','-d','Thesis-Ubuntu','-u','chris','--','timeout','55s','ssh','-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ConnectionAttempts=1','prometheus','timeout 45s python3 -B -c '+shlex.quote(boot)]
    b,rc=run('CURRENTROLE001',args,60,input=json.dumps({'read':paths,'stat':paths,'volume':P}).encode())
    assert rc==0,'preserved transport failure; no retry'
    d=json.loads(b)
    for r in d['reads']:
        raw=base64.b64decode(r.pop('base64'));dest='named-evidence/'+r['sha256']+'.txt';save(dest,raw);r['saved']=dest
    d['query_paths']=paths;d['source_program_sha256']=hashlib.sha256(code.encode()).hexdigest();save('CURRENT-ROLES.json',d)
    print(json.dumps({'files':[dict(path=r['path'],bytes=r['bytes'],sha256=r['sha256']) for r in d['reads']],'errors':d['errors']}))
