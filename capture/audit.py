"""Recompute exact layout bounds, RE2 checks and frozen holdout scores."""
import argparse
from fractions import Fraction
import json
from pathlib import Path

import numpy as np

from .soundwoofer import add_pack_argument
from .bounds import X, enumerate_layouts, inverse
from .engine import Engine, PIN, ROOT, verify_fits
from .planner import acquire
from .replay import cab, dataset, factorize
from .session import evaluate
from .transfer import GRID, TEN, Transfer


def corrected_fits(y, reference, curves):
    """Solve on 4*target - reference in integer units. Verify every fitted band."""
    d, V, H = inverse(TEN)
    ids = list(TEN)
    raw = np.rint(10000*y[ids]).astype(int)*4 - np.rint(10000*reference[ids]).astype(int)
    g = X[ids].T @ raw
    pts = V @ g
    expected = ((X @ pts).astype(float)/(10000*d) + reference)/4
    np.testing.assert_allclose(curves[[0, 4]], expected[[0, 4]], atol=1e-10, rtol=0)
    factor = factorize(H)
    fits = [dict(h=H.tolist(), g=grad.tolist(), x=[str(Fraction(v, d)) for v in point],
                 factor=factor) for grad, point in zip(g.T, pts.T, strict=True)]
    return fits, H, g


def audit(grids, engine=None, ledger=None):
    result, factors = enumerate_layouts(grids, ledger)
    fits, scores, blocks = [], [], []
    for bands, grid in grids.items():
        for k, name in enumerate(cab):
            y, reference = grid[k], grid[1-k]
            model = Transfer(GRID, bands, 2., reference)
            measured, steps = acquire(model, y.__getitem__)
            curves = steps[-1][1].profiles
            if tuple(measured) != TEN:
                raise ValueError("Unexpected acquisition order")
            checked, H, g = corrected_fits(y, reference, curves)
            fits.extend(checked)
            if engine:
                blocks.append(dict(target=name, bands=bands, band_index=0,
                                   report=engine.normal_block(H, g[:, 0])))
            report = evaluate(GRID, curves, measured, y.__getitem__, 2., render=True)
            scores.append(dict(target=name, bands=bands,
                               worst_db=round(report["worst_db"], 6),
                               exported_db=round(report["worst_exported_db"], 6)))
    verify_fits(factors, fits, engine.root if engine else None)
    result.update(scores=scores, normal_matrices=len(factors), verified_fits=len(fits))
    if engine:
        result.update(re2=PIN, blocks=blocks)
    return result


def compare(document, name, output, *, section=None):
    text = json.dumps(document, indent=2, ensure_ascii=False, allow_nan=False)+"\n"
    if output:
        output.mkdir(exist_ok=True, parents=True)
        with (output/(f"{section}.json" if section else name)).open("x", encoding="utf-8") as file:
            file.write(text)
    else:
        expected = json.loads((ROOT/"benchmarks"/name).read_text(encoding="utf-8"))
        if section:
            expected = expected[section]
            name += f" ({section})"
        if json.loads(text) != expected:
            raise ValueError(f"Replay differs from {name}")
        print("Matched", name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    add_pack_argument(parser)
    parser.add_argument("--re2", type=Path, help="Pinned source with a built native MCP binary")
    parser.add_argument("--ledger", type=Path, help="Write all constraints as JSONL")
    parser.add_argument("--out", type=Path, help="Write new reports instead of comparing")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Use Python with assertions enabled")
    engine = Engine(args.re2) if args.re2 else None
    grids, _ = dataset(args.pack)
    if args.ledger:
        with args.ledger.open("x", encoding="utf-8", newline="") as file:
            result = audit(grids, engine, file)
    else:
        result = audit(grids, engine)
    if engine:
        compare(dict(re2=result.pop("re2"), blocks=result.pop("blocks")), "normal_blocks.json", args.out)
    compare(result, "transfer_bounds.json", args.out)


if __name__ == "__main__":
    main()
