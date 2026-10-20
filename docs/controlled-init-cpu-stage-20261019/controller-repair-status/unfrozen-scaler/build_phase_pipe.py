"""Versioned incremental event pipe; old frozen transfer pipe unchanged."""
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
text=(ROOT/'control-v3/native_pipe.py').read_text()
old='b=self.proc.stdout.read(65536)'
if text.count(old)!=1:raise ValueError('exact original pipe source')
text=text.replace(old,'b=self.proc.stdout.read1(65536)')
with (HERE/'phase_pipe.py').open('x',encoding='utf8') as f:f.write(text)
print('incremental pipe constructed; no remote calls')
