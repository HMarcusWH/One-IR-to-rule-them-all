"""Integrity checks on the published summaries. For full replay see README.md."""
from pathlib import Path
import json
from hashlib import sha256
from math import comb

here = Path(__file__).resolve().parent
def read(name):
    return json.loads((here / (name+".json")).read_text(encoding="utf-8"))

if not __debug__:
    raise RuntimeError("Enable assertions")
for item in (here / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
    value,path = item.split("  ",1)
    assert sha256((here / path).read_bytes()).hexdigest() == value, path
r=read("results")
assert [x["total"] for x in r["layouts"]] == [comb(12,n) for n in range(13)]
assert sum(x["connected"] for x in r["layouts"])==1795
assert sum(x["connected_after_any_one_loss"] for x in r["layouts"])==217
assert not any(x["hindsight_per_slot_robust"] for x in r["layouts"])
assert r["layouts"][8]["hindsight_per_slot_best_no_loss"]["worst_db"]==2.426619
assert r["layouts"][9]["passing_no_loss"]["detail"]==[4014]
assert r["fixed"][0]["clean_db"]==1.916168
clean,*losses = r["phase_detail"]
assert clean["max_phase_db"] == 1.915714 and len(clean["scores"])==12
assert len(losses)==9 and sum(len(t["scores"]) for t in losses)==144
for a,b in zip(losses,r["fixed"][0]["cases"],strict=True):
    assert a["lost"]==b["lost"] and b["connected"] and b["passing_single_additions"]==[a["lost"]]
    assert a["max_model_db"]==b["worst_db"] and b["worst_slot"]==b["lost"]
    assert max(x["phase_db"] for x in a["scores"] if x["slot"]!=a["lost"])>2.
    assert max(x["phase_db"] for x in a["scores"])==a["max_phase_db"]
partial = read("partial")
assert (partial["connected_masks"], partial["disconnected_masks"]) == (1794, 2300)
assert (partial["connected_rows"], partial["partial_rows"], partial["blind_rows"]) == (8268, 4200, 12096)
assert partial["partial_passes"] == 62
assert partial["table_sha256"] == "a7eba24d3bcb6e508873d6c7e1e6a1b721690b45dd5cf313a39a54a3f2d0ba6e"
t=read("target")
assert t["operations"]==50 and set(t["refusals"])=={"9","12"}
assert [p["cost"] for p in t["probes"]]==[3,6,6,8,None]
assert all(p["corrupted_decoder"]=="invalid decoder" for p in t["probes"])
assert [p["min_cost"] for p in read("rail")]==[None,4,None,5]
assert min(x["sufficient_radius_db"] for x in read("perturb"))==0.05903615
n=read("normal")
assert n["membership"] is False
assert n["claim"]==read("normal-evidence")["conclusion"]
assert len(n["claim"]["schedules"])==2 and len(n["claim"]["premises"])==3
assert all(p["objective_met"] and p["formal"] for p in n["claim"]["premises"].values())
assert [p["obligation"] for p in n["claim"]["outstanding"]]==["theorem_8_2"]*2
print("Stored outputs agree with the reported development results.")
