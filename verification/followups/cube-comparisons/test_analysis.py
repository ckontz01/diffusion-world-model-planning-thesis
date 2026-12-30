"""Small independent checks. Run with python -B -m unittest test_analysis."""
from itertools import product
from unittest import TestCase

import numpy as np
import pandas as pd

from analyze import exact_interval
from paired import check_matched, validate


class BootstrapTests(TestCase):
    def test_exact_discrete_quantile(self):
        for d in (np.array([[-1, -1, 0], [1, 0, 0]]),
                  np.array([[-1, -1, -1], [1, 0, 0], [0, 1, 1], [0, 0, 1]]),
                  np.zeros((3, 3), dtype=int)):
            outcomes = sorted(sum(draw) for draw in product(d.sum(1).tolist(), repeat=len(d)))
            for denominator in (4, 40, 120):
                expected = []
                for p in (1, denominator - 1):
                    j = (len(outcomes) * p - 1) // denominator
                    expected.append(100. * outcomes[j] / d.size)
                self.assertEqual(exact_interval(d, denominator), tuple(expected))

    def test_resampling_keeps_fits_together(self):
        balanced = np.tile([1, 0, -1], (300, 1))
        self.assertEqual(exact_interval(balanced, 120), (0., 0.))


class PairingTests(TestCase):
    def setUp(self):
        self.rows = pd.DataFrame(dict(index=np.repeat(np.arange(300), 3),
                                      episode=np.repeat(np.arange(300), 3), start=0, t0=0,
                                      seed=np.tile([6101, 6102, 6103], 300),
                                      arm="plain", weight=0., success25=0, success50=0, actions=50))

    def test_bad_rows(self):
        validate(self.rows, {"plain": 0.}, "test")
        for field in ("index", "seed", "t0", "weight", "episode", "actions", "success25"):
            broken = self.rows.copy()
            broken.loc[0, field] = 1
            with self.assertRaises(ValueError):
                validate(broken, {"plain": 0.}, "test")
        with self.assertRaises(ValueError):
            validate(self.rows.iloc[:-1], {"plain": 0.}, "test")

    def test_disagreeing_state(self):
        one = self.rows.assign(identity="a")
        two = one.copy()
        two.loc[0, "identity"] = "b"
        with self.assertRaises(ValueError):
            check_matched(pd.concat([one, two]), ["identity"], "test")
