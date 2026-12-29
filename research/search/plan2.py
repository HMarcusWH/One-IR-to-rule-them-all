from adv import *
import sys
sys.path.insert(0,'pilot/replay')
import prepare
def solve(i,B):
 ids=np.array(sorted(set(range(368))-set(B))+[i])
 mat=G[np.ix_(ids,ids)]/G.max()
 w=prepare.propose(len(ids)-1,mat)
 v=np.zeros(368)
 for k,q in w:v[ids[k-1]]=q/1e14
 return np.linalg.norm((v*s)@X-X[i]*s[i])/s[i],v
def q(i,K):
 a,b=nnls(X[K].T,-X[i]);return b
def levels(e):
 Q=set(range(368))
 rows=list(csv.DictReader(open('pilot/data/matches.csv')))
 cand={i for i in Q if float(rows[i]['hull_lower_nrmse'])<=e}
 print('raw',len(cand))
 while True:
  r={i:float(rows[i]['hull_lower_nrmse'])/q(i,sorted(Q-cand)) for i in cand}
  if max(r.values())<=e:break
  print('force',[(i+1,round(v,5)) for i,v in r.items() if v>e])
  cand={i for i in cand if r[i]<=e}
 qs={i:q(i,sorted(Q-cand)) for i in cand}
 print('cand',len(cand),[(i+1,round(v,5)) for i,v in sorted(r.items())])
 conflict=[]
 for i in cand:
  v,w=solve(i,[i])
  for j in np.nonzero(w)[0]:
   if j in cand:
    y=solve(i,[i,j])[0]/qs[i]
    if y>e:conflict.append((i,j))
 print('conflict',[(int(i+1),int(j+1)) for i,j in conflict])
 return cand,conflict
def test(O,e):
 O=sorted(O);K=sorted(set(range(368))-set(O))
 W=np.array([solve(i,O)[1] for i in O]);R=(X[O]-(W*s[None,:])@X/s[O,None])
 V=[]
 for i in O:
  a,r=nnls(X[K].T,-X[i]);V.append(X[i]+a@X[K])
 V=np.stack(V); T= X[O]@V.T+V@X[O].T-V@V.T-R@R.T/e**2
 return T
def matcheck(O,T):
 print('O',np.array(O)+1)
 print('diag',np.round(np.diag(T),4))
 print('diag neg PSD',np.linalg.eigvalsh(np.minimum(T,0)+np.diag(np.maximum(np.diag(T),0)))[:4])
 print('neg entries',[(O[i]+1,O[j]+1,round(float(T[i,j]),4)) for i,j in zip(*np.where(np.triu(T,1)<0))])
def combos(C,cc):
 for n in range(len(C)+1):
  found=0
  for s0 in itertools.combinations(sorted(C),n):
   o=C-set(s0)
   if any(i in o and j in o for i,j in cc):continue
   yield sorted(o)
   found+=1
  if found:return
if __name__=='__main__':
 for e in (.1,.2):
  C,cc=levels(e); options=list(combos(C,cc))
  print(len(options))
  sts=[]
  for o in options:
   T=test(o,e)
   if T.diagonal().min()<0:continue
   sts.append((np.linalg.eigvalsh(np.minimum(T,0)+np.diag(T.diagonal()))[0],o))
  print('valid',len(sts))
  if sts:
   o=max(sts)[1];matcheck(o,test(o,e))
