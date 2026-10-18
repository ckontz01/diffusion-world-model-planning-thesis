"""Independent preparation-only process ledger. Not an execution supervisor."""
import datetime,hashlib,json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OLD=Path('C:/Users/Chris/thesis-recovery/all-ref-audit-20261018')
sys.path.insert(0,'C:/Users/Chris/thesis-recovery/world-model-diagnostic-preparation-20261004')
from wm_diag0.windows_limits import limits
PYTHON='python'
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(name,value):
    p=ROOT/name;p.parent.mkdir(parents=True,exist_ok=True)
    b=value if isinstance(value,bytes) else (json.dumps(value,sort_keys=True,ensure_ascii=False)+'\n').encode()
    with p.open('xb') as f:f.write(b)
def usage():
    # Existing dependency junctions are references, not copied preparation data.
    import stat
    total=0;pending=[ROOT]
    while pending:
        with os.scandir(pending.pop()) as entries:
            for e in entries:
                s=e.stat(follow_symlinks=False)
                if stat.S_ISLNK(s.st_mode) or getattr(s,'st_file_attributes',0)&0x400:continue
                if stat.S_ISDIR(s.st_mode):pending.append(Path(e.path))
                elif stat.S_ISREG(s.st_mode):total+=s.st_size
    return total
def run(label,args,timeout=60,input=None):
    receipts=ROOT/'operations';receipts.mkdir(exist_ok=True)
    if (receipts/(label+'.json')).exists() or (receipts/(label+'.started')).exists():raise FileExistsError('exclusive preparation label')
    # Conservative overhead allowance covers bootstrap, shell/source display and runner startup.
    # Nested child/parent measurements are both retained/charged conservatively, never refunded.
    measured=600+sum(json.loads(p.read_text()).get('elapsed_seconds',0) for p in receipts.glob('*.json'))
    if measured+timeout>3600:raise TimeoutError('independent preparation envelope; no old funding')
    if usage()>800000000:raise ValueError('reserve all-copy publication/backup space')
    save('operations/'+label+'.started',{'argv':args,'started':utc(),'limit_seconds':timeout,'research_execution_authorized':False})
    start=time.monotonic()
    try:
        p=subprocess.run(args,input=input,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',OMP_NUM_THREADS='4',OPENBLAS_NUM_THREADS='4',MKL_NUM_THREADS='4',GIT_LFS_SKIP_SMUDGE='1',GIT_TERMINAL_PROMPT='0'))
        save('operations/'+label+'.stdout',p.stdout)
        save('operations/'+label+'.json',{'argv':args,'returncode':p.returncode,'elapsed_seconds':time.monotonic()-start,'ended':utc(),'stdout_bytes':len(p.stdout),'stdout_sha256':hashlib.sha256(p.stdout).hexdigest(),'stderr':p.stderr.decode('utf8',errors='replace')[-12000:]})
        return p.stdout,p.returncode
    except Exception as e:
        save('operations/'+label+'.json',{'argv':args,'error':repr(e),'elapsed_seconds':time.monotonic()-start});raise
if __name__=='__main__':
    limits();label=sys.argv[1];timeout=int(sys.argv[2]);args=sys.argv[3:]
    if args and args[0]=='--':args=args[1:]
    out,rc=run(label,args,timeout);sys.stdout.buffer.write(out);sys.exit(rc)
