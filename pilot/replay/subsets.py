"""Generate and validate the two subset constructions and obstructions, using 1-based archive IDs."""
import sys, subprocess, json, math
from fractions import Fraction as F
import numpy as np
from prepare import DATA, ROOT, DEN, propose, csvout, load
GROUPS=[
 (10,[(9,10),(225,226)],[9,225]),
 (20,[(11,12),(143,146),(243,167),(225,226),(273,271),(346,347)],
  [9,10,12,71,96,108,143,167,191,204,216,218,225,232,259,271,298,337,346,348])]
def project(G,t,banned):
    ids=sorted(set(range(1,369))-set(banned))+[t]
    assert t in banned
    mat=G[np.ix_(np.array(ids)-1,np.array(ids)-1)]
    sup=propose(len(ids)-1,mat/G.max())
    return [(ids[k-1],w) for k,w in sup]
def verifyLower(h,energy,pct):
    norm=int(h['normalNormSquared'])
    m=int(h['minProjection'])
    assert m>1 and norm>0
    assert (m-1)**2 *10000>norm*energy*pct*pct
    assert F(m*m,norm)==F(h['lowerSSE'])
def run(repo,zfile):
    X,meta=load(zfile)
    G=X@X.T
    cert=json.loads((DATA/'certificates.json').read_text())
    proposals=[]
    for pct,pairs,omit in GROUPS:
        for t,b in pairs:
            proposals.append(dict(pct=pct,excluded=[t,b],target=t,weights=project(G,t,[t,b])))
    (DATA/'exclusions.json').write_text(json.dumps(proposals)+'\n')
    path=DATA/'exclusion_proofs.json'
    subprocess.run(['node',ROOT/'replay/check.mjs',repo,'groups','0',path],check=True)
    exclusions=json.loads(path.read_text())
    table=[]; rec=[]; conflicts=[]; summary=[]
    for pct,pairs,omit in GROUPS:
        forced=set()
        for r in cert:
            t=r['target']
            if 10000*F(r['hull']['lowerSSE'])>int(r['energy'])*pct**2:
                verifyLower(r['hull'],int(r['energy']),pct)
                forced.add(t)
        used=set()
        for t,b in pairs:
            assert not ({t,b}&(forced|used)) and t!=b
            used.update([t,b])
            [result]=[x for x in exclusions if x['pct']==pct and x['excluded']==[t,b] and x['target']==t]
            verifyLower(result['hull'],int(G[t-1,t-1]),pct)
            lower=math.sqrt(F(result['hull']['lowerSSE'])/int(G[t-1,t-1]))
            conflicts.append(dict(limit_pct=pct,target=t,also_excluded=b,error_lower_pct=lower*100))
        lower=len(forced)+len(pairs)
        kept=set(range(1,369))-set(omit)
        assert lower==len(kept) and forced<=kept
        maximum=0
        for t in range(1,369):
            if t not in kept:
                w=project(G,t,omit) if pct==20 else [(10 if t==9 else 226,DEN)]
                assert sum(q for i,q in w)==DEN and all(q>0 and i in kept for i,q in w)
                r=w+[(t,-DEN)]
                energy=int(G[t-1,t-1])
                sq=sum(int(G[i-1,j-1])*u*v for i,u in r for j,v in r)
                assert 0<sq*10000<=energy*DEN**2*pct**2
                err=math.sqrt(sq/energy)/DEN
                # Check also after a 24-bit round-trip from the stored recipes.
                full=sum(X[i-1].astype(object)*q for i,q in w)
                rounded=np.asarray((2*full+DEN)//(2*DEN),dtype=np.int64)
                delta=rounded-X[t-1]
                assert int(delta@delta)*10000<=energy*pct**2
                maximum=max(maximum,err)
                rec.extend([dict(limit_pct=pct,target=t,source=i,weight_numerator=q,weight_denominator=DEN,fit_error_pct=100*err) for i,q in w])
            table.append(dict(limit_pct=pct,id=t,filename=meta[t-1]['filename'],keep=int(t in kept),individually_required=int(t in forced)))
        summary.append(dict(limit_pct=pct,individually_required=len(forced),disjoint_pairs=len(pairs),minimum_kept=lower,omitted=len(omit),worst_replacement_pct=maximum*100))
    print(summary)
    for name,data in [('minimum_sets',summary),('keep',table),('replacements',rec),('conflicts',conflicts)]:csvout(name+'.csv',data)
if __name__=='__main__':run(*sys.argv[1:3])
