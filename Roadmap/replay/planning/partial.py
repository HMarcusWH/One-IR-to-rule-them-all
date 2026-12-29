"""Independently replay the additive X08 counts from the public 4 by 3 grids."""
from fractions import Fraction
from hashlib import sha256
import json
from math import lcm

import numpy as np

from capture.bounds import X, inverse
from capture.planner import rms
from capture.replay import dataset


def ratio(a, b):
    q = Fraction(int(a), int(b))
    return f"{q.numerator}/{q.denominator}"


def recover(rows, target, proposal):
    """Check a minimum-norm decoder or an obstruction with exact integers."""
    # The numerical inverse proposes coordinates only. Rationalize them, then
    # keep a common denominator for every equation. Use Python integers.
    y = [Fraction(float(x)).limit_denominator(10000) for x in proposal]
    d = lcm(*(x.denominator for x in y))
    numerators = np.array([int(x * d) for x in y], dtype=object)
    z = rows @ numerators
    residual = d * target - rows.T @ z
    if not residual.any():
        # z/d lies in the column space, orthogonal to the decoder null space.
        return z, d
    if (rows @ residual).any() or target @ residual == 0:
        raise ArithmeticError("Unverified obstruction")
    return None


def replay():
    grids = dataset(None)[0]
    table = sha256()
    counts = dict(connected_masks=0, disconnected_masks=0, connected_rows=0,
                  partial_rows=0, partial_passes=0, blind_rows=0)
    for mask in range(1, (1 << len(X)) - 1):
        ids = [i for i in range(len(X)) if mask & (1 << i)]
        rows = X[ids].astype(object)
        full = inverse(ids)
        counts["connected_masks" if full else "disconnected_masks"] += 1
        proposals = np.linalg.pinv(X[ids].T @ X[ids]) @ X.T
        for j in range(len(X)):
            if j in ids:
                continue
            result = recover(rows, X[j].astype(object), proposals[:, j])
            if result is None:
                if full:
                    raise ArithmeticError("Blind row on connected grid")
                counts["blind_rows"] += 1
                entry = "blind"
            else:
                z, d = result
                if full:
                    denom, adj, _ = full
                    if not np.array_equal(denom * z, d * (rows @ adj @ X[j])):
                        raise ArithmeticError("Decoder differs from the classic fit")
                    counts["connected_rows"] += 1
                else:
                    counts["partial_rows"] += 1
                    decoder = np.asarray(z, dtype=float) / d
                    worst = max(float(rms(decoder @ grid[:, ids] - grid[:, j]).max())
                                for grid in grids.values())
                    counts["partial_passes"] += int(worst <= 2)
                gain = ratio(z @ z, d * d)
                entry = gain + " " + ",".join(ratio(x, d) for x in z)
            # Same row order and fraction syntax as the archived native probe.
            table.update(f"{mask} {j} {entry}\n".encode("ascii"))
    return dict(counts, table_sha256=table.hexdigest())


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2))
