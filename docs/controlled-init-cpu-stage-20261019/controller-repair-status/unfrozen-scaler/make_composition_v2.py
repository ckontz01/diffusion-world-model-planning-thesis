"""Retain original regression source; new two-permission fixture version."""
from pathlib import Path
HERE=Path(__file__).resolve().parent
text=(HERE/'run_composition_test.py').read_text()
text=text.replace("'scaler_roles':base64.b64encode", "'runtime_bind':base64.b64encode(b'FIXTURE=True\\n').decode(),\n 'scaler_roles':base64.b64encode")
text=text.replace("d=json.loads(b)\n value=", "d=json.loads(b)\n assert d['phase']=='PRECHECK'\n s.sendall((json.dumps(dict(event='RUNTIME_PRECHECK_COMPLETE',role=role))+'\\\\n').encode())\n b=bytearray()\n while not b.endswith(b'\\\\n'):\n  c=s.recv(4096)\n  if not c:raise EOFError('fixture no actual phase')\n  b.extend(c)\n d=json.loads(b)\n assert d['phase']=='SCALER002'\n value=")
text=text.replace("spec=dict(exact_columns=", "runtime_binding={},spec=dict(exact_columns=")
text=text.replace('SCALEREXECCOMPOSE001','SCALEREXECCOMPOSE002').replace('ARTIFICIAL-COMPOSITION.json','ARTIFICIAL-COMPOSITION-002.json')
with (HERE/'run_composition_test_v2.py').open('x',encoding='utf8') as f:f.write(text)
print('new fixture protocol version prepared')
