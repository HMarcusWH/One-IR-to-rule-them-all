import unittest

import numpy as np

from capture.dictionary import archive, blend, choose, pack, read, reconstruct
from capture.geometry import polynomial
from capture.planner import rms
from capture.replay import T
from capture.virtual import path_curve


class Geometry(unittest.TestCase):
    def test_quadratic(self):
        sites = np.array([-.3, .2, 1.5])
        values = (2 + 3*sites - 4*sites**2)[:,None]*np.ones(25)
        point = .6
        expected = [2 + 3*point - 4*point**2, 3-8*point, -4]
        jet = polynomial(values, sites, point)
        np.testing.assert_allclose(jet, np.outer(expected, np.ones(25)))
        rows = [dict(mic="A", position=str(i), curve_db=v) for i,v in enumerate(values)]
        model = dict(schema="one-ir/grid-v1", slots=rows, bands=25)
        for t, v in zip(sites, values):
            np.testing.assert_allclose(path_curve(model,"A","012",t,sites,"quadratic"), v)
        for invalid in [[0,0,1],[0,.1], [1,2,3]]:
            with self.assertRaises(ValueError):
                polynomial(values, invalid, point)

    def test_storage(self):
        y = T/10000
        for table in (pack(y), choose(y), choose(y,0), pack(y,0,rank=1)):
            q = read(archive(table))
            self.assertLessEqual(max(rms(y-q)), 2)
            self.assertLessEqual(rms(blend(q,[0,100],[.3,.7])-blend(y,[0,100],[.3,.7])),2)
        np.testing.assert_array_equal(read(archive(choose(y,0))), y)
        np.testing.assert_array_equal(read(archive(pack(y,0,rank=1))), y)
        self.assertIn("step", choose(y))

    def test_invalid_codec(self):
        y = T[:10]/10000
        for tol in (np.nan, -2):
            with self.assertRaises(ValueError):
                choose(y,tol)
        bad = pack(y,0,1)
        bad["index"][0] = len(y)
        with self.assertRaises(ValueError):
            reconstruct(bad)
        with self.assertRaises(ValueError):
            reconstruct(dict(step=np.array([0],dtype="<i4"), profiles=np.ones((1,25),dtype="i1")))
        for indices, w in [([-1],[1]),([0,2],[.4,.4]),([0],[np.inf]),([0,1],[-1,2])]:
            with self.assertRaises(ValueError):
                blend(y,indices,w)
