"""Read-only acceptance of an EXISTING Slurm memory/cpuset hierarchy.

Does not create/move/configure cgroups or grant privileges. Fixtures can supply
ordinary bounded text; production entry uses exact /proc and /sys paths only.
"""
import os,re,stat
from pathlib import Path
LIMIT=6*1024**3

def need(value,message):
    if not value:raise ValueError(message)

def cpus(value):
    result=set()
    for item in value.strip().split(','):
        if not item:continue
        bounds=item.split('-')
        need(len(bounds)<=2 and all(x.isdigit() for x in bounds),'typed CPU list')
        first=int(bounds[0]);last=int(bounds[-1]);need(0<=first<=last<65536,'finite CPU range')
        result.update(range(first,last+1))
    return sorted(result)

def relative(path):
    need(path.startswith('/') and not any(x in ('.','..') for x in path.split('/')),'ordinary cgroup membership path')
    return path.lstrip('/')

def resolve(mount,mount_root,membership):
    root=mount_root.rstrip('/') or '/';member=membership.rstrip('/') or '/'
    need(root=='/' or member==root or member.startswith(root+'/'),'membership inside mounted controller root')
    suffix=member[len(root):] if root!='/' else member
    return Path(mount)/relative(suffix if suffix.startswith('/') else '/'+suffix)

def bounded(path):
    with open(path,'rb') as f:raw=f.read(65537)
    need(len(raw)<=65536,'bounded cgroup/proc text')
    return raw.decode('ascii').strip()

def number(text):
    if text=='max':return None
    need(text.isdigit(),'numeric existing memory limit');return int(text)

def inspect(job_id,read=bounded):
    need(type(job_id) is str and job_id.isdigit(),'exact owned scheduler job ID')
    membership=read('/proc/self/cgroup');mountinfo=read('/proc/self/mountinfo')
    entries=[]
    for line in membership.splitlines():
        parts=line.split(':',2);need(len(parts)==3,'cgroup membership grammar');entries.append(parts)
    mounts=[]
    for line in mountinfo.splitlines():
        left,sep,right=line.partition(' - ')
        if not sep:continue
        a=left.split();b=right.split()
        if len(a)>=6 and len(b)>=3 and b[0] in ('cgroup','cgroup2'):
            mounts.append(dict(kind=b[0],root=a[3],mount=a[4],controllers=set(b[2].split(','))))
    records=[];memory_path=None;cpu_path=None;cpu_ids=None;version=None
    for entry in entries:
        controllers=set(entry[1].split(',')) if entry[1] else set()
        if entry[0]=='0' and not controllers:
            candidates=[m for m in mounts if m['kind']=='cgroup2']
            need(len(candidates)==1,'one actual mounted v2 controller')
            m=candidates[0];p=resolve(m['mount'],m['root'],entry[2]);version=2
            memory_path=p;cpu_path=p
            records.append(dict(membership=entry[2],mount=m['mount'],mount_root=m['root']))
        elif 'memory' in controllers:
            candidates=[m for m in mounts if m['kind']=='cgroup' and 'memory' in m['controllers']]
            need(len(candidates)==1,'one actual mounted v1 memory controller')
            m=candidates[0];memory_path=resolve(m['mount'],m['root'],entry[2]);version=1
            records.append(dict(membership=entry[2],mount=m['mount'],mount_root=m['root']))
        elif 'cpuset' in controllers:
            candidates=[m for m in mounts if m['kind']=='cgroup' and 'cpuset' in m['controllers']]
            need(len(candidates)==1,'one actual mounted v1 cpuset controller')
            m=candidates[0];cpu_path=resolve(m['mount'],m['root'],entry[2])
    need(memory_path is not None and version in (1,2),'existing memory enforcement required; no configuration change')
    # A leaf can be unlimited while its OWN job ancestor supplies the limit.
    # Never accept merely a shared node-wide ancestor or an unrelated job.
    parts=memory_path.parts;owned=[i for i,name in enumerate(parts) if re.fullmatch(r'job[_-]'+re.escape(job_id),name)]
    need(bool(owned),'memory controller includes exact dispatched Slurm job, not env-only claim')
    job_root=Path(*parts[:owned[-1]+1]);current=memory_path;limits=[]
    while True:
        name='memory.max' if version==2 else 'memory.limit_in_bytes'
        value=number(read(current/name));limits.append(dict(path=str(current/name),bytes=value))
        if current==job_root:break
        need(current!=current.parent,'finite job ancestry');current=current.parent
    hierarchy=[]
    if version==1:
        for item in limits:
            parent=Path(item['path']).parent
            value=read(parent/'memory.use_hierarchy')
            need(value=='1','v1 hierarchical memory accounting evidence required at job and descendants')
            hierarchy.append(dict(path=str(parent/'memory.use_hierarchy'),value=value))
    job_limit=limits[-1]['bytes']
    need(job_limit is not None and 0<job_limit<=LIMIT,'COMMON JOB ancestor memory hard limit <=6GiB; leaf-only limits do not suffice')
    need(cpu_path is not None,'common job CPU controller')
    parts=cpu_path.parts;owned=[i for i,name in enumerate(parts) if re.fullmatch(r'job[_-]'+re.escape(job_id),name)]
    need(bool(owned),'exact same job CPU controller')
    cpu_root=Path(*parts[:owned[-1]+1])
    cpu_ids=cpus(read(cpu_root/('cpuset.cpus.effective' if version==2 else 'cpuset.cpus')))
    need(cpu_ids is not None and len(cpu_ids)==4,'existing job cpuset must confine entire graph to SAME four logical CPUs')
    need(set(os.sched_getaffinity(0))<=set(cpu_ids),'actual process affinity inside allocated cpuset')
    return dict(schema='existing-Slurm-cgroup-resource-binding-v1',job_id=job_id,version=version,
        hierarchy_evidence=hierarchy,job_root=str(job_root),common_CPU_root=str(cpu_root),membership=records,effective_memory_hard_bytes=job_limit,limits=limits,
        SAME_four_CPU_ids=cpu_ids,actual_affinity=sorted(os.sched_getaffinity(0)),
        metric='Linux memory-cgroup charged memory, not RLIMIT_AS virtual reservations or cross-platform RAM',
        existing_controllers_only=True,configuration_or_membership_changed=False,
        child_forks_inherit_collective_limit=True)

def peak(binding,read=bounded):
    root=Path(binding['job_root']);v=binding['version']
    result=dict(job_root=str(root),version=v)
    for key,name in (('current','memory.current' if v==2 else 'memory.usage_in_bytes'),
                     ('peak','memory.peak' if v==2 else 'memory.max_usage_in_bytes')):
        try:result[key+'_bytes']=int(read(root/name))
        except FileNotFoundError:result[key+'_bytes']=None
    result['scope']='job cgroup at this observation, not final scheduler accounting'
    if v==2:
        for key,name in (('swap_limit','memory.swap.max'),('swap_current','memory.swap.current')):
            try:result[key]=number(read(root/name))
            except FileNotFoundError:result[key]='unavailable'
        try:result['events']={line.split()[0]:int(line.split()[1]) for line in read(root/'memory.events').splitlines()}
        except FileNotFoundError:result['events']='unavailable'
    else:
        for key,name in (('RAM_plus_swap_limit','memory.memsw.limit_in_bytes'),('RAM_plus_swap_current','memory.memsw.usage_in_bytes'),('memory_failures','memory.failcnt')):
            try:result[key]=int(read(root/name))
            except FileNotFoundError:result[key]='unavailable'
    return result

def no_OOM(before,after):
    if before['version']!=after['version']:raise ValueError('memory event scope changed')
    if before['version']==2:
        if not isinstance(before.get('events'),dict) or not isinstance(after.get('events'),dict):raise ValueError('actual OOM event evidence unavailable')
        for record in (before,after):
            for key in ('oom','oom_kill'):
                need(type(record['events'].get(key)) is int and record['events'][key]>=0,'mandatory actual v2 OOM counter missing or invalid')
        need(('oom_group_kill' in before['events'])==('oom_group_kill' in after['events']),'optional v2 group counter availability changed')
        for key in ('oom','oom_kill')+ (('oom_group_kill',) if 'oom_group_kill' in before['events'] else ()):
            need(type(after['events'][key]) is int and type(before['events'][key]) is int,'typed OOM counters')
            if after['events'][key]!=before['events'][key]:raise ValueError('job memory/OOM event; preserve/prohibit progression')
    elif type(before.get('memory_failures')) is not int or after.get('memory_failures')!=before['memory_failures']:
        raise ValueError('job memory-limit event/unavailable evidence; prohibit progression')
