"""Check the new paired experiment and rebuild all intervals from trial records."""
import json, hashlib, subprocess, sys
from pathlib import Path
from tempfile import TemporaryDirectory
import pandas as pd
import numpy as np
root=Path(__file__).resolve().parent
src=root/'data'/'factor26'
def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def load(path): return json.loads(path.read_bytes())
def cohort(old, new):
    # Recreate the index order, frame offsets and partitions from parent IDs.
    source=root/'factor26/cohort/selection'
    audit=load(src/'audit.json')
    mirror=load(source/'audit.json')
    assert {k for k in mirror if audit[k]!=mirror[k]}=={'run_mode'}
    record=load(src/'selection.json')
    assert record['source']==audit['cube_confirm_sha256']==digest(source/'cube-confirm.tsv')
    assert record['eligible']==digest(src/'eligible.tsv')
    assert record['plan_sha256']==digest(root/'factor26/PLAN.md')
    assert digest(src/'tiers.tsv')==audit['tiers_sha256']==digest(source/'tiers.tsv')
    parents=pd.read_csv(source/'cube-confirm.tsv',sep='\t')
    eligible=pd.read_csv(src/'eligible.tsv',sep='\t')
    tiers=pd.read_csv(src/'tiers.tsv',sep='\t')
    assert len(parents)==record['total']==640 and parents.episode_id.is_unique
    assert len(eligible)==record['selected']==300 and record['unmet']==366
    assert tiers.tier.value_counts().to_dict()==audit['capacity']=={'P2':551,'P3':89}
    assert tiers.episode_id.tolist()==parents.episode_id.tolist()
    distances=root.parent/'audit/cube_distances.csv'
    assert digest(distances)=='67f8c0464a5a43a51712d2a235a7b79d756b0afece067a7826ae8d4f40887d5f'
    dist=pd.read_csv(distances,float_precision='round_trip')
    dist=dist.rename(columns={'index':'eval_index','episode':'episode_id','step':'start_step'})
    ids=['eval_index','episode_id','start_step']
    pd.testing.assert_frame_equal(dist[ids],parents[ids])
    assert np.isfinite(dist.distance_m).all() and (dist.distance_m>=0).all()
    unmet=dist[dist.distance_m>0.04]
    assert len(unmet)==record['unmet']
    pd.testing.assert_frame_equal(unmet[ids].head(300).reset_index(drop=True),eligible[ids])
    assert eligible.eval_index.is_monotonic_increasing
    assert set(eligible.episode_id)==set(new.episode)
    pd.testing.assert_frame_equal(
        parents[parents.eval_index.isin(eligible.eval_index)].reset_index(drop=True),eligible)
    assert not set(parents.episode_id)&set(old.episode)
    assert not set(parents.episode_id)&set(load(root/'factor26/cohort/sage_episode_ids.json'))
    prior=old.sort_values('index').drop_duplicates('index')
    assert prior.t0.tolist()==load(root/'factor26/past_resets.json')
    assert prior.t0.sum()==record['old_check']==148
    def sha(*keys):return hashlib.sha256(('\0'.join(map(str,keys))).encode()).hexdigest()
    order=[sha('vt-factor-order-v1',20261226,'cube',e) for e in parents.episode_id]
    assert order==sorted(order)
    for i,r in enumerate(parents.itertuples()):
        e=r.episode_id
        fraction=int(sha('ogbench/cube_single_expert',20260728,e)[:16],16)/2**64
        assert .7<=fraction<.9 and tiers.tier.iloc[i]==('P2' if fraction<.8 else 'P3')
        assert r.eval_index==tiers.eval_index.iloc[i]==30000+i
        assert r.start_step==int(sha('vt-factor-step-v1',20261226,'cube',e),16)%176
        assert r.dataset_goal_step==r.start_step+24 and r.declared_goal_offset==25
        assert r.source_global_row==201*e+r.start_step and r.goal_global_row==r.source_global_row+24

def trials(new):
    # A tuned setting can point to a fixed trial. Only actual trials consume a job slot.
    jobs=pd.read_csv(src/'jobs.csv')
    actual=new[new.reused_from.isna()]
    assert len(jobs)==198 and jobs.slot.is_unique and jobs.job.is_unique
    assert len(actual)==jobs.trials.sum()==9900 and jobs.trials.eq(50).all()
    assert (actual.decisions==1+(actual.actions>25).astype(int)).all()
    summary=actual.groupby(['slot','arm','seed','weight']).size().rename('trials').reset_index()
    expected=jobs.rename(columns={'label':'arm'})[summary.columns]
    pd.testing.assert_frame_equal(summary,expected.sort_values('slot').reset_index(drop=True))
    assert new.reused_from.value_counts().to_dict()=={'p_act':900,'d_free':900}
    def arm(label):
        return new[new.arm==label].sort_values(['index','seed']).reset_index(drop=True)
    for ref in ('p_act','d_free'):
        reused=arm(ref+'_opt')
        assert reused.reused_from.eq(ref).all()
        pd.testing.assert_frame_equal(reused.drop(columns=['arm','reused_from']),
                                      arm(ref).drop(columns=['arm','reused_from']))
    # Distinct executions trained to the same action-free specification.
    a,b=arm('d_free'),arm('free')
    assert (a.slot!=b.slot).all()
    assert (a.plan_sha256==b.plan_sha256).sum()==896
    for field in ('success50','success25','actions'):
        assert a[field].equals(b[field])

def direct_check(new):
    # Reconstruct the paired primary test by indexing parent contrasts directly.
    y=new.pivot(index=['index','seed'],columns='arm',values='success50')
    assert (y.d_act.sum(),y.d_free.sum(),y.p_act.sum(),y.p_free.sum())==(718,714,723,476)
    d=y.d_act-y.d_free
    p=y.p_act-y.p_free
    assert (int(p.sum()),int(d.sum()))==(247,4)
    contrasts=pd.DataFrame({'interaction':p-d,'denoiser':d}).groupby(level='index').sum().to_numpy()
    rng=np.random.Generator(np.random.PCG64(20261226))
    boot=np.empty((50000,2),dtype=float)
    for start in range(0,len(boot),500):
        ids=rng.integers(300,size=(500,300),dtype=np.int64)
        boot[start:start+500]=contrasts[ids].sum(axis=1)/9
    for column,alphas,report,fields in (
        (0,[2.5,97.5],'primary',['difference_pp','lower95_pp','upper95_pp']),
        (1,[5,95],'equivalence',['difference_pp','lower90_pp','upper90_pp'])):
        expected=pd.read_csv(src/'analysis'/(report+'.csv'))[fields].iloc[0].to_numpy()
        np.testing.assert_allclose([contrasts[:,column].sum()/9,*np.percentile(boot[:,column],alphas)],
                                   expected,rtol=0.0,atol=1e-8)

def main():
    if not __debug__: raise RuntimeError('Run without -O')
    snapshots=list((root/'factor26/stage_log').glob('*.sha256'))
    assert len(snapshots)==8
    for snapshot in snapshots:
        for line in snapshot.read_text().splitlines():
            sha,name=line.split('  ',1)
            assert digest(root/'factor26'/name)==sha,name
    ver=load(src/'verification.json')
    assert ver['plan_sha256']==digest(root/'factor26'/'PLAN.md')
    for f,h in ver['sha256'].items(): assert digest(src/f)==h,f
    new=pd.read_csv(src/'trials.csv')
    old=pd.read_csv(root/'data/pooled.csv')
    old=old[old.task=='cube']
    assert len(new)==11700 and new.episode.nunique()==300
    assert not set(new.episode)&set(old.episode)
    assert new.groupby('tier').episode.nunique().to_dict()=={'P2':250,'P3':50}
    assert (new.t0==0).all()
    assert new.reused_from.isna().sum()==ver['trials']
    cohort(old,new)
    trials(new)
    direct_check(new)
    pair=new.groupby(['index','seed'])
    assert len(pair)==900
    for field in ('episode','start','tier','cube_bank_sha256','opening_sha256','opening_cost_sha256'):
        assert pair[field].nunique().eq(1).all()
    dev=pd.read_csv(src/'dev.csv')
    assert len(dev)==1650 and len(set(dev.episode))==50
    assert not set(dev.episode)&set(new.episode)
    inherited=pd.read_csv(root/'data/dev.csv')
    inherited=inherited[(inherited.task=='cube') & (inherited.arm=='plain')]
    assert len(inherited)==50 and inherited.seed.eq(6101).all()
    fields=['index','episode','start','success50','t0']
    def controls(df):return df[fields].astype('int64').sort_values('index').reset_index(drop=True)
    pd.testing.assert_frame_equal(controls(dev[dev.arm=='plain']),controls(inherited))
    assert dev.groupby('index')[['episode','start','t0']].nunique().eq(1).all().all()
    assert not dev.duplicated(['index','arm','lambda']).any()
    assert dev.groupby(['arm','lambda']).size().eq(50).all()
    lock=load(src/'choice.json')
    assert lock['dev_sha256']==digest(src/'dev.csv')
    for a in ('d_act','d_free','p_act','p_free'):
        tested=dev[dev.arm.isin(['plain',a])]
        assert tested.groupby('index').size().eq(9).all()
        counts=tested.groupby('lambda').success50.sum().to_dict()
        assert counts=={float(k):v for k,v in lock['counts'][a].items()}
        assert max(sorted(counts),key=counts.get)==lock['weights'][a]
        assert new.loc[new.arm.eq(a+'_opt'),'weight'].eq(lock['weights'][a]).all()
    training=load(src/'validation.json')
    assert len(training)==12
    for label,model in training.items():
        name=label.rsplit('_',1)[0]
        assert model['checkpoint_sha256']==ver['models'][label]
        assert model['trainer_sha256']==digest(root/'factor26/fits/train.py')
        assert model['parameter_count']==2032320
        design=model['training_design']
        assert design['action_input']==('recorded' if name.endswith('_act') else 'zeros')
        assert design['change_input']==('corrupted' if name.startswith('d_') else 'zeros')
        assert design['contrastive_weight']==design['condition_dropout']==design['condition_present']==0
        assert design['target']=='standardized_clean_change' and design['sigmas']==[.25,1.,4.]
    for seed in range(6101,6104):
        cells=[v for k,v in training.items() if k.endswith(str(seed))]
        assert len(cells)==4 and all(v['step']==100000 and not v['smoke'] for v in cells)
        for k in ('initial_state_sha256','draw_sha256','model_config','split_sha256','stats_sha256','parameter_count'):
            assert all(v[k]==cells[0][k] for v in cells),k
    with TemporaryDirectory() as tmp:
        temp=Path(tmp)
        subprocess.run([sys.executable,'-B',str(root/'factor26/stats/analyze.py'),str(src/'trials.csv'),str(temp),'--eligible',str(src/'eligible.tsv'),'--tiers',str(src/'tiers.tsv')],check=True,stdout=subprocess.DEVNULL)
        previous=load(src/'analysis/audit.json')
        current=load(temp/'audit.json')
        assert set(previous)==set(current)
        for key in previous.keys()-{'numpy_version','pandas_version'}:
            assert previous[key]==current[key],key
        for f in ('primary','replication','equivalence','rates','paired','contrasts'):
            pd.testing.assert_frame_equal(pd.read_csv(temp/(f+'.csv')),pd.read_csv(src/'analysis'/(f+'.csv')),check_dtype=False,rtol=0.0,atol=1.e-8)
    print('Recomputed Cube factorial, equivalence, sensitivity and replication intervals.')
if __name__=='__main__':main()
