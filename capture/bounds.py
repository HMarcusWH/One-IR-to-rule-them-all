"""Exhaustive shared-layout certificates on the two published 4 x 3 grids."""
from decimal import Decimal, localcontext
from hashlib import sha256
from itertools import combinations
import json

import numpy as np

from .planner import design
from .transfer import GRID, TEN

X = design(GRID).astype(int)


def inverse(ids):
    """Graph connectivity decides eligibility. Floating proposals must pass an integer identity."""
    reached = {0}
    for _ in range(6):
        for i in ids:
            edge = {i//3, 4 + i%3}
            if edge & reached:
                reached |= edge
    if len(reached) != 7:
        return None
    M = X[list(ids)]
    H = M.T @ M
    d = round(np.linalg.det(H))
    V = np.rint(np.linalg.inv(H)*d).astype(int).astype(object)
    if d <= 0 or not np.array_equal(V @ H, d*np.eye(6, dtype=int)):
        raise ArithmeticError("Inexact normal matrix inverse")
    return d, V, H


def inequalities(ids, grid, d, V):
    """Return a*x^2 - 2*b*x + c <= 0 for each hidden slot in both directions."""
    missing = [i for i in range(12) if i not in ids]
    W = X[missing] @ V @ X[list(ids)].T
    e = d*grid[:, missing] - W @ grid[:, list(ids)]
    limit = grid.shape[-1]*(20000*d)**2
    return [(v@v, u@v, u@u-limit) for source in e.transpose(1, 0, 2)
            for u, v in (source, source[::-1])]


def feasible(rows):
    """Intersect closed intervals, including tangencies, using integers only."""
    # (b ± sqrt(D))/a. Include the exact bounds [0,1] via x² - x <= 0.
    roots = [(2, 1, 1)]
    for a, b, c in rows:
        if not a:
            if b:
                raise ValueError("Non-Gram coefficient")
            if c > 0:
                return False
            continue
        disc = b*b-a*c
        if disc < 0:
            return False
        for p, q, r in roots:
            # |bp-qa| <= p sqrt(disc) + a sqrt(r)
            gap = (b*p-q*a)**2 - p*p*disc - a*a*r
            if gap > 0 and gap*gap > 4*p*p*a*a*disc*r:
                return False
        roots.append((a, b, disc))
    return True


def display(rows):
    """Rounded labels only. The integer rows define the actual endpoints."""
    lo, hi = Decimal(0), Decimal(1)
    with localcontext() as ctx:
        ctx.prec = 48
        for a, b, c in rows:
            if a:
                radius = Decimal(b*b-a*c).sqrt()
                lo, hi = max(lo, (b-radius)/a), min(hi, (b+radius)/a)
        return [format(x, ".10f") for x in (lo, hi)]


def enumerate_layouts(grids, ledger=None):
    """Optionally emit all constraints as JSON lines for independent inspection."""
    from .replay import factorize

    data = {n: np.rint(grids[n]*10000).astype(int).astype(object) for n in (25, 100)}
    counts, digest, witness, factors = [], sha256(), {}, {}
    for size in range(6, 12):
        stats = {b: dict(takes=size, bands=b, connected=0, baseline=0, quarter=0, any_alpha=0)
                 for b in (25, 100, "both")}
        for ids in combinations(range(12), size):
            found = inverse(ids)
            if found is None:
                continue
            d, V, H = found
            factors.setdefault(tuple(H.flat), H)
            constraints = {b: inequalities(ids, y, d, V) for b, y in data.items()}
            line = json.dumps([ids, d, constraints], separators=(",", ":"))+"\n"
            digest.update(line.encode())
            if ledger is not None:
                ledger.write(line)
            for b, rows in [*constraints.items(), ("both", constraints[25]+constraints[100])]:
                entry = stats[b]
                entry["connected"] += 1
                entry["baseline"] += all(c <= 0 for a, t, c in rows)
                entry["quarter"] += all(a-8*t+16*c <= 0 for a, t, c in rows)
                passed = feasible(rows)
                entry["any_alpha"] += passed
                if ids == TEN and passed:
                    witness[str(b)] = dict(interval=display(rows), inequalities=rows)
        counts.extend(stats.values())
    result = dict(scope="Shared connected 4x3 additive layouts, one alpha in [0,1], 2 dB",
                  slots=GRID, ten=TEN, ten_witness=witness, counts=counts,
                  ledger_sha256=digest.hexdigest())
    return result, [(h.tolist(), factorize(h)) for h in factors.values()]
