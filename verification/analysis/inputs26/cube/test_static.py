"""Dependency-free checks before sending any jobs."""
from pathlib import Path
import ast,sys,hashlib,collections
from check import ARMS,PILOT,layout,base_arm,LEVELS
sys.path.insert(0,str(Path(__file__).resolve().parent/'planner'))
from control import parse_arms
assert __debug__
for p in Path('.').rglob('*.py'):
    compile(p.read_bytes(),str(p),'exec')
for p in Path('.').glob('*.sh'):
    assert b'\r' not in p.read_bytes() and p.read_bytes().startswith(b'#!/bin/bash\n')
for n in ('a2','fits'):
    assert hashlib.sha256(Path(n,'train_residual_diffusion_pilot_20260816.py').read_bytes()).hexdigest()=='871ebc12c4af778031155f78b060e017c7060775d3f2e32bb49dc986925a52ad'
hits=collections.Counter()
for i in range(180):
    name,shard,seed,lo,hi=layout(i)
    assert name in ARMS and hi-lo==50 and 0<=lo<hi<=300
    assert parse_arms(name+':0.25')==[(name,.25)]
    assert shard==(lo//50)*3+seed-6101
    assert base_arm(name) in ('permuted','d_act','d_free')
    for j in range(lo,hi):hits[name,seed,j]+=1
assert set(hits.values())=={1} and len(hits)==9000 and len(set(ARMS))==10
assert len(LEVELS)==6 and len(set(LEVELS.values()))==3
assert len(set(sum(PILOT,())))==len(sum(PILOT,()))==13
assert set(ARMS).issubset(sum(PILOT,()))
for arms in PILOT:
    assert parse_arms(','.join(a+':0.25' for a in arms))==[(a,.25) for a in arms]
print("Verified all 180 slots and four pilot groups, syntax and frozen trainer digests.")
