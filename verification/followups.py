"""Rebuild the follow-up tables and add the scripted condition to the summary."""
import argparse
import csv
import hashlib
from pathlib import Path
import subprocess
import sys
import os

ROOT = Path(__file__).resolve().parent
BASE = ROOT / 'followups'


def check_sources():
    seen = set()
    for line in (BASE/'SHA256SUMS.txt').read_text(encoding="utf-8").splitlines():
        checksum, name = line.split('  ', 1)
        path = (BASE/name).resolve()
        if path in seen or not path.is_relative_to(BASE):
            raise ValueError(f'Unexpected file {name}')
        seen.add(path)
        if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
            raise ValueError(f'Changed follow-up file {name}')
    if not seen:
        raise ValueError('Empty manifest')
    print(f'Checked {len(seen)} follow-up files.',flush=True)


def scripted(folder):
    def records(name):
        with (folder/(name+'.csv')).open(encoding="utf-8",newline='') as stream:
            return [x for x in csv.DictReader(stream)
                    if (x['experiment'],x['goals'],x['subset'])==('controller','P24','eligible')]
    r={x['arm']:x for x in records('rates')}
    c={x['contrast']:x for x in records('contrasts')}
    def fields(key):
        x=c[key]
        assert float(x['confidence'])==95 and int(x['starts'])==300
        return ['$' + format(float(x['pp']),'+.2f') + '$',
                '$[' + format(float(x['low']),'.2f') + ',' + format(float(x['high']),'.2f') + ']$']
    counts=[r[a]['successes'] for a in ('plain','p_free','p_act','d_free','d_act')]
    return (['Scripted Cube',*counts,*fields('reduction')],
            ['Scripted Cube',*fields('commands_without_copy'),*fields('commands_with_copy')])


def check_cube_compute():
    from collections import Counter
    folder = BASE/'cube-comparisons'
    with (folder/'compute.csv').open(encoding='utf-8', newline='') as f:
        ledger = list(csv.DictReader(f))
    with (folder/'trials.csv').open(encoding='utf-8', newline='') as f:
        counts = Counter((r['arm'],r['seed']) for r in csv.DictReader(f))
    assert {int(r['shard']) for r in ledger} == set(range(54)) and len(ledger)==54
    assert sum(int(r['gpu_seconds']) for r in ledger)==26560
    assert len(counts)==9
    for key, n in counts.items():
        rows = [r for r in ledger if (r['arm'],r['seed'])==key]
        assert len({r['verifier_sha256'] for r in rows})==1
        assert sum(int(r['trials']) for r in rows)==n==300
        assert sorted((int(r['start_offset']),int(r['stop_exclusive'])) for r in rows)==[
            (i,i+50) for i in range(0,n,50)]
    print('Checked 2,700 Cube evaluations against 54 GPU jobs.')


def run(output):
    check_cube_compute()
    output=output.resolve()
    python=sys.executable
    def execute(directory, script, *args):
        subprocess.run([python,'-B','-X','utf8',str(BASE/directory/script),*args],
                       cwd=ROOT,check=True,env=dict(os.environ,OPENBLAS_NUM_THREADS='2'))
    execute('goal-state','verify.py','--out',output/'goal-state')
    execute('diagnostics','diagnostics.py','.', '--output',output/'diagnostics')
    for name in ('analyze.py','pusht.py'):
        execute('cube-comparisons',name,'--out',output/'cube-comparisons')
    for directory in ('cube-comparisons','diagnostics'):
        for p in (BASE/directory/'tables').glob('*.csv'):
            actual=(output/directory/p.name).read_text(encoding='utf-8')
            if actual!=p.read_text(encoding='utf-8'):
                raise ValueError(f'Rebuilt results differ in {directory}/{p.name}')
    # Keep the original table files for the historical analyses.
    for stem,row in zip(('factor','gains'),scripted(output/'goal-state')):
        lines=(output/(stem+'plus10.tex')).read_text(encoding='utf-8').splitlines()
        assert len(lines)==5 and lines[0].startswith('Cube &')
        lines.insert(1,' & '.join(row)+r' \\')
        (output/(stem+'-all.tex')).write_bytes(('\n'.join(lines)+'\n').encode())
    subprocess.run([python,'-B','-X','utf8','overview.py','--tables',str(output)],cwd=ROOT,check=True)
    print('Reproduced the follow-up estimates, six goal rows and the summary chart.')


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--out',type=Path,default=ROOT/'generated')
    parsed=args.parse_args()
    if not __debug__:
        raise RuntimeError('Use Python without optimization.')
    check_sources()
    run(parsed.out)
