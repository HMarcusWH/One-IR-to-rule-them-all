from plan2 import *
def prep(O):
 O=sorted(O);K=sorted(set(range(368))-set(O))
 W=np.array([solve(i,O)[1] for i in O]);R=(X[O]-(W*s[None,:])@X/s[O,None])
 return K,W,R
def check(O,e=.2):
 K,W,R=prep(O)
 A=X[O]; B=X[K]
 def testone(x):
  v=x@A
  a,r=nnls(B.T,-v)
  return np.linalg.norm(x@R)/r
 val=np.array([testone(x)for x in np.eye(len(O))])
 pairs=[]
 for i,j in itertools.combinations(range(len(O)),2):
  if A[i]@A[j]>0.3:continue
  sc=np.max([testone(np.eye(len(O))[i]*u+np.eye(len(O))[j]*(1-u)) for u in [.1,.25,.5,.75,.9]])
  if sc>e:pairs.append((O[i]+1,O[j]+1,round(sc,5)))
 print('pairs',pairs)
 print('scores',np.round(val,5))
if __name__=='__main__':
 O=np.array([9,11,71,96,146,167,191,218,225,232,259,271,298,337,347])-1
 check(O)
 from scipy.optimize import milp,Bounds,LinearConstraint
 from scipy.spatial.distance import cdist
 T=np.array([float(r['target'])for r in csv.DictReader(open('pilot/data/spectra_db.csv'))]).reshape(-1,25)
 D=cdist(T,T)/5
 for db in [1,1.5,2,2.5,3,4,5]:
  M=D<=db
  r=milp(np.ones(368),integrality=1,bounds=Bounds(0,1),constraints=LinearConstraint(M,1,np.inf),options={'time_limit':2})
  b=milp(-np.ones(368),integrality=1,bounds=Bounds(0,1),constraints=LinearConstraint(M,0,1),options={'time_limit':2})
  print('dB',db,r.fun,-b.fun)
