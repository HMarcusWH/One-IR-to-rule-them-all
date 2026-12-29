import os,csv,json
from scipy.optimize import milp,Bounds,LinearConstraint
from scipy.spatial.distance import cdist
import numpy as np
from scipy.sparse import csr_matrix
T=np.array([float(r['target'])for r in csv.DictReader(open('pilot/data/spectra_db.csv'))]).reshape(-1,25)
T=np.round(T,4)
def approx(X,f,tol=1e-8,goal=-1):
 # minimize f-PQ over rows P
 z=X-f; v=(z*z).sum(1)
 ids=[int(np.argmin(v))]; a=np.ones(1)
 for it in range(500):
  res=a@z[ids];u=z@res
  if res@res<goal or u.min()>=res@res-tol:
   return ids,a,res
  k=int(np.argmin(u))
  if k in ids:return ids,a,res
  ids.append(k); a=np.r_[a,0.]
  while True:
   M=np.ones((len(ids)+1,len(ids)+1)); M[-1,-1]=0; M[:-1,:-1]=z[ids]@z[ids].T
   w=np.linalg.solve(M,np.r_[np.zeros(len(ids)),1.])[:-1]
   if np.min(w)>0:a=w;break
   ix=np.flatnonzero(w<=0)
   j=ix[np.argmin(a[ix]/(a[ix]-w[ix]))]
   a+=a[j]/(a[j]-w[j])*(w-a);a=np.delete(a,j);ids.pop(j)
 raise RuntimeError
def distances(K):
 return np.array([np.linalg.norm(approx(T[[i for i in K if i!=t]],T[t])[2])/5 for t in range(368)])
if __name__=='__main__':
 d=distances(range(368));print(np.percentile(d,[0,10,25,50,75,90,100]))
 np.save('t-dist.npy',d)
 for db in [.5,.75,1,1.5,2,2.5,3,3.5,4,5]:
  K=np.where(d>db)[0].tolist()
  ds=distances(K)
  print(db,'forced',len(K),'more',np.sum(np.logical_and(d<=db,ds>db)), 'max',max(ds[d<=db]))
