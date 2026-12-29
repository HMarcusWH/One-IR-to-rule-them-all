"""An online additive planner. The only target input is the chronological observation map."""
from dataclasses import dataclass
from itertools import combinations
from math import comb, isfinite
import numpy as np


def rms(x):
    return np.sqrt(np.mean(np.square(x), axis=-1))


def design(slots):
    """Use one column per mic and one per position except the first position."""
    if len(set(slots)) != len(slots) or not slots:
        raise ValueError("Provide unique (microphone, position) slots")
    mics = list(dict.fromkeys(m for m, _ in slots))
    pos = list(dict.fromkeys(p for _, p in slots))
    X = np.array([[int(m == v) for v in mics] + [int(p == v) for v in pos[1:]]
                  for m, p in slots], dtype=float)
    if np.linalg.matrix_rank(X) < X.shape[1]:
        raise ValueError("The requested mic-position graph must be connected")
    return X


def fit(X, ids, y):
    """Return all linear predictions and the Jacobian with respect to the readings."""
    M = X[list(ids)]
    if np.linalg.matrix_rank(M) != X.shape[1]:
        raise ValueError("Unidentified layout")
    W = X @ np.linalg.solve(M.T @ M, M.T)
    return W @ y, W


def seed_layout(X, reference=None):
    """Plan a connected seed with one residual degree of freedom, where possible."""
    n, rank = X.shape
    count = min(rank + 1, n)
    if count == n:
        return tuple(range(n))
    if comb(n, count) <= 5000:
        best = None
        for ids in combinations(range(n), count):
            M = X[list(ids)]
            if np.linalg.matrix_rank(M) < rank:
                continue
            W = X @ np.linalg.solve(M.T @ M, M.T)
            missing = sorted(set(range(n)) - set(ids))
            if reference is None:
                # Geometric uncertainty under constant independent measurement noise.
                loss = (W[missing] ** 2).sum(axis=1)
            else:
                loss = rms(W[missing] @ reference[list(ids)] - reference[missing])
            key = (round(float(max(loss)), 9), ids)
            if best is None or key < best:
                best = key
        return best[1]
    # Larger designs get a geometry-only seed. Prefer rank gains, then maximum leverage.
    ids = []
    while len(ids) < count:
        M = X[ids]
        H = M.T @ M + np.eye(rank) * 1e-8
        gain = np.sum(X * np.linalg.solve(H, X.T).T, axis=1)
        if len(ids) < rank:
            candidates = [i for i in range(n) if i not in ids and
                          np.linalg.matrix_rank(X[ids + [i]]) > len(ids)]
        else:
            candidates = [i for i in range(n) if i not in ids]
        ids.append(max(candidates, key=lambda i: (round(float(gain[i]), 7), -i)))
    return tuple(ids)


@dataclass
class Decision:
    status: str
    next_id: int | None
    risk: dict
    profiles: np.ndarray | None = None
    guard_error: float | None = None

    @property
    def worst(self):
        return max(self.risk.values(), default=None)


class Planner:
    """The stop rule is a heuristic. The guard checks one actual prospective prediction."""

    def __init__(self, slots, bands=25, tolerance=2.0, reference=None):
        self.slots = tuple(slots)
        self.X = design(self.slots)
        self.bands = bands
        self.tolerance = float(tolerance)
        if not isfinite(self.tolerance) or self.tolerance <= 0 or bands not in (25, 100):
            raise ValueError("Use a positive finite tolerance and 25 or 100 bands")
        self.reference = None if reference is None else np.array(reference, float, copy=True)
        if self.reference is not None and (self.reference.shape != (len(slots), bands)
                                           or not np.isfinite(self.reference).all()):
            raise ValueError("Reference must be a complete matching calibration grid")
        self.seed = self.initial_layout()

    def initial_layout(self):
        return seed_layout(self.X, self.reference)

    def extension(self, ids, y):
        return fit(self.X, ids, y)

    def estimate(self, ids, y):
        """Residual scale, locally shrunk by two global residual degrees of freedom."""
        X = self.X
        predicted, W = self.extension(ids, y)
        resid = (rms(y - predicted[list(ids)])) ** 2
        df = len(ids) - X.shape[1]
        if df < 1:
            raise ValueError("No residual degrees of freedom")
        variance = float(resid.sum() / df)
        hat = np.diag(W[list(ids)])
        prior = np.zeros(len(X))
        if self.reference is not None:
            prior = rms(W @ self.reference[list(ids)] - self.reference)
        scores = {}
        for j, (mic, _) in enumerate(self.slots):
            if j in ids:
                continue
            same = [k for k, i in enumerate(ids) if self.slots[i][0] == mic]
            local_df = max(0.0, float(np.sum(1 - hat[same])))
            local = (2 * variance + resid[same].sum()) / (2 + local_df)
            score = max(float(prior[j]), float(np.sqrt(local * (1 + W[j] @ W[j]))))
            scores[j] = round(score, 9)
        predicted[list(ids)] = y
        return predicted, scores

    @staticmethod
    def largest(scores):
        return max(scores, key=lambda j: (scores[j], -j))

    def decide(self, observed):
        """Insert observations in the order actually acquired. Ignore no supplied values."""
        ids = tuple(observed)
        if any(not isinstance(i, int) or i not in range(len(self.slots)) for i in ids):
            raise ValueError("Unknown observation index")
        y = np.array(list(observed.values()), float)
        if ids and (y.shape != (len(ids), self.bands) or not np.isfinite(y).all()):
            raise ValueError("Each observation must be a finite tone vector")
        if len(ids) == len(self.slots):
            return Decision("complete", None, {}, y[np.argsort(ids)])
        for j in self.seed:
            if j not in ids:
                return Decision("seed", j, {})
        prediction, scores = self.estimate(ids, y)
        guard = None
        if set(self.seed) <= set(ids[:-1]):
            previous, old = self.estimate(ids[:-1], y[:-1])
            if max(old.values()) <= self.tolerance and self.largest(old) == ids[-1]:
                guard = float(rms(previous[ids[-1]] - y[-1]))
        candidate = self.largest(scores)
        if max(scores.values()) > self.tolerance:
            return Decision("measure", candidate, scores, prediction, guard)
        if guard is not None and guard <= self.tolerance:
            return Decision("provisional_stop", None, scores, prediction, guard)
        return Decision("guard", candidate, scores, prediction, guard)


def acquire(planner, read):
    """Stop calling read as soon as the policy stops. Never accept a matrix of target labels."""
    observed = {}
    trace = []
    while True:
        step = planner.decide(observed)
        trace.append((tuple(observed), step))
        if step.next_id is None:
            return observed, trace
        j = step.next_id
        if j in observed:
            raise RuntimeError("Planner requested an already measured slot")
        observed[j] = np.asarray(read(j), dtype=float).copy()
