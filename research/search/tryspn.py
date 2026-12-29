from cross import *
O=np.array([9,12,71,96,146,167,191,218,225,232,259,298,337,347])-1
def spn(A,it=4000,pad=1e-3):
 B=A.copy()
 for i in range(it):
  d,P=np.linalg.eigh(B)
  if min(d)>0:return B,i
  B=np.minimum(A,(P*np.maximum(d,pad))@P.T)
 return B,np.linalg.eigvalsh(B)[0]
if __name__=='__main__':
 T=test(O,.2)
 print('eig',spn(T)[1])
 for ids in [[8],[11],[8,11],[8,11,224],[224]]:
  print(ids,spn(test(sorted(set(O)-set(ids)),.2))[1])
 print(T.round(3))
