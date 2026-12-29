from bnb import *
import json,math
from fractions import Fraction as F
def encode(e,name):
 A,forced,p=load(e)
 n=len(p['K'])-len(forced)-(e>3)
 result=search(A,n,100)
 if result is None or 'sol' in str(result):print('inconclusive',e);return
 caps=[];memo={}
 def ref(i):
  if i not in memo:
   memo[i]=len(caps)
   v=p['v'][i]
   caps.append([int(p['t'][i])+1,np.rint(v/np.linalg.norm(v)*1e10).astype(np.int64).tolist()])
  return memo[i]
 def build(x):
  if len(x)==3:return [x[0]+1,build(x[1]),build(x[2])]
  if x[1] is not None:return [ref(x[1])]
  return [[ref(i),str(F(w).limit_denominator(10**7))]for i,w in x[0].items()]
 tree=build(result)
 json.dump(dict(forced=(forced+1).tolist(),tree=tree,caps=caps,goal=int(n)),open(name,'w'),separators=(',',':'))
 print('ok',e,n,len(caps))
if __name__=='__main__':encode(float(sys.argv[1]),sys.argv[2])
