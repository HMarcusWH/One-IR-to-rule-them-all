"""Replay the comparison restricted to individual source WAVs using the same PCM Gram matrix."""
import csv,math
from check import read,G,n,U,P,parse,dot,add
def finite():
    data=read('proposals.json')
    L=data['den']
    def floor_bound(i,excluded,probe,p):
        y=add(parse(probe,U-excluded,L),{i:-L})
        q=dot(y,y)
        c=dot(y,{i:1})
        m=min(dot(y,{j:1})-c for j in U-excluded)
        return m>0 and q>0 and 10000*m*m>p*p*G[i][i]*q
    for p in (10,20):
        forced={i for i in U if floor_bound(i,{i},data['rows'][i],p)}
        pairs=set()
        for w in read('exclusions.json'):
            if w['pct']!=p:continue
            i=w['target']-1
            ex={j-1 for j in w['excluded']}
            assert len(ex)==2 and i in ex and ex<=U and ex.isdisjoint(pairs|forced)
            assert floor_bound(i,ex,w['weights'],p)
            pairs.update(ex)
        W={}
        for w in csv.DictReader((P/'finite_recipes.csv').open()):
            if int(w['limit_pct'])!=p:continue
            assert int(w['weight_denominator'])==L
            W.setdefault(int(w['target'])-1,[]).append((int(w['source']),int(w['weight_numerator'])))
        K=U-set(W)
        assert len(K)==len(forced)+len(pairs)//2 and forced<=K
        for i,row in W.items():
            r=add(parse(row,K,L),{i:-L})
            assert 10000*dot(r,r)<=p*p*G[i][i]*L**2
        print(p,'percent, individual targets only. Minimum',len(K))
        if p==20:
            i,j=347,264
            assert i in W and j in K
            r=add(parse(W[i],K,L),{i:-L})
            t={i:85,j:15}
            assert 10000*85**2*dot(r,r)>p*p*L**2*dot(t,t)
            print('Source 348 alone',100*math.sqrt(dot(r,r)/G[i][i])/L,'percent')
            print('85% source 348, 15% source 265',100*85*math.sqrt(dot(r,r)/dot(t,t))/L,'percent')
if __name__=='__main__':finite()
