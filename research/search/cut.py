from tone import *
import sys,time
d=np.load('t-dist.npy')
rng=np.random.default_rng(128)
def add(t,K,e,expand=False):
 Z=T-T[t];pool=sorted(K-{t})
 v=None;mask=None
 while True:
  ids,a,res=approx(T[pool],T[t],goal=(e*5)**2)
  q=np.linalg.norm(res)
  if q<=e*5+1e-10:break
  r=Z@(res/q)
  cap=np.where(r<=e*5+1e-9)[0]
  assert not set(pool)&set(cap)
  if mask is None or len(cap)<=len(mask):mask=cap;v=res
  if len(cap)<2 or not expand:break
  if expand=='single' or len(cap)<8:
   i=cap[np.argmax(r[cap])]
   if i==t:break
   pool.append(i)
  else:
   v2=cap[np.argsort(-r[cap])[:len(cap)//2]]
   pool.extend(list(v2[v2!=t]))
 return (tuple(mask.tolist()),v) if mask is not None else ((),None)
def calc(e,lim):
 st=time.time()
 F=set(np.where(d>e)[0].tolist());U=set(range(len(T)))-F
 cuts={};K=F
 for j in range(1000):
  misses=0
  for t in U-K:
   b,v=add(t,K,e,True)
   if b:
    assert not K&set(b)
    cuts[b]=(t,v);misses+=1
  if not misses:break
  if j%5==0:print(j,'total',len(K),'misses',misses,'cuts',len(cuts), 'bestcut',min(map(len,cuts)),round(time.time()-st,2),flush=True)
  A=np.zeros((len(cuts),len(T)))
  for k,key in enumerate(cuts):A[k,list(key)]=1
  r=milp(1+rng.random(368)/1000,integrality=1,bounds=Bounds(0,1),constraints=LinearConstraint(csr_matrix(A),1,np.inf),options={'time_limit':1,'mip_rel_gap':0})
  K=F|set(np.where(r.x>.5)[0].tolist())
  if time.time()-st>lim:break
 print('end',e,len(K),len(cuts),misses,round(time.time()-st,2))
 np.savez('cuts'+str(e)+'.npz',K=np.array(sorted(K)),A=A,t=np.array([v[0]for v in cuts.values()]),v=np.stack([v[1]for v in cuts.values()]))
if __name__=='__main__':calc(float(sys.argv[1]),float(sys.argv[2]))
