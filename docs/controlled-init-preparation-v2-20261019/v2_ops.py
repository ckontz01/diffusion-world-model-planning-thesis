"""Continuation of the SAME preparation allowance; no new execution authority."""
import datetime,hashlib,json,os,stat,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
V1=ROOT.parent
AUDIT=Path('C:/Users/Chris/thesis-recovery/all-ref-audit-20261018')
PYTHON='python'
REVIEWED='71972dbad238885386f085707e69b1479c843ff8'
sys.path.insert(0,'C:/Users/Chris/thesis-recovery/world-model-diagnostic-preparation-20261004')
from wm_diag0.windows_limits import limits
def sha(b):return hashlib.sha256(b).hexdigest()
def put(name,value):
    p=ROOT/name;p.parent.mkdir(parents=True,exist_ok=True)
    b=value if isinstance(value,bytes) else (json.dumps(value,sort_keys=True,ensure_ascii=False)+'\n').encode()
    with p.open('xb') as f:f.write(b)
def ledger():
    old=list((V1/'operations').glob('*.json'));new=list((ROOT/'operations').glob('*.json'))
    used=900+sum(json.loads(p.read_text()).get('elapsed_seconds',0) for p in old+new)
    # 600 prior overhead +180 prior retained bookkeeping +120 NEW v2 shell/startup
    # allowance charged inside the original 3600, never a new grant or refund.
    return {'original_limit_seconds':3600,'conservative_charged_seconds':used,'remaining_seconds':3600-used,'prior_operation_count':len(old),'v2_operation_count':len(new),'fixed_once_allowances_seconds':900,'v1_all_copy_reservation_retained_bytes':150694922,'v2_all_copy_reservation_bytes':200000000,'combined_preparation_copy_reservation_bytes':350694922,'copy_limit_bytes':1000000000}
def run(label,args,timeout=30,input=None,env=None):
    d=ROOT/'operations';d.mkdir(exist_ok=True)
    if (d/(label+'.started')).exists() or (d/(label+'.json')).exists():raise FileExistsError('exclusive operation, never retry a label')
    state=ledger()
    if state['remaining_seconds']<timeout:raise TimeoutError('original remaining preparation allowance insufficient')
    put('operations/'+label+'.started',{'argv':args,'timeout_seconds':timeout,'started':datetime.datetime.now(datetime.timezone.utc).isoformat(),'reviewed_source':REVIEWED,'execution_authorized':False})
    before=time.monotonic()
    try:
        p=subprocess.run(args,input=input,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',OMP_NUM_THREADS='4',OPENBLAS_NUM_THREADS='4',MKL_NUM_THREADS='4',GIT_LFS_SKIP_SMUDGE='1',GIT_TERMINAL_PROMPT='0',**(env or {})))
        put('operations/'+label+'.stdout',p.stdout);put('operations/'+label+'.json',{'argv':args,'returncode':p.returncode,'elapsed_seconds':time.monotonic()-before,'stdout_sha256':sha(p.stdout),'stderr':p.stderr.decode('utf8',errors='replace')[-12000:]})
        return p.stdout,p.returncode
    except Exception as e:
        put('operations/'+label+'.json',{'argv':args,'error':repr(e),'elapsed_seconds':time.monotonic()-before});raise
def bootstrap():
    assert not list((ROOT/'operations').glob('*.started'))
    old=list((V1/'operations').glob('*.json'));opened=[p.name for p in (V1/'operations').glob('*.started') if not p.with_suffix('.json').exists()];assert not opened
    state=ledger();assert state['remaining_seconds']>=1000 and state['combined_preparation_copy_reservation_bytes']<1000000000
    put('ALLOWANCE-START.json',dict(state,reviewed_commit=REVIEWED,old_unclosed_started=opened,old_receipt_commitment=sha(b''.join(p.name.encode()+b'\0'+p.read_bytes() for p in sorted(old))),execution_authorized=False,whole_column_reads_authorized=False,source_initial_shell_read_error='one malformed quoted read-only shell command before bootstrap; no output/change; covered by v2 shell allowance'))
    print(json.dumps(state))
if __name__=='__main__':
    limits()
    if sys.argv[1:]==['bootstrap']:bootstrap()
    else:
        label=sys.argv[1];timeout=int(sys.argv[2]);args=sys.argv[3:];args=args[1:] if args and args[0]=='--' else args
        b,rc=run(label,args,timeout);sys.stdout.buffer.write(b);sys.exit(rc)
