"""Grouped log-band detail transfer and microphone block elimination."""
from functools import lru_cache

import numpy as np

from .planner import design, rms
from .transfer import GRID, Fixed

NINE = tuple(i for i in range(12) if i not in (0, 4, 6))


@lru_cache(maxsize=16)
def structure(slots):
    X = design(slots)
    k = len({m for m, _ in slots})
    return X[:, :k].argmax(axis=1), X[:, k:], k


@lru_cache(maxsize=256)
def weights(slots, ids):
    """Eliminate diagonal microphone block D before solving the position system."""
    labels, positions, k = structure(slots)
    rows = list(ids)
    mic, pos = labels[rows], positions[rows]
    counts = np.bincount(mic, minlength=k)
    if np.any(counts == 0):
        raise ValueError("Each microphone needs an observation")
    means = np.zeros((k,len(ids)))
    means[mic, np.arange(len(ids))] = 1/counts[mic]
    grouped = means @ pos
    residual = pos - grouped[mic]
    if pos.shape[1] and np.linalg.matrix_rank(residual) < pos.shape[1]:
        raise ValueError("Disconnected observation graph")
    # Centering the position columns implicitly applies I - mic @ means to the RHS.
    slope = np.linalg.solve(residual.T @ residual, residual.T)
    within = means[labels]
    extension = within + (positions-grouped[labels]) @ slope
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


def detail_model(slots, ids, y, reference):
    """Three-scale variant. Shrink only detail finer than the 50-band projection."""
    W, B = weights(slots, ids)
    r = reference[list(ids)]
    def predict(w, alpha):
        L = w*W + (1-w)*B
        return L @ (y-alpha*r) + alpha*reference
    broad = predict(.9,.6)
    fine = predict(.7,.2)
    q = coarse(broad) + fine-coarse(fine)
    if y.shape[-1] > 50:
        q -= .25*(fine-coarse(fine,50))
    q[list(ids)] = y
    return q


class Split(Fixed):
    policy = "split"
    note = ("Nine-take retrospective multiscale fit. Risk is departure from the additive "
            "control. No accuracy guarantee.")

    def __init__(self, slots, bands, tolerance, reference):
        if reference is None or len(slots) != 12 or set(slots) != set(GRID):
            raise ValueError(f"{self.policy} requires the four-mic study layout and a reference")
        super().__init__(slots, bands, tolerance, reference)

    def initial_layout(self):
        return tuple(self.slots.index(GRID[i]) for i in NINE)

    def estimate(self, ids, y):
        v = models(self.slots, ids, y, self.reference)
        return v["split"], {j: float(rms(q)) for j, q in enumerate(v["split"]-v["additive"])
                            if j not in ids}


class Detail(Split):
    policy = "detail"

    def estimate(self, ids, y):
        q = detail_model(self.slots, ids, y, self.reference)
        W, _ = weights(self.slots, ids)
        return q, {j: float(rms(row)) for j,row in enumerate(q-W@y) if j not in ids}
