"""Check stored study summaries. Uses saved summaries without reading the original audio."""
from hashlib import sha256
import json
from pathlib import Path
import numpy as np
from collections import Counter

if not __debug__:
    raise RuntimeError("Enable assertions")
folder = Path(__file__).resolve().parent
for item in (folder / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
    value, path = item.split("  ", 1)
    assert sha256((folder / path).read_bytes()).hexdigest() == value, path

read=lambda name:json.loads((folder/name).read_text(encoding="utf-8"))
x=read("results.json")
r=x["rows"]
l=read("lapses.json")
assert {i["id"] for i in r}==set(range(1,369)) and len(r)==368
assert len(l)==2944 and Counter(i['mistake_at'] for i in l)=={i:368 for i in range(1,9)}
f={i["id"]:i['family'] for i in r}
assert len(set(f.values()))==31
for item in r:
    assert len(item['choices'])==len(set(item['choices']))==9
    assert item['selected'] in item['choices']
    assert all(f[q]!=item['family'] for q in item['choices'])
a,b,c=np.array([[i[k] for k in ('adaptive','fixed','best_available')] for i in r]).T
assert np.all(np.minimum(a,b)>=c) and c.min()>2
assert ((a<b).sum(),(a==b).sum(),(a>b).sum())==(186,170,12)
assert ((a-c<=.5).sum(),(b-c<=.5).sum())==(157,83)
assert ((a==c).sum(),(b==c).sum())==(63,19)
assert (np.array(x['shortening_db'])>2).sum()==116
assert len(x['shortening_db'])==368
assert [round(np.median(v),3) for v in [a,b,c]]==[4.883,5.301,4.164]
assert [sum(q[key]-q['best_available']<=.5 for q in l)
        for key in ('adaptive','fixed','best_auditioned')]==[577,127,1165]
for k in range(1,9):
    cases=[i for i in l if i['mistake_at']==k]
    assert set(f)=={i['id'] for i in cases}
    assert all(i['best_available']<=i['best_auditioned']<=i["adaptive"] for i in cases)
print("All row counts, exclusions, score summaries and simulated lapses checked.")
