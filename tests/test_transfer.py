import unittest

import numpy as np

from capture.bounds import feasible, inequalities, inverse
from capture.planner import acquire
from capture.replay import dataset
from capture.transfer import GRID, TEN, Transfer


class TransferTests(unittest.TestCase):
    def test_mask_and_correct(self):
        for bands, grid in dataset(None)[0].items():
            for y, ref in [grid, grid[::-1]]:
                def read(i):
                    self.assertIn(i, TEN)
                    return y[i]
                observed, trace = acquire(Transfer(GRID, bands, 2, ref), read)
                q = trace[-1][1].profiles
                self.assertEqual(tuple(observed), TEN)
                np.testing.assert_array_equal(q[list(TEN)], y[list(TEN)])
                self.assertLess(np.sqrt(((q-y)**2).mean(axis=1)).max(), 1.88)
                reordered = Transfer(GRID[::-1], bands, 2, ref[::-1])
                self.assertEqual(reordered.seed, tuple(11-i for i in TEN))

    def test_inputs(self):
        y, ref = dataset(None)[0][25]
        for x in [None, ref[:-1]]:
            with self.assertRaises(ValueError):
                Transfer(GRID, 25, 2, x)
        for a in [-1, 1.1, np.nan]:
            with self.assertRaises(ValueError):
                Transfer(GRID, 25, 2, ref, a)

    def test_tangent_and_separation(self):
        self.assertTrue(feasible([(4, 2, 1), (1, 0, -1)]))
        self.assertTrue(feasible([(1, 1, 1), (1, 0, -1)]))
        self.assertFalse(feasible([(1, 2, 4)]))
        self.assertFalse(feasible([(0, 0, 1)]))
        scale = 10**60
        self.assertFalse(feasible([(4, 2, 1), (scale**2, 0, -(scale//2-1)**2)]))

    def test_witness(self):
        self.assertIsNone(inverse(tuple(range(6))))
        d, v, _ = inverse(TEN)
        y = np.rint(dataset(None)[0][100]*10000).astype(int).astype(object)
        rows = inequalities(TEN, y, d, v)
        self.assertTrue(feasible(rows))
        self.assertTrue(any(c > 0 for a,b,c in rows))
        self.assertTrue(all(a-8*b+16*c <= 0 for a,b,c in rows))
        self.assertFalse(feasible(rows+[(1, 1, 1)]))
