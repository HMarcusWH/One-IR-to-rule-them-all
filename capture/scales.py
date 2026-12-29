"""Grouped log-band detail transfer and microphone block elimination."""
from functools import lru_cache

import numpy as np

from .planner import design, rms
from .transfer import GRID, Fixed

NINE = tuple(i for i in range(12) if i not in (0, 4, 6))


@lru_cache(maxsize=256)
def weights(slots, ids):
    """Eliminate diagonal microphone block D before solving the position system."""
    X = design(slots)
    k = len({m for m, _ in slots})
    mic, pos = X[list(ids), :k], X[list(ids), k:]
    counts = mic.sum(axis=0)
    if np.any(counts == 0):
        raise ValueError("Each microphone needs an observation")
    means = mic.T/counts[:, None]
    residual = pos - mic @ (means @ pos)
    if pos.shape[1] and np.linalg.matrix_rank(residual) < pos.shape[1]:
        raise ValueError("Disconnected observation graph")
    # Centering the position columns implicitly applies I - mic @ means to the RHS.
    slope = np.linalg.solve(residual.T @ residual, residual.T)
    within = X[:, :k] @ means
    extension = within + (X[:, k:]-within @ pos) @ slope
    extension.flags.writeable = within.flags.writeable = False
    return extension, within


def coarse(y, bands=25):
    """Orthogonal projection of normalized dB values, not power reanalysis."""
    n = y.shape[-1]
    if bands < 1 or n % bands:
        raise ValueError("The coarse grid must divide the input")
    return y.reshape(*y.shape[:-1], bands, -1).mean(-1).repeat(n//bands, axis=-1)


def layers(y):
    n = y.shape[-1]
    if n not in (25, 50, 100, 200, 400):
        raise ValueError("Use a dyadic multiple of 25 through 400")
    prev = 0
    size = 25
    while size <= n:
        value = coarse(y, size)
        yield size, value-prev
        prev, size = value, 2*size


def models(slots, ids, y, reference):
    """Predict all slots from a masked target. Each model interpolates actual readings."""
    W, B = weights(slots, ids)
    base, same = W @ y, B @ y
    if reference is None:
        dr = dm = np.zeros_like(base)
    else:
        z = reference[list(ids)]
        dr, dm = reference-W @ z, reference-B @ z
    broad = .9*(base+.5*dr) + .1*(same+.5*dm)
    fine = .6*(base+.2*dr) + .4*(same+.2*dm)
    variants = dict(additive=base, same_mic=same, quarter=base+.25*dr,
                    split=fine+coarse(broad-fine))
    for curves in variants.values():
        curves[list(ids)] = y
    return variants


class Split(Fixed):
    policy = "split"
    note = ("Nine-take retrospective multiscale fit. Risk is departure from the additive "
            "control. No accuracy guarantee.")

    def __init__(self, slots, bands, tolerance, reference):
        if reference is None or len(slots) != 12 or set(slots) != set(GRID):
            raise ValueError("split requires the four-mic study layout and a reference")
        super().__init__(slots, bands, tolerance, reference)

    def initial_layout(self):
        return tuple(self.slots.index(GRID[i]) for i in NINE)

    def estimate(self, ids, y):
        v = models(self.slots, ids, y, self.reference)
        return v["split"], {j: float(rms(q)) for j, q in enumerate(v["split"]-v["additive"])
                            if j not in ids}
