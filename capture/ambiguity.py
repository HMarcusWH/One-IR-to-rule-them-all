"""Active queries among a finite set of masked reconstruction candidates."""
from collections import Counter

import numpy as np

from .planner import Planner, rms
from .scales import models, weights


def select(variants, risk, ids, engine=None):
    """Minimize the largest indistinguishable group. Prefer the larger risk on ties."""
    baseline = variants["additive"]
    bins = {key: np.rint(2*rms(q-baseline)).astype(int).tolist() for key,q in variants.items()}
    ordered = sorted(risk, key=lambda j: (-risk[j], j))
    costs = {j: i for i,j in enumerate(ordered)}
    groups = {j: max(Counter(seq[j] for seq in bins.values()).values()) for j in risk}
    choice = min(ordered, key=lambda j: (groups[j], costs[j]))
    separated = groups[choice] < len(bins)
    if engine is not None:
        checked = engine.distinguish(bins, costs, ids)
        if checked != (choice if separated else None):
            raise ValueError("Local query and RE2 disagree")
    return choice, groups, separated


class Ambiguity(Planner):
    policy = "ambiguity"
    note = ("Finite-model disagreement with a prospective guard. Risk is heuristic. "
            "Agreement on a menu does not imply acoustic accuracy.")

    def __init__(self, slots, bands, tolerance, reference, engine=None):
        if len(slots) > 64:
            raise ValueError("The finite query menu supports up to 64 slots")
        super().__init__(slots, bands, tolerance, reference)
        self.engine = engine
        self.queries = []

    def extension(self, ids, y):
        W, _ = weights(self.slots, ids)
        return W @ y, W

    def estimate(self, ids, y):
        _, scores = super().estimate(ids, y)
        variants = models(self.slots, ids, y, self.reference)
        q = variants["split"]
        risk = {j: max(score, float(rms(q[j]-variants["additive"][j])))
                for j, score in scores.items()}
        selected, groups, separated = select(variants, risk, ids, self.engine)
        # Planner.decide also reevaluates the preceding model to check its guard.
        if not self.queries or len(ids) > self.queries[-1]["takes"]:
            self.queries.append(dict(takes=len(ids), candidate=selected,
                                     largest_group=groups[selected], separated=separated,
                                     re2=self.engine is not None))
        return q, Menu(risk, selected)

    @staticmethod
    def largest(scores):
        return scores.selected


class Menu(dict):
    def __init__(self, scores, selected):
        super().__init__(scores)
        self.selected = selected
