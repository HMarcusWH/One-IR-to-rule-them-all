"""One-microphone design thought experiment. No physical intermediate recordings."""
from fractions import Fraction as F
import json
from encabulator_mcp.shtuka import shtuka

def query(op,d):
    a=shtuka("solve",op,d)
    if not a["verified"] or shtuka("check",op,d,a["evidence"])!=a:
        raise ValueError("review mismatch")
    return a["evidence"]["result"]

def comparison():
    targets=[1,3,5,7]
    results=[]
    for degree in (1,2):
        def row(i):
            return [str(F(i,8)**d) for d in range(degree+1)]
        for sites in [[0,4,8],[0,2,4,6,8]]:
            source=dict(dimension=1,order=degree+1,
                        sites=[dict(at=str(F(i,8)),frame=dict(levels=[0],basis=[["1"]])) for i in sites])
            measurements=query("jets_erasure",dict(source=source,level=1))
            if measurements["measurements"]!=list(map(row,sites)):
                raise ValueError("jet convention changed")
            d=dict(measurements=dict(source=source,level=1),target=list(map(row,targets)),
                   costs=[1]*len(sites),loss=1,radius="1",max_error_squared="3")
            result=query("recovery_design",d)
            if result["parent"]!=measurements:
                raise ValueError("wrong jet parent")
            def worst(mask):
                losses=[mask]+[mask^(1<<j) for j in range(len(sites)) if mask&(1<<j)]
                facts=[p for m in losses for p in result["panels"][m]]
                if any("separator" in p for p in facts):
                    return None
                return str(max(F(p["gain_squared"]) for p in facts))
            result_row=dict(degree=degree,sites_eighths=sites,targets_eighths=targets,
                            common_dimension=measurements["common_dimension"],
                            all_sites_worst_squared_gain=worst((1<<len(sites))-1),
                            min_cost=result["minimum_cost"],
                            winners=[dict(sites_eighths=[i for j,i in enumerate(sites) if m&(1<<j)],
                                          worst_squared_gain=worst(m)) for m in result["winners"]])
            results.append(result_row)
    return results

if __name__=="__main__":
    print(json.dumps(comparison(),indent=2))
