"""Hash-checked read of named previously recovered source only. Never import it."""
import ast,json,sys
from v2_ops import AUDIT,V1,ROOT,sha
cat=json.loads((AUDIT/'SUPPLEMENT-RECORD-CATALOG-001.json').read_text())
def record(suffix):
    if suffix.startswith('@impl:'):
        r=next(r for r in json.loads((ROOT/'IMPLEMENTATION-SOURCES.json').read_text())['files'] if r['path'].endswith(suffix.split(':',1)[1]));b=(ROOT/r['saved']).read_bytes()
    elif suffix.startswith('@new:'):
        r=next(r for r in json.loads((ROOT/'CONTROLLER-SOURCES.json').read_text())['files'] if r['path'].endswith(suffix.split(':',1)[1]));b=(ROOT/r['saved']).read_bytes()
    elif suffix.startswith('@current:'):
        r=next(r for r in json.loads((V1/'CURRENT-BINDING.json').read_text())['reads'] if r['path'].endswith(suffix.split(':',1)[1]));b=(V1/r['saved']).read_bytes()
    else:
        found=[(p,r) for p,r in cat.items() if p.endswith(suffix)]
        if len(found)!=1:raise ValueError(('exact named source required',suffix,len(found)))
        p,r=found[0];r=dict(r,path=p);b=(AUDIT/r['saved']).read_bytes()
    assert len(b)==r['bytes'] and sha(b)==r['sha256'];return r,b
if __name__=='__main__':
    r,b=record(sys.argv[1]);a=int(sys.argv[2]);z=int(sys.argv[3]);print(json.dumps({k:r[k] for k in ('path','bytes','sha256')}));lines=b.decode().splitlines()
    if a==0:print([(n.name,n.lineno,n.end_lineno) for n in ast.walk(ast.parse(b)) if isinstance(n,(ast.FunctionDef,ast.ClassDef))])
    elif a==-1:
        terms=sys.argv[4:]
        for ix,line in enumerate(lines,1):
            if any(t in line for t in terms):print(str(ix)+': '+line)
    else:
        for ix in range(a,min(z,len(lines))+1):print(str(ix)+': '+lines[ix-1])
