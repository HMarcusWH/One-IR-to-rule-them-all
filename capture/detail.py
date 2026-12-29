"""Exploratory three-layer search. Keep this separate from the original split benchmark."""
import argparse
from itertools import combinations
from pathlib import Path

import numpy as np

from .soundwoofer import add_pack_argument
from .audit import compare
from .bounds import inverse
from .frontier import check_nine
from .replay import dataset
from .scales import coarse, weights
from .transfer import GRID


def search(grid, size):
    params = [(w, a) for w in range(14) for a in range(7)]
    mix = np.array([[w*10,-w*a,(10-w)*10,-(10-w)*a] for w,a in params])/100
    scales = (.25,.5,.75,1.,1.25)
    best = None
    count = 0

    def energies(panel, truth):
        return np.array([np.mean((gain*panel+(1-gain)*truth)**2, axis=-1)
                         for gain in scales])

    for ids in combinations(range(12), size):
        if inverse(ids) is None:
            continue
        count += 1
        W,B = weights(GRID, ids)
        hidden = [j for j in range(12) if j not in ids]
        y = grid[:,list(ids)]
        truth = grid[:,hidden]
        u,v = (truth-op[hidden] @ y for op in (W,B))
        panel = np.array([u,u[::-1],v,v[::-1]])
        error = (mix @ panel.reshape(4,-1)).reshape(len(params),-1,100)
        t = truth.reshape(-1,100)
        broad = coarse(error)
        base = (broad**2).mean(-1)
        # All omitted terms are nonnegative. Prune only if already worse
        # than a feasible upper bound. Keep a small numerical tie buffer.
        bound = np.inf if best is None else best[0]+1e-10
        keep = np.flatnonzero(base.max(-1) <= bound)
        if not len(keep):
            continue
        half = coarse(error,50)
        a = energies(half-broad, coarse(t,50)-coarse(t))
        b = energies(error-half, t-coarse(t,50))
        pairs = (a[:,None]+b[None,:]).reshape(-1,len(t))
        feasible = np.flatnonzero(pairs.max(-1) <= bound)
        if not len(feasible):
            continue
        scores = (base[keep,None]+pairs[None,feasible]).max(-1)
        i,j = np.unravel_index(scores.argmin(), scores.shape)
        g1,g2,k = np.unravel_index(feasible[j], (len(scales),len(scales),len(params)))
        item = (float(scores[i,j]),hidden,params[keep[i]],params[k],scales[g1],scales[g2])
        best = min(item,best) if best is not None else item
    return dict(takes=size, layouts=count, settings_per_layout=len(params)**2*len(scales)**2,
                worst_db=round(best[0]**.5,6), hidden=best[1], broad_tenths=best[2],
                detail_tenths=best[3], gains=best[4:])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path)
    add_pack_argument(parser)
    args = parser.parse_args()
    if not __debug__:
        parser.error("Use Python with assertions enabled")
    grids = dataset(args.pack)[0]
    result = dict(search=[search(grids[100], n) for n in (8,9)],
                  witnesses={str(b):check_nine(grid,shrink=True) for b,grid in grids.items()})
    compare(result, "detail.json", args.out)


if __name__ == "__main__":
    main()
