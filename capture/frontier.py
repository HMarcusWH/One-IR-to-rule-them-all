"""Reproduce the two-scale search and compare masked acquisition policies."""
import argparse
from itertools import combinations
from math import lcm
from pathlib import Path

import numpy as np

from .soundwoofer import add_pack_argument
from .ambiguity import Ambiguity
from .audit import compare
from .bounds import X, inverse
from .engine import Engine
from .planner import Planner, acquire, rms
from .replay import cab, dataset
from .scales import NINE, Split, coarse, detail_model, models, weights
from .session import evaluate
from .transfer import GRID, Transfer


def search(grid, size):
    """Hindsight search over broad/detail pairs on identical hidden slot sets."""
    params = [(w, a) for w in range(14) for a in range(7)]
    mix = np.array([[w*10, -w*a, (10-w)*10, -(10-w)*a] for w,a in params])/100
    best, passing, count = None, 0, 0
    for ids in combinations(range(12), size):
        found = inverse(ids)
        if found is None:
            continue
        count += 1
        W, B = weights(GRID, ids)
        d, V, _ = found
        np.testing.assert_allclose(W*d, (X@V@X[list(ids)].T).astype(float), atol=1e-10, rtol=0)
        hidden = [j for j in range(12) if j not in ids]
        y = grid[:, list(ids)]
        u = grid[:, hidden]-W[hidden] @ y
        v = grid[:, hidden]-B[hidden] @ y
        panel = np.array([u, u[::-1], v, v[::-1]])
        broad = coarse(panel)

        def square(layer):
            residual = mix @ layer.reshape(4, -1)
            return np.mean(residual.reshape(len(params), -1, 100)**2, axis=-1)

        # The two subspaces are orthogonal. Combine energy without allocating
        # a layout x parameter-pair x recording x frequency tensor.
        error = square(broad)[:, None, :] + square(panel-broad)[None, :, :]
        peak = error.max(axis=2)
        i,j = np.unravel_index(peak.argmin(), peak.shape)
        item = (float(np.sqrt(peak[i,j])), hidden, params[i], params[j])
        passing += int(item[0] <= 2)
        best = min(best, item) if best else item
    return dict(takes=size, layouts=count, pairs_per_layout=len(params)**2, passing_layouts=passing,
                worst_db=round(best[0], 6), hidden=best[1], broad_tenths=best[2], detail_tenths=best[3])


def check_nine(grid, shrink=False):
    """Independent integer calculation of the selected split fit and its threshold margins."""
    d, V, _ = inverse(NINE)
    ids = list(NINE)
    mic = X[ids, :4]
    counts = mic.sum(axis=0).tolist()
    D = lcm(d, *counts)
    W = (X @ V @ X[ids].T)*(D//d)
    B = X[:, :4] @ ((D//np.array(counts))[:, None]*mic.T)
    z = np.rint(grid*10000).astype(int).astype(object)
    u, v = (D*z-op @ z[:, ids] for op in (W, B.astype(object)))
    # Numerators in units of 1/(D*100*10000) dB.
    broad = 90*u+10*v - 45*u[::-1]-5*v[::-1]
    detail = 60*u+40*v - 12*u[::-1]-8*v[::-1]
    length = grid.shape[-1]//25
    e = length*detail+(broad-detail).reshape(2, 12, 25, length).sum(-1).repeat(length, axis=-1)
    scale = D*100*10000*length
    if shrink:
        broad = 90*u+10*v - 54*u[::-1]-6*v[::-1]
        detail = 70*u+30*v - 14*u[::-1]-6*v[::-1]
        e = length*detail+(broad-detail).reshape(2,12,25,length).sum(-1).repeat(length,axis=-1)
        if length == 4:
            # At 100 bands shrink the fine pair contrast of the prediction by 1/4.
            pred = 100*D*z-detail
            contrast = pred-pred.reshape(2,12,50,2)[:,:,:,::-1].reshape(pred.shape)
            e = 2*e+contrast
            scale *= 2
    err = e[:, [0,4,6]]
    margins = grid.shape[-1]*(2*scale)**2 - (err*err).sum(axis=-1)
    if np.min(margins) < 0:
        raise ValueError("Selected nine-take witness failed")
    for k in range(2):
        args = (GRID, NINE, grid[k, ids], grid[1-k])
        q = detail_model(*args) if shrink else models(*args)["split"]
        np.testing.assert_allclose((grid[k]-q)[[0,4,6]], err[k].astype(float)/scale, atol=1e-10, rtol=0)
    return dict(scale=scale, squared_margins=margins.tolist())


def replay(grids, engine=None):
    rows = []
    for bands, grid in grids.items():
        for k, target in enumerate(cab):
            y, r = grid[k], grid[1-k]
            for name, cls, prior in [("classic", Planner, r), ("ten", Transfer, r),
                                     ("split", Split, r), ("active", Ambiguity, r),
                                     ("active_cold", Ambiguity, None), ("cold", Planner, None)]:
                planner = cls(GRID, bands, 2., prior, **({"engine": engine} if cls is Ambiguity else {}))
                measured, steps = acquire(planner, y.__getitem__)
                ids = tuple(measured)
                q = steps[-1][1].profiles
                stats = evaluate(GRID, q, ids, y.__getitem__, 2., render=cls in (Split, Ambiguity))
                row = dict(target=target, bands=bands, policy=name, takes=len(ids),
                           order=ids, outcome=stats["outcome"])
                if stats["remaining"]:
                    row["worst_db"] = round(stats["worst_db"], 6)
                    if "worst_exported_db" in stats:
                        row["exported_db"] = round(stats["worst_exported_db"], 6)
                    variants = models(GRID, ids, y[list(ids)], prior)
                    row["same_mask_db"] = {key: round(float(rms(q0-y).max()), 6)
                                           for key,q0 in variants.items()}
                if cls is Ambiguity:
                    row["menu"] = [[s["takes"], s["candidate"], s["largest_group"]]
                                   for s in planner.queries]
                rows.append(row)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--re2", type=Path)
    add_pack_argument(parser)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error("Use Python with assertions enabled")
    grids, _ = dataset(args.pack)
    engine = Engine(args.re2) if args.re2 else None
    data = dict(search=[search(grids[100], n) for n in (8, 9)],
                witness={str(b): check_nine(grid) for b,grid in grids.items()},
                runs=replay(grids, engine))
    compare(data, "frontier.json", args.out)


if __name__ == "__main__":
    main()
