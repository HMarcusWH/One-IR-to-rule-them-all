"""Optional Lean review of selected source-bound RE2 normal-block handoffs."""
import argparse
import json
import os
from pathlib import Path

import numpy as np

from .audit import compare
from .bounds import X
from .engine import Engine, PIN
from .replay import cab, dataset
from .scales import NINE
from .transfer import TEN


def run(engine, grids):
    from encabulator_mcp.solver_composition import composition_solve

    cache, reports = {}, []
    # Numerator in the correction's denominator units. One band per distinct
    # transfer coefficient and layout. The other bands are not Lean claims.
    cases = [("ten", TEN, 1,4), ("split-broad", NINE, 1,2), ("detail-broad", NINE, 3,5),
             ("fine", NINE, 1,5)]
    for label, chosen, num, den in cases:
        ids = list(chosen)
        M = X[ids]
        y = np.rint(grids[100][:,ids,0]*10000).astype(int)
        for k, target in enumerate(cab):
            requests = {}
            rhs = M.T @ (den*y[k]-num*y[1-k])
            block = engine.normal_block(M.T @ M, rhs, requests)
            if set(requests) != {"original_conditions","reduced_conditions","integral_schur"}:
                raise ValueError("Incomplete formal handoffs")
            digests = {}
            for name, request in requests.items():
                key = json.dumps(request,sort_keys=True)
                if key not in cache:
                    print("Lean",label,target,name,flush=True)
                    solved = composition_solve(**request)
                    if not solved["objective_met"]:
                        raise ValueError("Unmet Lean handoff")
                    checked = composition_solve(**request,action="check",proof=solved["proof"])
                    if checked != solved["verification"] or not checked["formal"]:
                        raise ValueError("Lean replay mismatch")
                    cache[key] = checked
                verification = cache[key]
                claim = verification["conclusion"]
                if name == "integral_schur":
                    if (claim["image_member"],claim["cancelled"]) != (block["integral_member"],block["cancelled"]):
                        raise ValueError("Integral image or contraction mismatch")
                elif claim["certificate"]["bound"] != block[name.split("_")[0]]["bound"]:
                    raise ValueError("Chain bound mismatch")
                digests[name] = verification["request_sha256"]
            reports.append(dict(model=label,target=target,band=0,member=block["integral_member"],
                                cancelled=block["cancelled"],request_sha256=digests))
    return dict(re2=PIN, unique_requests=len(cache), blocks=reports)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--re2", type=Path, required=True)
    parser.add_argument("--lean", type=Path, required=True)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    os.environ.update(ENCABULATOR_LEAN=str(args.lean.resolve(strict=True)), LEAN_NUM_THREADS="1",
                      LEAN_IMPORT_WORKERS="1", LEAN_STACK_SIZE_KB="65536", MALLOC_ARENA_MAX="2")
    compare(run(Engine(args.re2),dataset(None)[0]), "formal_blocks.json", args.out)


if __name__ == "__main__":
    main()
