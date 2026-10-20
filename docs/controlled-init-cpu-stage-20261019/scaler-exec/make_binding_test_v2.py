"""New segment-aware fixture version; prior passing source and receipt retained."""
from pathlib import Path
HERE=Path(__file__).resolve().parent
text=(HERE/'run_runtime_bind_test.py').read_text()
old="spec=dict(manifest_path=path,manifest_bytes=len(raw),manifest_sha256=hashlib.sha256(raw).hexdigest())"
new="""tail=folder+'/tail';tail_bytes=(json.dumps(dict(kind='summary',id='completion',data={}))+'\\\\n').encode()
 with open(tail,'xb') as f:f.write(tail_bytes)
 segments=[dict(path=path,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),dict(path=tail,bytes=len(tail_bytes),sha256=hashlib.sha256(tail_bytes).hexdigest())]
 spec=dict(segments=segments,manifest_sha256=hashlib.sha256(json.dumps(segments,sort_keys=True).encode()).hexdigest())"""
if old not in text:raise ValueError('exact prior fixture')
text=text.replace(old,new).replace('SCALEREXECRUNTIMEBIND001','SCALEREXECRUNTIMEBIND002').replace('ARTIFICIAL-RUNTIME-BIND.json','ARTIFICIAL-RUNTIME-BIND-002.json')
with (HERE/'run_runtime_bind_test_v2.py').open('x',encoding='utf8') as f:f.write(text)
print('new segment-aware binding fixture prepared')
