"""Compare a fresh normal solve, fresh Schur solve and cached Schur extension."""
from statistics import median
import timeit

import numpy as np

from capture.planner import design, fit
from capture.scales import weights


def microseconds(f, repeats):
    f()
    return round(median(timeit.repeat(f, repeat=7, number=repeats))*1e6/repeats, 2)


def trial(m, n, repeats):
    slots = tuple((i,j) for i in range(m) for j in range(n))
    ids = tuple(k for k,(i,j) in enumerate(slots) if i==0 or j==0 or (i+j)%3 == 0)
    X = design(slots)
    y = np.random.default_rng(42).standard_normal((len(ids),100))

    def direct():
        return fit(X, ids, y)[0]

    def cached():
        return weights(slots,ids)[0] @ y

    matrix = fit(X, ids, y)[1]

    def reuse_direct():
        return matrix @ y

    def fresh():
        weights.cache_clear()
        return cached()

    np.testing.assert_allclose(direct(),fresh(),atol=1e-10,rtol=0)
    return dict(mics=m, positions=n, takes=len(ids), full=m+n-1, reduced=n-1,
                direct_us=microseconds(direct,repeats), fresh_us=microseconds(fresh,repeats),
                cached_us=microseconds(cached,repeats), reused_full_us=microseconds(reuse_direct,repeats))


if __name__ == "__main__":
    for m,n,r in ((4,3,200),(16,5,50),(48,9,10)):
        print(trial(m,n,r))
