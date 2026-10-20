"""Reuse published DIAG1 transport/control code with explicit scope substitutions."""
import ast,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
PKG=ROOT/'wm_diag2_time_v1';DOC=ROOT/'docs/world-model-diagnostic-diag2-time-v1-20261017'

def ident(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def put(p,raw):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(raw)

def main():
    records={}
    replacements=[('wm_diag1_saved_v1','wm_diag2_time_v1'),('world-model-diagnostic-diag1-saved','world-model-diagnostic-diag2-time'),('wm-diag1-saved','wm-diag2-time'),('WM-DIAG1','WM-DIAG2'),('00:30:00','00:20:00'),("'--time=30'","'--time=20'"),('1800','1200'),('.worker_v2','.worker'),('1000000000','500000000')]
    for name in ('common.py','local.py','transport.py','driver.py','stage.py','collect.py','publish.py','final_publish.py'):
        p=ROOT/'wm_diag1_saved_v1'/name;raw=p.read_bytes();text=raw.decode()
        for old,new in replacements:text=text.replace(old,new)
        ast.parse(text,feature_version=(3,11));put(PKG/name,text.encode());records[name]={'published_DIAG1_source':ident(raw),'new_source':ident(text.encode()),'substitutions':replacements}
    functions=[]
    for filename,names in (('worker_v2.py',('array','describe')),('numerics.py',('clock_summary',))):
        p=ROOT/'wm_diag1_saved_v1'/filename;text=p.read_text(encoding='utf8');tree=ast.parse(text)
        for node in tree.body:
            if isinstance(node,ast.FunctionDef) and node.name in names:functions.append(ast.get_source_segment(text,node))
        records['reader_'+filename]={'published_DIAG1_source':ident(p.read_bytes()),'verbatim_functions':names}
    reused='import ast,math\nfrom pathlib import Path\nimport numpy as np\nfrom .common import ordinary,identity\n\n'+'\n\n'.join(functions)+'\n'
    put(PKG/'reused.py',reused.encode());put(DOC/'REUSED-INFRASTRUCTURE.json',(json.dumps(records,sort_keys=True)+'\n').encode())
    print('Published DIAG1 control/reader infrastructure reused; new separate scope only')

if __name__=='__main__':main()
