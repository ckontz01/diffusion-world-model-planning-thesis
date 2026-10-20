"""Corrected CPU-stage checker, NOT an edit of the preserved reviewed v2.
Delegates unchanged native numeric predicates/trace arithmetic to hash-pinned v2.
Public success/terminal invariants and canonical clock are stricter consumers;
saved flags are NEVER modified or repaired.
"""
import hashlib,importlib.util,math,sys
from pathlib import Path
V2=Path(__file__).resolve().parent.parent/'v2'
path=V2/'acceptance_v2.py'
assert hashlib.sha256(path.read_bytes()).hexdigest()=='7fe8a1ef0d271bf505eee57ce38b348d82f8c670566eec3d84e9a3f908c582a6'
sys.path.insert(0,str(V2))
spec=importlib.util.spec_from_file_location('_preserved_reviewed_acceptance_v2',path)
old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
require=old.require;digest=old.digest;native_success=old.native_success
TERMINATE_ON_SUCCESS={
 'pusht':{'source':'d8d0de35aaab5b846db4e79b0fbfd6b17375178cce40a25df5301c8030ca6d68','binding':'step returns eval_state success as terminated'},
 'reacher':{'source':'e5e2e82c0621efca7b4c3c194f422c946db59edb12db7735fbe8bdcf12e37e7c','binding':'qpos_match task returns termination0 on success; bridge ends current command/repeats'},
 'cube':{'source':'03524eb1c95155bbc2ec3d29e9836fccffe8eb9fce1be15b6f0e7062cc1bb5fd','binding':'frozen terminate_at_goal=True, success_timing=post; changed constructor blocks use'}
}
def initial_category(record,expected_digest):
    clock=record['simulation_time']
    require(type(clock) in (int,float) and math.isfinite(clock) and clock==0,'canonical initial clock must be finite numeric zero in EVERY lifecycle branch')
    return old.initial_category(record,expected_digest)
def validate_episode(task,goal,initial_state,initial,expected_digest,rows,reported_success):
    initial_category(initial,expected_digest) # before terminal OR nonterminal branch
    require(task in TERMINATE_ON_SUCCESS,'unbound task termination contract')
    require(type(rows) is list,'saved bounded row list')
    ended=False
    for row in rows:
        require(not ended,'later physical command after success/terminal is invalid; never repair flags')
        success=native_success(task,row['endpoint_state'],goal)
        require(type(row['terminated']) is bool and type(row['native_success']) is bool,'strict success/termination flags')
        require(row['native_success']==success and row['terminated']==success,'source-bound terminate-on-success must hold in BOTH directions')
        ended=success
    return old.validate_episode(task,goal,initial_state,initial,expected_digest,rows,reported_success)
def validate_pairs(records,grid):
    for row in records:initial_category(row['initial'],row['externally_authenticated_initial_sha256'])
    return old.validate_pairs(records,grid)
def execute(*args,**kwargs):raise PermissionError('CPU preparation/checker only; no native use or campaign authorized')
