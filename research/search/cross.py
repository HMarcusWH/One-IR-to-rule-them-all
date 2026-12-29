from explore import *
def signed(i,j,t,f):
 o=[i,j];v=t*X[i]+(1-t)*X[j]
 y=nnls(X[f].T,-v)[1]
 ids=sorted(set(range(368))-set(o))
 H=np.vstack([X[ids]*s[ids,None]*(t/s[i]+(1-t)/s[j]),v])
 A=H@H.T;w=prepare.propose(len(ids),A/A.max())
 return np.linalg.norm(v-np.array([b/1e14 for k,b in w])@H[[k-1 for k,b in w]])/y
def cop(A):
 # near SPN via alternating projections
 B=A.copy();R=np.zeros_like(A)
 for i in range(500):
  d,P=np.linalg.eigh(B+R)
  V=(P*np.maximum(d,1e-4))@P.T
  R+=B-V
  B=np.minimum(A,V)
  if i%10==0 and np.linalg.eigvalsh(B)[0]>0:return i
 return np.linalg.eigvalsh(B)[0]
if __name__=='__main__':
 O=np.array([9,11,71,96,146,167,191,218,225,232,259,271,298,337,347])-1
 C,cc=levels(.2)
 for j in [259,337,347]:
  print('271 vs',j,[round(signed(270,j-1,t,sorted(set(range(368))-C)),6)for t in [.5,.55,.6,.65,.7,.75,.80,.85,.9]])
 for o in list(combos(C,cc))[:]:
  o.remove(270)
  T=test(o,.2)
  print([i+1 for i in o if i<12 or i in [215,217,224,225]],'cop',cop(T),'tightest pair',np.min(T+np.sqrt(np.outer(np.diag(T),np.diag(T)))))
