"""Descriptive audit of first decisions. No additional inference or new simulation.

Both continuation arms plan from the same observation at the first decision.
The second observation can depend on the first action sequence and is excluded
from comparisons of predicted cost across policies.
"""
import json
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'


def check(d):
    assert d['arms'][1:3].tolist()==['diff9000','vp_refine']
    old=d['historical']
    y=d['success'].astype(int)
    steps=d['steps']
    early=(steps<=25).astype(int)
    assert np.all(y>=early)
    results={}
    for g,name in enumerate(d['goals'].tolist()):
        # Position 1 is continued diffusion and position 2 is diffusion then CEM.
        costs=d['best_min'][:,g,:,:,0]
        fst=d['first_min'][:,g,:,:,0]
        assert np.isfinite(costs).all() and (costs<=fst).all()
        assert np.all(fst[...,:3]==fst[...,:1])
        assert np.all(costs[...,0]==fst[...,0])
        b=costs[...,1]
        a=costs[...,2]
        same=d['chosen_hash'][:,g,:,1]==d['chosen_hash'][:,g,:,2]
        b25=early[:,g,:,1]
        a25=early[:,g,:,2]
        assert np.all(a25[same]==b25[same])
        assert np.all(a[same]==b[same])
        if same.any():
            np.testing.assert_array_equal(np.minimum(steps[:,g,:,1],25)[same],np.minimum(steps[:,g,:,2],25)[same])
        row=dict(first_decision=dict(more_lower=int((b<a).sum()),switch_lower=int((a<b).sum()),
                    same_cost=int((a==b).sum()),same_sequence=int(same.sum()),
                    lower_switch_cost_but_only_more_hits25=int(((a<b)&(b25>a25)).sum()),
                    lower_more_cost_but_only_switch_hits25=int(((a>b)&(b25<a25)).sum()),
                    tied_cost_only_one_hits25=int(((a==b)&(a25!=b25)).sum())),
                 by_arm={})
        for i,k in enumerate(d['arms'].tolist()):
            z=y[:,g,:,i]
            q=early[:,g,:,i]
            init=d['initial'][:,g]
            win=d['winner'][:,g,:,i,0]
            kept=win==0
            assert np.all(q<=z)
            if i<3:
                assert np.all(d['chosen_hash'][:,g,:,i][kept]==d['chosen_hash'][:,g,:,0][kept])
            row['by_arm'][k]=dict(retained_first_batch=int(kept.sum()),
                lower_than_initial_batch=int((costs[...,i]<fst[...,i]).sum()),
                successes_after_action_25=int((z-q).sum()),still_unsolved_at_25=int((q==0).sum()),
                successes_at_action_50=int(((z==1)&(steps[:,g,:,i]==50)).sum()),
                successes_at_action_1=int((steps[:,g,:,i]==1).sum()),
                successes_from_initial_matches=int((init*z).sum()),
                initial_matches=int(init.sum()),trials=int(z.size))
        row['control_replay']=dict(
            new_hits_only=int((y[:,g,:,0]>old[:,g,:,0,0]).sum()),
            archived_hits_only=int((y[:,g,:,0]<old[:,g,:,0,0]).sum()),
            different_action_count=int((steps[:,g,:,0]!=old[:,g,:,0,1]).sum()))
        results[name]=row
    return results


def main():
    import sys
    with np.load(DATA/'paired.npz',allow_pickle=False) as nd:
        out=check(dict(nd))
    file=DATA/'diagnostics.json'
    if '--build' in sys.argv:file.write_bytes((json.dumps(out,indent=2,sort_keys=True)+'\n').encode())
    assert out==json.loads(file.read_bytes())
    print('First-decision and control replay checks passed.')


if __name__=='__main__':
    main()
