"""Independent check of original-file counts for the Soundwoofer RE2 run.

Usage: python tools/verify_ir_limits.py [Soundwoofer-RE2-run.zip]
Inputs are the archived PCM Gram matrix, proposed directions and subset recipes.
No third-party packages. To rebuild the Gram matrix from the original WAVs or
replay the RE2 certificates, follow README.txt inside the results archive.
Use ordinary Python 3.10+ without -O. All thresholds concern continuous linear
mixtures of retained originals at fixed timing, with nonnegative gains summing
to one. Scores are Euclidean residual norms divided by target norm.

This script checks the reported unlimited-source counts independently and
adds one- and two-source limits. It does not measure perception.
"""
import csv
import hashlib
import itertools as it
import json
import sys
import zipfile
from pathlib import Path

if not __debug__:
    raise SystemExit("Use Python without -O")
from contextlib import nullcontext
base = Path(__file__).resolve().parents[1] / "pilot"
archive = Path(sys.argv[1]) if len(sys.argv)>1 else None
if archive and hashlib.sha256(archive.read_bytes()).hexdigest() != '7a57c377dc22afcda3fa30db8ed3602ce04361e5fe035ebfa3ed7c9badf60d26':
    raise SystemExit("Expected the original Soundwoofer-RE2-run.zip")
with (zipfile.ZipFile(archive) if archive else nullcontext()) as z:
    def data(name):
        if z is None:
            return (base / "data" / name).read_text(encoding="utf-8")
        return z.read('Soundwoofer-RE2/data/'+name).decode('utf8')
    G = [[int(v) for v in r] for r in json.loads(data('gram.json'))]
    proposals = json.loads(data('proposals.json'))
    exclusions = json.loads(data('exclusions.json'))
    keep = list(csv.DictReader(data('keep.csv').splitlines()))
    recipes = list(csv.DictReader(data('replacements.csv').splitlines()))
n = len(G)
assert n == 368 and all(len(r) == n for r in G)
I = range(n)
assert all(G[i][i] > 0 and all(G[i][j]==G[j][i] for j in I) for i in I)
D = [[G[i][i]+G[j][j]-2*G[i][j] for j in I] for i in I]
assert all(D[i][j]>0 for i,j in it.combinations(I,2))

def check_direction(t, blocked, weights, L):
    # y = sum(q_j * x_j) - L * x_t. Both upper and lower bounds use integer arithmetic.
    assert L>0 and t in blocked and sum(q for j,q in weights)==L
    assert all(1<=j<=n and j-1 not in blocked and q>0 for j,q in weights)
    r = [sum(row[j-1]*q for j,q in weights)-L*row[t] for row in G]
    yy = sum((r[j-1]-r[t])*q for j,q in weights)
    m = min(r[j]-r[t] for j in I if j not in blocked)
    # By convexity and Cauchy-Schwarz, squared error is at least m²/||y||².
    assert yy>0
    return m,yy

directions=[check_direction(t,{t},proposals['rows'][t],proposals['den']) for t in I]

def impossible(t, bound, pct):
    m,yy=bound
    return m>0 and m*m*10000 > pct*pct*G[t][t]*yy

def unlimited(pct):
    forced = {t for t in I if impossible(t,directions[t],pct)}
    used = set()
    for item in exclusions:
        if item['pct'] != pct:
            continue
        t=item['target']-1
        pair={i-1 for i in item['excluded']}
        assert len(pair)==2 and pair.issubset(I) and pair.isdisjoint(used|forced)
        assert impossible(t,check_direction(t,pair,item['weights'],proposals['den']),pct)
        used.update(pair)
    lower = len(forced)+len(used)//2
    retained = {int(r['id'])-1 for r in keep if int(r['limit_pct'])==pct and int(r['keep'])}
    assert retained.issubset(I) and lower==len(retained)
    blocked=set(I)-retained
    for t in blocked:
        rows=[r for r in recipes if int(r['limit_pct'])==pct and int(r['target'])==t+1]
        weights=[(int(r['source']),int(r['weight_numerator'])) for r in rows]
        L,={int(r['weight_denominator']) for r in rows}
        _,yy=check_direction(t,blocked,weights,L)
        assert yy*10000 <= pct*pct*G[t][t]*L*L
    return lower

def capped(pct):
    # Every individually forced target stays even with an unlimited source count.
    # Enumerate feasible singles and all pairs for the remaining targets.
    possible=[t for t in I if not impossible(t,directions[t],pct)]
    assert len(possible)<=26
    singles={}
    pairs={}
    for t in possible:
        limit=G[t][t]*pct*pct
        hits={i for i in I if i!=t and D[t][i]*10000<=limit}
        if hits:
            singles[t]=[(i,) for i in sorted(hits)]
        options=singles.get(t,[])[:]
        # If either endpoint works the pair adds no new removable subset.
        ids=[i for i in I if i!=t and i not in hits]
        for i,j in it.combinations(ids,2):
            # Project x_t on the segment from x_i to x_j. For interior
            # weights w=p/(2q), the minimum squared residual is a-p²/(4q).
            a=D[t][i]
            q=D[i][j]
            p=a+q-D[t][j]
            if 0<p<2*q and 10000*(4*a*q-p*p)<=4*q*limit:
                options.append((i,j))
        if options:
            pairs[t]=options
    for cap,choices in [(1,singles),(2,pairs)]:
        assert len(choices)<=10
        # The first success proves maximal removal since we exhaust every larger size.
        for size in range(len(choices),-1,-1):
            solution=None
            for ids in it.combinations(choices,size):
                omit=set(ids)
                feasible={t:next((s for s in choices[t] if omit.isdisjoint(s)),None) for t in ids}
                if all(feasible.values()):
                    solution=feasible
                    break
            if solution is not None:
                break
        print(f"  At most {cap} source(s): keep {n-size}. One set of substitutions (IDs start at 1)")
        for t,s in solution.items():
            w=0.0 if len(s)==1 else (D[t][s[0]]+D[s[0]][s[1]]-D[t][s[1]])/(2*D[s[0]][s[1]])
            example = str(s[0]+1) if len(s)==1 else f"{s[0]+1} ({1-w:.5%}) + {s[1]+1} ({w:.5%})"
            print(f"    {t+1} <- {example}")
for pct in (10,20):
    print(f"Maximum relative waveform error {pct}%")
    capped(pct)
    print(f"  Unlimited sources: keep {unlimited(pct)}")
