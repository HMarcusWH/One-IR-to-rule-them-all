from cut import *
from scipy.optimize import linprog
def redo(e,l):
 p=np.load('cuts'+str(e)+'.npz')
 cuts={tuple(np.where(row>0)[0].tolist()):(i,v) for row,i,v in zip(p['A'],p['t'],p['v'])}
 st=time.time()
 F=set(np.where(d>e)[0].tolist());U=set(range(len(T)))-F
 K=set(p['K'].tolist());best=1000
 for j in range(500):
  misses=0
  for t in U-K:
   b,v=add(t,K,e,True)
   if b:
    assert not K&set(b)
    cuts[b]=(t,v);misses+=1
  if len(K)+misses<best:
   goal=set(K)
   for t in U-K:
    if add(t,K,e,False)[0]:goal.add(t)
   for t in sorted(goal-F):
    n=goal-{t}
    if all(not add(i,n,e,False)[0]for i in U-n):goal=n
   best=len(goal)
  A=np.zeros((len(cuts),len(T)))
  for k,key in enumerate(cuts):A[k,list(key)]=1
  r=linprog(-np.ones(len(A)),A_ub=A.T,b_ub=np.ones(368))
  lb=len(F)-round(r.fun,5)
  if j%5==0 or not misses:print(j,'total',len(K),'misses',misses,'cuts',len(cuts), 'best',best,'LP',lb,round(time.time()-st,2),flush=True)
  if j%3==0 or not misses or time.time()-st>l:np.savez('redo'+str(e)+'.npz',K=np.array(sorted(goal)),A=A,t=np.array([v[0]for v in cuts.values()]),v=np.stack([v[1]for v in cuts.values()]))
  if (not misses and j>0 and (r.success and len(K)<=int(np.ceil(lb)))) or time.time()-st>l:break
  cols=np.nonzero(A.sum(0))[0]
  # Discard subset-dominated rows.
  order=np.argsort(A.sum(1));keep=[]
  M=A[:,cols].astype(bool)
  for i in order:
   if not keep or not np.any(~M[keep][:,~M[i]].any(axis=1)):keep.append(i)
  A=A[keep][:,cols]
  r=milp(1+rng.random(len(cols))*.00001,integrality=1,bounds=Bounds(0,1),constraints=LinearConstraint(csr_matrix(A),1,np.inf),options={'time_limit':4,'mip_rel_gap':0})
  if r.x is None:continue
  K=F|set(cols[r.x>.5].tolist())
  if len(K)>int(np.ceil(lb)) or (not misses and K==goal):K.remove(list(K-F)[int(rng.integers(len(K-F)))])
if __name__=='__main__':redo(float(sys.argv[1]),float(sys.argv[2]))
