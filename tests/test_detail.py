import unittest

import numpy as np

from capture.frontier import check_nine
from capture.planner import acquire, rms
from capture.replay import dataset
from capture.scales import Detail, NINE, detail_model, weights
from capture.transfer import GRID


class DetailTests(unittest.TestCase):
    def test_orders_masks_and_exact_check(self):
        for bands, grid in dataset(None)[0].items():
            check_nine(grid,shrink=True)
            for y, reference in [grid,grid[::-1]]:
                poisoned = y.copy()
                poisoned[[0,4,6]] = np.nan
                planner = Detail(GRID,bands,2.,reference)
                obs, steps = acquire(planner,poisoned.__getitem__)
                self.assertEqual(tuple(obs),NINE)
                p = steps[-1][1].profiles
                np.testing.assert_array_equal(p[list(NINE)],y[list(NINE)])
                self.assertLess(float(rms(p-y).max()), 1.917)
                perm = NINE[::-1]
                q = detail_model(GRID,perm,y[list(perm)],reference)
                np.testing.assert_allclose(q,p,atol=1e-10)
                obs[0] = y[0]
                step = planner.decide(obs)
                np.testing.assert_array_equal(step.profiles[0], y[0])

    def test_large_cached_design(self):
        slots = tuple((i,j) for i in range(16) for j in range(5))
        ids = tuple(k for k,(i,j) in enumerate(slots) if i==0 or j==0 or (i+j)%3 == 0)
        W,B = weights(slots,ids)
        self.assertIs(W,weights(slots,ids)[0])
        self.assertFalse(W.flags.writeable)
        y = np.array([3*i-j for i,j in slots])
        np.testing.assert_allclose(W@y[list(ids)],y,atol=1e-10)
        np.testing.assert_allclose(B.sum(1),1)
