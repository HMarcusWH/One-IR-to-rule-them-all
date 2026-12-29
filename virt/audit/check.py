"""Independent integer verification of the supplied certificates. Needs Python 3 and Node 24."""
import sys,json,math,subprocess
from fractions import Fraction as F
from pathlib import Path
asserts=__debug__
if not asserts:raise SystemExit('Python assertions must be enabled')
P=Path(__file__).resolve().parent
def read(n):return json.loads((P/n).read_text())
G=[[int(a) for a in r]for r in read('gram.json')]
n=len(G);U=set(range(n))
assert n==368 and all(len(r)==n and r[i]>0 and all(r[j]==G[j][i] for j in U) for i,r in enumerate(G))
checks={'lp':[],'ldl':[]}
def minimum(v):
 m=min(v)
 checks['lp'].append(([str(q)for q in v],str(m)))
 return m
def pd(S):
 # Supply an exact rational factor. RE2 reconstructs every entry and checks the signs.
 L=[];D=[]
 for i,row in enumerate(S):
  v=[]
  for j in range(i):
   v.append((F(row[j])-sum(x*y*z for x,y,z in zip(v,L[j],D)))/D[j])
  D.append(F(row[i])-sum(x*x*d for x,d in zip(v,D)))
  L.append(v+[F(1)]+[F(0)]*(len(S)-i-1))
 checks['ldl'].append((S,dict(lower=[list(map(str,v))for v in L],diagonal=list(map(str,D)))))
def parse(items,allowed,mass=None):
 w={k-1:v for k,v in items}
 assert set(w)<=allowed and len(w)==len(items) and all(type(v)==int and v>0 for v in w.values())
 assert mass is None or sum(w.values())==mass
 return w
def add(a,b,m=1,d=1):
 return {i:m*a.get(i,0)+d*b.get(i,0) for i in a.keys()|b.keys()}
def dot(a,b):
 return sum(u*v*G[i][j] for i,u in a.items() for j,v in b.items())
def wave():
 data=read('wave.json'); L=data['mass'];D=data['probe_mass']
 assert L>0 and D>0
 for case in data['cases']:
  p=case['limit']; F0=set(); used=set()
  for length,key in [(1,'forced'),(2,'pairs')]:
   for w in case[key]:
    E={i-1 for i in w['exclude']}
    assert len(E)==length and E<=U and E.isdisjoint(used|F0)
    t=parse(w['target'],E,L)
    z=parse(w['extra'],F0)
    h=parse(w['probe'],U-E,D)
    # Y = LD * (probe - target); the probe need not be optimal.
    Y=add(h,t,L,-D)
    r=[sum(G[j][i]*v for i,v in Y.items()) for j in range(n)]
    base=sum(r[i]*v for i,v in t.items())
    m=minimum([L*r[j]-base for j in sorted(U-E)])
    y2=sum(r[i]*v for i,v in Y.items())
    q=add(t,z)
    assert m>0 and y2>0 and 10000*m*m>p*p*y2*dot(q,q), (p,key,E)
    if length==1:F0.update(E)
    else:used.update(E)
  O=[k-1 for k in case['omitted']];K=U-set(O)
  assert len(set(O))==len(O) and set(O)<=U and len(K)==len(F0)+len(used)//2
  R=[];B=[]
  assert len(case['recipes'])==len(O)==len(case['shift'])
  for i,w,b in zip(O,case['recipes'],case['shift']):
   r=add({i:L},parse(w,K,L),1,-1);R.append(r)
   u=parse(b,K);B.append(u)
   assert minimum([dot(add({i:L},u),{k:1}) for k in sorted(K)])>=0
  S=case['S']; H=case['Sden']
  scales=[math.isqrt(G[i][i]) for i in O]
  assert H>0 and len(S)==len(O) and all(len(row)==len(O) for row in S)
  for a,i in enumerate(O):
   for b,j in enumerate(O):
    t=p*p*(L*L*G[i][j]-dot(B[a],B[b]))-10000*dot(R[a],R[b])
    assert S[a][b]==S[b][a] and H*t>=p*p*L*L*scales[a]*scales[b]*S[a][b]
  pd(S)
  print('Wave',p,'percent. Forced',len(F0),'disjoint pairs',len(used)//2,'minimum',len(K),flush=True)
def recheck():
 checks['fits']=read('fits.json')
 for row in checks['fits']:
  pd(row['h']); row['factor']=checks['ldl'].pop()[1]
 subprocess.run(['node',P/'re2.mjs'],input=json.dumps(checks).encode(),check=True)
def tone():
 T=read('features.json')
 assert len(T)==n and all(len(r)==25 for r in T)
 # Exact minimax errors if the model may retain only one or two original shapes.
 D=[[sum((a-b)**2 for a,b in zip(x,y))for y in T] for x in T]
 err,best=min((max(row),i) for i,row in enumerate(D))
 print('Single best minimax anchor',best+1,math.sqrt(err)/50000,'dB')
 lo,den=err,1;chosen=[best]
 order=sorted(U,key=lambda j:-sum(D[j]))
 for i in range(n):
  for j in range(i+1,n):
   q=D[i][j]
   if q==0:continue
   num=0
   for k in order:
    a,b=D[i][k],D[j][k]
    p=a+q-b
    num=max(num,4*q*min(a,b) if p<=0 or p>=2*q else 4*a*q-p*p)
    if num*den>=lo*4*q:break
   else:lo,den,chosen=num,4*q,[i+1,j+1]
 print('Best minimax segment',chosen,math.sqrt(lo/den)/50000,'dB')
 for item in read('caps.json'):
  M=read('../models/'+item['model'])
  K={int(j)-1 for j in M['anchors']}
  assert K<=U and all(T[i]==M['anchors'][str(i+1)] for i in K)
  eps=F(str(M['limit_db']))*50000
  assert eps.denominator==1
  eps=int(eps);L=M['den'];mx=0
  for i,t in enumerate(T):
   w=parse(M['recipes'][str(i+1)],K,L)
   if i in K:assert w=={i:L}
   d2=sum((sum(T[j][a]*v for j,v in w.items())-L*t[a])**2 for a in range(25))
   assert d2<=(L*eps)**2
   mx=max(mx,d2)
  # A point within epsilon must include at least one source in every associated cap.
  load=[F(0)]*n;total=F(0)
  def cap(t,v):
   assert len(v)==25 and 1<=t<=n
   r2=sum(a*a for a in v)*eps**2;assert r2>0
   base=sum(x*y for x,y in zip(T[t-1],v))
   score=[sum(x*y for x,y in zip(row,v))-base for row in T]
   outside=[];inside=set()
   for j,q in enumerate(score):
    if q<=0 or q*q<=r2:inside.add(j)
    else:outside.append(q)
   m=minimum(outside)
   assert m>0 and m*m>r2
   return inside
  singles=set()
  for t,v,h in item['caps']:
   h=F(h);assert h>0
   total+=h
   eligible=cap(t,v)
   if len(eligible)==1:singles.update(eligible)
   for j in eligible:load[j]+=h
  assert max(load)<=1
  low=math.ceil(total)
  if 'branch' in item:
   b=item['branch']
   F0={q-1 for q in b['forced']}
   assert F0<=singles
   choices=[cap(*entry) for entry in b['caps']]
   def recurse(tree,yes,no):
    if len(tree)==3 and type(tree[0])==int:
     j=tree[0]-1;assert j in U-yes-no
     recurse(tree[1],yes|{j},no)
     recurse(tree[2],yes,no|{j})
     return
    if len(tree)==1 and type(tree[0])==int:
     assert choices[tree[0]]<=no
     return
    costs={};mass=F(0)
    for k,q in tree:
     h=F(q);assert h>0 and choices[k].isdisjoint(yes)
     mass+=h
     for i in choices[k]-no:costs[i]=costs.get(i,F(0))+h
    assert max(costs.values(),default=0)<=1
    assert len(yes-F0)+math.ceil(mass)>=b['goal']
   recurse(b['tree'],F0,set())
   low=max(low,len(F0)+b['goal'])
  assert low==item['lower']==len(K)
  print('Tone',eps/50000,'dB RMS, lower',low,'upper',len(K),'max.',round(math.sqrt(mx)/L/50000,7),flush=True)
if __name__=='__main__':wave();tone();recheck()
