"""Read only the named recovered source/metadata corpus; never import it."""
import ast, hashlib, json
from prepare_ops import OLD, ROOT
CAT = json.loads((OLD/'SUPPLEMENT-RECORD-CATALOG-001.json').read_text())
SNAP='/lustreFS/data/superworld/ckontzias/thesis/snapshots/gdp-cem-e11-1c52b60488373719/'
def raw(path):
    r=CAT[path]; b=(OLD/r['saved']).read_bytes()
    if len(b)!=r['bytes'] or hashlib.sha256(b).hexdigest()!=r['sha256']:raise ValueError('recovered identity mismatch: '+path)
    return b
def data(path):return json.loads(raw(path))
def named(suffix):
    found=[p for p in CAT if p.endswith(suffix)]
    if len(found)!=1:raise ValueError(('not an exact named record',suffix,len(found)))
    return found[0]
def constants(name):
    out={}
    for n in ast.parse(raw(SNAP+name)).body:
        if isinstance(n,ast.Assign):
            try:v=ast.literal_eval(n.value)
            except (ValueError,TypeError):continue
            for t in n.targets:
                if isinstance(t,ast.Name):out[t.id]=v
    return out
def identity(p):return {'path':p,'bytes':CAT[p]['bytes'],'sha256':CAT[p]['sha256']}
if __name__=='__main__':
    import sys
    if sys.argv[1].startswith('@current:'):
        record=next(r for r in json.loads((ROOT/'CURRENT-BINDING.json').read_text())['reads'] if r['path'].endswith(sys.argv[1].split(':',1)[1]));p=record['path'];content=(ROOT/record['saved']).read_bytes();assert hashlib.sha256(content).hexdigest()==record['sha256'];ident=record
    else:p=named(sys.argv[1]);content=raw(p);ident=identity(p)
    lines=content.decode().splitlines();a=int(sys.argv[2]);z=int(sys.argv[3])
    print(json.dumps(ident))
    if a==0:print([(n.name,n.lineno,n.end_lineno) for n in ast.walk(ast.parse(content)) if isinstance(n,(ast.ClassDef,ast.FunctionDef))])
    else:
        for i in range(a,min(z,len(lines))+1):print(str(i)+': '+lines[i-1])
