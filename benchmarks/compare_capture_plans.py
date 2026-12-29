#!/usr/bin/env python3
"""Compare three recording strategies on the two published Soundwoofer grids.

Run from the One-IR-to-rule-them-all root with Python 3.10+ and no packages.
    python compare_capture_plans.py
    python compare_capture_plans.py --root /path/to/checkout --csv comparison.csv

Uses the two measured grids in revision 237ea0c8ffcd1eeea9207aab77417ac0bbc179ad.
No source WAVs required. Each method gets its own best common layout. We also
test them all on the same seven measured slots and select on one cabinet at
a time. All layout comparisons use exact squared distances on quantized data.
This is retrospective. The results describe band shapes, not physical accuracy
at unmeasured points or perceptual indistinguishability.
"""
import argparse
import csv
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from math import sqrt
from pathlib import Path
from statistics import median

# All slots in mic-major order. Each mic has start, middle, end.
IDS = (
    (331, 334, 332, 335, 337, 336, 338, 340, 339, 341, 343, 342),
    (344, 347, 345, 348, 350, 349, 351, 353, 352, 354, 356, 355),
)
MICS = ("Beta58", "E906", "SM7B", "X1A")
SLOTS = range(12)
SEVEN = (0, 2, 3, 7, 8, 9, 10)
METHODS = ("nearest", "interpolate", "additive")
PIN = {
    "audit/features.json": "b99003de7b8d1dd59a701c84f3ca8acede7d8a09ca980e404141f30f5342cd17",
    "audit/grid100.json": "a8a90cca4ef5df478bcae4867f9ec7917589fdc7b78baf7cb27f6cf88ca65c16",
    "resolution.csv": "ce3d37070fe2d551749f427dfdabb7684c45309a60a784cdba77b3693297a1a2",
}


def load(root, name):
    data = (root / "virt" / name).read_bytes()
    if sha256(data).hexdigest() != PIN[name]:
        raise SystemExit(f"Reference input differs from the study: {name}")
    return data.decode("utf-8")


def grouping(keep):
    return [tuple(i for i in keep if i // 3 == m) for m in range(4)]


def position_effects(groups):
    """Eliminate each mic's intercept, solve for two common position effects.

    The start effect is zero. Multiply the centered position normal equations
    by six to clear all group-size denominators. Each row of g is a linear
    combination of the 12 input labels. A singular system leaves positions
    unidentified and makes this layout inadmissible for the additive method.
    """
    h = [[0] * 2 for _ in range(2)]
    g = [[0] * 12 for _ in range(2)]
    for slots in groups:
        for i in slots:
            a = i % 3
            if a == 0:
                continue
            for j in slots:
                weight = 6 * (i == j) - 6 // len(slots)
                g[a-1][j] += weight
                if j % 3:
                    h[a-1][j % 3 - 1] += weight
    (a, b), (c, d) = h
    det = a*d - b*c
    if not det:
        return None
    effects = [[0] * 12, [d*x-b*y for x,y in zip(*g)], [a*y-c*x for x,y in zip(*g)]]
    return effects, det


def predictor(method, target, groups, fit):
    """Integer coefficients and common positive denominator for one prediction."""
    slots = groups[target // 3]
    w = [0] * 12
    if method == "nearest":
        # At a midpoint the lower coordinate wins a distance tie.
        w[min(slots, key=lambda x: abs(x-target))] = 1
        return w, 1
    if method == "interpolate":
        # Interpolate between brackets, otherwise hold the closest measured endpoint.
        left = max((x for x in slots if x < target), default=slots[0])
        right = min((x for x in slots if x > target), default=slots[-1])
        if left == right:
            w[left] = 1
            return w, 1
        w[left], w[right] = right-target, target-left
        return w, right-left
    effects, det = fit
    # Mean of observed (tone - position effect) for this mic, plus target effect.
    for j in SLOTS:
        w[j] = len(slots)*effects[target % 3][j] - sum(effects[i % 3][j] for i in slots)
    for i in slots:
        w[i] += det
    return w, len(slots)*det


def gram(grid):
    return [[sum(a*b for a,b in zip(x,y)) for y in grid] for x in grid]


def evaluate(method, keep, groups, fit, matrices, bands):
    errors = [[], []]
    for t in SLOTS:
        if t in keep:
            continue
        w, den = predictor(method, t, groups, fit)
        if den <= 0 or sum(w) != den or any(w[j] for j in SLOTS if j not in keep):
            raise ArithmeticError("Invalid predictor or hidden input used")
        w[t] = -den
        terms = [(i, u) for i,u in enumerate(w) if u]
        for n, G in enumerate(matrices):
            sq = sum(u*v*G[i][j] for i,u in terms for j,v in terms)
            errors[n].append(Fraction(sq, bands*den*den*10000**2))
    return errors


def summarize(method, cases, n, bands):
    worst = {k: tuple(max(e, default=0) for e in errors) for k, errors in cases.items()}
    best = min(cases, key=lambda k: (max(worst[k]), k))
    chosen = [min(cases, key=lambda k: (worst[k][i], k)) for i in (0,1)]
    row = dict(bands=bands, method=method, captures=n, layouts=len(cases),
               passing_2dB=sum(max(pair) <= 4 for pair in worst.values()),
               best_worst_db=sqrt(max(worst[best])),
               slots=" ".join(map(str, best)),
               Marshall_to_Peavey_db=sqrt(worst[chosen[0]][1]),
               Peavey_to_Marshall_db=sqrt(worst[chosen[1]][0]),
               fixed7_worst_db="", fixed7_median_db="", fixed7_passes="")
    if n == 7:
        values = [sqrt(x) for seq in cases[SEVEN] for x in seq]
        row.update(fixed7_worst_db=max(values), fixed7_median_db=median(values),
                   fixed7_passes=sum(x <= 4 for seq in cases[SEVEN] for x in seq))
    return row


def benchmark(root):
    coarse = json.loads(load(root, "audit/features.json"))
    grids = {25: [[coarse[i-1] for i in ids] for ids in IDS],
             100: json.loads(load(root, "audit/grid100.json"))}
    published = {(int(r["bands"]), int(r["recordings"])): r
                 for r in csv.DictReader(load(root, "resolution.csv").splitlines())}
    rows = []
    for bands, grid in grids.items():
        matrices = list(map(gram, grid))
        for n in range(4, 13):
            data = {method: {} for method in METHODS}
            for keep in combinations(SLOTS, n):
                groups = grouping(keep)
                if not all(groups):
                    continue
                fit = position_effects(groups)
                for method in METHODS:
                    if method == "additive" and fit is None:
                        continue
                    data[method][keep] = evaluate(method, keep, groups, fit, matrices, bands)
            for method, cases in data.items():
                if not cases:
                    continue
                row = summarize(method, cases, n, bands)
                if method == "additive":
                    ref = published[bands, n]
                    if (row["layouts"] != int(ref["connected"])
                        or row["passing_2dB"] != int(ref["shared_passing_2dB"])
                        or abs(row["best_worst_db"]-float(ref["best_worst_db"])) > 1e-10
                        or row["slots"] != ref["slots"]):
                        raise ArithmeticError(f"Published result mismatch at {bands} bands, n={n}")
                rows.append(row)
    if sum(r["method"] == "additive" for r in rows) != len(published):
        raise ArithmeticError("Incomplete layout enumeration")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--csv", type=Path, help="Optional new file for all budgets")
    args = parser.parse_args()
    rows = benchmark(args.root)
    print("Both grids. Each method chooses its own layout to minimize the worst omitted-slot RMS.")
    print("A budget of 12 retains every measurement and has zero prediction error by convention.")
    for bands in (25, 100):
        print(f"\n{bands} bands")
        for method in METHODS:
            group = [r for r in rows if r["bands"] == bands and r["method"] == method]
            minimum = min(r["captures"] for r in group if r["passing_2dB"])
            seven = next(r for r in group if r["captures"] == 7)
            print(f"{method:12}  minimum at 2 dB {minimum:2d}   best seven {seven['best_worst_db']:.4f} dB"
                  f"   fixed seven {seven['fixed7_passes']}/10 within 2 dB"
                  f"   median {seven['fixed7_median_db']:.4f} dB")
            print(f"              select on Marshall, fit Peavey {seven['Marshall_to_Peavey_db']:.4f} dB"
                  f"   reverse {seven['Peavey_to_Marshall_db']:.4f} dB")
    print("\nAll 14 published additive layout results reproduced.")
    if args.csv:
        with args.csv.open("x", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
