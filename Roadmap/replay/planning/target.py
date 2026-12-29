"""Finite target-specific design. Use PR 76 on PYTHONPATH with a matching Rust worker."""
from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import numpy as np
from capture.bounds import X
from capture.replay import dataset
from capture.planner import rms
from capture.scales import NINE
from encabulator_mcp import shtuka as api
from encabulator_mcp.failures import ToolFailure

OPTIONS = [1,2,3,4,6,8,9,10]
OP = "recovery_design"

def problem(ids, targets, loss, cap):
    return dict(measurements=X[ids].astype(str).tolist(), costs=[1]*len(ids),
                target=X[targets].astype(str).tolist(), loss=loss, radius="1",
                max_error_squared=cap)

def expect_refusal(action):
    try:
        action()
    except ToolFailure as e:
        return str(e)[:160]
    raise ValueError("Unexpected acceptance")

def probe(targets, loss, cap):
    query = problem(OPTIONS,targets,loss,cap)
    answer = api.shtuka("solve",OP,query)
    evidence = answer["evidence"]
    if api.shtuka("check",OP,query,evidence) != answer or not answer["verified"]:
        raise ValueError("bad replay")
    result = evidence["result"]
    adversary = deepcopy(evidence)
    adversary["result"]["panels"][-1][0]["decoder"][0] = "99"
    changed = expect_refusal(lambda:api.shtuka("check",OP,query,adversary))
    # Independently aggregate all per-panel error bounds, then find all minimum-cost masks.
    panels = result["panels"]
    if len(panels)!=2**len(OPTIONS):
        raise ValueError("incomplete coverage")
    def chosen(m):
        return [v for i,v in enumerate(OPTIONS) if m & (1<<i)]
    def scenarios(m):
        return [m]+([m ^ (1<<i) for i in range(len(OPTIONS)) if m & (1<<i)] if loss else [])
    def panel_ok(t):
        return all("decoder" in p and Fraction(p["error_squared"])<=Fraction(cap)
                   for p in panels[t])
    good = [m for m in range(256) if all(panel_ok(t) for t in scenarios(m))]
    best = min((m.bit_count() for m in good),default=None)
    winners = [m for m in good if m.bit_count()==best]
    if best!=result["minimum_cost"] or winners!=result["winners"]:
        raise ValueError("minimum cost differs")
    rows = []
    grids = dataset(None)[0]
    for m in winners:
        max_db = {"additive":0., "quarter":0.}
        worst = Fraction(0)
        for t in scenarios(m):
            ids = chosen(t)
            for target, proof in zip(targets,panels[t],strict=True):
                w = np.array([Fraction(x) for x in proof["decoder"]],dtype=object)
                np.testing.assert_array_equal(w@X[ids],X[target])
                if w@w!=Fraction(proof["error_squared"]):
                    raise ValueError("gain mismatch")
                worst = max(worst,w@w)
                for grid in grids.values():
                    for k,y in enumerate(grid):
                        ref = grid[1-k]
                        base = w.astype(float) @ y[ids]
                        update = .25*(ref[target] - w.astype(float) @ ref[ids])
                        for name,q in [("additive",base),("quarter",base+update)]:
                            max_db[name] = max(max_db[name],float(rms(q-y[target])))
        rows.append(dict(mask=m,slots=chosen(m),worst_squared_gain=str(worst),
                         worst_db={k:round(v,6) for k,v in max_db.items()}))
    return dict(targets=targets,loss=loss,radius="1",cap_squared=cap,cost=best,
                corrupted_decoder=changed,winners=rows)

if __name__=="__main__":
    if not api.producer_available():
        raise ValueError("Use a matching PR 76 native worker")
    records = [probe(g,k,"3") for g in [[0],[0,5,7,11]] for k in (0,1)]
    records.append(probe([0],1,"299/100"))
    rejections = {}
    for ids in (list(NINE),list(range(12))):
        q = problem(ids,[0],1,"3")
        rejections[len(ids)] = expect_refusal(lambda:api.shtuka("solve",OP,q))
    print(json.dumps(dict(operations=api.describe()["count"],options=OPTIONS,
                          identities=api.identities(),refusals=rejections,probes=records),indent=2))
