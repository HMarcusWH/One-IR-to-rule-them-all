from tone import *
from pathlib import Path
from scipy.optimize import linprog
from fractions import Fraction as F
import math,collections
P=Path('virt');scores=[];certs=[];L=10**10
allids=set(range(368)); I=sorted(allids)
tt=np.rint(T*10000).astype(np.int64)
(P/'audit'/'features.json').write_text(json.dumps(tt.tolist()))
def cone(i,v,e):
 # res = proposed minus target
 v=np.rint(v/np.linalg.norm(v)*1e10).astype(np.int64)
 rhs=sum(int(q)**2 for q in v)*int(50000*e)**2
 z=(tt-tt[i])@v;A=np.where(z<=math.isqrt(rhs))[0]
 assert i in A
 return tuple(A.tolist()),v.tolist()
def make(e):
 a=np.load(('cuts' if e<=3 else 'redo')+str(e)+'.npz')
 K=sorted(a['K'].tolist())
 if e>3:K=json.load(open("found"+str(e)+".json"))
 allcuts={}
 for i in I:
  ids=sorted(allids-{i})
  v=approx(T[ids],T[i])[2]
  if np.linalg.norm(v)>5*e:
   key,vi=cone(i,v,e)
   assert key==(i,)
   allcuts[key]=(i,vi)
 for i,v in zip(a['t'],a['v']):
  key,vi=cone(int(i),v,e)
  allcuts[key]=(int(i),vi)
 A=np.zeros((len(allcuts),len(I)))
 for j,k in enumerate(allcuts):A[j,list(k)]=1
 r=linprog(-np.ones(len(A)),A_ub=A.T,b_ub=np.ones(368))
 dual=[F(float(v)).limit_denominator(100000) for v in r.x]
 cover=[F(0)]*368
 out=[]
 for (key,(t,v)),h in zip(allcuts.items(),dual):
  if h<=0:continue
  out.append([t+1,v,str(h)])
  for i in key:cover[i]+=h
 assert max(cover)<=1
 lb=math.ceil(sum(dual))
 D={};errors=[]
 for i in I:
  if i in K:D[str(i+1)]=[[i+1,L]];errors.append(0);continue
  ids,u,v=approx(T[K],T[i])
  w=np.round(u*L).astype(np.int64);w[np.argmax(w)]+=L-w.sum()
  D[str(i+1)]=[[K[j]+1,int(q)] for j,q in zip(ids,w) if q>0]
  assert min(w)>=0
  errors.append(float(np.linalg.norm((w/L)@T[np.array(K)[ids]]-T[i])/5))
 assert max(errors)<=e,(e,max(errors))
 assert lb<=len(K)
 print(e,len(K),lb,'certs',len(out),'max',max(errors),'median',np.median(errors),'avg',np.mean(errors))
 name=f'tone_{int(100*e):03d}.json'
 (P/'models'/name).write_text(json.dumps(dict(limit_db=e,den=L,anchors={str(i+1):tt[i].tolist() for i in K},recipes=D),separators=(',',':')))
 certs.append({'model':name,'lower':lb,'caps':out})
 scores.append(dict(limit_db=e,minimum_at_least=lb,demonstrated=len(K),exact_minimum=int(lb==len(K)),max_error_db=max(errors),median_error_db=np.median(errors),mean_error_db=np.mean(errors)))
for e in [.5,.75,1.,1.25,1.5,1.75,2.,2.5,3.,3.5,4.,5.]:make(e)
(P/'audit'/'caps.json').write_text(json.dumps(certs,separators=(',',':')))
with (P/'palette_counts.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=scores[0].keys());w.writeheader();w.writerows(scores)
