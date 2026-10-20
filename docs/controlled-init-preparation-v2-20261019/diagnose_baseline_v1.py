"""Read-only comparison of exact reviewed/local preparation metadata only."""
import hashlib,json,subprocess
from v2_ops import ROOT,V1,REVIEWED,put,sha
PREFIX='docs/controlled-init-preparation-20261019/'
def diff(a,b,path=''):
    if type(a)!=type(b):return [path+': type differs']
    if isinstance(a,dict):
        out=[]
        for k in sorted(a.keys()|b.keys()):
            if k not in a or k not in b:out.append(path+'/'+k+': key absent on one side')
            else:out.extend(diff(a[k],b[k],path+'/'+k))
        return out
    if isinstance(a,list):
        if len(a)!=len(b):return [path+': length differs']
        out=[]
        for i,(x,y) in enumerate(zip(a,b)):out.extend(diff(x,y,path+'/'+str(i)))
        return out
    return [] if a==b else [path+': value differs']
out=[]
for name in ('contracts.py','analysis_design.py','GRID.json','INPUTS.json','PROTOCOL.md','INITIALIZATION-AND-ENDPOINTS.md','RESOURCE-ARITHMETIC.json','READINESS.md'):
    p=subprocess.run(['git','--git-dir='+str(V1/'publication.git'),'show',REVIEWED+':'+PREFIX+name],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=20);assert p.returncode==0
    a=p.stdout;b=(V1/name).read_bytes();entry={'name':name,'reviewed_bytes':len(a),'local_bytes':len(b),'reviewed_sha256':sha(a),'local_sha256':sha(b),'raw_equal':a==b}
    if name.endswith('.json'):
        x=json.loads(a);y=json.loads(b);entry['semantic_diff_paths']=diff(x,y);entry['semantic_equal']=x==y
    out.append(entry)
put('BASELINE-DISPOSITION-001.json',{'failed_operation':'operations/V2SPEC001.json','scope':'local v2 preparation audit only; no native work/publication/source changes','files':out})
print(json.dumps(out))
