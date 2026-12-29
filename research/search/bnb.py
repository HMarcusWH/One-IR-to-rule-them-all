from scipy.optimize import linprog
import numpy as np,sys,itertools
from scipy.sparse import csr_matrix
from time import time
def load(e):
 p=np.load(('cuts' if e<3 else 'redo')+str(e)+'.npz')
 A=p['A']
 forced=np.where(np.load('t-dist.npy')>e)[0]
 return A,forced,p
def search(A,cap,timeLimit):
 c=0;best=cap;start=time()
 def branch(rows,cols,path,lim):
  nonlocal c,best
  c+=1
  if time()-start>timeLimit:raise TimeoutError()
  if not rows.size:
   if len(path)<best:best=len(path);print('sol found',len(path),path,flush=True)
   return ([],'sol')
  B=A[rows][:,cols]
  if B.sum(1).min()==0:return ([],int(rows[B.sum(1).argmin()]))
  r=linprog(-np.ones(len(B)),A_ub=csr_matrix(B.T),b_ub=np.ones(len(cols)))
  if r.fun < -lim+0.99999:return ({int(i):float(q)for i,q in zip(rows,r.x)if q>1e-8},None)
  x=-r.ineqlin.marginals
  if np.max(x-np.floor(x+1e-8))<=1e-7:
   if len(path)-round(r.fun)<best:best=len(path)-round(r.fun);print('sol int',best,flush=True)
   return (list(path)+cols[x>0.5].tolist(),'sol')
  k=np.argmax(np.minimum(x,1-x))
  a=int(cols[k]);new=cols[cols!=a]
  return a,branch(rows[A[rows,a]==0],new,path+[a],lim-1),branch(rows,new,path,lim)
 try:res=branch(np.arange(len(A)),np.flatnonzero(A.sum(0)),[],cap);print(c,len(str(res)),best,flush=True);return res
 except TimeoutError:print('time',c,best)
if __name__=='__main__':
 for e in [1.75,3.5,4.,5.]:
  A,forced,p=load(e)
  print(e, len(forced),flush=True)
  search(A,len(p['K'])-len(forced),8)
