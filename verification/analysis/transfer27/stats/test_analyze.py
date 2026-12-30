"""Independent small-sample checks. Run python -B stats/test_analyze.py."""
import itertools
from pathlib import Path
import tempfile
import unittest

import numpy as np
import analyze as a


class AnalysisTest(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(116)
        self.n = 11
        self.b = 2013
        self.data = {}
        for study, goals in [("replay", a.PUSH), ("anygoal",a.AG), ("p3",a.PUSH)]:
            x = {}
            for goal in goals:
                actions = rng.integers(1,71,(self.n,3,5))
                x[goal] = np.stack([actions <= 25, actions <= 50], axis=2).astype(int)
            self.data[study] = x

    def test_intervals(self):
        rows, seeds = a.analyze(self.data, self.b)
        self.assertEqual(len(seeds), len(rows)*3)
        primary = [(r["study"],r["goal"]) for r in rows if r["leading"]]
        self.assertEqual(primary, [("replay","M16"), ("anygoal","mean")])
        # Do not call resample() or effects(). Compare direct indexed trial means.
        gen = np.random.Generator(np.random.PCG64(20261227))
        draw = [gen.integers(self.n,size=(self.b,self.n)) for _ in range(4)]
        ix = dict(replay=[0,0], anygoal=[1,2], p3=[3,3])
        for r in rows:
            study = r["study"]
            horizon = 0 if r["horizon"]==25 else 1
            if study == "replay - p3":
                inputs = [(1,"replay"),(-1,"p3")]
            else:
                inputs = [(1,study)]
            totals = np.zeros(self.b)
            est = 0
            name = r["contrast"]
            for sign, s in inputs:
                for j,(g,y) in enumerate(self.data[s].items()):
                    arm = {k:y[:,:,horizon,i] for i,k in enumerate(a.ARMS)}
                    if name=="command_by_copy":
                        v = arm["p_act"]-arm["p_free"]-arm["d_act"]+arm["d_free"]
                    elif r["kind"]=="rate":
                        v = arm[name]
                    else:
                        l,b = name.split(" - ")
                        v = arm[l]-arm[b]
                    if " - " in r["goal"]:
                        factor = sign*(1-2*j)
                    elif r["goal"]=="mean":
                        factor = sign/2
                    else:
                        factor = sign * int(r["goal"]==g)
                    totals += factor * v[draw[ix[s][j]]].mean(axis=(1,2))
                    est += factor*v.mean()
            self.assertAlmostEqual(r["estimate"],100*est)
            expected = 100*np.percentile(totals,[2.5,97.5])
            np.testing.assert_allclose([r["low95"],r["high95"]],expected,atol=1.e-10)
            if r["leading"]:
                np.testing.assert_allclose([r["low_adj"],r["high_adj"]],
                                           100*np.percentile(totals,[1.25,98.75]),atol=1.e-10)
            else:
                self.assertEqual((r["low_adj"],r["high_adj"]),("",""))

    def test_pairing(self):
        entries = [dict(index=i,episode=i+7,start=0,goal=g,seed=s,arm=k,
                        opening_sha256="hash",success25=0,success50=i%2)
                   for i,g,s,k in itertools.product(range(self.n),a.PUSH,a.FITS,a.ARMS)]
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as tmp:
            root = Path(tmp)
            def load(rows):
                path = root/(str(len(list(root.iterdir())))+".csv")
                a.write_csv(path,rows)
                return a.load(path,a.PUSH,self.n)[0]
            x = load(entries)
            y = load(entries[::-1])
            for goal in a.PUSH:
                np.testing.assert_array_equal(x[goal],y[goal])
            bad = [entries[1:], entries+[entries[0]],
                   [dict(r,episode=102) if r["goal"]=="F" and r["index"]==0 else r for r in entries]]
            for change in (dict(success25=1,success50=0),dict(opening_sha256="bad"),
                           dict(arm="unseen"),dict(seed=99),dict(goal="StackT")):
                bad.append([dict(entries[0],**change)]+entries[1:])
            for broken in bad:
                with self.assertRaises(ValueError):
                    load(broken)


if __name__=="__main__":
    unittest.main()
