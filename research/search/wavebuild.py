from tryspn import *
from pathlib import Path
import math
path=Path('virt/audit')
prev=json.load(open('pilot/data/proposals.json'))
n=len(G); L=10**11; Q=set(range(n))
s0=np.array([math.isqrt(int(x)) for x in np.load('G.npy').diagonal()])
def sparse(w,mass=False):
 a=np.rint(w*L).astype(np.int64)
 if mass:a[np.argmax(a)]+=L-a.sum()
 assert min(a)>=0
 return [[int(i+1),int(a[i])]for i in np.flatnonzero(a)]
def trial(block,ids,perm):
 b=np.zeros(n); b[ids]=1/s[ids]; b/=sum(b)
 t=(b*s)@X
 A=sorted(Q-set(block)); H=np.vstack([X[A]*s[A,None],t])
 g=H@H.T;w=prepare.propose(len(A),g/g.max())
 z=np.zeros(n)
 if perm:
  ix=sorted(perm)
  a,r=nnls(X[ix].T,-t)
  z[ix]=a/s[ix]
 return {'exclude':[i+1 for i in block],'target':sparse(b,True),'extra':sparse(z),'probe':[[A[k-1]+1,q] for k,q in w]}
def upper(p,ids):
 I=np.array(ids)-1;K=sorted(Q-set(I));e=p/100
 if p==10:
  W=np.eye(368)[[9,225]]
 else:
  W=np.array([solve(i,I)[1] for i in I])
 R=(X[I]-(W*s[None,:])@X/s[I,None])
 B=np.zeros((len(I),n))
 for h,i in enumerate(I):
  a,r=nnls(X[K].T,-X[i])
  active=np.array(K)[a>0]
  B[h,K]=a
  B[h,active]+=np.linalg.solve(C[np.ix_(active,active)],np.full(len(active),1e-7))
  assert np.min((np.eye(n)[i]+B[h])@C[:,K])>1e-9
 B=B*s[I,None]/s[None,:]
 T=(C[np.ix_(I,I)]-(B/s[I,None])@G@(B/s[I,None]).T-R@R.T/e**2)*np.outer(s[I]/s0[I],s[I]/s0[I])
 M,it=spn(T-1e-5,pad=.001)
 M=np.rint((M+M.T)*5e7).astype(np.int64)
 assert np.linalg.eigvalsh(M)[0]>0
 return dict(omitted=ids,recipes=[sparse(w,True) for w in W],shift=[sparse(b)for b in B],
             S=M.tolist(),Sden=10**8)
def create(p):
 rows=list(csv.DictReader(open('pilot/data/matches.csv')))
 F=[i for i in Q if float(rows[i]['hull_lower_nrmse'])>p/100]
 forced=[dict(exclude=[i+1],target=[[i+1,L]],extra=[],probe=prev['rows'][i])for i in F]
 new=[] if p==10 else [143,273,204,346,348,108,243]
 for i in new:
  forced.append(trial([i-1],[i-1],F))
  F.append(i-1)
 pairs=[[9,10],[225,226]] if p==10 else [[9,10],[11,12],[216,218],[225,226],[271,347]]
 tests=[]
 for i,j in pairs:
  tests.append(trial([i-1,j-1],[i-1,j-1] if i==271 else [i-1],F))
 solution=upper(p,[9,225] if p==10 else [9,12,71,96,146,167,191,218,225,232,259,298,337,347])
 return dict(limit=p,forced=forced,pairs=tests,**solution)
json.dump({'mass':L,'probe_mass':10**14,'cases':[create(p) for p in (10,20)]},open(path/'wave.json','w'),separators=(',',':'),default=int)
