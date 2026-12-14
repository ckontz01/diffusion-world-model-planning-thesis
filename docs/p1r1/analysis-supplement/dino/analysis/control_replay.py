"""Audit technical D300 replays without changing the original estimates.

Run with --build in the complete local directory. Default mode uses only the
reduced files and checks comparison counts including first-decision hashes.
"""
from pathlib import Path
import hashlib, json, csv, sys
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
REP=ROOT/'replay'
DATA=ROOT/'data'
AUX=[0,1,100,199,300,399]
GOALS=('F','M16')
SHAPE=(400,2,3)
OBS=['current','target','initial_noise','state','samples']
CARDS=['NVIDIA RTX 6000 Ada Generation','NVIDIA RTX A5000']
SCRIPT='4b11579e23765ac3138342abaf0e0b560a92a429534e9afefa8199ec3aab6c4e'
PLAN='65c7ffedc2f4fd784ff92c29db0a2a2094ccc93d02f2166f59fff556faa64834'


def read(p):
    return json.loads(p.read_bytes())


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def build():
    from anchors import start_rows, identity
    ref=start_rows()
    for line in (REP/'meta'/'files.sha256').read_text(encoding='utf-8').splitlines():
        digest,name=line.split('  ',1)
        assert sha(REP/name)==digest,name
    assert sha(REP/'code'/'evaluate.py')==sha(ROOT/'code'/'evaluate.py')
    assert sha(REP/'code'/'PROTOCOL.md')==sha(ROOT/'code'/'PROTOCOL.md')
    assert len(read(REP/'meta'/'archived-settings.json'))==48
    with (REP/'meta'/'allocations.psv').open(encoding='utf-8',newline='') as f:
        ledger={r['JobIDRaw']:r for r in csv.DictReader(f,delimiter='|') if '.' not in r['JobIDRaw']}
    assert len(ledger)==15
    proof=read(DATA/'audit.json')
    arrays={key:np.full(SHAPE,-1,dtype=np.int16) for key in ['outcome','length','ada_index','main_index']}
    arrays.update({key:np.zeros(SHAPE,dtype='S64') for key in ['ada_bank','ada_score','ada_selected']})
    arrays.update({key:np.zeros(SHAPE,bool) for key in ['same_pixels','same_goal']})
    obs=np.zeros((2,len(AUX),2,3,len(OBS)),dtype='S64')
    covered=set()
    entries=[]
    for hw,kind in enumerate(['ada','a5000']):
        for slot in range(12 if hw==0 else 3):
            loc=REP/kind/str(slot)
            d=read(loc/'complete.json')
            job=d['job']
            assert job not in covered
            covered.add(job)
            line=ledger[job]
            assert line['State']=='COMPLETED' and line['ExitCode']=='0:0'
            assert line['JobName']=='dino-replay' and int(line['JobID'].split('_')[1])==slot
            assert line['AllocCPUS']=='4' and line['ReqMem']=='24Gn' and 'gres/gpu=1,' in line['AllocTRES']
            assert line['NodeList']==d['host'].split('.')[0] and int(line['ElapsedRaw'])+2>=d['seconds']
            assert line['Partition']==('a6000' if hw==0 else 'defq')
            assert d['script']==SCRIPT and d['slot']==slot and d['gpu']==CARDS[hw] and d['mode']==kind
            seed=6101+slot%3
            assert d['seed']==seed and d['config']['velocity_checkpoint_sha256']==proof['training_blocks_sha256'][str(seed)]
            assert d['torch']==proof['torch'] and d['python']==proof['python']
            indices=list(range(slot//3*100,slot//3*100+100)) if hw==0 else AUX
            assert d['indices']==indices and d['executed']==len(indices)*2
            assert len(list(loc.glob('unit-*.json')))==len(indices)
            entries.append(dict(mode=kind,slot=slot,seconds=int(line['ElapsedRaw']),device=d['gpu'],
                                start=line['Start'],end=line['End'],peak_allocated_B=d['peak_allocated'],
                                peak_reserved_B=d['peak_reserved'],episodes=d['executed']))
            for i in indices:
                u=read(loc/f'unit-{i:03d}.json')
                for k in ('script','job','mode','gpu','seed'):assert u[k]==d[k]
                assert u['index']==i and sorted(e['cell'] for e in u['episodes'])==list(GOALS)
                main_slot=(i//5)*3+(seed-6101)
                old=read(ROOT/'raw'/'main'/str(main_slot)/f'unit-{i:03d}.json')
                for e in u['episodes']:
                    assert e['arm']=='vp_k300' and e['seed']==seed and e['eval_index']==i
                    g=GOALS.index(e['cell'])
                    b=seed-6101
                    pt=(i,g,b)
                    assert identity(e,g,ref)==pt
                    match=next(v for v in old['episodes'] if v['arm']=='vp_k300' and v['cell']==e['cell'])
                    for k in ('initial_predicate','seeds','episode_id','start_step','initialization_max_abs_error',
                              'candidates_per_decision','outline','world_model','reference_file','goal_step','goal_source'):
                        assert e.get(k)==match.get(k)
                    assert e['candidates_per_decision']==300 and e['wm_cost_calls']==len(e['audit'])==e['decisions']
                    assert all(len(q['rounds'])==1 and q['winner']==0 for q in e['audit'])
                    first=e['audit'][0]
                    q=first['rounds'][0]
                    base=match['audit'][0]['rounds'][0]
                    assert e['extra']['samples']==q['candidates']
                    if i in AUX:
                        obs[hw,AUX.index(i),g,b]=[e['extra'][k] for k in OBS]
                    if hw==0:
                        assert arrays['outcome'][pt]==-1
                        arrays['outcome'][pt]=int(e['success'])
                        arrays['length'][pt]=e['actions']
                        arrays['ada_index'][pt]=q['index']
                        arrays['main_index'][pt]=base['index']
                        arrays['ada_bank'][pt]=q['candidates']
                        arrays['ada_score'][pt]=q['scores']
                        arrays['ada_selected'][pt]=first['executed']
                        arrays['same_pixels'][pt]=q['pixels']==base['pixels']
                        arrays['same_goal'][pt]=q['goal']==base['goal']
                    else:
                        for k in ('audit','actions','success','reason','decision_costs','boundary_fraction_max','diversity_min'):
                            assert e.get(k)==match.get(k),(pt,k)
    assert covered==set(ledger)
    arrays['observations']=obs
    arrays['sample']=np.array(AUX)
    arrays['allocations']=np.array(json.dumps(entries,sort_keys=True))
    np.savez_compressed(DATA/'control_replay.npz',**arrays)


def summary():
    with np.load(DATA/'control_replay.npz',allow_pickle=False) as data:rep=dict(data)
    with np.load(DATA/'paired.npz',allow_pickle=False) as data:d=dict(data)
    assert sha(REP/'code'/'replay.py')==SCRIPT and sha(REP/'code'/'REPLAY.md')==PLAN
    assert sha(REP/'code'/'evaluate.py')==d['script'].item()
    assert rep['sample'].tolist()==AUX
    assert rep['outcome'].shape==rep['length'].shape==SHAPE
    assert np.isin(rep['outcome'],[0,1]).all() and (rep['length'][rep['outcome']==0]==50).all()
    assert np.all((rep['length']>=1)&(rep['length']<=50))
    for k in ('ada_index','main_index'):
        assert np.all((rep[k]>=0)&(rep[k]<300))
    for k in ('ada_bank','ada_score','ada_selected','observations'):
        assert (np.char.str_len(rep[k])==64).all()
    tasks=json.loads(rep['allocations'].item())
    obs=rep['observations']
    assert obs.shape==(2,6,2,3,5)
    np.testing.assert_array_equal(obs[0,...,4],rep['ada_bank'][AUX])
    np.testing.assert_array_equal(obs[1,...,4],d['bank_hash'][AUX,:,:,0])
    comparisons={}
    for g,goal in enumerate(GOALS):
        def dif(a,b):
            return int((a[:,g]!=b[:,g]).sum())
        def cnt(a):
            return int(a[:,g].sum())
        comparisons[goal]=dict(trials=1200,ada_replay_hits=cnt(rep['outcome']),
            historical_ada_hits=cnt(d['historical'][:,:,:,0,0]),main_hits=cnt(d['success'][...,0]),
            flags_different_from_historical=dif(rep['outcome'],d['historical'][...,0,0]),
            length_different_from_historical=dif(rep['length'],d['historical'][...,0,1]),
            flags_different_from_main=dif(rep['outcome'],d['success'][...,0]),
            length_different_from_main=dif(rep['length'],d['steps'][...,0]),
            different_start_frames=1200-cnt(rep['same_pixels']),different_goals=1200-cnt(rep['same_goal']),
            different_first_banks=dif(rep['ada_bank'],d['bank_hash'][...,0]),
            different_first_scores=dif(rep['ada_score'],d['score_hash'][...,0]),
            different_choices=dif(rep['ada_selected'],d['chosen_hash'][...,0]),
            different_first_indices=dif(rep['ada_index'],rep['main_index']))
    totals={}
    for j,key in enumerate(['ada','a5000']):
        sel=[x for x in tasks if x['mode']==key]
        assert [x['slot'] for x in sel]==list(range([12,3][j]))
        assert all(x['device']==CARDS[j] and x['episodes']==[200,12][j] for x in sel)
        sec=sum(x['seconds'] for x in sel)
        totals[key]=dict(device=CARDS[j],allocations=len(sel),elapsed_s=sec,gpu_hours=sec/3600,
                         episodes=sum(x['episodes'] for x in sel),peak_allocated_GiB=max(x['peak_allocated_B'] for x in sel)/2**30,
                         first_utc=min(x['start'] for x in sel),last_utc=max(x['end'] for x in sel))
    changed={k:int((obs[0,...,j]!=obs[1,...,j]).sum()) for j,k in enumerate(OBS)}
    hours=sum(x['seconds'] for x in tasks)/3600
    return dict(control_replay_analysis='post-run diagnostic only',comparisons=comparisons,
                checks_on_a5000=36,check_indices=AUX,changed_digests_by_stage=changed,
                diagnostic_allocations=totals,extra_gpu_hours=hours,
                dino_total_including_replay_gpu_hours=read(DATA/'compute.json')['all_gpu_hours']+hours)


if __name__=='__main__':
    if '--build' in sys.argv:build()
    value=summary()
    file=DATA/'control_replay.json'
    if '--build' in sys.argv:file.write_bytes((json.dumps(value,indent=2,sort_keys=True)+'\n').encode())
    assert value==read(file)
    print(json.dumps(value,sort_keys=True,indent=2))
