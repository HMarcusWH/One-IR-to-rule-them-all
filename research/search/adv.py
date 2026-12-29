import csv,json,itertools
import numpy as np
from scipy.optimize import nnls
G=np.load('G.npy').astype(float)
s=np.sqrt(G.diagonal())
X=np.linalg.cholesky(G)/s[:,None]
C=X@X.T
def mats(p):
 rec=[r for r in csv.DictReader(open('pilot/data/replacements.csv')) if r['limit_pct']==str(p)]
 om=sorted(set(int(r['target'])-1 for r in rec))
 M=np.zeros_like(G)
 for r in rec:M[int(r['target'])-1,int(r['source'])-1]=int(r['weight_numerator'])/1e14
 E=(np.eye(len(X))-M)[om]*s[None,:]/s[om,None]
 return np.array(om), E, E@C@E.T
if __name__=='__main__':
 for p in (10,20):
  om,E,R=mats(p)
  K=np.setdiff1d(range(368),om)
  V=[]
  for j,i in enumerate(om):
   a,q=nnls(X[K].T,-X[i],maxiter=5000)
   v=X[i]+a@X[K];V.append(v)
   print(i+1,round(R[j,j]**.5,4),round(q,4),round(R[j,j]**.5/q,4),len(np.where(a>0)[0]))
  V=np.array(V)
  print('pair correction', np.min(V@X.T),'check')
  print('miss',np.min(X[om]@V.T+V@X[om].T-V@V.T-R/(p*.01)**2))
