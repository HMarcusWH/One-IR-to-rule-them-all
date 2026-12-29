import unittest

import numpy as np

from capture.ambiguity import Ambiguity, select
from capture.frontier import check_nine
from capture.planner import acquire, design, fit
from capture.replay import dataset
from capture.scales import NINE, Split, coarse, layers, weights
from capture.transfer import GRID


class Scales(unittest.TestCase):
    def test_schur_rectangular(self):
        for m,n in [(1,3),(4,1),(4,3),(8,5)]:
            slots = tuple((i,j) for i in range(m) for j in range(n))
            ids = tuple(k for k,(i,j) in enumerate(slots) if i == 0 or j == 0 or i == j)
            W,B = weights(slots, ids)
            _, full = fit(design(slots), ids, np.ones((len(ids), 2)))
            np.testing.assert_allclose(W, full, atol=1e-12)
            np.testing.assert_allclose(B.sum(1), 1)
        with self.assertRaises(ValueError):
            weights(GRID, (0, 3, 6, 9))

    def test_layers(self):
        y = np.random.default_rng(42).standard_normal((12,400))
        parts = [q for n,q in layers(y)]
        np.testing.assert_allclose(sum(parts), y, atol=1e-14)
        for q in parts[1:]:
            np.testing.assert_allclose(coarse(q), 0, atol=1e-14)
        with self.assertRaises(ValueError):
            coarse(y, 30)

    def test_private_targets(self):
        for bands, grid in dataset(None)[0].items():
            check_nine(grid)
            p = Split(GRID, bands, 2, grid[1])
            def read(i):
                self.assertIn(i, NINE)
                return grid[0,i]
            measured, steps = acquire(p, read)
            self.assertEqual(tuple(measured), NINE)
            np.testing.assert_allclose(steps[-1][1].profiles[list(NINE)], grid[0,list(NINE)])

    def test_menu(self):
        z = np.zeros((2,25))
        v = dict(additive=z, b=z, c=z, d=z)
        self.assertEqual(select(v, {0:1, 1:3}, ())[::2], (1,False))
        v.update(c=np.array([np.ones(25),np.zeros(25)]), d=z+1)
        self.assertEqual(select(v, {0:1, 1:3}, ())[::2], (0,True))
        class Wrong:
            def distinguish(self, *args):
                return 1
        with self.assertRaises(ValueError):
            select(v, {0:1, 1:3}, (), Wrong())

    def test_masked_active(self):
        y, ref = dataset(None)[0][25]
        p = Ambiguity(GRID, 25, 2, ref)
        a, t = acquire(p, y.__getitem__)
        poisoned = y.copy()
        for i in set(range(12))-set(a):
            poisoned[i] = np.nan
        b, u = acquire(Ambiguity(GRID,25,2,ref), poisoned.__getitem__)
        self.assertEqual(tuple(a), tuple(b))
        np.testing.assert_array_equal(t[-1][1].profiles, u[-1][1].profiles)
