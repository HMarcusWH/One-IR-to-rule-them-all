"""Frozen ten-take experiment. No target samples enter layout selection."""
import numpy as np

from .planner import Decision, Planner, fit, rms

GRID = tuple((mic, pos) for mic in ("Beta58", "E906", "SM7B", "X1A")
             for pos in ("start", "middle", "end"))
TEN = tuple(i for i in range(12) if i not in (0, 4))


def predict(X, ids, y, reference, alpha):
    """Transfer only the part of the calibration grid the same fit misses."""
    if not np.isfinite(alpha) or not 0 <= alpha <= 1:
        raise ValueError("alpha must be in [0,1]")
    baseline, weights = fit(X, ids, y)
    delta = reference - weights @ reference[list(ids)]
    curves = baseline + alpha * delta
    curves[list(ids)] = y
    return curves, delta


class Fixed(Planner):
    def decide(self, observed):
        # Reuse input validation, seed ordering and the full-grid result.
        step = super().decide(observed)
        if step.profiles is not None and step.risk:
            return Decision("provisional_stop", None, step.risk, step.profiles)
        return step


class Transfer(Fixed):
    policy = "ten"
    note = ("Retrospective fixed layout. Risk is correction size only. "
            "No error guarantee or tolerance-based stop.")

    def __init__(self, slots, bands, tolerance, reference, alpha=.25):
        if len(slots) != 12 or set(slots) != set(GRID) or reference is None:
            raise ValueError("ten requires the complete four-mic study layout and a reference")
        if not np.isfinite(alpha) or not 0 <= alpha <= 1:
            raise ValueError("alpha must be in [0,1]")
        super().__init__(slots, bands, tolerance, reference)
        self.alpha = alpha

    def initial_layout(self):
        return tuple(self.slots.index(GRID[i]) for i in TEN)

    def estimate(self, ids, y):
        curves, delta = predict(self.X, ids, y, self.reference, self.alpha)
        return curves, {j: float(self.alpha*rms(row)) for j, row in enumerate(delta) if j not in ids}
