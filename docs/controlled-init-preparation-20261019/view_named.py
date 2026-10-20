"""Print bounded, hash-checked source text only; no research imports."""
import ast,hashlib,json,subprocess,sys
from prepare_ops import OLD
cat=json.loads((OLD/'SUPPLEMENT-RECORD-CATALOG-001.json').read_text())
name=sys.argv[1];a=int(sys.argv[2]) if len(sys.argv)>2 else 1;b=int(sys.argv[3]) if len(sys.argv)>3 else a+180
if name=='@fresh':
    p=subprocess.run(['git','--git-dir='+str(OLD/'objects.git'),'show','f0cabb92d4b4214f3d423d9d19c77d3083d547da:cluster/prometheus/pusht_fresh_initialization.py'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=15);assert p.returncode==0,p.stderr;raw=p.stdout;path='f0:cluster/prometheus/pusht_fresh_initialization.py';assert hashlib.sha256(raw).hexdigest()=='798bb6749dd30b9c6a91ac7018422edbefd356f3bb6bc322bd8ca95987506a65'
elif name.startswith('@'):
    suffix={'@world':'/stable_worldmodel/world.py','@wrapper':'/stable_worldmodel/wrapper.py','@policy':'/stable_worldmodel/policy.py','@push':'/stable_worldmodel/envs/pusht/env.py','@reacher':'/stable_worldmodel/envs/dmcontrol/reacher.py','@custom':'/stable_worldmodel/envs/dmcontrol/custom_tasks/reacher.py','@dm':'/stable_worldmodel/envs/dmcontrol/dmcontrol.py','@cube':'/stable_worldmodel/envs/ogbench/cube_env.py','@dataset':'/stable_worldmodel/data/dataset.py'}[name]
    path=next(p for p in cat if p.endswith(suffix));r=cat[path];raw=(OLD/r['saved']).read_bytes();assert hashlib.sha256(raw).hexdigest()==r['sha256']
else:
    path=next(p for p in cat if '/snapshots/gdp-cem-e11-1c52b60488373719/' in p and p.endswith('/'+name));r=cat[path];raw=(OLD/r['saved']).read_bytes();assert hashlib.sha256(raw).hexdigest()==r['sha256']
lines=raw.decode('utf8').splitlines();print(path,'SHA256',hashlib.sha256(raw).hexdigest(),'lines',len(lines))
if a==0:
    print(json.dumps([(n.name,n.lineno,n.end_lineno) for n in ast.walk(ast.parse(raw)) if isinstance(n,(ast.FunctionDef,ast.ClassDef))]))
else:
    for i in range(a,min(b,len(lines))+1):print(str(i)+': '+lines[i-1])
