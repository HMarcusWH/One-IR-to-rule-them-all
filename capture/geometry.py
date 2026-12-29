"""Exact jet panels and joint spatial/detail flags for a three-site microphone path."""
from fractions import Fraction

import numpy as np

from .planner import rms


def polynomial(y, nodes, position):
    """Degree-two Taylor jet in physical coordinate units at an in-range point."""
    t = np.asarray(nodes, float)
    if (t.shape != (3,) or not np.isfinite(t).all() or not np.all(np.diff(t)>0)
            or not t[0] <= position <= t[2] or len(y) != 3):
        raise ValueError("Quadratic interpolation needs three increasing sites and an interior or endpoint query")
    z = t-position
    # Return value, first derivative and half the second derivative.
    return np.linalg.solve(np.stack([np.ones(3),z,z*z], axis=1), y)


def jets(engine):
    result = []
    for order in (2,3):
        sites = [dict(at=t, frame=dict(levels=[0], basis=[["1"]])) for t in ("0","1/2","1")]
        checked = engine.prove("jets_erasure", dict(source=dict(dimension=1, order=order,
                                                              sites=sites), level=1))
        expected = [[str(Fraction(t)**i) for i in range(order)] for t in ("0","1/2","1")]
        if checked["measurements"] != expected:
            raise ValueError("The jet evaluation rows changed")
        result.append(dict(order=order, evaluations=expected, common=checked["common_dimension"]))
    return result


def spatial_report(engine, grid):
    """Diagnostic only. It sees complete 100-band profiles after the capture experiment."""
    if grid.shape != (12,100):
        raise ValueError("Use four tracks of three positions at 100 bands")
    # Per-position spectral grade from the RMS of unresolved fine detail.
    # Work in units of a quarter of 0.0001 dB for exact boundary decisions.
    y = np.rint(grid*10000).astype(np.int64)
    detail = 4*y-y.reshape(12,25,4).sum(-1).repeat(4, axis=-1)
    energy = (detail**2).sum(1)
    grades = [sum(int(s) >= 100*(40000*h)**2 for h in (1,2)) for s in energy]
    spatial = np.kron(np.eye(4, dtype=int), [[1,1,1],[-1,0,1],[1,-2,1]])
    goal = dict(format="encabulator/solver-goal-v1", kind="flag.joint", method="flag_joint",
                ring="Q", n=12, left=dict(levels=[0,1,2]*4, basis=spatial.astype(str).tolist()),
                right=dict(levels=grades, basis=np.eye(12, dtype=int).astype(str).tolist()))
    joint = engine.prove("flag_joint", dict(goal=goal))["joint"]["evidence"]["result"]["conclusion"]
    rows = []
    for track in grid.reshape(4,3,100):
        value, slope, bend = polynomial(track, [0,.5,1], .5)
        np.testing.assert_allclose(value, track[1], atol=1e-10)
        rows.append(dict(midpoint_error_db=round(float(rms(track[1]-(track[0]+track[2])/2)),6),
                         slope_rms=round(float(rms(slope)),6), curvature_rms=round(float(rms(2*bend)),6)))
    return dict(details=grades, joint=joint["joint"], tracks=rows)
