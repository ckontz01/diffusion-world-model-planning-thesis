"""Read the exact three YAML paths named by the frozen evaluator, not dataset payloads."""
import base64,hashlib,json,shlex
from pathlib import Path
from bind_current import PROGRAM,P
from prepare_ops import ROOT,run,save
if __name__=='__main__':
    assert Path('D:/WSL/Thesis-Ubuntu/ext4.vhdx').is_file()
    paths=[P+'/src/hi-lewm/third_party/lewm/config/eval/'+t+'.yaml' for t in ('pusht','reacher','cube')]
    code=PROGRAM.replace("('.py','.txt','.tsv','/METADATA')","('.py','.txt','.tsv','.yaml','/METADATA')")
    boot='import base64;exec(compile(base64.b64decode('+repr(base64.b64encode(code.encode()).decode())+'),"<named-eval-config>","exec"))'
    args=['wsl.exe','-d','Thesis-Ubuntu','-u','chris','--','timeout','55s','ssh','-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ConnectionAttempts=1','prometheus','timeout 45s python3 -B -c '+shlex.quote(boot)]
    b,rc=run('EVALCONFIG001',args,60,input=json.dumps({'read':paths,'stat':paths,'volume':P}).encode());assert rc==0
    d=json.loads(b)
    for r in d['reads']:
        raw=base64.b64decode(r.pop('base64'));dest='named-evidence/'+r['sha256']+'.txt';save(dest,raw);r['saved']=dest
    d['source_program_sha256']=hashlib.sha256(code.encode()).hexdigest();save('CURRENT-EVAL-CONFIG.json',d)
    for r in d['reads']:print(r['path'],r['sha256'],'\n'+(ROOT/r['saved']).read_text())
    print(json.dumps({'errors':d['errors']}))
