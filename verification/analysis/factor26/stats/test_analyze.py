"""Synthetic tests only. Run python -B test_analyze.py from this directory."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
import pandas as pd

import analyze as a


def fixture(n=15):
    """Generate paired data with both types of alias, late hits and heterogeneous seeds."""
    rng = np.random.default_rng(744)
    rows = []
    for i in range(n):
        for seed in a.SEEDS:
            arms = {}
            for arm in a.ARMS:
                weight = {"plain": 0., "d_act_opt": 0., "d_free_opt": .25,
                          "p_act_opt": .04, "p_free_opt": .07}.get(arm, .25)
                hits = int(rng.integers(1, 84))
                if arm == "d_act_opt":
                    hits = arms["plain"]
                if arm == "d_free_opt":
                    hits = arms["d_free"]
                arms[arm] = hits
                rows.append(dict(index=30000+2*i, episode=200-i, start=i, tier="P3" if i%4 == 2 else "P2",
                                 seed=seed, arm=arm, weight=weight, success25=int(hits<=25),
                                 success50=int(hits<=50), actions=min(hits, 50), t0=0))
    return pd.DataFrame(rows)


class PairedTests(unittest.TestCase):
    def setUp(self):
        local = TemporaryDirectory(dir=Path(__file__).resolve().parent)
        self.addCleanup(local.cleanup)
        self.root = Path(local.name)
        self.file = self.root/"trials.csv"
        self.q = fixture()
        self.q.sample(frac=1., random_state=37).to_csv(self.file, index=False)
        self.eligible = self.root/"eligible.tsv"
        self.tiers = self.root/"tiers.tsv"
        meta = self.q.drop_duplicates("index").rename(
            columns={"index":"eval_index", "episode":"episode_id", "start":"start_step"})
        meta[["eval_index","episode_id","start_step"]].to_csv(self.eligible, sep="\t", index=False)
        meta[["eval_index","episode_id","tier"]].to_csv(self.tiers, sep="\t", index=False)

    def test_paired_parent_resampling(self):
        dest = self.root/"report"
        audit = a.run(self.file, dest, self.eligible, self.tiers)
        self.assertEqual(audit["verified_tuned_reuse"], {"d_act_opt":"plain", "d_free_opt":"d_free"})
        self.assertEqual(audit["parents_by_tier"], {"P2":11,"P3":4})
        self.assertEqual(audit["logical_trials"], 15*3*13)
        self.assertEqual(audit["bootstrap"]["repetitions"], 50_000)
        # Direct reference using a fresh index matrix and explicit parent-level differences.
        z = self.q.pivot(index=["index","seed"],columns="arm",values="success50")
        def compare(row, delta, alpha=.05, fields=("lower95_pp", "upper95_pp")):
            by_parent = delta.groupby(level="index").mean().to_numpy()
            draw = np.random.Generator(np.random.PCG64(20261226)).integers(
                len(by_parent), size=(50000,len(by_parent)))
            truth = np.percentile(by_parent[draw].mean(axis=1)*100, [alpha*50,100-alpha*50])
            self.assertAlmostEqual(row["difference_pp"], np.mean(by_parent)*100)
            np.testing.assert_allclose([row[k] for k in fields], truth, atol=1e-10)
        compare(audit["primary"], z.p_act-z.p_free-z.d_act+z.d_free)
        compare(audit["weight_sensitivity"], z.p_act_opt-z.p_free_opt-z.d_act_opt+z.d_free_opt)
        compare(audit["equivalence"], z.d_act-z.d_free, .1, ("lower90_pp","upper90_pp"))
        rep = pd.read_csv(dest/"replication.csv")
        self.assertEqual(len(rep), 3)
        for row in rep.to_dict("records"):
            compare(row, z.rdx-z[row["rhs"]], .05/3, ("lower_bonferroni_pp","upper_bonferroni_pp"))
        pairs = pd.read_csv(dest/"paired.csv", dtype={"tier":str,"seed":str})
        self.assertTrue(((pairs.lhs_only+pairs.rhs_only+pairs.both+pairs.neither) == pairs.trials).all())
        row = pairs.query("seed=='all' and tier=='all' and horizon==50 and lhs=='masked' and rhs=='permuted'")
        self.assertEqual(len(row), 1)
        compare(row.iloc[0], z.masked-z.permuted)
        ci = pd.read_csv(dest/"contrasts.csv",dtype={"tier":str,"seed":str})
        early = self.q.pivot(index=["index","seed"],columns="arm",values="success25")
        delta = early.p_act-early.p_free-early.d_act+early.d_free
        row = ci.query("tier=='P3' and horizon==25 and setting=='fixed'").iloc[0]
        compare(row, delta.loc[self.q.loc[self.q.tier=="P3","index"].unique()])
        row = ci.query("seed=='6103' and horizon==25 and setting=='fixed'").iloc[0]
        compare(row, delta.xs(6103,level="seed"))
        self.assertEqual(len(pd.read_csv(dest/"rates.csv")), 13*2*6)
        with self.assertRaises(FileExistsError):
            a.run(self.file, dest)

    def test_decision_rules(self):
        self.assertEqual(a.equivalence(-2.999, 2.99), "within_margin")
        for limits in [(-3., 1.), (-1.,3.),(-4.,4.)]:
            self.assertEqual(a.equivalence(*limits), "not_established")
        self.assertEqual(a.direction(0.,2.), "uncertain")
        self.assertEqual(a.direction(-1.,0.), "uncertain")
        self.assertEqual(a.direction(1.,2.), "greater_for_state_only")
        self.assertEqual(a.direction(-2.,-1.), "greater_with_noisy_change")
        self.assertIsNone(a.bootstrap(np.empty((1,3,2,13))))
        self.assertEqual(a.percentile(None,3), (None, None))

    def test_validation(self):
        for col, value in (("t0", 1),("actions",0),("index",29000),("episode",5),
                           ("start",100),("seed",6104),("success50",2),("tier","P1"),
                           ("arm","other"),("weight",.1)):
            with self.subTest(field=col):
                d=self.q.copy()
                d.at[0,col]=value
                d.to_csv(self.file,index=False)
                with self.assertRaises(ValueError):
                    a.load(self.file)
        d=self.q.copy()
        d.loc[d["index"]==30000,"episode"]=199
        for bad in [d, self.q.iloc[1:], pd.concat([self.q,self.q.iloc[:1]])]:
            bad.to_csv(self.file,index=False)
            with self.assertRaises(ValueError):
                a.load(self.file)
        d=self.q.copy()
        d.loc[d.arm=="d_act_opt","actions"]=2
        d.loc[d.arm=="d_act_opt",["success25","success50"]]=1
        d.to_csv(self.file,index=False)
        with self.assertRaisesRegex(ValueError,"reused weight"):
            a.load(self.file)
        self.q.loc[self.q["index"]!=30000].to_csv(self.file,index=False)
        with self.assertRaisesRegex(ValueError,"eligible manifest"):
            a.load(self.file, self.eligible)
        self.q.assign(tier="P2").to_csv(self.file,index=False)
        with self.assertRaisesRegex(ValueError,"tier manifest"):
            a.load(self.file, self.eligible, self.tiers)


if __name__ == "__main__":
    unittest.main()
