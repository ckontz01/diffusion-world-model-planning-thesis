import ast,math
from pathlib import Path
import numpy as np
from .common import ordinary,identity

def array(path,want,header):
    p=ordinary(Path(path));before=p.stat()
    if want['bytes']>50000000 or identity(p)!=want:raise ValueError('required numeric input identity '+str(p))
    with p.open('rb') as f:
        if f.read(6)!=b'\x93NUMPY':raise ValueError('numeric NPY only')
        version=tuple(f.read(2));width=2 if version==(1,0) else 4 if version==(2,0) else 0
        if not width:raise ValueError('supported numeric format only')
        n=int.from_bytes(f.read(width),'little')
        if n>4096:raise ValueError('bounded non-executable numeric header')
        h=ast.literal_eval(f.read(n).decode('latin1'));dtype=np.dtype(h['descr'])
        if h['fortran_order'] or dtype.hasobject or dtype.str!=header['dtype'] or list(h['shape'])!=header['shape'] or math.prod(h['shape'])*dtype.itemsize+f.tell()!=want['bytes']:raise ValueError('scientific NPY schema cannot be reconciled')
    a=np.load(p,allow_pickle=False,max_header_size=4096)
    if not np.isfinite(a).all() or a.dtype.str!=header['dtype'] or list(a.shape)!=header['shape']:raise ValueError('finite accepted numeric schema')
    after=p.stat()
    if (before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns)!=(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns):raise ValueError('accepted numeric input changed during load')
    a.flags.writeable=False;return a

def describe(values):
    values=[float(v) for v in values if v is not None]
    if not values:return {'n':0,'mean':None,'median':None,'min':None,'max':None}
    if not np.isfinite(values).all():raise ValueError('finite descriptive population')
    return {'n':len(values),'mean':float(np.mean(values)),'median':float(np.median(values)),'min':min(values),'max':max(values)}

def clock_summary(record,prefix=False):
    elapsed=record['actions'] if prefix else record['elapsed'];events=record['events'];maximum=25 if prefix else 50
    if type(elapsed) is not int or not 0<=elapsed<=maximum or len(events)!=elapsed+1:raise ValueError('saved actual action-clock schema')
    for index,event in enumerate(events):
        if event['clock']!=index or any(type(event[k]) is not bool for k in ('success','terminated','truncated')):raise ValueError('saved clock/flag typing')
        if index<elapsed and any(event[k] for k in ('success','terminated','truncated')):raise ValueError('saved post-stop event')
    last=events[-1];success=last['success'];first=next((i for i,e in enumerate(events) if e['success']),None)
    result={'actions':elapsed,'success':success,'success_clock':first,'initial_success':events[0]['success'],'terminated':last['terminated'],'truncated':last['truncated']}
    if prefix:
        if record['sampling']!=[5,10,15,20,25] or type(record['absorbed_after_stop']) is not bool:raise ValueError('saved prefix sampling/absorption')
        stopped=any(last[k] for k in ('success','terminated','truncated'))
        if record['absorbed_after_stop']!=stopped or elapsed<25 and not stopped:raise ValueError('actual prefix stop/absorption consistency')
        result.update(absorbed_after_stop=record['absorbed_after_stop'],absorbed_sampling_positions=[t for t in record['sampling'] if t>elapsed] if stopped else [],
            terminal_feature_post_stop_absorbed=bool(stopped and elapsed<25),stopped_exactly_at_horizon=bool(stopped and elapsed==25))
    else:
        reason='success' if success else 'truncated' if last['truncated'] else 'terminal_failure' if last['terminated'] else 'budget_failure'
        if record['reason']!=reason or record['tail_replans']!=int(elapsed>25) or record['replay_steps']!=20:raise ValueError('saved full-budget branch/tail record')
        active=elapsed>=25 and not any(events[25][k] for k in ('success','terminated','truncated'))
        if elapsed>25 and not active:raise ValueError('tail requires active actual state at25')
        result.update(reason=reason,active_at25=active,phase='prefix_success' if success and first<=25 else 'tail_success' if success else 'failure')
    return result
